"""Assina o ZIP e um inventário de componentes com Ed25519 e OpenSSH."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

SIGNERS = Path(__file__).with_name("release.allowed_signers")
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


def verify(artifact, signature):
    subprocess.run(["ssh-keygen", "-Y", "verify", "-f", str(SIGNERS), "-I", IDENTITY,
                    "-n", NS, "-s", str(signature)], input=artifact.read_bytes(), check=True)


def sign(artifact, key):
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
