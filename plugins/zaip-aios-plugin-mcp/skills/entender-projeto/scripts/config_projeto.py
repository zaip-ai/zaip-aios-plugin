"""Configuração editável do projeto ZAIP-AIOS. Execute na raiz do projeto."""
import argparse
import json
from pathlib import Path

ARQUIVO = ".agents/zaip-aios/setup.json"
MODOS = ("equilibrado", "economico", "uniforme")


def inicial(perfil="equilibrado", preferencias=None):
    return {"versao": 1, "ativo": True, "delegar": True, "perfil": perfil,
            "preferencias": {} if preferencias is None else preferencias}


def sem_duplicatas(pares):
    objeto = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError(f"Chave duplicada em {ARQUIVO}: {chave}")
        objeto[chave] = valor
    return objeto


def carregar(raw):
    dados = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=sem_duplicatas)
    if not isinstance(dados, dict) or dados.keys() != inicial().keys():
        raise ValueError(f"Confira as chaves de {ARQUIVO}: {', '.join(inicial())}.")
    if type(dados["versao"]) is not int or dados["versao"] != 1:
        raise ValueError(f"Versão incompatível em {ARQUIVO}.")
    if any(type(dados[campo]) is not bool for campo in ("ativo", "delegar")):
        raise ValueError(f"ativo e delegar exigem true ou false em {ARQUIVO}.")
    if dados["perfil"] not in MODOS:
        raise ValueError(f"Perfil inválido em {ARQUIVO}. Opções: {', '.join(MODOS)}.")
    prefs = dados["preferencias"]
    if not isinstance(prefs, dict):
        raise ValueError(f"preferencias exige um objeto em {ARQUIVO}.")
    for papel, campos in prefs.items():
        if (not papel.startswith("zaip-agent-") or not isinstance(campos, dict)
                or campos.keys() - {"model", "model_reasoning_effort"}
                or any(not isinstance(v, str) or not v.strip() or not v.isprintable() for v in campos.values())):
            raise ValueError(f"Preferência inválida para {papel} em {ARQUIVO}.")
    return dados


def codificar(dados):
    return (json.dumps(dados, ensure_ascii=False, indent=2) + "\n").encode("utf8")


def consultar(raiz):
    from fila import local
    arquivo = local(raiz / ARQUIVO)
    if not arquivo.is_file():
        raise ValueError(f"Configuração ausente em {arquivo}. Reaplique o setup do projeto.")
    return carregar(arquivo.read_bytes())


def configurar(raiz, acao):
    from fila import BACKLOG, atomic, exclusive, local
    if acao == "status":
        return consultar(raiz)
    with exclusive(raiz, BACKLOG):
        arquivo = local(raiz / ARQUIVO)
        original = arquivo.read_bytes()
        dados = carregar(original)
        desejado = acao == "ativar"
        if dados["ativo"] != desejado:
            dados["ativo"] = desejado
            if local(arquivo).read_bytes() != original:
                raise ValueError("Configuração alterada durante a operação. Releia o arquivo.")
            atomic(arquivo, codificar(dados))
        return dados


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acao", choices=("status", "ativar", "desativar"), default="status", nargs="?")
    parser.add_argument("--projeto", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        print(json.dumps(configurar(args.projeto.resolve(), args.acao), ensure_ascii=True))
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Configuração do projeto: {erro}\n")
