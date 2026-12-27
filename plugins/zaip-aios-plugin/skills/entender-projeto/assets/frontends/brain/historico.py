"""Prévia local de recuperação no Git e de referências em documentos ativos. Somente leitura."""
import argparse
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import os
import re
import stat
import subprocess
from urllib.parse import unquote


def git(root, *args):
    result = subprocess.run(["git", "--no-lazy-fetch", *args], cwd=root, capture_output=True)
    if result.returncode:
        raise ValueError("Confira a raiz do Git, a revisão e a disponibilidade do histórico no clone.")
    return result.stdout


def linked(path):
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 0x400)


def document(root, name):
    parts = name.replace("\\", "/").split("/")
    if any(part in ("", ".", "..") or ":" in part or part.casefold() == ".git" for part in parts):
        raise ValueError("Use um caminho relativo dentro do projeto.")
    path = root
    for part in parts:
        path /= part
        if os.path.lexists(path) and linked(path):
            raise ValueError("O caminho contém um link ou uma junção.")
    if path.exists() and (not path.is_file() or path.stat().st_nlink != 1):
        raise ValueError("Indique um único arquivo regular sem vínculos físicos.")
    return path


LINK = re.compile(r"""(?:\]\(\s*<?|(?:href|src)=["'])([^"'<>)\s]+)""", re.I)


def references(root, target):
    for area in ("context", "memories", "goals", "rules", "policies"):
        source = root / ".agents" / area
        if not source.exists() or linked(source.parent) or linked(source):
            continue
        for folder, dirs, files in os.walk(source):
            parent = Path(folder)
            dirs[:] = [d for d in dirs if not linked(parent/d) and d != ".git"]
            for filename in files:
                p = parent / filename
                if p == target or p.suffix.lower() not in (".md", ".html") or linked(p):
                    continue
                if not p.is_file() or p.stat().st_nlink != 1:
                    continue
                for n, line in enumerate(p.read_text("utf-8-sig", errors="replace").splitlines(), 1):
                    for value in LINK.findall(line):
                        dest = unquote(value.split("#")[0].split("?")[0]).replace("\\", "/")
                        if dest and ":" not in dest and not dest.startswith("/") and Path(os.path.abspath(parent / dest)) == target:
                            yield {"arquivo": p.relative_to(root).as_posix(), "linha": n}
                            break


def inspect(root, name, revision):
    root = root.resolve(strict=True)
    if git(root, "rev-parse", "--show-prefix").strip():
        raise ValueError("Execute na raiz do repositório.")
    path = document(root, name)
    rel = path.relative_to(root).as_posix()
    commit = git(root, "rev-parse", "--verify", "--end-of-options", revision + "^{commit}").decode().strip()
    entry = git(root, "ls-tree", "-z", commit, "--", ":(literal)" + rel)
    digest = None
    if entry:
        mode, kind, oid = entry.split(b"\t", 1)[0].split()
        if mode not in (b"100644", b"100755") or kind != b"blob":
            raise ValueError("O alvo histórico não é um arquivo regular.")
        digest = sha256(git(root, "cat-file", "blob", oid.decode())).hexdigest()
    current = sha256(path.read_bytes()).hexdigest() if path.exists() else None
    return {"arquivo": rel, "commit": commit, "sha256_git": digest,
            "sha256_local": current, "identico": bool(digest and digest == current),
            "referencias": list(references(root, path))}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--arquivo", required=True)
    cli.add_argument("--revisao", default="HEAD")
    args = cli.parse_args()
    try:
        print(json.dumps(inspect(Path.cwd(), args.arquivo, args.revisao), ensure_ascii=False))
    except (OSError, ValueError) as error:
        cli.error(str(error))
