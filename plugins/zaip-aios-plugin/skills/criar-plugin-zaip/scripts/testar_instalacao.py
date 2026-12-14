"""Instala e inspeciona um ZIP ZAIP em um perfil temporário do Codex CLI."""

import argparse
import asyncio
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def require(value, message):
    if not value:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_bytes())


async def discover(cli, env, root, cache, market, manifest, names):
    server = await asyncio.create_subprocess_exec(
        cli, "app-server", cwd=root, env=env, stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL,
        limit=8 * 1024 * 1024,
    )

    async def request(number, method, params):
        message = {"id": number, "method": method, "params": params}
        server.stdin.write((json.dumps(message) + "\n").encode())
        await server.stdin.drain()
        while line := await server.stdout.readline():
            response = json.loads(line)
            if response.get("id") == number:
                require("result" in response, f"{method}: {response.get('error')}")
                return response["result"]
        raise RuntimeError(f"Codex encerrou durante {method}.")

    try:
        await asyncio.wait_for(request(1, "initialize", {"clientInfo": {"name": "zaip-qa", "version": "1.0.0"}}), 30)
        server.stdin.write(b'{"method":"initialized"}\n')
        listing = await asyncio.wait_for(request(2, "skills/list", {"cwds": [str(root)], "forceReload": True}), 60)
        details = await asyncio.wait_for(request(3, "plugin/read", {
            "pluginName": manifest["name"], "marketplacePath": str(market),
        }), 30)
        plugin = details["plugin"]
        summary = plugin["summary"]
        interface = manifest["extensions"]["com.openai"]["interface"]
        require(summary["localVersion"] == manifest["version"], "Versão instalada divergente.")
        require(summary["interface"]["displayName"] == interface["displayName"], "Nome visível divergente.")
        declared = read_json(cache / "mcp.json")["mcpServers"]
        require(len(declared) == 1 and plugin["mcpServers"] == list(declared), "MCP anunciado divergente.")
        expected = {(cache/name).resolve() for name in names
                    if name.startswith("skills/") and name.endswith("/SKILL.md") and len(Path(name).parts)==3}
        found = {Path(item["path"]).resolve() for group in listing["data"] for item in group["skills"]
                 if item.get("enabled", True) and Path(item["path"]).resolve().is_relative_to(cache.parent)}
        require(expected and expected == found, f"Descoberta divergente: {expected ^ found}")
        return len(found)
    finally:
        server.stdin.close()
        await server.stdin.wait_closed()
        try:
            await asyncio.wait_for(server.communicate(), 10)
        except asyncio.TimeoutError:
            if server.returncode is None:
                server.kill()
            await server.communicate()


def verify(archive, previous=None):
    cli = shutil.which("codex.exe") or shutil.which("codex")
    if os.name == "nt" and (not cli or not cli.lower().endswith(".exe")):
        launcher = shutil.which("codex.cmd")
        if launcher:
            vendor = Path(launcher).parent / "node_modules/@openai/codex/node_modules/@openai"
            cli = next((str(p) for p in vendor.glob("codex-win32-*/vendor/*/bin/codex.exe")), launcher)
    require(cli, "Instale o Codex CLI para ensaiar a instalação.")
    with TemporaryDirectory(prefix="zqa-") as temporary:
        root = Path(temporary).resolve()
        profile = root / "perfil"
        profile.mkdir()
        catalog = root / "catalogo"
        market = catalog / ".agents/plugins/marketplace.json"
        market.parent.mkdir(parents=True)
        env = {k: v for k, v in os.environ.items()
               if k.lower() not in {"http_proxy", "https_proxy", "all_proxy", "no_proxy"}}
        env.update(CODEX_HOME=str(profile), HTTP_PROXY="http://127.0.0.1:9",
                   HTTPS_PROXY="http://127.0.0.1:9", ALL_PROXY="http://127.0.0.1:9")

        def run(*args):
            result = subprocess.run([cli, *args], cwd=root, env=env, capture_output=True,
                                    text=True, encoding="utf-8", errors="replace", timeout=120)
            require(result.returncode == 0, f"Codex {args}: {result.stderr} {result.stdout}")
            return result.stdout

        prior_manifest = None
        for index, source in enumerate([previous, archive] if previous else [archive]):
            package = catalog / "plugins" / f"pacote-{index}"
            with ZipFile(source) as zipped:
                names = zipped.namelist()
                require(len(names) == len(set(names)), "O ZIP contém entradas repetidas.")
                for name in names:
                    require((package / name).resolve().is_relative_to(package), f"Entrada fora da raiz: {name}")
                zipped.extractall(package)
                manifest = read_json(package / "plugin.json")
                if prior_manifest:
                    require(manifest["name"] == prior_manifest["name"] and manifest["version"] != prior_manifest["version"],
                            "Selecione duas versões distintas do mesmo plugin.")
                entry = {"name": manifest["name"], "source": {"source": "local", "path": f"./plugins/pacote-{index}"},
                         "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                         "category": manifest["extensions"]["com.openai"]["interface"]["category"]}
                market.write_text(json.dumps({"name": "zaip-qa", "plugins": [entry]}), encoding="utf-8")
                if not prior_manifest:
                    run("plugin", "marketplace", "add", "./catalogo")
                installed = json.loads(run("plugin", "add", manifest["name"] + "@zaip-qa", "--json"))
                cache = Path(installed["installedPath"]).resolve()
                require(cache.is_relative_to(profile), "Instalação fora do perfil de teste.")
                for info in zipped.infolist():
                    if not info.is_dir():
                        require((cache / info.filename).read_bytes() == zipped.read(info), f"Arquivo divergente: {info.filename}")
            count = asyncio.run(discover(cli, env, root, cache, market, manifest, names))
            action = "Atualização" if prior_manifest else "Instalação limpa"
            print(f"{action} de {manifest['name']} {manifest['version']}: {count} skills ativas, "
                  f"1 MCP anunciado, {len(names)} entradas conferidas no cache.", flush=True)
            prior_manifest = manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("--atualizar-de", type=Path, help="Instalar primeiro este ZIP no mesmo perfil de teste.")
    args = parser.parse_args()
    verify(args.zip, args.atualizar_de)
