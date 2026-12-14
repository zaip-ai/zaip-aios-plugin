"""Resume amostras de CPU, RAM e ocupação por volume no período solicitado."""
import argparse
from datetime import datetime, timedelta, timezone
import json
import math
import os
from pathlib import Path
import re
import runpy
from urllib.error import HTTPError


CLIENTE = Path(__file__).resolve().parents[2] / "consultar-metricas-grafana/scripts/consultar.py"
consultar_fonte = runpy.run_path(str(CLIENTE))["consultar_fonte"]


def janela(periodo, inicio, fim, agora):
    if inicio is not None or fim is not None:
        if periodo or not inicio or not fim:
            raise ValueError("Informe início e fim juntos, ou somente o período relativo.")
        limites = [datetime.fromisoformat(s.replace("Z", "+00:00")) for s in (inicio, fim)]
        if any(d.tzinfo is None for d in limites):
            raise ValueError("Inclua o fuso nos dois limites.")
        a, b = limites
    else:
        m = re.fullmatch(r"([1-9][0-9]*)([mhd])", periodo or "6h")
        if not m:
            raise ValueError("Período esperado em minutos, horas ou dias, por exemplo 6h.")
        b = agora
        a = b - timedelta(seconds=int(m[1]) * {"m": 60, "h": 3600, "d": 86400}[m[2]])
    if a >= b or b > agora:
        raise ValueError("Informe um intervalo passado com início anterior ao fim.")
    return int(a.timestamp()*1000), int(b.timestamp()*1000)


def consulta(uid, instancia, inicio, fim):
    host = ["instance=" + json.dumps(instancia, ensure_ascii=False)] if instancia else []
    def seletor(*rotulos):
        return "{" + ",".join([*rotulos, *host]) + "}"
    cpu = "node_cpu_seconds_total" + seletor('mode="idle"')
    ram = seletor()
    disco = seletor('fstype!~"tmpfs|devtmpfs|overlay|squashfs|ramfs|nsfs|proc|sysfs|cgroup2?"')
    # Espaço disponível ao processo, descontada a reserva administrativa.
    expressoes = {
        "cpu": f"100 * (1 - avg without (cpu, mode) (rate({cpu}[5m])))",
        "memoria": f"100 * (1 - node_memory_MemAvailable_bytes{ram} / (node_memory_MemTotal_bytes{ram} > 0))",
        "disco": f"100 * (1 - node_filesystem_avail_bytes{disco} / (node_filesystem_size_bytes{disco} > 0))",
    }
    passo = max(15000, math.ceil((fim-inicio)/300000)*1000)
    return {"from": str(inicio), "to": str(fim), "queries": [
        {"refId": nome, "expr": expr, "datasource": {"type": "prometheus", "uid": uid},
         "range": True, "instant": False, "format": "time_series", "maxDataPoints": 301, "intervalMs": passo}
        for nome, expr in expressoes.items()]}


def iso(ms):
    return datetime.fromtimestamp(ms/1000, timezone.utc).isoformat(timespec="seconds")


def resumir(respostas, pedido):
    inicio, fim = int(pedido["from"]), int(pedido["to"])
    saida = {"inicio": iso(inicio), "fim": iso(fim), "series": [], "avisos": []}
    vistos = {}
    for q in pedido["queries"]:
        nome = q["refId"]
        resultado = respostas.get(nome, {})
        if resultado.get("error") or resultado.get("status", 200) != 200:
            saida["avisos"].append(f"{nome}: falha de consulta")
            continue
        series = []
        for frame in resultado.get("frames", []):
            campos = frame["schema"]["fields"]
            valores = frame["data"]["values"]
            indice = next((i for i, c in enumerate(campos) if c["type"] == "time"), None)
            if indice is None or len(campos) != len(valores):
                raise ValueError("Frame do Grafana com esquema inesperado.")
            for campo, coluna in zip(campos, valores):
                if campo["type"] != "number":
                    continue
                rotulos = campo.get("labels", {})
                if len(valores[indice]) != len(coluna):
                    raise ValueError("Colunas de tamanhos diferentes no Grafana.")
                pontos = sorted((t,v) for t,v in zip(valores[indice], coluna)
                                if isinstance(t,(int,float)) and inicio <= t < fim and
                                isinstance(v,(int,float)) and math.isfinite(v))
                if not pontos:
                    continue
                if not rotulos.get("instance") or (nome == "disco" and not rotulos.get("mountpoint")):
                    saida["avisos"].append(f"{nome}: série sem identificação suficiente")
                    continue
                vistos.setdefault(rotulos["instance"], set()).add(nome)
                pico = max(pontos, key=lambda par: par[1])
                passo = q["intervalMs"]
                lacuna = any(b[0]-a[0] > 2*passo for a,b in zip(pontos,pontos[1:]))
                series.append({"recurso": nome, "rotulos": rotulos, "media_pct": round(sum(v for _,v in pontos)/len(pontos),2),
                               "pico_pct": round(pico[1],2), "hora_pico": iso(pico[0]),
                               "ultimo_pct": round(pontos[-1][1],2), "ultima_amostra": iso(pontos[-1][0]),
                               "amostras": len(pontos), "atrasada": fim-pontos[-1][0] > 2*passo,
                               "parcial": lacuna or pontos[0][0]-inicio > 2*passo or fim-pontos[-1][0] > 2*passo})
        saida["series"].extend(series)
        if not series:
            saida["avisos"].append(f"{nome}: sem amostras válidas identificadas")
    for host, recursos in sorted(vistos.items()):
        for nome in sorted({"cpu","memoria","disco"} - recursos):
            saida["avisos"].append(f"{host}: {nome} indisponível")
    return saida


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for campo in ("periodo","inicio","fim","instancia"):
        cli.add_argument("--" + campo)
    args = cli.parse_args()
    try:
        inicio, fim = janela(args.periodo, args.inicio, args.fim, datetime.now(timezone.utc))
        nomes = ("GRAFANA_URL","GRAFANA_DATASOURCE_UID","GRAFANA_TOKEN")
        faltam = [nome for nome in nomes if not os.environ.get(nome)]
        if faltam:
            cli.exit(1, "Configuração ausente: " + ", ".join(faltam) + "\n")
        url, uid, token = (os.environ[nome] for nome in nomes)
        pedido = consulta(uid, args.instancia, inicio, fim)
        resumo = resumir(consultar_fonte(url, token, pedido), pedido)
    except HTTPError as exc:
        cli.exit(1, f"Grafana retornou HTTP {exc.code}.\n")
    except (ValueError, OverflowError, OSError, TypeError, KeyError, IndexError) as exc:
        cli.exit(1, f"Consulta indisponível ({type(exc).__name__}). Confira período, fonte e formato de resposta.\n")
    print(json.dumps(resumo, ensure_ascii=True))


if __name__ == "__main__":
    main()
