"""Migre somente resultados com análise comprovada, independentemente da instalação de Work."""
from contextlib import nullcontext
from hashlib import sha256
import json
from pathlib import Path
import re

import knowledge
from task_queue import BACKLOG, atomic, exclusive, identifier, local
from work_layout import document, migration_guard, unique

HOME = ".local/zaip-aios/migration-analyses"


class Pending(ValueError):
    """Mensagem limitada a uma orientação segura, sem incluir o corpo do registro."""


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def _references(row):
    """Uma referência qualificada é diferente de um título, uma etiqueta ou uma coincidência."""
    if "analysis_id" in row:
        if not isinstance(row["analysis_id"], str) or not row["analysis_id"].strip():
            raise ValueError("analysis_id inválido")
        yield row["analysis_id"]
    for source in [*row.get("sources", []), *row.get("derived_from", [])]:
        if not isinstance(source, str):
            raise ValueError("Fonte inválida")
        if source.startswith(".agents/records/analyses/"):
            source = source.replace(".agents/records/", ".agents/memories/", 1)
        match = re.fullmatch(r"analyses/([\w.-]+)", source)
        if match:
            yield match[1]
            continue
        match = re.fullmatch(r"\.agents/memories/analyses/(?:([\w-]+)\.json|"
                             r"\d{4}/\d{1,2}/\d{1,2}/\d{4}_\d{1,2}_\d{1,2}_([\w-]+\.[\w-]+)\.md)", source)
        if match:
            yield match[1] or match[2]


def normalize(root, row, kind, key):
    if not isinstance(row, dict) or row.get("kind") != kind or row.get("id") != identifier(key):
        raise Pending("Confira tipo, ID e nome do arquivo")
    ids = set(_references(row))
    if len(ids) != 1:
        raise Pending("Origens conflitantes" if ids else "Sem vínculo explícito com uma análise")
    result = dict(row, analysis_id=ids.pop())
    try:
        # verify encaminha os derivados a validate_origin, inclusive aliases antigos.
        knowledge.verify(result, root=root)
    except ValueError as exc:
        raise Pending("Confira os metadados e a identidade da análise indicada") from exc
    return result


def backup(root, kind, key, digest):
    if kind not in knowledge.DERIVED or not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("Referência de backup inválida")
    return local(root / HOME / "before" / digest / kind / (identifier(key) + ".json"))


def _retain(path, raw):
    local(path.parent, True).mkdir(parents=True, exist_ok=True)
    created = not local(path).exists()
    if created:
        atomic(path, raw, create=True)
    if local(path).read_bytes() != raw:
        raise ValueError("Cópia divergente. Preserve os dois arquivos")
    return created


def _entry(root, source, dest, kind):
    raw = local(source).read_bytes()
    if source.name == ".gitkeep":
        if raw:
            raise Pending("Marcador personalizado")
        return raw, raw, None
    if source.suffix != ".json":
        raise Pending("Tipo de arquivo sem conversão automática")
    row = json.loads(raw, object_pairs_hook=unique)
    result = normalize(root, row, kind, source.stem)
    after = raw if result == row else encoded(result)
    if dest.exists() and local(dest).read_bytes() != after:
        # Uma cópia equivalente pode ter outra indentação. Mantenha seus bytes.
        other = local(dest).read_bytes()
        existing = json.loads(other, object_pairs_hook=unique)
        if json.dumps(existing, sort_keys=True) != json.dumps(result, sort_keys=True):
            raise Pending("Destino divergente. Preserve os dois registros")
        after = other
    return raw, after, result


def _migrate(root, apply):
    base = root / ".agents/memories"
    moves, moved, pending = {}, [], {}
    legacy = local(root / ".agents/records", True)
    if legacy.is_dir():
        for kind in knowledge.DERIVED:
            if local(legacy / kind, True).exists():
                pending[".agents/records/" + kind] = "Conclua a atualização de records para memories no setup"
    for kind in knowledge.DERIVED:
        folder = local(base / kind, True)
        if not folder.is_dir():
            continue
        targets = local(base / "analyses" / kind, True)
        entries = sorted(folder.iterdir())
        taken = {p.name.casefold(): p.name for p in targets.iterdir()} if targets.is_dir() else {}
        for item in entries:
            key = item.name.casefold()
            if taken.setdefault(key, item.name) != item.name:
                taken[key] = None
        for source in entries:
            old = source.relative_to(root).as_posix()
            try:
                dest = local(targets / source.name)
                if taken[source.name.casefold()] != source.name:
                    raise Pending("Colisão de nome")
                raw, after, row = _entry(root, source, dest, kind)
                if row is None and dest.exists() and dest.read_bytes() != after:
                    raise Pending("Marcador de destino personalizado")
            except Pending as exc:
                pending[old] = str(exc)
                continue
            except (ValueError, OSError, KeyError, TypeError, AttributeError, RecursionError):
                pending[old] = "Conferir identidade, análise de origem e eventual conflito de destino"
                continue
            moves[old] = dest.relative_to(root).as_posix()
            if not apply:
                continue
            if row is not None:
                _retain(backup(root, kind, source.stem, sha256(raw).hexdigest()), raw)
            created = _retain(dest, after)
            if row is not None:
                try:
                    knowledge.validate_origin(root, row)
                except ValueError:
                    if created and local(dest).read_bytes() == after and local(source).read_bytes() == raw:
                        dest.unlink()
                    raise
            if local(source).read_bytes() != raw or local(dest).read_bytes() != after:
                raise ValueError("Resultado alterado durante a migração")
            source.unlink()
            moved.append(old)
        if apply and not any(local(folder, True).iterdir()):
            folder.rmdir()
    report = None
    if pending:
        data = encoded(dict(version=1, pending=pending))
        report = HOME + "/pending-" + sha256(data).hexdigest()[:24] + ".json"
        if apply:
            _retain(root / report, data)
    return dict(moves=moves, moved=moved, pending=pending, unchanged=not moved, report=report)


def migrate(root, *, apply=False, locked=False):
    """Use locked=True somente sob a trava de escrita BACKLOG do setup."""
    if type(apply) is not bool or type(locked) is not bool:
        raise ValueError("Opções de migração inválidas")
    root = Path(root).resolve()
    if not apply or not any(local(root / ".agents" / name / k, True).exists()
                            for name in ("memories", "records") for k in knowledge.DERIVED):
        return _migrate(root, False)
    with nullcontext() if locked else exclusive(root, BACKLOG):
        migration_guard(root)
        return _migrate(root, True)


def protected_analyses(root):
    """Inclua vínculos explícitos pendentes e resultados já arquivados, ainda restauráveis."""
    base = root / ".agents/memories"
    linked = set()
    for kind in knowledge.DERIVED:
        for pattern in (kind + "/*.json", "analyses/" + kind + "/*.json",
                        "historical/*/originals/*/" + kind + "/*.json"):
            for path in base.glob(pattern):
                try:
                    row = document(local(path))
                    linked.update(_references(row))
                except (ValueError, OSError, TypeError, RecursionError):
                    # A pendência não impede a consulta ou o resumo. A remoção
                    # profunda precisa aguardar a identificação da origem.
                    linked.add(None)
    return linked
