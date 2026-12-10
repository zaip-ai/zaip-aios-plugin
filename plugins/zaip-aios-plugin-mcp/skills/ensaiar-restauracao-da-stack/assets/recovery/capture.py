"""Capture a quiesced Linux Compose project for the offline recovery drill. Binary stdout only."""
import argparse
import hashlib
import io
import json
import os
import re
from pathlib import Path
import stat
import subprocess
import sys
import tarfile
import tempfile
import time


LOCAL_DOCKER = ["docker", "--host", "unix:///var/run/docker.sock"]


def docker(*args):
    return subprocess.check_output([*LOCAL_DOCKER, *args], text=True).strip()


def inspect(obj, kind):
    return json.loads(docker(kind, "inspect", obj))[0]


class Measured:
    def __init__(self, source):
        self.source = source
        self.digest = hashlib.sha256()

    def read(self, count):
        data = self.source.read(count)
        self.digest.update(data)
        return data


def include(archive, source, target, records, device=None):
    st = source.lstat()
    if target in records:
        return
    if device is not None and st.st_dev != device:
        raise ValueError("nested mount needs an explicit snapshot")
    if not (stat.S_ISREG(st.st_mode) or stat.S_ISDIR(st.st_mode)):
        raise ValueError("links and special files require a dedicated backup adapter")
    item = tarfile.TarInfo(target)
    item.uid, item.gid, item.mode = st.st_uid, st.st_gid, st.st_mode & 0o777
    item.mtime = int(st.st_mtime)
    if stat.S_ISDIR(st.st_mode):
        item.type = tarfile.DIRTYPE
        archive.addfile(item)
        records[target] = None
        for child in sorted(source.iterdir()):
            include(archive, child, target + "/" + child.name, records, st.st_dev)
    else:
        item.size = st.st_size
        with source.open("rb") as stream:
            reader = Measured(stream)
            archive.addfile(item, reader)
        if source.stat().st_mtime_ns != st.st_mtime_ns:
            raise RuntimeError("file changed during backup")
        records[target] = reader.digest.hexdigest()


def quiescent(containers, volumes):
    for obj in containers:
        if inspect(obj, "container")["State"]["Status"] not in ("exited", "created"):
            raise RuntimeError("stop the selected services before capture")
    for volume in volumes:
        if docker("ps", "-q", "--filter", "volume=" + volume):
            raise RuntimeError("a writer is using a selected volume")


def pair_role(stack, project, volatile=Path("/run/stack-pair"), durable=Path("/var/lib/stack-pair"),
              boot_file=Path("/proc/sys/kernel/random/boot_id")):
    if stack.get("beta_mode") != "always-on-active":
        return None
    node = stack.get("node", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", node) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", project):
        raise ValueError("invalid pair labels")
    active, epoch = volatile/project/node/"active.json", durable/project/node/"epoch.json"
    if active.is_file() and epoch.is_file():
        lease = json.loads(active.read_bytes())
        if (isinstance(lease, dict) and lease.get("node") == node and
                lease.get("boot_id") == boot_file.read_text().strip() and lease == json.loads(epoch.read_bytes())):
            return "active"
    return "standby"


def cold_inventory(name, spec, config, root, ids, binds, volumes):
    """Inspect named stores even after compose rm; never create a source resource."""
    project = config["name"]
    found = {}
    absent_files = []
    host_mounts = False
    for mount in spec.get("volumes", []):
        if not isinstance(mount, str) or ":" not in mount:
            raise ValueError("unsupported cold mount in " + name)
        src = mount.split(":", 1)[0]
        if src.startswith("/"):
            host_mounts = True
            continue
        if src.startswith("./"):
            path = (root / src).resolve()
            if not path.is_relative_to(root) or path == root:
                raise ValueError("missing or external cold bind in " + name)
            if not path.exists():
                if ids:
                    raise ValueError("missing bind for an installed cold service")
                absent_files.append(src)
            else:
                binds[path.relative_to(root).as_posix()] = path
            continue
        definition = config.get("volumes", {}).get(src)
        if not isinstance(definition, dict) or definition.get("external") or definition.get("driver", "local") != "local":
            raise ValueError("unsupported cold volume in " + name)
        expected_name = definition.get("name", project + "_" + src)
        matches = docker("volume", "ls", "-q", "--filter", "label=com.docker.compose.project=" + project,
                         "--filter", "label=com.docker.compose.volume=" + src).splitlines()
        if not matches:
            if ids or expected_name in docker("volume", "ls", "-q").splitlines():
                raise ValueError("missing or unowned cold volume " + src)
            found[src] = False
            continue
        if matches != [expected_name]:
            raise ValueError("ambiguous cold volume " + src)
        vol = inspect(expected_name, "volume")
        path = Path(vol["Mountpoint"])
        if vol["Driver"] != "local" or vol.get("Options") or not path.is_dir():
            raise ValueError("unsupported volume backing " + src)
        volumes[expected_name] = (src, path)
        found[src] = True
    for item in spec.get("env_file", []):
        if not isinstance(item, str):
            raise ValueError("use a local env file path")
        file = (root / item).resolve()
        if not file.is_relative_to(root) or file == root:
            raise ValueError("external cold environment")
        if file.is_file():
            binds[file.relative_to(root).as_posix()] = file
        elif ids:
            raise ValueError("missing environment for installed cold service")
        else:
            absent_files.append(item)
    return {"installed": bool(ids), "volumes": found, "unmaterialized_files": sorted(set(absent_files)), "host_mounts": host_mounts}


def capture(root, selected):
    config = json.loads((root / "compose.json").read_text())
    project = config["name"]
    services = config["services"]
    names = selected or list(services)
    if set(names) - services.keys() or len(names) != len(set(names)):
        raise ValueError("unknown or repeated service")
    stack_file = root / "stack.json"
    stack = json.loads(stack_file.read_bytes()) if stack_file.is_file() else {}
    if (any(spec.get("labels", {}).get("io.zaip.stack.environment") == "beta" for spec in services.values())
            and stack.get("beta_mode") not in ("on-demand", "always-on-active")):
        raise ValueError("beta services require a known source lifecycle policy")
    captured_role = pair_role(stack, project)
    cold_services = {}
    cold_container_ids = {}
    records, image_ids, binds, volumes, gaps, containers = {}, {}, {}, {}, [], []
    for name in names:
        ids = docker("ps", "-aq", "--filter", "label=com.docker.compose.project=" + project,
                     "--filter", "label=com.docker.compose.service=" + name).split()
        spec = services[name]
        cold = captured_role == "standby" or (stack.get("beta_mode") == "on-demand" and
                spec.get("labels", {}).get("io.zaip.stack.environment") == "beta")
        if cold:
            cold_container_ids[name] = ids
            cold_services[name] = cold_inventory(name, spec, config, root, ids, binds, volumes)
            if cold_services[name]["host_mounts"]:
                gaps.append("host mount: " + name)
        if not ids and cold:
            # The absent container has no observed runtime image ID. Never pull or start it.
            continue
        if len(ids) != 1:
            raise ValueError("expected one installed container for " + name)
        obj = inspect(ids[0], "container")
        containers.append(ids[0])
        image_ids[name] = obj["Image"]
        for mount in obj["Mounts"]:
            path = Path(mount["Source"])
            if mount["Type"] == "volume":
                vol = inspect(mount["Name"], "volume")
                labels = vol["Labels"] or {}
                if labels.get("com.docker.compose.project") != project:
                    raise ValueError("volume belongs to a different Compose project")
                label = labels.get("com.docker.compose.volume")
                if not label or label not in config.get("volumes", {}) or not path.is_dir():
                    raise ValueError("unsupported external volume in " + name)
                volumes[mount["Name"]] = (label, path)
            elif mount["Type"] == "bind" and path.is_relative_to(root) and path != root:
                binds[path.relative_to(root).as_posix()] = path
            else:
                gaps.append("host mount: " + name)
        for item in services[name].get("env_file", []):
            if not isinstance(item, str):
                raise ValueError("use a local env file path")
            path = (root / item).resolve()
            if not path.is_relative_to(root) or not path.is_file():
                raise ValueError("environment file outside this project")
            binds[path.relative_to(root).as_posix()] = path
    if selected is None:
        owned = docker("volume", "ls", "-q", "--filter", "label=com.docker.compose.project=" + project).splitlines()
        if set(owned) - set(volumes):
            raise ValueError("unmapped project volumes require a dedicated capture")
    quiescent(containers, volumes)
    files = ["compose.json", "stack.json"]
    if selected is None:
        files.append(".runtime")
    for f in files:
        if (root / f).exists():
            binds[f] = root / f
    with tempfile.TemporaryDirectory(prefix="recovery-images-") as tmp:
        images = Path(tmp) / "images.tar"
        if image_ids:
            subprocess.run([*LOCAL_DOCKER, "image", "save", "-o", str(images), *sorted(set(image_ids.values()))], check=True)
        else:
            with tarfile.open(images, "w"):
                pass
        with tarfile.open(fileobj=sys.stdout.buffer, mode="w|") as archive:
            for rel, path in sorted(binds.items()):
                include(archive, path, "project/" + rel, records)
            for label, path in sorted(volumes.values()):
                include(archive, path, "volumes/" + label, records)
            include(archive, images, "images.tar", records)
            quiescent(containers, volumes)
            for name, previous in cold_services.items():
                now = docker("ps", "-aq", "--filter", "label=com.docker.compose.project=" + project,
                             "--filter", "label=com.docker.compose.service=" + name).split()
                if now != cold_container_ids[name] or cold_inventory(name, services[name], config, root, now, {}, {}) != previous:
                    raise ValueError("cold inventory changed during backup")
            if pair_role(stack, project) != captured_role:
                raise ValueError("pair role changed during backup")
            manifest = dict(version=1, pair_role=captured_role, captured=int(time.time()), services=image_ids, entries=records, cold_services=cold_services,
                            omitted=sorted(set(services) - set(names)), gaps=sorted(set(gaps)),
                            external=["business database and authentication provider"])
            data = json.dumps(manifest, sort_keys=True).encode()
            header = tarfile.TarInfo("recovery-manifest.json")
            header.size = len(data)
            archive.addfile(header, io.BytesIO(data))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stack", type=Path)
    parser.add_argument("--service", action="append")
    args = parser.parse_args()
    if os.name != "posix" or os.geteuid() != 0 or sys.stdout.isatty():
        parser.error("requires root on the Linux source and a binary pipe")
    capture(args.stack.resolve(), args.service)

