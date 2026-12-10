#!/usr/bin/python3 -I
"""Root-owned SSH forced-command receiver. One policy file per project and environment."""
import argparse
from contextlib import contextmanager, nullcontext
from datetime import datetime
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

DIGEST = r"sha256:[0-9a-f]{64}"


def trusted(path, directory=False):
    if not path.is_absolute() or path.resolve(strict=True) != path:
        raise ValueError("Caminho de operação inválido")
    for item in (*path.parents, path):
        info = item.stat()
        kind = stat.S_ISDIR if item != path or directory else stat.S_ISREG
        if not kind(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
            raise ValueError("Requer arquivo e diretórios administrativos protegidos")


def request(policy, data):
    if set(data) not in ({"environment", "revision", "image"}, {"environment", "revision", "image", "release"}) or data["environment"] != policy["environment"]:
        raise ValueError("Ambiente de release divergente")
    if not re.fullmatch(r"[0-9a-f]{40}", data["revision"]) or not re.fullmatch(
        re.escape(policy["repository"]) + "@" + DIGEST, data["image"]
    ):
        raise ValueError("Origem, digest ou revisão inválida")
    return {key: data[key] for key in ("image", "revision")}


def record(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(json.dumps(data).encode())
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
        if os.name == "posix":
            fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
    finally:
        tmp.unlink(missing_ok=True)


def verify_image(version, run, cached=False):
    image = version["image"]
    inspect = ["image", "inspect", "--format", '{{index .Config.Labels "org.opencontainers.image.revision"}}', image]
    if cached:
        try:
            label = run(inspect, image)
        except subprocess.CalledProcessError:
            cached = False
    if not cached:
        run(["pull", image], image)
        label = run(inspect, image)
    if label != version["revision"]:
        raise ValueError("Revisão da imagem divergente")


def install(policy, wanted, old, state_path, run, *, publication=None, cached=False):
    """Persist the intent before replacement and reconcile interrupted runs under the caller's lock."""
    svc = policy["service"]
    prefix = ["compose", "--project-name", policy["project"], "-f", policy["compose"]]

    def invoke(args, image):
        return run(args, image)

    def activate(version):
        image = version["image"]
        verify_image(version, invoke, cached)
        invoke([*prefix, "up", "--no-build", "--no-deps", "--detach", "--wait", "--wait-timeout", "120", svc], image)
        cid = invoke([*prefix, "ps", "-q", svc], image)
        if not re.fullmatch(r"[a-f0-9]{12,64}", cid):
            raise ValueError("Instância implantada ausente ou ambígua")
        result = json.loads(invoke(["inspect", "--format", "{{json .}}", cid], image))
        if result["Config"]["Image"] != image or result["State"].get("Health", {}).get("Status") != "healthy":
            raise ValueError("Healthcheck ou digest em execução divergente")

    current = old.get("current")
    if "pending" in old:
        if current:
            activate(current)
        else:
            invoke([*prefix, "rm", "--stop", "--force", svc], old["pending"]["image"])
        old.pop("pending")
        record(state_path, old)
    if wanted is None:
        wanted = old.get("previous")
        if not wanted:
            raise ValueError("Sem release anterior verificada")
    # First adoption needs explicit registration of the existing release to avoid replacing unknown state.
    if current is None and invoke([*prefix, "ps", "--all", "-q", svc], wanted["image"]):
        raise ValueError("Instância existente sem estado de release; reconcilie antes da adoção")
    record(state_path, {**old, "pending": wanted})
    try:
        activate(wanted)
    except (ValueError, KeyError, subprocess.SubprocessError):
        if current:
            activate(current)
        else:
            invoke([*prefix, "rm", "--stop", "--force", svc], wanted["image"])
        record(state_path, old)
        raise
    new = {"current": wanted, "previous": current if current != wanted else old.get("previous")}
    if publication or old.get("publication"):
        new["publication"] = publication or old["publication"]
    record(state_path, new)
    return new


def read_policy(policy_path):
    trusted(policy_path)
    policy = json.loads(policy_path.read_bytes())
    trusted(Path(policy["compose"]))
    folder = Path(policy["state_directory"])
    trusted(folder, directory=True)
    if policy["environment"] not in ("beta", "prod") or not all(re.fullmatch("[a-z0-9][a-z0-9_-]*", policy[k])
                                                               for k in ("service", "project")):
        raise ValueError("Perfil administrativo inválido")
    if not re.fullmatch(r"ghcr\.io/[a-z0-9_.-]+/[a-z0-9_.-]+", policy["repository"]):
        raise ValueError("Registry não permitido")
    return policy


def docker(argv, image):
    env = {"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "HOME": "/root", "RELEASE_IMAGE": image}
    return subprocess.check_output(["/usr/bin/docker", *argv], text=True, env=env, timeout=300).strip()


@contextmanager
def locked(path):
    import fcntl
    with path.open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def owned_state(path):
    if not path.exists():
        return {}
    trusted(path)
    return json.loads(path.read_bytes())


def single_beta(policy):
    if policy["environment"] != "beta":
        return None
    compose = Path(policy["compose"])
    root = Path(policy["stack_root"]) if "stack_root" in policy else None
    if root is None:
        # Existing generated policies predate stack_root. Resolve their canonical
        # compose layout; independent, administrator-supplied policies stay usable.
        if len(compose.parents) < 4 or compose.parents[2].name != "deploy":
            return None
        root = compose.parents[3]
        if not (root / "stack.json").exists():
            if (root / "bootstrap.py").exists() or (root / ".runtime" / "files.json").exists():
                raise ValueError("Manifesto da stack ausente; restaurar stack.json antes da release")
            return None
    if compose != root / "deploy" / "beta" / policy["service"] / "compose.json":
        raise ValueError("Compose do beta fora da raiz da stack")
    stack_file = root / "stack.json"
    trusted(stack_file)
    stack = json.loads(stack_file.read_bytes())
    project = stack["project"]
    if not re.fullmatch("[a-z][a-z0-9-]{0,15}", project):
        raise ValueError("Projeto de stack inválido")
    if stack["profile"] == "dual" and stack.get("beta_mode", "always-on-active") == "always-on-active":
        return None
    if stack["profile"] != "single" or stack.get("beta_mode", "on-demand") != "on-demand":
        raise ValueError("Modo de execução do beta inválido")
    return root, project


def beta_is_open(project, runtime=Path("/run/stack-beta"), boot_id=Path("/proc/sys/kernel/random/boot_id")):
    marker = runtime / project / "open.json"
    if not marker.exists():
        return False
    trusted(marker)
    return json.loads(marker.read_bytes()) == {"project": project, "boot_id": boot_id.read_text().strip()}


def release_order(value):
    if not isinstance(value, dict) or set(value) != {"published_at", "id"} or type(value["id"]) is not int or value["id"] <= 0:
        raise ValueError("Identificação da publicação inválida")
    stamp = value["published_at"]
    if not isinstance(stamp, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", stamp):
        raise ValueError("Data da publicação inválida")
    datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ")
    return stamp, value["id"]


def deliver(policy, data, old, path, run, *, awake):
    wanted = request(policy, data) if data is not None else None
    publication = None
    if wanted:
        previous = old.get("publication")
        if previous and "release" not in data:
            raise ValueError("Receptor já usa ordenação de releases; atualize o workflow")
        if "release" in data:
            order = release_order(data["release"])
            publication = {"release": data["release"], "version": wanted}
            if previous:
                prior = release_order(previous["release"])
                if order < prior:
                    return {"outcome": "superseded"}
                if order == prior and wanted != previous["version"]:
                    raise ValueError("Esta publicação já está vinculada a outra imagem ou revisão")
                if order == prior and wanted != (old.get("desired") or old.get("current")):
                    return {"outcome": "superseded"}  # An administrator rolled this version back.
    if awake:
        updated = install(policy, wanted, old, path, run, publication=publication)
        return {"outcome": "active", **updated["current"], "current": updated["current"]}
    if wanted is None:
        if old.get("desired") and not old.get("current"):
            record(path, {k: v for k, v in old.items() if k != "desired"})
            return {"outcome": "cancelled"}
        cancelling = old.get("desired") and old["desired"] != old.get("current")
        wanted = old.get("current") if cancelling else old.get("previous")
        if not wanted:
            raise ValueError("Sem release anterior verificada")
    verify_image(wanted, run)
    state = {**old, "desired": wanted}
    if publication:
        state["publication"] = publication
    record(path, state)
    return {"outcome": "staged", "desired": wanted}


def activate_desired(policy_path):
    """Operator bootstrap only. Caller holds the stack's .bootstrap.lock throughout beta startup."""
    policy = read_policy(Path(policy_path))
    if single_beta(policy) is None:
        raise ValueError("A ativação manual requer uma stack single e o ambiente beta")
    folder = Path(policy["state_directory"])
    path = folder / "release.json"
    with locked(folder / "release.lock"):
        state = owned_state(path)
        wanted = state.get("desired") or state.get("current") or state.get("pending")
        if not wanted:
            return {"outcome": "empty"}
        wanted = request(policy, {"environment": "beta", **wanted})
        result = install(policy, wanted, state, path, docker, cached=True)
        return {"outcome": "active", "current": result["current"]}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("policy", type=Path)
    cli.add_argument("--rollback", action="store_true", help="Somente administrador local")
    args = cli.parse_args()
    if os.geteuid() or os.environ.get("SSH_ORIGINAL_COMMAND") or (args.rollback and "SSH_CONNECTION" in os.environ):
        cli.error("Receptor restrito a uma operação fixa")
    policy = read_policy(args.policy)
    if not args.rollback:
        raw = sys.stdin.buffer.read(2049)
        if len(raw) > 2048:
            raise ValueError("Pedido excessivo")
        data = json.loads(raw)
    else:
        data = None
    os.umask(0o077)
    beta = single_beta(policy)
    folder = Path(policy["state_directory"])
    path = folder / "release.json"
    with locked(beta[0] / ".bootstrap.lock") if beta else nullcontext():
        with locked(folder / "release.lock"):
            result = deliver(policy, data, owned_state(path), path, docker, awake=not beta or beta_is_open(beta[1]))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
