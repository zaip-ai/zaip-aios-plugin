"""Leia os contadores dos painéis BullMQ por loopback, com a credencial de leitura."""
import base64
from http.client import HTTPConnection, HTTPException
import json

ESTADOS = ("wait", "active", "paused", "delayed", "completed", "failed")


def coletar(ambiente, porta, token):
    if ambiente not in ("beta", "prod") or not token:
        raise ValueError("Ambiente ou credencial de leitura ausente.")
    conexao = HTTPConnection("127.0.0.1", porta, timeout=5)
    try:
        autorizacao = base64.b64encode(("operator:"+token).encode()).decode()
        conexao.request("GET", "/counts", headers={"Authorization":"Basic "+autorizacao})
        resposta = conexao.getresponse()
        if resposta.status != 200:
            raise ValueError("Painel indisponível.")
        dados = json.loads(resposta.read(8193))
        if dados["environment"] != ambiente or dados["queue"] != "stack-demo":
            raise ValueError("Identidade do painel divergente.")
        valores = dados["counts"]
        if any(type(valores[k]) is not int or valores[k] < 0 for k in ESTADOS):
            raise ValueError("Contagem inválida.")
        return [f'stack_bullmq_jobs{{environment="{ambiente}",queue="stack-demo",state="{k}"}} {valores[k]}'
                for k in ESTADOS] + [f'stack_bullmq_scrape_success{{environment="{ambiente}"}} 1']
    except (OSError, HTTPException, ValueError, KeyError, TypeError):
        return [f'stack_bullmq_scrape_success{{environment="{ambiente}"}} 0']
    finally:
        conexao.close()
