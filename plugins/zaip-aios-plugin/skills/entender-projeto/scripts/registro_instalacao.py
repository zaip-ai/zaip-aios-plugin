"""Registro local do setup. Caminhos do registro só são chaves de comparação."""
import json
from pathlib import Path
import re


from project_config import MODOS, OLD_PROFILES
MARKER = ".agents/zaip-aios/version.md"
NUMBER = r"(?:0|[1-9][0-9]*)"
VERSION = rf"{NUMBER}\.{NUMBER}\.{NUMBER}"
HEADER = "# ZAIP-AIOS\n\nVersão: "
DETAILS = "\n\nRegistro do setup do projeto.\n\n```json\n"


def package_version():
    script = Path(__file__).resolve()
    directory = script.parents[3]
    if script.parent.name == "tools" and script.parents[1].name == ".agents":
        directory = script.parents[1]
    path = directory / "plugin.json"
    if directory.name == ".agents" and (directory / "zaip-aios/plugin.json").exists():
        path = directory / "zaip-aios/plugin.json"
    if not path.exists() and directory.name == "catalog":
        path = directory.parent / "plugin/plugin.json"
    manifest = json.loads(path.read_bytes())
    version = manifest["version"]
    if not isinstance(version, str) or not re.fullmatch(VERSION, version):
        raise ValueError(f"Versão do pacote inválida em {path}.")
    return version


def read_record(raw, target, *, exigir_perfil=False):
    if exigir_perfil and raw is None:
        raise ValueError("Prepare o projeto para usar a calibração.")
    if raw is None:
        return None, {}, [], {}, None
    text = raw.decode("utf-8-sig").replace("\r\n", "\n")
    minimal = re.fullmatch(r"(?:# ZAIP-AIOS\n+)?(?:Versão: )?(" + VERSION + r")", text.strip())
    if minimal:
        check_version(minimal[1], target)
        if exigir_perfil:
            raise ValueError("Atualize o setup para usar a calibração.")
        return minimal[1], {}, [], {}, None
    match = re.fullmatch(re.escape(HEADER) + rf"({VERSION}|pendente)" + re.escape(DETAILS)
                         + r"(.+)\n```\n?", text, re.S)
    if not match:
        raise ValueError(f"Registro de instalação não reconhecido: {MARKER}.")
    previous, payload = match.groups()
    state = json.loads(payload)
    if not isinstance(state, dict) or set(state) - {"perfil_esforco"} != {"alvo", "arquivos", "squads", "preferencias", "estado"}:
        raise ValueError(f"Campos inválidos em {MARKER}.")
    modo = state.get("perfil_esforco")
    modo = OLD_PROFILES.get(modo, modo)
    if "perfil_esforco" in state and modo not in MODOS:
        raise ValueError(f"Perfil de esforço inválido em {MARKER}.")
    if exigir_perfil and (modo is None or state["estado"] != "verificado"):
        raise ValueError("Atualize ou conclua o setup antes de calibrar.")
    hashes, squads, preferences = state["arquivos"], state["squads"], state["preferencias"]
    if (not isinstance(hashes, dict) or not all(isinstance(v, str) and re.fullmatch(r"[a-f0-9]{64}", v)
                                                for v in hashes.values())
            or not isinstance(squads, list) or not all(isinstance(s, str) for s in squads)
            or not isinstance(preferences, dict) or not isinstance(state["alvo"], str)
            or not re.fullmatch(VERSION, state["alvo"])):
        raise ValueError(f"Dados inválidos em {MARKER}.")
    for recorded in (previous, state["alvo"]):
        if recorded != "pendente":
            check_version(recorded, target)
    return None if previous == "pendente" else previous, hashes, squads, preferences, modo


def check_version(recorded, target):
    if tuple(map(int, recorded.split("."))) > tuple(map(int, target.split("."))):
        raise ValueError(f"Projeto registra {recorded}, mais recente que o plugin {target}.")


def render_record(version, target, hashes, squads, preferences, pending, modo):
    state = {"perfil_esforco": modo, "alvo": target, "arquivos": hashes, "squads": squads, "preferencias": preferences,
             "estado": "pendente" if pending else "verificado"}
    body = json.dumps(state, sort_keys=True, ensure_ascii=False, indent=2)
    return (HEADER + (version or "pendente") + DETAILS + body + "\n```\n").encode()
