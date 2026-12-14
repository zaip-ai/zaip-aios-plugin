"""Calcula a nota ZAIP a partir das quatro avaliações, em ordem."""
import argparse
import json


def pontuar(eixos):
    conhecidos = [int(nota) for nota in eixos if nota != "ND"]
    minimo = sum(conhecidos) * 6.25
    faltantes = 4 - len(conhecidos)
    resultado = {"avaliados": len(conhecidos), "total_de_pilares": 4}
    if faltantes:
        resultado["intervalo"] = [minimo, minimo + 25 * faltantes]
    else:
        resultado["nota"] = minimo
    return resultado


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("eixos", nargs=4, choices=("0", "1", "2", "3", "4", "ND"),
                        help="Resultado, probabilidade, tempo e esforço. Use ND para dado insuficiente.")
    print(json.dumps(pontuar(parser.parse_args().eixos)))
