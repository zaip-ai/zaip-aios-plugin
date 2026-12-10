"""Prepare os arquivos administrativos de uma conta SSH de release para revisão."""
import argparse
import base64
import hashlib
import json
import re
from pathlib import Path, PurePosixPath


def caminho(valor):
    if (not valor.startswith("/") or not re.fullmatch(r"/[a-zA-Z0-9_./-]+", valor)
            or str(PurePosixPath(valor)) != valor or ".." in PurePosixPath(valor).parts):
        raise ValueError("Caminho administrativo inválido.")
    return valor


def arquivos(projeto, ambiente, repositorio, raiz, chave, stack_gerada=False):
    if (not re.fullmatch(r"[a-z][a-z0-9-]{0,15}", projeto) or ambiente not in ("beta", "prod")
            or not re.fullmatch(r"ghcr\.io/[a-z0-9._-]+/[a-z0-9._-]+", repositorio)):
        raise ValueError("Projeto, ambiente ou repositório inválido.")
    raiz = caminho(raiz)
    partes = chave.strip().split()
    if len(partes) < 2 or partes[0] != "ssh-ed25519" or "\n" in chave.strip():
        raise ValueError("Informe uma chave pública Ed25519 exclusiva.")
    blob = base64.b64decode(partes[1], validate=True)
    prefixo = bytes.fromhex("0000000b") + b"ssh-ed25519" + bytes.fromhex("00000020")
    if not blob.startswith(prefixo) or len(blob) != len(prefixo) + 32:
        raise ValueError("Chave pública inválida.")
    usuario = f"rel-{projeto}-{ambiente}"
    base = f"/etc/{projeto}/releases/{ambiente}"
    receptor = raiz + "/deploy/receber_release.py"
    comando = f"/usr/bin/python3 -I {receptor} {base}/policy.json"
    policy = dict(environment=ambiente, project=f"{projeto}-example-{ambiente}", service="example",
                  repository=repositorio, compose=f"{raiz}/deploy/{ambiente}/example/compose.json",
                  state_directory=f"/var/lib/{projeto}/releases/{ambiente}-example")
    if stack_gerada:
        policy["stack_root"] = raiz
    return {"policy.json":json.dumps(policy, indent=2) + "\n",
            "authorized_keys":f'restrict,command="/usr/bin/sudo -n -- {comando}" ssh-ed25519 {partes[1]}\n',
            "sudoers":f"{usuario} ALL=(root) NOPASSWD:NOSETENV: {comando}\n",
            "dados.json":json.dumps({"conta":usuario,"politica":base+"/policy.json",
                          "fingerprint":"SHA256:"+base64.b64encode(hashlib.sha256(blob).digest()).decode().rstrip("=")},
                          indent=2) + "\n"}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("projeto")
    p.add_argument("ambiente", choices=["beta","prod"])
    p.add_argument("repositorio")
    p.add_argument("raiz_host")
    p.add_argument("chave_publica", type=Path)
    p.add_argument("destino", type=Path)
    p.add_argument("--stack-gerada", action="store_true", help="Exige o stack.json da instalação single ou dual")
    args = p.parse_args()
    try:
        saida = arquivos(args.projeto, args.ambiente, args.repositorio, args.raiz_host, args.chave_publica.read_text(),
                         stack_gerada=args.stack_gerada)
        args.destino.mkdir(mode=0o700, parents=True, exist_ok=False)
        for nome, conteudo in saida.items():
            (args.destino / nome).write_text(conteudo, encoding="utf8", newline="\n")
    except (ValueError, OSError) as erro:
        p.exit(2, f"Preparação interrompida: {erro}\n")
