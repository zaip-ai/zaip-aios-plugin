"""Prévia, aplicação sob trava e retomada de decisões. A autorização humana é declarada."""
from copy import deepcopy
import json

from decisions import transition, validity
from effects import candidates, revision
from knowledge import document, save, target, verify
from policies import consolidate
from task_queue import BACKLOG, atomic, exclusive, local


def read(root, kind, key, area=None):
    path = target(root, kind, key, area)
    row = verify(document(path))
    if row["kind"] != kind or row["id"] != key or (area and row["area"] != area):
        raise ValueError("Identidade incompatível")
    return row


def preview(root, key, action, spec=None, *, effective_at=None, expires_at=None):
    row = read(root, "decisions", key)
    if action not in ("approve", "reject", "revoke"):
        raise ValueError("Ação inválida")
    if action != "approve" and (spec is not None or effective_at or expires_at):
        raise ValueError("Efeito incompatível com a ação")
    if action == "revoke":
        spec = row.get("effect")
    previous = replaced = None
    if spec is not None:
        if spec.get("kind") not in ("policies","facts"):
            raise ValueError("Destino inválido")
        kind, item = spec["kind"], spec["id"]
        if target(root, kind, item, row["area"]).exists():
            previous = read(root, kind, item, row["area"])
            source = previous["current"]
            if not source.startswith("decisions/"):
                raise ValueError("Origem inválida")
            if action == "revoke" and source != "decisions/" + key:
                raise ValueError("A decisão já foi substituída")
            if action == "approve":
                replaced = read(root, "decisions", source.split("/")[1])
        elif action == "revoke":
            raise ValueError("Fonte declarada ausente")
    result = dict(proposal=row, action=action, effect=spec, previous=previous, replaced=replaced,
                  effective_at=effective_at, expires_at=expires_at, overlaps=list(candidates(root, row)))
    return dict(result, revision=revision(result))


def changes(plan, by, reason):
    current, previous, action = plan["proposal"], plan["previous"], plan["action"]
    row = transition(current, action, by, reason, effective_at=plan["effective_at"], expires_at=plan["expires_at"])
    writes = [(current,row)]
    spec = plan["effect"]
    if spec is None:
        return writes
    if action == "approve":
        row["effect"] = deepcopy(spec)
        official = consolidate(row, spec, previous)
        if previous:
            old = plan["replaced"]
            if validity(row) != "active":
                raise ValueError("A substituição deve entrar em vigor agora para preservar a regra atual")
            if validity(old) in ("scheduled", "active"):
                writes.append((old, transition(old, "supersede", by, reason, replacement=row["id"])))
    else:
        official = dict(previous, validity="revoked", updated_by=row["updated_by"], updated_at=row["updated_at"])
    return [*writes,(previous,official)]


def pending(root):
    return local(root / ".local/zaip-aios/decision-pending.json")


def reconcile(root, expected):
    with exclusive(root, BACKLOG):
        marker = pending(root)
        if not marker.exists():
            return dict(pending=False)
        return replay(root, expected)


def replay(root, expected):
    marker = pending(root)
    journal = document(marker)
    if journal["revision"] != expected or revision(journal["writes"]) != journal["digest"]:
        raise ValueError("Operação divergente")
    todo = []
    for old, row in journal["writes"]:
        path = target(root, row["kind"], row["id"], row["area"])
        actual = document(path) if path.exists() else None
        if actual == row:
            continue
        if actual != old:
            raise ValueError("Edição concorrente. Reconcilie antes de continuar")
        todo.append((old, row))
    for old, row in todo:
        save(root, row, create=old is None)
    marker.unlink()
    return dict(pending=False, updated=[row["id"] for _,row in todo])


def apply(root, key, action, expected, by, reason, *, authorized, **options):
    if authorized is not True:
        raise ValueError("Exige confirmação humana explícita")
    with exclusive(root, BACKLOG):
        marker = pending(root)
        if marker.exists():
            raise ValueError("Reconcilie a operação anterior")
        plan = preview(root,key,action,**options)
        from curators import require_owner
        require_owner(root,dict(plan["proposal"],ref="decisions/"+key),by)
        if plan["revision"] != expected:
            raise ValueError("Prévia desatualizada")
        writes = changes(plan,by,reason)
        journal = dict(revision=expected, writes=writes, digest=revision(writes))
        atomic(marker, json.dumps(journal).encode(), create=True)
        return replay(root, expected)
