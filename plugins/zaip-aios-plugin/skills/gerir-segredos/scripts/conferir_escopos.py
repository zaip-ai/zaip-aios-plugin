"""Valide no Infisical a autorização de duas identidades usando apenas um segredo-canário."""
import argparse
import hashlib
import hmac
import json
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request


class SemRedirecionamento(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def cliente(origem):
    uri = urllib.parse.urlsplit(origem)
    if (uri.scheme != "https" or not uri.hostname or uri.username or uri.password
            or uri.path not in ("", "/") or uri.query or uri.fragment):
        raise ValueError("Informe somente a origem HTTPS do cofre.")
    opener = urllib.request.build_opener(SemRedirecionamento())

    def enviar(path, data=None, bearer=None):
        headers = {"Accept": "application/json"}
        if data:
            headers["Content-Type"] = "application/json"
        if bearer:
            headers["Authorization"] = "Bearer " + bearer
        request = urllib.request.Request(origem.rstrip("/") + path, data=data, headers=headers)
        try:
            with opener.open(request, timeout=10) as res:
                return res.status, json.loads(res.read(65537))
        except urllib.error.HTTPError as error:
            error.close()
            return error.code, {}
    return enviar


def conferir(perfis, enviar):
    if set(perfis) != {"beta","prod"}:
        raise ValueError("Forneça duas identidades de máquina.")
    if perfis["beta"]["clientId"] == perfis["prod"]["clientId"]:
        raise ValueError("Use identidades distintas.")
    acessos = {}
    for nome, perfil in perfis.items():
        data = json.dumps({k:perfil[k] for k in ("clientId","clientSecret")}).encode()
        status, body = enviar("/api/v1/auth/universal-auth/login", data=data)
        if status != 200 or not body.get("accessToken"):
            raise ValueError("Falha de autenticação da identidade " + nome)
        acessos[nome] = body["accessToken"]
    for destino, perfil in perfis.items():
        digest = perfil["canario_sha256"]
        if not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError("Hash do marcador inválido.")
        query = urllib.parse.urlencode({k:perfil[k] for k in ("projectId","environment","secretPath")})
        path = "/api/v4/secrets/STACK_SCOPE_CANARY?" + query
        status, body = enviar(path, bearer=acessos[destino])
        value = body.get("secret",{}).get("secretValue") if status == 200 else None
        if not isinstance(value,str) or not hmac.compare_digest(hashlib.sha256(value.encode()).hexdigest(),digest):
            raise ValueError("Leitura do canário esperado não confirmada em " + destino)
        outro = "prod" if destino == "beta" else "beta"
        status, _ = enviar(path, bearer=acessos[outro])
        if status not in (403,404):
            raise ValueError("Isolamento não confirmado para " + outro + " em " + destino)
    return {"identidades":2,"leituras_do_proprio_ambiente":2,"recusas_cruzadas":2}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("origem")
    p.add_argument("config_privada", type=Path)
    args = p.parse_args()
    try:
        print(json.dumps(conferir(json.loads(args.config_privada.read_bytes()),cliente(args.origem))))
    except (ValueError, KeyError, OSError, TypeError):
        sys.exit("Falha na conferência de escopos. Verifique a origem, o canário e as permissões no cofre.")
