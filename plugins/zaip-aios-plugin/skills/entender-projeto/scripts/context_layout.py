"""Converta mapas e subáreas sem mudar a aprovação de fichas ou reescrever históricos."""
from contextlib import nullcontext
from hashlib import sha256
import json
from pathlib import Path
import posixpath
import re
from urllib.parse import quote, unquote

from task_queue import BACKLOG, CONTEXT_ROOTS, ROUTES, atomic, control_moves, exclusive, local, resolve_reference


def _walk(folder, directories):
    for path in sorted(local(folder, True).iterdir()):
        if path.is_dir():
            directories.add(path)
            yield from _walk(path, directories)
        else:
            yield local(path)


def _classify(path, raw, default):
    if path.suffix.lower() == ".md":
        labels = set(re.findall(rb"(?im)^<!--\s*zaip-context:\s*(knowledge|rules)\s*-->\s*$", raw.lower()))
        if len(labels) > 1:
            raise ValueError(f"Classificações conflitantes em {path}")
        if labels:
            return labels.pop().decode()
    return default


def _inventory(root):
    context = local(root / ".agents/context", True)
    controls = control_moves(root / ".agents")
    files, old_dirs = {}, set()
    if not context.exists():
        return files, old_dirs
    for area in (*CONTEXT_ROOTS, "documents", "media"):
        base = local(context / area, True)
        if not base.exists():
            continue
        for path in sorted(base.iterdir()):
            subarea = ROUTES.get(path.name) == f"{area}/knowledge/{path.name}"
            if area in ("documents", "media") and path.name != "README.md":
                continue
            if path.is_dir():
                if not subarea and path.name not in ("knowledge", "rules"):
                    continue
                if subarea:
                    old_dirs.add(path)
                docs = _walk(path, old_dirs if subarea else set())
            else:
                docs = [local(path)]
            for doc in docs:
                if doc in controls:
                    continue
                name = doc.relative_to(root).as_posix()
                dest = Path(resolve_reference(name))
                if doc.suffix.lower() not in (".md", ".json") and dest.as_posix() == name:
                    continue
                raw = doc.read_bytes()
                if area in ("documents", "media"):
                    if _classify(doc, raw, None) != "knowledge":
                        continue  # Um acervo de documentos não é um mapa de contexto.
                    old_dirs.add(base)
                elif subarea or (doc == path and dest.as_posix() != name) or (
                        path.name == "knowledge" and len(dest.parts) > 5):
                    kind = _classify(doc, raw, dest.parts[3])
                    dest = Path(*dest.parts[:3], kind, *dest.parts[4:])
                files[name] = dest.as_posix(), raw
    return files, old_dirs


def _unique(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError("Chaves duplicadas na ficha de contexto")
    return record


def _rebase(root, raw, source, dest, mapping):
    def lookup(name):
        return mapping[name] if name in mapping else resolve_reference(name, root=root)

    def relative(match):
        link = match[1]
        if link.startswith(".agents/context/"):
            return absolute(link)
        if re.match(r"(?:[a-zA-Z]+:|/|\.agents/)", link):
            return link
        name = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(link)))
        if not name.startswith(".agents/"):
            return link
        target = lookup(name)
        if target == name and source == dest:
            return link
        path = posixpath.relpath(target, posixpath.dirname(dest))
        return (quote(path) if "%" in link else path) + ("/" if link.endswith("/") else "")

    def absolute(link):
        target = lookup(unquote(link.rstrip("/")))
        return (quote(target) if "%" in link else target) + ("/" if link.endswith("/") else "")

    if source.lower().endswith(".md"):
        text = re.sub(r"(?<=\x60)\.agents/context/[\w./% -]+(?=\x60)",
                      lambda m: absolute(m[0]), raw.decode("utf8"))
        return re.sub(r"(?<=\]\()([^\s)#?]+)", relative, text).encode()
    if source.endswith(".json") and any(name.encode() in raw for name in mapping):
        row = json.loads(raw, object_pairs_hook=_unique)
        if isinstance(row, dict) and row.get("kind") in ("facts", "policies"):
            # Seções históricas e texto aprovado conservam exatamente seus valores.
            changed = False
            for key in ("sources", "current", "evidence", "related"):
                value = row.get(key)
                if isinstance(value, str):
                    updated = mapping.get(value, value)
                elif isinstance(value, list):
                    updated = [mapping.get(v, v) if isinstance(v, str) else v for v in value]
                else:
                    continue
                if updated != value:
                    row[key], changed = updated, True
            if changed:
                return (json.dumps(row, ensure_ascii=False, indent=2) + "\n").encode()
    return raw


def _plan(root):
    files, folders = _inventory(root)
    mapping = {src: dst for src, (dst, _) in files.items() if src != dst}
    writes, seen = {}, set()
    for src, (dst, raw) in files.items():
        if src == dst and (not mapping or src in mapping.values()):
            continue
        target = local(root / dst)
        if dst.casefold() in seen or dst in mapping:
            raise ValueError(f"Destinos de contexto conflitantes em {dst}")
        seen.add(dst.casefold())
        updated = _rebase(root, raw, src, dst, mapping)
        if src == dst and updated == raw:
            continue
        if src != dst and target.exists() and target.read_bytes() != updated:
            raise ValueError(f"Destino de contexto ocupado em {dst}. Preserve ambas as fontes.")
        writes[src] = dst, raw, updated
    return writes, folders


def migrate(root, *, apply=False, locked=False):
    """Primeiro valide todos os destinos. Retome uma cópia parcial sem duplicá-la."""
    if type(apply) is not bool or type(locked) is not bool:
        raise ValueError("Confirme o modo da migração")
    root = Path(root)
    with exclusive(root, BACKLOG) if apply and not locked else nullcontext():
        writes, folders = _plan(root)
        moves = {src: dst for src, (dst, _, _) in writes.items() if src != dst}
        result = dict(moves=moves, moved=[], references=sorted(set(writes) - set(moves)), backup=None)
        if not apply or not (writes or folders):
            return result
        if writes:
            manifest = {src: dict(destination=dst, before=sha256(old).hexdigest(),
                                  after=sha256(new).hexdigest(), existed=local(root / dst).exists())
                        for src, (dst, old, new) in writes.items()}
            data = json.dumps(manifest, sort_keys=True, indent=2).encode()
            backup = local(root / ".local/zaip-aios/context-layout" / sha256(data).hexdigest()[:16], True)
            result["backup"] = backup.relative_to(root).as_posix()
            for name, raw in [("manifest.json", data), *((src, old) for src, (_, old, _) in writes.items())]:
                path = local(backup / name)
                path.parent.mkdir(parents=True, exist_ok=True)
                if not path.exists():
                    atomic(path, raw, create=True)
                if local(path).read_bytes() != raw:
                    raise ValueError("Cópia de contexto divergente")
        # Só depois da cópia completa atualize referências nos arquivos que ficam.
        for src in [*moves, *result["references"]]:
            dst, old, new = writes[src]
            if local(root / src).read_bytes() != old:
                raise ValueError(f"Origem de contexto alterada em {src}")
            path = local(root / dst)
            path.parent.mkdir(parents=True, exist_ok=True)
            if src == dst or not path.exists():
                atomic(path, new, create=src != dst)
            if local(path).read_bytes() != new:
                raise ValueError(f"Destino de contexto alterado em {dst}")
        for src, dst in moves.items():
            _, old, new = writes[src]
            if local(root / src).read_bytes() != old or local(root / dst).read_bytes() != new:
                raise ValueError(f"Contexto alterado durante a migração em {src}")
            (root / src).unlink()
            result["moved"].append(dst)
        for folder in sorted(folders, key=lambda p: -len(p.parts)):
            if not any(local(folder, True).iterdir()):
                folder.rmdir()
        return result
