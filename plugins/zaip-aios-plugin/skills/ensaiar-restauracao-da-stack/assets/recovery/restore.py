"""Recover in a disposable Linux VM with a fresh Docker daemon and no outbound network."""
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

from probes import check_service


def verify_cold_volume(folder, label, entries):
    prefix = "volumes/" + label
    expected = {k: v for k, v in entries.items() if k == prefix or k.startswith(prefix + "/")}
    actual = {prefix: None}
    for path in folder.rglob("*"):
        key = prefix + "/" + path.relative_to(folder).as_posix()
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError("unexpected entry in restored volume")
        if path.is_dir():
            actual[key] = None
        else:
            digest = sha256()
            with path.open("rb") as file:
                for block in iter(lambda: file.read(1024 * 1024), b""):
                    digest.update(block)
            actual[key] = digest.hexdigest()
    if actual != expected:
        raise ValueError("restored cold volume differs from authenticated backup")


def restore(args, reader):
    if os.name != "posix" or os.geteuid() != 0 or not args.socket.is_socket():
        raise ValueError("restore requires root and the Unix socket of the disposable Linux VM")
    # Stay on the local socket selected by the operator. Never use an ambient Docker context.
    cli = ["docker", "--host", "unix://" + str(args.socket.resolve())]
    def docker(*command):
        result = subprocess.run(cli + list(command), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        if result.returncode:
            raise RuntimeError("Docker command failed: " + command[0])
        return result.stdout.strip()

    if docker("info", "--format", "{{.ID}}") != args.engine_id:
        raise ValueError("wrong Docker engine")
    if (docker("ps", "-aq") or docker("image", "ls", "-aq") or docker("volume", "ls", "-q")
            or set(docker("network", "ls", "--format", "{{.Name}}").splitlines()) - {"none", "host", "bridge"}):
        raise ValueError("restore requires a fresh, empty Docker engine")
    # A default route can expose real providers or clients during service startup.
    for family in ("-4", "-6"):
        if subprocess.check_output(["ip", family, "route", "show", "default"], text=True).strip():
            raise ValueError("close the VM's external network before restore")
    expected = json.loads(args.probes.read_text())
    if not isinstance(expected, dict):
        raise ValueError("invalid operator probe plan")
    with tempfile.TemporaryDirectory(dir=args.scratch, prefix="restore-") as td, ExitStack() as cleanup:
        work = Path(td)
        manifest = reader(args, work)
        doc = json.loads((work / "project/compose.json").read_text())
        project, nets, services, volumes = "offline-restore", {}, {}, {}
        stack_file = work / "project/stack.json"
        stack = json.loads(stack_file.read_bytes()) if stack_file.is_file() else {}
        mode = stack.get("beta_mode")
        if (any(spec.get("labels", {}).get("io.zaip.stack.environment") == "beta" for spec in doc["services"].values())
                and mode not in ("on-demand", "always-on-active")):
            raise ValueError("beta services require a known archived lifecycle policy")
        pair = manifest.get("pair_role")
        if mode == "always-on-active" and pair not in (None, "active", "standby"):
            raise ValueError("invalid captured role")
        standby = mode == "always-on-active" and pair != "active"
        results = {}
        cold = dict(manifest.get("cold_services", {}))
        cold_volumes = set()
        if manifest["services"]:
            docker("image", "load", "-i", str(work / "images.tar"))
        for name, image in manifest["services"].items():
            if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name) or not re.fullmatch("sha256:[0-9a-f]{64}", image):
                raise ValueError("invalid service or image")
            if docker("image", "inspect", "--format", "{{.Id}}", image) != image:
                raise ValueError("image identity mismatch")
            source = doc["services"][name]
            beta = source.get("labels", {}).get("io.zaip.stack.environment") == "beta"
            if standby or beta and mode == "on-demand":
                if name not in cold:
                    # A capture from the previous kit may have images and volume data
                    # without the cold-service inventory. Require those mounted stores.
                    cold[name] = {"installed": True, "volumes": {m.split(":")[0]: True for m in source.get("volumes", [])
                                   if m.split(":")[0] in doc.get("volumes", {})}}
                continue
            # Only this subset of the generated template is valid in the rehearsal.
            if (source.get("privileged") or source.get("devices") or source.get("cap_add")
                    or source.get("pid") or source.get("network_mode")
                    or any(v.startswith("/") for v in source.get("volumes", []))):
                results[name] = "omitted-host-integration"
                continue
            allowed = ("command","entrypoint","user","working_dir","volumes","env_file","environment",
                       "read_only","healthcheck","cap_drop","pids_limit","networks","depends_on","tmpfs",
                       "cpus","mem_limit","mem_reservation","memswap_limit","cpu_shares","cpu_period","cpu_quota")
            srv = {k: source[k] for k in allowed if k in source}
            if source.get("cgroup_parent"):
                raise ValueError("qualify the custom cgroup of this active service in the recovery lab")
            srv.update(image=image, pull_policy="never", restart="no", security_opt=["no-new-privileges:true"])
            for net in srv.get("networks", ["default"]):
                nets[net] = {"internal": True}
            bindings = []
            for mount in srv.get("volumes", []):
                src = mount.split(":")[0]
                if src.startswith("./"):
                    p = (work / "project" / src).resolve()
                    if not p.is_relative_to(work / "project") or not p.exists():
                        raise ValueError("missing or external bind")
                    bindings.append(mount)
                else:
                    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", src):
                        raise ValueError("invalid volume")
                    volumes[src] = {}
                    bits = mount.split(":")
                    bindings.append({"type":"volume","source":src,"target":bits[1],
                                     "read_only":len(bits) == 3 and bits[2] == "ro","volume":{"nocopy":True}})
            if bindings:
                srv["volumes"] = bindings
            for ef in srv.get("env_file", []):
                p = (work / "project" / ef).resolve()
                if not p.is_relative_to(work / "project") or not p.is_file():
                    raise ValueError("missing private environment")
            services[name] = srv
        for name, info in cold.items():
            spec = doc["services"][name]
            if not standby and (mode != "on-demand" or spec.get("labels", {}).get("io.zaip.stack.environment") != "beta"):
                raise ValueError("cold inventory is inconsistent with source policy")
            for label, present in info["volumes"].items():
                if not re.fullmatch(r"[a-z0-9][a-z0-9-]*",label) or label not in doc.get("volumes",{}) or type(present) is not bool:
                    raise ValueError("invalid cold volume declaration")
                if present:
                    cold_volumes.add(label)
                elif (work/"volumes"/label).exists():
                    raise ValueError("unexpected data for an unmaterialized volume")
        if not services and not cold:
            raise ValueError("no services can start in the isolated VM")
        cfg = work / "project/offline-compose.json"
        cfg.write_text(json.dumps({"name":project,"services":services,"networks":nets,"volumes":volumes}))
        compose = ["compose","-f",str(cfg)]
        try:
            if services:
                docker(*compose, "create", "--pull", "never")
            for vol in sorted(cold_volumes - set(volumes)):
                resource = project + "_" + vol
                docker("volume", "create", "--name", resource)
                cleanup.callback(docker, "volume", "rm", resource)
            for vol in sorted(set(volumes) | cold_volumes):
                name = project + "_" + vol
                folder = Path(docker("volume","inspect","--format","{{.Mountpoint}}",name))
                source = work / "volumes" / vol
                if not source.is_dir() or not folder.is_dir() or any(folder.iterdir()):
                    raise ValueError("missing or nonempty volume")
                # GNU cp preserves numeric ownership and permissions, including the volume root.
                subprocess.run(["cp","-a",str(source) + "/.",str(folder)], check=True)
                if vol in cold_volumes:
                    verify_cold_volume(folder, vol, manifest["entries"])
            for name, info in cold.items():
                results[name] = "cold-data-verified" if info["installed"] or any(info["volumes"].values()) else "cold-not-materialized"
            if services:
                docker(*compose, "start")
            for name in services:
                container = docker(*compose,"ps","-aq",name)
                try:
                    results[name] = check_service(name, container, docker, expected.get(name), work / "project")
                except Exception:
                    results[name] = "failed"
        finally:
            # This VM/disk must still be destroyed after the receipt, including imported layers.
            if services:
                docker(*compose,"down","--volumes","--remove-orphans")
        return dict(operation="restore", sha256=args.sha256, captured=manifest["captured"],
                    age_seconds=max(0,int(time.time())-manifest["captured"]), services=results, cold_services=cold, pair_role=pair,
                    omitted=manifest["omitted"], gaps=manifest["gaps"], external=manifest["external"],
                    passed=all(v in ("verified", "cold-data-verified", "cold-not-materialized") for v in results.values()) and not manifest["omitted"] and not manifest["gaps"])

