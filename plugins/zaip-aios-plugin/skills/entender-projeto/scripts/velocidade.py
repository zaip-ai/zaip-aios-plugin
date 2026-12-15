"""Preferência da sessão principal, compartilhada pelos especialistas do projeto."""
import os
from pathlib import Path
import tomllib

from task_queue import atomic, local

CONFIG = ".codex/config.toml"
HEADERS = {flag: f'service_tier = "{tier}" # ZAIP-AIOS\n'.encode()
           for flag, tier in ((False, "default"), (True, "fast"))}


def plan_speed(root, fast):
    """Altere somente a linha gerenciada, mantendo o restante byte a byte."""
    home = Path.home().resolve()
    global_dir = Path(os.environ.get("CODEX_HOME") or home / ".codex").resolve()
    if root.resolve() == home or (root / ".codex").resolve() == global_dir:
        raise ValueError("A velocidade só pode ser definida no projeto.")
    path = local(root / CONFIG)
    original = path.read_bytes() if path.exists() else None
    data = original or b""
    settings = tomllib.loads(data.decode("utf8"))
    tier = "fast" if fast else "default"
    if settings.get("service_tier") == tier:
        return original, original
    line, _, rest = data.partition(b"\n")
    if "service_tier" in settings:
        if line.rstrip(b"\r") != HEADERS[not fast].rstrip():
            raise ValueError(f"service_tier personalizado em {CONFIG}. Preserve a escolha da equipe e revise o conflito.")
        data = rest
    updated = HEADERS[fast] + data
    if tomllib.loads(updated.decode("utf8")) != {**settings, "service_tier": tier}:
        raise ValueError(f"Confira a configuração de velocidade em {CONFIG}.")
    return original, updated


def save_settings(root, path, original, updated, speed):
    before, after = speed
    target = local(root / CONFIG)
    if (target.read_bytes() if target.exists() else None) != before:
        raise ValueError(f"{CONFIG} mudou durante a operação. Releia o projeto.")
    if (local(path).read_bytes() if path.exists() else None) != original:
        raise ValueError("O setup mudou durante a operação. Releia o projeto.")
    if original != updated:
        atomic(path, updated, create=original is None)
    if before != after:
        try:
            local(target.parent, True).mkdir(exist_ok=True)
            if (local(target).read_bytes() if target.exists() else None) != before:
                raise ValueError(f"Configuração alterada em {CONFIG}.")
            atomic(target, after, create=before is None)
        except (OSError, ValueError):
            if original is not None and original != updated and local(path).read_bytes() == updated:
                atomic(path, original)
            raise


def check_speed(root, fast):
    before, after = plan_speed(root, fast)
    if before != after:
        raise ValueError("Velocidade divergente em setup.json e config.toml. Reaplique a escolha de Fast.")
    return "fast" if fast else "default"
