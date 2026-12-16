"""Confere uma referência local sob a raiz autorizada pelo host, sem guardar conteúdo."""
import argparse
import hashlib
import json
from pathlib import Path
import re


def arquivo(raiz, nome):
    if not isinstance(nome, str) or not re.fullmatch(r"[\w][\w. -]*[\w]", nome):
        raise ValueError("Use apenas o nome do arquivo aprovado.")
    alvo = raiz / nome
    if alvo.resolve(strict=True) != alvo or not alvo.is_file() or alvo.stat().st_nlink != 1:
        raise ValueError("É necessário um arquivo regular no perfil.")
    return alvo


def perfil(raiz):
    dados = json.loads(arquivo(raiz, "perfil.json").read_text(encoding="utf-8-sig"))
    if dados.get("ativo") is not True:
        raise ValueError("Perfil inativo.")
    for campo in ("empresa", "marca"):
        if not re.fullmatch("[a-z0-9]{1,24}", dados[campo]):
            raise ValueError("Use identificadores alfanuméricos simples.")
    return dados, f"gestora-{dados['empresa']}-{dados['marca']}"


def consultar(raiz, identidade, chave):
    dados, atual = perfil(raiz)
    if atual != identidade or not re.fullmatch("[a-z][a-z0-9-]{0,40}", chave):
        raise ValueError("Perfil ou identificador incompatível.")
    item = dados["fontes"][chave]
    caminho = arquivo(raiz / "fontes", item["arquivo"])
    resumo = hashlib.sha256()
    with caminho.open("rb") as entrada:
        for bloco in iter(lambda: entrada.read(65536), b""):
            resumo.update(bloco)
    if resumo.hexdigest() != item["sha256"]:
        raise ValueError("A fonte difere da versão aprovada.")
    return caminho


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("perfil", type=Path)
    parser.add_argument("fonte")
    args = parser.parse_args()
    try:
        vinculo = Path(__file__).with_name("vinculo.json")
        identidade = json.loads(vinculo.read_bytes())["id"]
        alvo = consultar(args.perfil.resolve(strict=True), identidade, args.fonte)
    except (ValueError, OSError, KeyError, TypeError, AttributeError, RuntimeError):
        parser.error("Fonte indisponível ou não autorizada para este perfil.")
    print(json.dumps({"arquivo": str(alvo)}))
