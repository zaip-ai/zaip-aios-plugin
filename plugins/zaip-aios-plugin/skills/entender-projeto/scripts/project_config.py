"""Configuração editável do projeto ZAIP-AIOS. Execute na raiz do projeto."""
import argparse
import json
from pathlib import Path

ARQUIVO = ".agents/zaip-aios/setup.json"
ROUTES = ("Direct", "Executive", "Hierarchical")
MODOS = ("Balanced", "Economic", "Uniform")


def inicial(perfil="Balanced", preferencias=None):
    return {"versao": 1, "ativo": True, "delegar": True, "perfil": perfil, "allow_fast": True, "orchestration": "Executive",
            "preferencias": {} if preferencias is None else preferencias}


def sem_duplicatas(pares):
    objeto = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError(f"Chave duplicada em {ARQUIVO}: {chave}")
        objeto[chave] = valor
    return objeto


FIELDS = dict(versao="version", ativo="enabled", delegar="delegate", perfil="profile", allow_fast="allow-fast-mode-via-chat", orchestration="orchestration", preferencias="preferences")
OLD_PROFILES = {"equilibrado": "Balanced", "economico": "Economic", "uniforme": "Uniform"}


def external(data):
    return {FIELDS[k]: v for k, v in data.items()}


def carregar(raw, migrate=False):
    dados = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=sem_duplicatas)
    if isinstance(dados, dict):
        from velocidade import KEY, permission
        allowed = permission(dados)
        dados.pop("fast", None)
        dados[KEY if "version" in dados else "allow_fast"] = allowed
        dados.setdefault("orchestration", "Executive")
        if dados["orchestration"] not in ROUTES:
            raise ValueError("orchestration exige Direct, Executive ou Hierarchical.")
    if isinstance(dados, dict) and dados.keys() == set(FIELDS.values()):
        dados = {k: dados[v] for k, v in FIELDS.items()}
    elif migrate and isinstance(dados, dict) and dados.keys() == FIELDS.keys():
        dados["perfil"] = OLD_PROFILES.get(dados["perfil"], dados["perfil"])
    else:
        raise ValueError(f"Confira as chaves de {ARQUIVO}: {', '.join(FIELDS.values())}.")
    if type(dados["versao"]) is not int or dados["versao"] != 1:
        raise ValueError(f"Versão incompatível em {ARQUIVO}.")
    if any(type(dados[campo]) is not bool for campo in ("ativo", "delegar", "allow_fast")):
        raise ValueError(f"enabled, delegate e allow-fast-mode-via-chat exigem true ou false em {ARQUIVO}.")
    if dados["perfil"] not in MODOS:
        raise ValueError(f"Perfil inválido em {ARQUIVO}. Opções: {', '.join(MODOS)}.")
    prefs = dados["preferencias"]
    if not isinstance(prefs, dict):
        raise ValueError(f"preferences exige um objeto em {ARQUIVO}.")
    for papel, campos in prefs.items():
        if (not papel.startswith("zaip-agent-") or not isinstance(campos, dict)
                or campos.keys() - {"model", "model_reasoning_effort"}
                or any(not isinstance(v, str) or not v.strip() or not v.isprintable() for v in campos.values())):
            raise ValueError(f"Preferência inválida para {papel} em {ARQUIVO}.")
    return dados


def codificar(dados):
    return (json.dumps(external(dados), ensure_ascii=False, indent=2) + "\n").encode("utf8")


def consultar(raiz):
    from task_queue import local
    arquivo = local(raiz / ARQUIVO)
    if not arquivo.is_file():
        raise ValueError(f"Configuração ausente em {arquivo}. Reaplique o setup do projeto.")
    return carregar(arquivo.read_bytes())


def configurar(raiz, acao):
    from task_queue import BACKLOG, atomic, exclusive, local
    if acao == "status":
        return consultar(raiz)
    with exclusive(raiz, BACKLOG):
        arquivo = local(raiz / ARQUIVO)
        original = arquivo.read_bytes()
        dados = carregar(original)
        if acao in ("fast-on", "fast-off"):
            raise ValueError("A velocidade pertence ao chat. Use o controle do chat raiz.")
        if acao in ("permitir-fast", "bloquear-fast"):
            from velocidade import plan_speed, save_settings
            dados["allow_fast"] = acao == "permitir-fast"
            speed = plan_speed(raiz, dados["allow_fast"])
            save_settings(raiz, arquivo, original, codificar(dados), speed)
            from dashboard import refresh_project
            refresh_project(raiz)
            return dados
        if acao in ROUTES:
            dados["orchestration"] = acao
            if local(arquivo).read_bytes() != original:
                raise ValueError("O setup mudou. Releia o arquivo.")
            if original != codificar(dados):
                atomic(arquivo, codificar(dados))
                from dashboard import refresh_project
                refresh_project(raiz)
            return dados
        desejado = acao == "ativar"
        if dados["ativo"] != desejado:
            dados["ativo"] = desejado
            if local(arquivo).read_bytes() != original:
                raise ValueError("Configuração alterada durante a operação. Releia o arquivo.")
            atomic(arquivo, codificar(dados))
            from dashboard import refresh_project
            refresh_project(raiz)
        return dados


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acao", choices=("status", "ativar", "desativar", "permitir-fast", "bloquear-fast", "fast-on", "fast-off", *ROUTES), default="status", nargs="?")
    parser.add_argument("--projeto", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        root = args.projeto.resolve()
        if args.acao in ("fast-on", "fast-off"):
            from velocidade import KEY
            cfg = consultar(root)
            allowed = cfg["ativo"] and cfg["allow_fast"]
            if args.acao == "fast-on" and not allowed:
                raise ValueError("Fast bloqueado pelo projeto. A permissão não foi alterada.")
            result = {KEY: allowed, "destino": "chat_raiz", "aplicado": False,
                      "velocidade_solicitada": "fast" if args.acao == "fast-on" else "standard"}
        else:
            result = external(configurar(root, args.acao))
        print(json.dumps(result, ensure_ascii=True))
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Configuração do projeto: {erro}\n")
