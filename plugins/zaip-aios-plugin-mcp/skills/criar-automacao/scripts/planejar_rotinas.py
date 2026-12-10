"""Planeja mudanças a partir do estado observado. Nenhum acesso ao agendador."""
import argparse
from collections import Counter
import json
import sys


def planejar(modo, itens):
    if modo not in ("instalar", "agendar", "atualizar") or not isinstance(itens, list):
        raise ValueError("Informe o modo e uma lista de rotinas.")
    ids = Counter(item["id"] for item in itens)
    plano = []
    for item in itens:
        identidade = item["id"]
        estado = item.get("estado")
        alterada = item.get("alterada")
        motivo = item.get("pendencia")
        if not isinstance(identidade, str) or not identidade.strip() or ids[identidade] > 1:
            motivo = "ID ausente ou repetido."
        if not motivo and (estado not in ("ausente", "pausada", "ativa") or type(alterada) is not bool):
            motivo = "Estado ou comparação não verificado."

        if motivo:
            acao = "pendente"
        elif estado == "ausente":
            acao = {"instalar": "criar pausada", "agendar": "criar ativa", "atualizar": "a instalar"}[modo]
        elif modo == "agendar" and estado == "pausada":
            acao = "sincronizar e ativar"
        elif modo != "instalar" and alterada:
            acao = "sincronizar mantendo estado"
        else:
            acao = "preservar"
        plano.append({"id": identidade, "acao": acao, "motivo": motivo})
    return plano


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modo", choices=("instalar", "agendar", "atualizar"))
    args = parser.parse_args()
    try:
        print(json.dumps(planejar(args.modo, json.load(sys.stdin)), ensure_ascii=True, indent=2))
    except (ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Entrada inválida: {error}\n")
