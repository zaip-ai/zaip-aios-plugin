"""Gera os contratos de cliente e descoberta usados no ensaio do servidor de negócio."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit


def https(url):
    u = urlsplit(url)
    if u.scheme != "https" or not u.hostname or u.username is not None or u.query or u.fragment:
        raise ValueError("Informe URL HTTPS canônica sem credenciais, consulta ou fragmento.")
    return url


def preparar(c, nome):
    endpoint = https(c["endpoint"])
    if c["transporte"] != "streamable-http" or not re.fullmatch(r"[a-z][a-z0-9-]*", nome):
        raise ValueError("Confira o transporte e o nome do servidor.")
    auth = c["autenticacao"]
    if auth["modo"] not in ("oauth", "bearer-servico") or not auth["politica"].strip():
        raise ValueError("Identifique o perfil de autenticação protegido e a política do projeto.")
    if auth["modo"] == "oauth":
        https(auth["emissor"])
        if not auth["audiencia"].strip():
            raise ValueError("Informe a audiência esperada pelo verificador.")
    elif not re.fullmatch(r"[A-Z][A-Z0-9_]+", auth["variavel_credencial"]):
        raise ValueError("Informe o nome da variável do cofre.")
    tools = []
    nomes = set()
    for t in c["tools"]:
        name = t["name"]
        if not re.fullmatch(r"[a-zA-Z0-9_.-]{1,128}", name) or name in nomes:
            raise ValueError("Nome de ferramenta inválido ou duplicado.")
        nomes.add(name)
        if not (t["description"].strip() and t["handler"].strip() and t["efeito"] in ("leitura", "escrita")
                and isinstance(t["escopos"], list) and t["escopos"]
                and all(isinstance(s, str) and s.strip() for s in t["escopos"])):
            raise ValueError("Identifique handler, escopos e efeito de cada ferramenta.")
        if t["inputSchema"].get("type") != "object":
            raise ValueError("A entrada MCP precisa ser um objeto JSON Schema.")
        tools.append({k: t[k] for k in ("name", "description", "inputSchema")})
    if not tools:
        raise ValueError("Declare ao menos uma ferramenta de negócio.")
    return {"cliente": {"mcpServers": {nome: {"type": "streamable-http", "url": endpoint}}},
            "descoberta_esperada": {"tools": tools}}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("contrato", type=Path)
    p.add_argument("--nome", required=True)
    a = p.parse_args()
    try:
        print(json.dumps(preparar(json.loads(a.contrato.read_bytes()), a.nome), ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        p.exit(2, f"Contrato inválido: {type(exc).__name__}. Confira o exemplo da skill.\n")
