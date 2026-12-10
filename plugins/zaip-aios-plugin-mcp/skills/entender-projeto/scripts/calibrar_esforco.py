"""Resolve o esforço de uma delegação no projeto preparado, em leitura."""
import argparse
import json
from hashlib import sha256
from pathlib import Path

from config_projeto import consultar
from registro_instalacao import MARKER, package_version, read_record


FIXOS_EQUILIBRADO = {
    "zaip-agent-security-auditor": "high",
    "zaip-agent-reviewer": "high",
    "zaip-agent-designer": "medium",
    "zaip-agent-writer": "low",
}
FIXOS_ECONOMICO = {
    **FIXOS_EQUILIBRADO,
    "zaip-agent-finalizer": "medium",
    "zaip-agent-customer-support": "low",
    "zaip-agent-sdr": "low",
    "zaip-agent-social-community": "low",
}
FIXOS = {"equilibrado": FIXOS_EQUILIBRADO, "economico": FIXOS_ECONOMICO}
DINAMICOS = {
    "equilibrado": {"leve": "low", "normal": "medium", "critica": "high"},
    "economico": {"leve": "low", "normal": "low", "critica": "medium"},
}
CRITICOS = {"producao", "acao-externa", "irreversivel", "seguranca-dados",
            "migracao", "auditoria-ampla", "reversao-complexa"}
SINAIS = CRITICOS | {"local-delimitada", "incerteza", "entre-sistemas", "retrabalho", "custo-alto"}


def classificar(sinais):
    sinais = set(sinais)
    desconhecidos = sinais - SINAIS
    if desconhecidos:
        raise ValueError("Sinais desconhecidos: " + ", ".join(sorted(desconhecidos)))
    if (sinais & CRITICOS or {"incerteza", "entre-sistemas"} <= sinais
            or {"retrabalho", "custo-alto"} <= sinais):
        return "critica"
    if sinais == {"local-delimitada"}:
        return "leve"
    return "normal"


def preferencias_ativas(modo, papel, preferencias):
    if modo == "uniforme":
        return {}
    ativas = dict(preferencias)
    if papel in FIXOS[modo]:
        ativas.setdefault("model_reasoning_effort", FIXOS[modo][papel])
    return ativas


def cabecalho_preferencias(ativas):
    return "".join(f"{k} = {json.dumps(ativas[k], ensure_ascii=False)}\n"
                   for k in sorted(ativas, reverse=True)).encode()


def plano(projeto, papel, sinais, modelo_chat=None, esforco_chat=None):
    if bool(modelo_chat) != bool(esforco_chat):
        raise ValueError("Informe juntos o modelo e o esforço observados no chat.")
    config = consultar(projeto)
    if not config["ativo"] or not config["delegar"]:
        raise ValueError("Delegação desativada no setup do projeto. Continue no chat principal.")
    registro = projeto / MARKER
    raw = registro.read_bytes() if registro.is_file() else None
    _, hashes, _, _, _ = read_record(raw, package_version(), exigir_perfil=True)
    catalogo = Path(__file__).resolve().parents[1] / "assets/organograma.json"
    fichas = json.loads(catalogo.read_bytes())["agents"]
    ficha = next((item for item in fichas if item["role"] == papel), None)
    if not ficha:
        raise ValueError("Papel desconhecido: " + papel)
    # Detecta um perfil personalizado ou parcial antes de recomendar o despacho.
    caminho = ".codex/agents/" + ficha["file"]
    perfil_local = (projeto / caminho).read_bytes()
    if sha256(perfil_local).hexdigest() != hashes.get(caminho):
        raise ValueError("Perfil local diverge do setup. Confira " + caminho)
    risco = classificar(sinais)
    modo, preferencias = config["perfil"], config["preferencias"]
    ativas = preferencias_ativas(modo, papel, preferencias.get(papel, {}))
    # O registro também pode vir de uma edição com outros padrões por papel.
    if not perfil_local.startswith(cabecalho_preferencias(ativas) + b"name = "):
        raise ValueError("O papel precisa de outro TOML. Reaplique o setup e recarregue os perfis no host.")
    if modo == "uniforme":
        origem, effort = "chat", None
    elif "model_reasoning_effort" in ativas:
        origem = "preferencia" if "model_reasoning_effort" in preferencias.get(papel, {}) else "papel"
        effort = ativas["model_reasoning_effort"]
    else:
        origem, effort = "criticidade", DINAMICOS[modo][risco]
    parametros = {}
    modelo = ativas.get("model")
    if origem == "criticidade":
        parametros["reasoning_effort"] = effort
    elif origem == "chat" and modelo_chat and esforco_chat:
        modelo, effort = modelo_chat, esforco_chat
        parametros = {"model": modelo, "reasoning_effort": effort}
    return {"perfil": modo, "papel": papel, "criticidade": risco, "sinais": sorted(set(sinais)),
            "origem": origem, "esforco_planejado": effort, "modelo_configurado": modelo,
            "parametros_chamada": parametros}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--projeto", type=Path, default=Path.cwd())
    cli.add_argument("--papel", required=True)
    cli.add_argument("--sinal", action="append", choices=sorted(SINAIS), default=[])
    cli.add_argument("--modelo-chat", help="Modelo observado na sessão para reproduzir a escolha uniforme.")
    cli.add_argument("--esforco-chat", help="Esforço observado na mesma sessão.")
    args = cli.parse_args()
    try:
        print(json.dumps(plano(args.projeto, args.papel, args.sinal, args.modelo_chat, args.esforco_chat), ensure_ascii=True))
    except (OSError, ValueError) as erro:
        cli.exit(1, f"Calibração: {erro}\n")
