"""Confere um ZIP de plugin ZAIP e as páginas observadas de tools/list, sem enviar relatos."""
import argparse
import json
import re
from zipfile import ZipFile, BadZipFile
from pathlib import Path


def conferir(zip_path, descoberta, endpoint):
    if not re.fullmatch(r"https://plugin\.zaip\.com\.br/mcp-[a-z0-9]+(?:-[a-z0-9]+)*", endpoint):
        raise ValueError("Use uma rota exata em https://plugin.zaip.com.br/mcp-<nome>.")
    with ZipFile(zip_path) as z:
        manifest = json.loads(z.read("plugin.json"))
        plugin = manifest["name"]
        servers = json.loads(z.read("mcp.json"))["mcpServers"]
    # Cadastros históricos sem sufixo de versão podem ter uma rota própria, como /mcp-codex.
    versionado = r"-v[0-9]+-[0-9]+$"
    if re.search(versionado, plugin) or re.search(versionado, endpoint):
        version = re.fullmatch(r"([0-9]+)\.([0-9]+)\.[0-9]+", manifest["version"])
        if (not version or not plugin.endswith(f"-v{version[1]}-{version[2]}")
                or endpoint != f"https://plugin.zaip.com.br/mcp-{plugin}"):
            raise ValueError("Nome, versão e caminho do MCP precisam identificar a mesma edição.")
    if set(servers) != {plugin} or servers[plugin].get("url") != endpoint or servers[plugin].get("type") != "streamable-http":
        raise ValueError("O MCP exclusivo do manifesto precisa corresponder à rota ensaiada.")
    if descoberta["endpoint"] != endpoint or not descoberta["paginas"]:
        raise ValueError("Capture a listagem do endpoint deste plugin.")
    tools = []
    cursor = None
    vistos = set()
    for i, page in enumerate(descoberta["paginas"]):
        if page.get("cursor") != cursor or (i and not cursor) or cursor in vistos:
            raise ValueError("Sequência de paginação divergente.")
        vistos.add(cursor)
        tools.extend(page["resultado"]["tools"])
        cursor = page["resultado"].get("nextCursor")
    if cursor or [t["name"] for t in tools] != ["reportar_erro_zaip"]:
        raise ValueError("Esperada a listagem completa com apenas reportar_erro_zaip.")
    schema = tools[0]["inputSchema"]
    campos = {"relato", "envio_confirmado", "id_envio"}
    if schema.get("type") != "object" or set(schema["required"]) != campos or set(schema["properties"]) != campos:
        raise ValueError("Contrato de suporte divergente.")
    props = schema["properties"]
    if (schema.get("additionalProperties") is not False or props["relato"].get("type") != "string"
            or props["relato"].get("minLength") != 1 or props["relato"].get("maxLength") != 3000
            or props["envio_confirmado"].get("const") is not True
            or props["id_envio"].get("type") != "string" or props["id_envio"].get("format") != "uuid"):
        raise ValueError("Confira limites de relato, confirmação literal e UUID do envio.")
    return {"plugin": plugin, "endpoint": endpoint, "tools": 1, "tool": tools[0]["name"]}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("zip", type=Path)
    p.add_argument("descoberta", type=Path)
    p.add_argument("--endpoint", required=True)
    a = p.parse_args()
    try:
        print(json.dumps(conferir(a.zip, json.loads(a.descoberta.read_bytes()), a.endpoint)))
    except (BadZipFile, ValueError, OSError, TypeError, KeyError, AttributeError) as exc:
        p.exit(2, f"Falha na verificação de suporte: {exc}\n")
