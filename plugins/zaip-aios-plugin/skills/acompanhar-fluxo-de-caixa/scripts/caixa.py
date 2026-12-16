"""Conferência local de eventos financeiros normalizados, em centavos."""
import argparse
from collections import defaultdict
from datetime import date, timedelta
import json
from pathlib import Path


def validar(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def texto(valor):
    return isinstance(valor, str) and bool(valor.strip())


def data(valor):
    dia = date.fromisoformat(valor)
    validar(dia.isoformat() == valor, "Use datas AAAA-MM-DD.")
    return dia


def prazo(corte, dia):
    if dia is None:
        return None
    dias = (dia - corte).days
    return {"data": dia.isoformat(), "dias": dias, "meses_aprox": round(dias / 30.4375, 2)}


def projetar(corte, fim, saldo, reserva, futuros):
    diario = defaultdict(int)
    diario[corte] = 0
    fora = []
    for evento, (dia, valor) in futuros.items():
        if dia > fim:
            fora.append(evento)
        else:
            diario[dia] += valor
    saldos = {}
    for dia, valor in sorted(diario.items()):
        saldo += valor
        saldos[dia] = saldo
    pior = min(saldos, key=saldos.get)
    minimo = saldos[pior]
    abaixo = next((d for d, s in saldos.items() if s < reserva), None)
    esgotado = next((d for d, s in saldos.items() if s <= 0), None)
    return {
        "saldos": {d.isoformat(): s for d, s in saldos.items()},
        "saldo_final": saldo, "minimo": minimo, "dia_minimo": pior.isoformat(),
        "abaixo_da_reserva": prazo(corte, abaixo), "caixa_esgotado": prazo(corte, esgotado),
        "para_reserva": max(0, reserva - minimo), "para_zero": max(0, -minimo),
        "apos_horizonte": fora,
    }


def calcular(base):
    inicio, corte, fim = (data(base[k]) for k in ("inicio", "corte", "fim"))
    validar(inicio <= corte < fim, "Confira início, corte e fim.")
    moeda = base["moeda"]
    validar(texto(moeda) and len(moeda) == 3 and moeda.isalpha(), "Informe uma moeda.")
    saldo, reserva = base["saldo_inicial"], base["reserva"]
    validar(saldo is None or type(saldo) is int, "Saldo em centavos ou null.")
    validar(reserva is None or (type(reserva) is int and reserva >= 0), "Confira a reserva.")
    lacunas = base["lacunas"]
    validar(isinstance(lacunas, list) and all(map(texto, lacunas)), "Liste as lacunas.")
    pendencias = list(lacunas)
    if saldo is None:
        pendencias.append("Saldo inicial sem conciliação")
    if reserva is None:
        pendencias.append("Reserva mínima indefinida")

    meses, vinculos, futuros = {}, {}, {}
    ids = set()
    for livro in ("competencia", "caixa"):
        validar(isinstance(base[livro], list), "Use listas de eventos.")
        for item in base[livro]:
            evento, chave = item["id"], item["vinculo"]
            validar(texto(evento) and texto(chave), "Informe ID e vínculo.")
            validar((livro, evento) not in ids, "ID repetido no mesmo livro.")
            ids.add((livro, evento))
            dia, valor = data(item["data"]), item["valor"]
            validar(type(valor) is int, "Informe o valor em centavos inteiros.")
            validar(item.get("moeda", moeda) == moeda, "Separe as moedas.")
            validar(inicio <= dia <= fim, "Evento fora do período da base.")
            if dia > corte:
                validar(livro == "caixa", "Competência futura fora do realizado.")
                futuros[evento] = dia, valor
                continue
            for tabela, indice in ((meses, dia.isoformat()[:7]), (vinculos, chave)):
                linha = tabela.setdefault(indice, {"competencia": 0, "caixa": 0})
                linha[livro] += valor
                linha["diferenca"] = linha["competencia"] - linha["caixa"]

    variacao = sum(linha["caixa"] for linha in meses.values())
    disponivel = None if saldo is None or lacunas else saldo + variacao
    resultado = {
        "moeda": moeda, "corte": corte.isoformat(), "fim": fim.isoformat(),
        "pendencias": pendencias, "meses_realizados": dict(sorted(meses.items())),
        "vinculos_realizados": vinculos, "variacao_observada": variacao,
        "saldo_corte": disponivel, "cenarios": {},
    }
    if pendencias:
        return resultado
    resultado["cenarios"]["base"] = projetar(corte, fim, disponivel, reserva, futuros)
    for nome, alteracoes in base.get("cenarios", {}).items():
        validar(texto(nome) and nome != "base" and alteracoes, "Confira o cenário.")
        ajustado = futuros.copy()
        for evento, mudanca in alteracoes.items():
            validar(evento in futuros, "Altere apenas eventos futuros conhecidos.")
            validar(mudanca and set(mudanca) <= {"data", "valor"}, "Ajuste data ou valor.")
            dia, valor = futuros[evento]
            if "data" in mudanca:
                dia = data(mudanca["data"])
            novo = mudanca.get("valor", valor)
            validar(dia > corte and type(novo) is int, "Data futura e centavos inteiros exigidos.")
            ajustado[evento] = dia, novo
        resultado["cenarios"][nome] = projetar(corte, fim, disponivel, reserva, ajustado)
    return resultado


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("arquivo", type=Path)
    args = cli.parse_args()
    try:
        print(json.dumps(calcular(json.loads(args.arquivo.read_bytes())), indent=2))
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as erro:
        cli.error(str(erro))
