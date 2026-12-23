"""Resolve o esforço de uma delegação no projeto preparado, em leitura."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
import sys

if sys.version_info < (3, 11):
    sys.exit("A calibração requer Python 3.11 ou superior. Use o mesmo Python da instalação.")

from identidades import check_selected
from project_config import consultar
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
FIXOS = {"Balanced": FIXOS_EQUILIBRADO, "Economic": FIXOS_ECONOMICO}
DINAMICOS = {
    "Balanced": {"leve": "low", "normal": "medium", "critica": "high"},
    "Economic": {"leve": "low", "normal": "low", "critica": "medium"},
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
    if modo == "Uniform":
        return {}
    ativas = {"model": "gpt-6.3-astra", **preferencias}
    if papel in FIXOS[modo]:
        ativas.setdefault("model_reasoning_effort", FIXOS[modo][papel])
    return ativas


def cabecalho_preferencias(ativas):
    return "".join(f"{k} = {json.dumps(ativas[k], ensure_ascii=False)}\n"
                   for k in sorted(ativas, reverse=True)).encode()


def plano(projeto, papel, sinais, modelo_chat=None, esforco_chat=None, *,
          velocidade_chat=None, esforco_extra=None, disponiveis=(), objetivo="", aceite="", limite_minutos=None):
    if bool(modelo_chat) != bool(esforco_chat):
        raise ValueError("Informe juntos o modelo e o esforço observados no chat.")
    config = consultar(projeto)
    if not config["ativo"] or not config["delegar"]:
        raise ValueError("Delegação desativada no setup do projeto. Continue no chat principal.")
    registro = projeto / MARKER
    raw = registro.read_bytes() if registro.is_file() else None
    target = "5.9.0"
    version, hashes, _, saved, profile = read_record(raw, target, exigir_perfil=True)
    if version != target or (profile, saved) != (config["perfil"], config["preferencias"]):
        raise ValueError("Atualize o setup e confira o perfil antes de delegar.")
    catalogo = Path(__file__).with_name("organograma.json")
    fichas = json.loads(catalogo.read_bytes())["agents"]
    nomes = [item["role"] for item in fichas if item["name"].casefold() == papel.casefold()]
    if len(nomes) == 1:
        papel = nomes[0]
    ficha = next((item for item in fichas if item["role"] == papel), None)
    if not ficha:
        raise ValueError("Papel desconhecido: " + papel)
    check_selected(projeto, fichas, {papel}, hashes)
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
    if modo == "Uniform":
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
    from velocidade import chat_policy, check_speed
    check_speed(projeto, config["allow_fast"])
    resultado = {**chat_policy(config["allow_fast"], velocidade_chat),
                 "orchestration": config["orchestration"], "perfil": modo, "papel": papel, "criticidade": risco, "sinais": sorted(set(sinais)),
                 "origem": origem, "esforco_planejado": effort, "modelo_configurado": modelo,
                 "parametros_chamada": parametros}
    # Preserve o campo legado, limitado a opções de esforço e modelo.
    resultado["chamada"] = {"agent_type": papel, "task_name": ficha["task_name"], **parametros}
    resultado["nickname"] = ficha["nickname"]
    if not esforco_extra:
        return resultado
    if esforco_extra not in {"max", "persistent"}:
        raise ValueError("Esforço adicional desconhecido.")
    if esforco_extra == "persistent":
        if not objetivo.strip() or not aceite.strip() or not limite_minutos or limite_minutos < 1:
            raise ValueError("Informe objetivo, aceite verificável e limite positivo em minutos.")
        resultado["execucao"] = {"objetivo": objetivo.strip(), "aceite": aceite.strip(),
                                  "limite_minutos": limite_minutos}
    if origem != "criticidade":
        resultado["restricao"] = "O esforço segue o perfil, a preferência explícita ou o chat uniforme."
    elif esforco_extra == "persistent" and modelo != "gpt-6.3-astra":
        resultado["restricao"] = "O modo persistente exige um agente com GPT-6.3 Astra."
    elif esforco_extra not in disponiveis:
        resultado["restricao"] = "O cliente precisa oferecer esse esforço na chamada do agente."
    else:
        resultado.update(origem="sob-demanda", esforco_planejado=esforco_extra)
        parametros["reasoning_effort"] = esforco_extra
        resultado["chamada"]["reasoning_effort"] = esforco_extra
    return resultado


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--projeto", type=Path, default=Path.cwd())
    cli.add_argument("--papel", required=True)
    cli.add_argument("--sinal", action="append", choices=sorted(SINAIS), default=[])
    cli.add_argument("--modelo-chat", help="Modelo observado na sessão para reproduzir a escolha uniforme.")
    cli.add_argument("--esforco-chat", help="Esforço observado na mesma sessão.")
    cli.add_argument("--esforco-extra", choices=["max", "persistent"], help="Somente nesta delegação.")
    cli.add_argument("--disponivel", choices=["max", "persistent"], action="append", default=[],
                     help="Nível anunciado pelo cliente para o modelo e a ferramenta de delegação.")
    cli.add_argument("--objetivo", default="")
    cli.add_argument("--aceite", default="")
    cli.add_argument("--limite-minutos", type=int)
    cli.add_argument("--velocidade-chat", choices=("standard", "fast", "ultrafast"))
    args = cli.parse_args()
    try:
        resultado = plano(args.projeto, args.papel, args.sinal, args.modelo_chat, args.esforco_chat,
                          velocidade_chat=args.velocidade_chat, esforco_extra=args.esforco_extra, disponiveis=args.disponivel,
                          objetivo=args.objetivo, aceite=args.aceite, limite_minutos=args.limite_minutos)
        print(json.dumps(resultado, ensure_ascii=True))
    except (OSError, ValueError) as erro:
        cli.exit(1, f"Calibração: {erro}\n")
