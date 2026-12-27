"""Cria diretórios locais relativos somente após validação e confirmação."""
from pathlib import Path
import argparse
import os
import stat

AREAS = {"business", "product", "technology", "operations", "growth", "finance"}


def folder(root, relative, *, apply=False):
    root = Path(root).resolve(strict=True)
    parts = relative.replace("\\", "/").split("/")
    if not root.is_dir() or any(not part or part in {".", ".."} or ":" in part or part.rstrip(". ") != part for part in parts):
        raise ValueError("Informe caminho relativo, sem atalhos.")
    lower = [p.casefold() for p in parts]
    if ".agents" in lower:
        if (len(parts) < 4 or lower[:2] != [".agents", "context"] or lower[2] not in AREAS or
                lower[3] not in {"knowledge", "rules"} or ".agents" in lower[1:]):
            raise ValueError("Use o setup, a curadoria ou a fila para pastas gerenciadas.")
    dest = root
    for part in parts:
        dest = dest / part
        if os.path.lexists(dest):
            info = dest.lstat()
            if (not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
                    or dest.resolve() != dest):
                raise ValueError("Conflito ou redirecionamento no caminho.")
        elif apply:
            dest.mkdir()
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("caminho")
    parser.add_argument("--aplicar", action="store_true")
    args = parser.parse_args()
    print(folder(".", args.caminho, apply=args.aplicar).relative_to(Path.cwd().resolve()))
