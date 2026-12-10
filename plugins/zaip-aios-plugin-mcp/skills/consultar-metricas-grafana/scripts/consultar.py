"""Lê séries do Grafana por uma consulta Prometheus com destino fixo."""
import argparse
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


METRICAS = {
    "memoria": "node_memory_MemAvailable_bytes",
    "cpu": '100 * (1 - avg by (instance) (rate(node_cpu_seconds_total{mode="idle"}[5m])))',
    "projetos": 'sum by (instance, container_label_com_docker_compose_project, container_label_com_docker_compose_service) (container_memory_working_set_bytes{container_label_com_docker_compose_project!=""})',
    "kuma": "monitor_status",
    "latencia-kuma": "monitor_response_time",
}


class SemRedirecionamento(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def consultar_fonte(url, token, consulta):
    origem = urlsplit(url)
    if origem.scheme != "https" or not origem.hostname or origem.username is not None or origem.query or origem.fragment:
        raise ValueError("Configure a origem HTTPS autorizada do Grafana.")
    if not token:
        raise ValueError("Falta credencial de leitura no ambiente.")
    req = Request(url.rstrip("/") + "/api/ds/query", data=json.dumps(consulta).encode(), method="POST",
                  headers={"Content-Type": "application/json", "Authorization": "Bearer " + token})
    with build_opener(SemRedirecionamento()).open(req, timeout=20) as resposta:
        raw = resposta.read(4_000_001)
    if len(raw) > 4_000_000:
        raise ValueError("Resposta excede o limite. Reduza a janela ou restrinja a fonte.")
    return json.loads(raw)["results"]


def consultar(url, uid, token, metrica, minutos, monitor=None):
    if not uid:
        raise ValueError("Falta UID da fonte no ambiente.")
    expr = METRICAS[metrica]
    if monitor is not None:
        if metrica not in ("kuma", "latencia-kuma") or not monitor.strip():
            raise ValueError("O filtro de monitor exige uma consulta ao Kuma.")
        expr += "{monitor_name=" + json.dumps(monitor, ensure_ascii=False) + "}"
    consulta = {"from": f"now-{minutos}m", "to": "now", "queries": [
        {"refId": "A", "datasource": {"type": "prometheus", "uid": uid}, "expr": expr,
         "range": True, "instant": False, "maxDataPoints": 300, "intervalMs": max(1000, minutos * 200)}]}
    resultado = consultar_fonte(url, token, consulta)["A"]
    if resultado.get("error") or resultado.get("status", 200) != 200:
        raise ValueError("Grafana informou falha na consulta A.")
    frames = resultado["frames"]
    if not isinstance(frames, list):
        raise ValueError("Formato de resposta inesperado.")
    return frames


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--metrica", choices=METRICAS, required=True)
    p.add_argument("--minutos", type=int, default=30)
    p.add_argument("--monitor", help="Nome exato do monitor Kuma.")
    a = p.parse_args()
    if not 1 <= a.minutos <= 1440:
        p.error("Janela aceita de 1 a 1440 minutos.")
    try:
        frames = consultar(os.getenv("GRAFANA_URL", ""), os.getenv("GRAFANA_DATASOURCE_UID", ""),
                           os.getenv("GRAFANA_TOKEN", ""), a.metrica, a.minutos, a.monitor)
    except HTTPError as exc:
        p.exit(1, f"Grafana retornou HTTP {exc.code}.\n")
    except (ValueError, URLError, TimeoutError, TypeError, KeyError, OSError):
        p.exit(1, "Falha ao obter dados. Confira origem, janela, UID e credencial.\n")
    print(json.dumps({"metrica": a.metrica, "minutos": a.minutos, "frames": frames}))


if __name__ == "__main__":
    main()
