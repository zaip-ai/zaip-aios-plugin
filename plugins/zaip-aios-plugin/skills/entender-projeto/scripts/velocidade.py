"""Permissão de Fast no projeto. A velocidade efetiva pertence ao chat raiz."""
import os
from pathlib import Path
import re
import tomllib

from task_queue import atomic, local

CONFIG = ".codex/config.toml"
KEY = "allow-fast-mode-via-chat"
DEFAULT_ALLOW_FAST = True
BLOCK = b"fast_mode = false # ZAIP-AIOS"
LEGACY = {b'service_tier = "default" # ZAIP-AIOS', b'service_tier = "fast" # ZAIP-AIOS'}


def permission(data, fallback=DEFAULT_ALLOW_FAST):
    if KEY in data and "fast" in data:
        raise ValueError(f"Use apenas {KEY}. Remova a chave antiga fast.")
    value = data.get(KEY, data.get("fast", fallback))
    if type(value) is not bool:
        raise ValueError(f"{KEY} exige true ou false.")
    return value


def speed_request(root, config, action):
    """O controle nativo muda o próximo turno. Nunca grave o tier no projeto."""
    allowed = config["ativo"] and config["allow_fast"]
    if action == "fast-on":
        if not allowed:
            raise ValueError("Fast bloqueado pelo projeto. A permissão não foi alterada.")
        current = check_speed(root, allowed)
        if current and tomllib.loads(current.decode("utf8")).get("features", {}).get("fast_mode") is False:
            raise ValueError(f"Fast bloqueado por configuração personalizada em {CONFIG}.")
    elif action != "fast-off":
        raise ValueError("Pedido de velocidade desconhecido.")
    return {KEY: allowed, "destino": "chat_raiz", "aplicado": False,
            "velocidade_solicitada": "fast" if action == "fast-on" else "standard"}


def chat_policy(allowed, observed=None):
    """Avalie a observação desta chamada. Nunca memorize a seleção do chat."""
    if observed not in (None, "standard", "fast", "ultrafast"):
        raise ValueError("Velocidade do chat desconhecida.")
    if not allowed and observed in ("fast", "ultrafast"):
        raise ValueError("Fast bloqueado no projeto. Volte a Standard no chat raiz antes de delegar.")
    return {KEY: allowed, "origem_velocidade": "chat_raiz", "velocidade_observada": observed}


def plan_speed(root, allowed):
    """Gerencie apenas o bloqueio. Preserve opções da equipe e remova o tier antigo."""
    home = Path.home().resolve()
    global_dir = Path(os.environ.get("CODEX_HOME") or home / ".codex").resolve()
    if root.resolve() == home or (root / ".codex").resolve() == global_dir:
        raise ValueError("A velocidade só pode ser definida no projeto.")
    path = local(root / CONFIG)
    original = path.read_bytes() if path.exists() else None
    data = original or b""
    settings = tomllib.loads(data.decode("utf8"))
    lines = data.splitlines(keepends=True)
    newline = b"\r\n" if b"\r\n" in data else b"\n"
    if lines and lines[0].rstrip(b"\r\n") in LEGACY:
        lines.pop(0)
        settings.pop("service_tier")
    features = settings.get("features", {})
    if not isinstance(features, dict):
        raise ValueError(f"Confira features em {CONFIG}.")
    current = features.get("fast_mode")
    if current is not None and type(current) is not bool:
        raise ValueError(f"features.fast_mode inválido em {CONFIG}.")
    if allowed and current is False:
        for pos, line in enumerate(lines):
            if line.rstrip(b"\r\n") in (BLOCK, b"features." + BLOCK):
                lines.pop(pos)
                del features["fast_mode"]
                if not features and line.startswith(b"features."):
                    del settings["features"]
                break
    elif not allowed:
        if current is True or settings.get("service_tier") in ("fast", "priority", "ultrafast"):
            raise ValueError(f"Fast personalizado em {CONFIG}. Preserve e revise o conflito antes de bloquear.")
        if current is None:
            header = next((i for i, line in enumerate(lines)
                           if re.fullmatch(rb"\s*\[\s*features\s*\]\s*(?:#.*)?", line.strip())), None)
            if header is None:
                lines.insert(0, b"features." + BLOCK + newline)
            else:
                if not lines[header].endswith(b"\n"):
                    lines[header] += newline
                lines.insert(header + 1, BLOCK + newline)
            settings.setdefault("features", {})["fast_mode"] = False
    updated = b"".join(lines)
    if tomllib.loads(updated.decode("utf8")) != settings:
        raise ValueError(f"Confira o bloqueio de Fast em {CONFIG}.")
    return original, updated if updated or original is not None else None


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


def check_speed(root, allowed):
    before, after = plan_speed(root, allowed)
    if before != after:
        raise ValueError("Reaplique a permissão de Fast para sincronizar o bloqueio do projeto.")
    return before
