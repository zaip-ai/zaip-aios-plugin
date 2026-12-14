"""Calcule as medianas por perfil a partir dos registros de instalações independentes."""
import argparse
from datetime import datetime
import json
from pathlib import Path
from statistics import median

MARCOS = ("https", "login", "release", "restore")
ESPERAS = ("operador_s", "execucao_s", "dns_tls_s")
CONTADORES = ("perguntas", "retomadas", "correcoes_manuais", "valores_fixos")


def instante(texto):
    valor = datetime.fromisoformat(texto.replace("Z", "+00:00"))
    if valor.tzinfo is None:
        raise ValueError("Informe o fuso horário.")
    return valor


def comparar(registros):
    if len(registros) < 3:
        raise ValueError("São necessárias três instalações limpas ou mais.")
    ids = set()
    tempos = []
    referencia = None
    for registro in registros:
        grupo = tuple(registro[k] for k in ("perfil", "versao", "classe_host", "cenario"))
        if (not all(isinstance(k, str) and k.strip() for k in grupo)
                or grupo[0] not in ("single", "dual") or grupo[3] not in ("laboratorio", "implantacao")):
            raise ValueError("Grupo de comparação inválido.")
        if referencia and referencia != grupo:
            raise ValueError("As instalações precisam ter condições comparáveis.")
        referencia = grupo
        identificador = registro["instalacao"]
        if registro["limpa"] is not True or not identificador or identificador in ids:
            raise ValueError("Informe instalações limpas e distintas.")
        ids.add(identificador)
        inicio = instante(registro["inicio"])
        amostra = {}
        for marco in MARCOS:
            amostra[marco] = (instante(registro[marco]) - inicio).total_seconds()
            if amostra[marco] < 0:
                raise ValueError("Marco anterior ao início.")
        for campo in (*ESPERAS, *CONTADORES):
            valor = registro[campo]
            if type(valor) is not int or valor < 0:
                raise ValueError("Contadores e durações devem ser inteiros não negativos.")
            amostra[campo] = valor
        tempos.append(amostra)
    return {"perfil": referencia[0], "versao": referencia[1], "classe_host": referencia[2],
            "cenario": referencia[3], "instalacoes": len(ids),
            "medianas": {k: median(t[k] for t in tempos) for k in tempos[0]}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("registros", nargs="+", type=Path)
    args = cli.parse_args()
    try:
        print(json.dumps(comparar([json.loads(p.read_bytes()) for p in args.registros]), indent=2))
    except (ValueError, KeyError, AttributeError, TypeError, OSError) as error:
        cli.exit(2, f"Medição incompleta: {error}\n")
