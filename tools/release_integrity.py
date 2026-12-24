"""Assina o ZIP e um inventário de componentes com Ed25519 e OpenSSH."""
import argparse
import base64
from io import BytesIO
import re
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

LEGACY_SIGNERS = Path(__file__).with_name("release.allowed_signers")
SIGNERS = Path(__file__).with_name("release-v594.allowed_signers")
LEGACY_FP = "XlPnXbYzPHc0TAsKa5q1W/FDK1/aaTgpLjPMwFFdQzs"
CURRENT_FP = "ZNO+K+YvNvFbgQ3Tf9FErvUESe/sQNLQFLnuKf0+MoM"
ROTATION = (5, 9, 4)
NS = "zaip-aios-distribution"
IDENTITY = "zaip-aios-release"


def inventory(archive):
    with ZipFile(archive) as z:
        names = z.namelist()
        if len(set(names)) != len(names):
            raise ValueError("Entradas duplicadas.")
        files = {name: sha256(z.read(name)).hexdigest() for name in sorted(names)}
        manifest = json.loads(z.read("plugin.json"))
        dependencies = {}
        for name in sorted(names):
            if name.endswith("/package-lock.json"):
                dependencies[name] = {path: {k: obj[k] for k in ("version", "integrity", "license") if k in obj}
                                      for path, obj in json.loads(z.read(name)).get("packages", {}).items() if path}
            elif name.endswith("/package.json"):
                package = json.loads(z.read(name))
                dependencies[name] = {k: package[k] for k in ("dependencies", "devDependencies") if k in package}
            elif name.endswith("/requirements.txt"):
                dependencies[name] = z.read(name).decode().splitlines()
        runtime = {"python": ">=3.11", "modules": "stdlib"}
        if "skills/ativar-operacao-autonoma/scripts/owner.py" in files:
            runtime["optional"] = {"protected_executor": ["cryptography (Ed25519)"]}
        if "skills/diagramar-brandbook/scripts/brandbook.py" in files:
            runtime.setdefault("optional", {})["brandbook_pdf"] = [
                "reportlab", "Pillow", "pypdf", "qrcode (somente links com QR)"
            ]
        return {"plugin": manifest["name"], "version": manifest["version"],
                "archive_sha256": sha256(archive.read_bytes()).hexdigest(), "files": files,
                "runtime": runtime, "bundled_manifests": dependencies}


def trust_for(version):
    """Cada versão aceita uma única identidade. Nunca tente outra após uma falha."""
    if not isinstance(version, str) or not re.fullmatch(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", version):
        raise ValueError("Versão de distribuição inválida.")
    if tuple(map(int, version.split("."))) < ROTATION:
        return LEGACY_SIGNERS, LEGACY_FP
    return SIGNERS, CURRENT_FP


def trusted_line(path, fingerprint):
    fields = path.read_text("ascii").split()
    if len(fields) != 4 or fields[:3] != [IDENTITY, f'namespaces="{NS}"', "ssh-ed25519"]:
        raise ValueError("Confira o escopo do assinante autorizado.")
    digest = sha256(base64.b64decode(fields[3], validate=True)).digest()
    if base64.b64encode(digest).decode().rstrip("=") != fingerprint:
        raise ValueError("A impressão pública do assinante diverge da referência.")
    return " ".join(fields)


def signed_version(payload):
    if payload.startswith(b"PK"):
        with ZipFile(BytesIO(payload)) as package:
            if package.namelist().count("plugin.json") != 1 or package.getinfo("plugin.json").file_size > 1024 * 1024:
                raise ValueError("Manifesto ausente, ambíguo ou excessivo.")
            payload = package.read("plugin.json")
    return json.loads(payload)["version"]


def verify(artifact, signature):
    payload = artifact.read_bytes()
    path, fingerprint = trust_for(signed_version(payload))
    # Use os mesmos bytes e a mesma linha conferida, mesmo após renomear os downloads.
    with tempfile.TemporaryDirectory() as td:
        signer = Path(td) / "allowed_signers"
        signer.write_text(trusted_line(path, fingerprint) + "\n", encoding="ascii")
        subprocess.run(["ssh-keygen", "-Y", "verify", "-f", str(signer), "-I", IDENTITY,
                        "-n", NS, "-s", str(signature)], input=payload, check=True)


def sign(artifact, key):
    if trust_for(signed_version(artifact.read_bytes()))[0] != SIGNERS:
        raise ValueError("A identidade histórica está reservada à verificação.")
    with tempfile.TemporaryDirectory() as td:
        copy = Path(td) / "data"
        copy.write_bytes(artifact.read_bytes())
        subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(key), "-n", NS, str(copy)], check=True)
        sig = copy.with_suffix(".sig")
        verify(artifact, sig)
        Path(str(artifact) + ".sig").write_bytes(sig.read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--key", type=Path, help="Somente para gerar as assinaturas.")
    args = parser.parse_args()
    archive = args.archive
    components = archive.with_suffix(".components.json")
    if args.key:
        components.write_bytes((json.dumps(inventory(archive), indent=2, sort_keys=True) + "\n").encode())
        for path in (archive, components):
            sign(path, args.key)
    for path in (archive, components):
        verify(path, Path(str(path) + ".sig"))
    if json.loads(components.read_bytes()) != inventory(archive):
        raise SystemExit("Inventário divergente.")
    print("ZIP e inventário autenticados", sha256(archive.read_bytes()).hexdigest())
