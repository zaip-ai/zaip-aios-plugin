"""Consolida sinais elegíveis em uma linha financeira por pedido."""
from collections import Counter
import json
import sys


def atribuir(linhas):
    if not isinstance(linhas, list):
        raise ValueError("Informe uma lista de sinais.")
    pedidos = {}
    for item in linhas:
        pedido, criador = item["pedido"], item["criador"]
        total, estorno = item["total"], item["estorno"]
        if (not isinstance(pedido, str) or not pedido.strip()
                or (criador is not None and (not isinstance(criador, str) or not criador.strip()))
                or item["sinal"] not in ("link", "cupom", "crm", "ausente")
                or (criador is None) != (item["sinal"] == "ausente")):
            raise ValueError("Confira o pedido e o sinal.")
        if type(total) is not int or type(estorno) is not int or not 0 <= estorno <= total or total == 0:
            raise ValueError("Confira os valores consolidados em centavos.")
        pago, devolvido, donos = pedidos.setdefault(pedido, (total, estorno, set()))
        if (pago, devolvido) != (total, estorno):
            raise ValueError("Valores divergentes no mesmo pedido.")
        if criador is not None:
            donos.add(criador)
    grupos = {"criadores": {}, "disputa": Counter(), "sem_sinal": Counter()}
    for total, estorno, donos in pedidos.values():
        if len(donos) == 1:
            grupo = grupos["criadores"].setdefault(next(iter(donos)), Counter())
        else:
            grupo = grupos["disputa" if donos else "sem_sinal"]
        grupo["pedidos_validos"] += total > estorno
        grupo["estornos_totais"] += total == estorno
        grupo["bruto"] += total
        grupo["estorno"] += estorno
        grupo["liquido"] += total - estorno
    return grupos


if __name__ == "__main__":
    try:
        print(json.dumps(atribuir(json.load(sys.stdin))))
    except (KeyError, TypeError, ValueError):
        sys.exit("Dados inconsistentes. Confira os sinais e os valores por pedido.")
