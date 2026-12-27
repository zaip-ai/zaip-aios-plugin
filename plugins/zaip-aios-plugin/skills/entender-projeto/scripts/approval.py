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
    row = verify(document(path), root=root)
    if row["kind"] != kind or row["id"] != key or (area and row["area"] != area):
        raise ValueError("Identidade incompatível")
    return row


def list_effects(row):
    if "effects" in row:
        return row["effects"]
    return [row["effect"]] if row.get("effect") else []


def evidence_scope(root, row):
    """A prévia fixa apenas as memórias citadas e preserva o recorte comprovado."""
    from knowledge import MEMORY
    from decisions import LIMITS
    hashes, limits = {}, {}
    for ref in row.get("sources", []):
        kind, sep, key = ref.partition("/")
        if not sep or kind not in MEMORY or "/" in key:
            continue
        source = read(root, kind, key)
        if source.get("status") in ("pending", "rejected", "draft", "unavailable", "unconfirmed"):
            raise ValueError("Fonte ainda não conferida")
        hashes[ref] = revision(source)
        for dimension in LIMITS:
            proven = source.get(dimension, [])
            if not proven:
                continue
            selected = row.get(dimension) or limits.get(dimension) or proven
            if not isinstance(proven,list) or set(selected)-set(proven):
                raise ValueError("Escopo fora da fonte citada")
            limits[dimension] = selected
    return hashes,limits


def preview(root, key, action, spec=None, *, effective_at=None, expires_at=None, amendment=None,
            overlap_review=None, instruction=False):
    from decisions import RELATIONS
    from policies import guard_scope
    row = read(root, "decisions", key)
    if action not in ("approve", "reject", "revoke", "amend"):
        raise ValueError("Ação inválida")
    if action != "approve" and (spec is not None or effective_at or expires_at):
        raise ValueError("Efeito incompatível com a ação")
    if (action=="amend") != (amendment is not None):
        raise ValueError("Informe o novo texto somente ao alterar uma proposta")
    selected = list_effects(row) if action=="revoke" else (
        spec if isinstance(spec,list) else [] if spec is None else [spec])
    if action=="approve":
        from collections import Counter
        kinds=Counter(e.get("kind") for e in selected if isinstance(e,dict))
        selected=[dict(e,subject=e["id"]) if isinstance(e,dict) and kinds[e.get("kind")]>1
                  and "subject" not in e else e for e in selected]
    hashes,limits=evidence_scope(root,row) if action=="approve" else ({},{})
    requires_instruction=action=="approve" and any(
        isinstance(e,dict) and e.get("kind")=="policies" for e in selected)
    if requires_instruction and instruction is not True:
        raise ValueError("Confirme separadamente a instrução futura recorrente com instruction=true")
    if not requires_instruction and instruction is not False:
        raise ValueError("A confirmação de instrução se aplica apenas à aprovação de regra")
    explicit={}
    if action=="approve":
        for rel in RELATIONS:
            for ref in row.get(rel, []):
                ref=ref.removeprefix("decisions/")
                linked=read(root,"decisions",ref)
                if rel in ("supersedes","amends"):
                    if validity(linked) not in ("active","scheduled"):
                        raise ValueError("Decisão anterior sem vigência")
                    explicit[ref]=linked
    destinations=[]
    seen=set()
    for entry in selected:
        if not isinstance(entry,dict) or entry.get("kind") not in ("policies","facts"):
            raise ValueError("Destino inválido")
        kind,item = entry["kind"],entry["id"]
        if (kind,item) in seen:
            raise ValueError("Efeitos repetidos no mesmo destino")
        seen.add((kind,item))
        if action=="approve":
            guard_scope(row | limits,entry)
            if entry.get("work_refs"):
                from promotion import check_work
                check_work(root,entry["work_refs"])
        previous=replaced=None
        if target(root,kind,item,row["area"]).exists():
            previous=read(root,kind,item,row["area"])
            source=previous["current"]
            if action=="revoke" and source!="decisions/"+key:
                continue  # O efeito já pertence a outra escolha
            if action=="approve" and source.startswith("decisions/"):
                replaced=read(root,"decisions",source.split("/")[1])
        elif action=="revoke":
            raise ValueError("Fonte declarada ausente")
        destinations.append(dict(effect=entry,previous=previous,replaced=replaced))
    overlaps=list(candidates(root,row)) if selected else []
    needs_review=action=="approve" and any(
        (r["area"]!=row["area"] or (r["kind"],r["id"]) not in seen)
        and r["validity"] in ("active","scheduled") for r in overlaps)
    single=destinations[0] if len(destinations)==1 else {}
    result=dict(proposal=row,action=action,effect=single.get("effect"),previous=single.get("previous"),
                replaced=single.get("replaced"),destinations=destinations,explicit=explicit,
                effective_at=effective_at,expires_at=expires_at,amendment=amendment,
                overlaps=overlaps,needs_review=needs_review,overlap_review=overlap_review,
                source_revisions=hashes,limits=limits,instruction=instruction)
    return dict(result,revision=revision(result))


def changes(plan, by, reason):
    from task_queue import nonempty
    from authority import nome_decisor
    current,action=plan["proposal"],plan["action"]
    authority=current.get("authority") or current.get("approved_by")
    if authority and nome_decisor(by).casefold()!=authority.casefold():
        raise ValueError("Alçada divergente")
    row=transition(current,action,by,reason,effective_at=plan["effective_at"],
                   expires_at=plan["expires_at"],amendment=plan["amendment"])
    if plan["needs_review"] and not nonempty(plan["overlap_review"]):
        raise ValueError("Revise sobreposições antes de aprovar")
    if plan["overlap_review"]:
        row["history"][-1]["overlap_review"]=plan["overlap_review"]
    writes=[(current,row)]
    if action in ("reject","amend"):
        return writes
    if action=="approve":
        row.update(plan["limits"])
        row["source_revisions"]=plan["source_revisions"]
        row["history"][-1].update(source_revisions=plan["source_revisions"],instruction=plan["instruction"])
        row["effects"]=[deepcopy(d["effect"]) for d in plan["destinations"]]
        if len(row["effects"])==1:
            row["effect"]=row["effects"][0]
    replaced=dict(plan["explicit"])
    slots=set()
    context=[]
    for d in plan["destinations"]:
        spec,previous=d["effect"],d["previous"]
        slots.add((spec["kind"],spec["id"]))
        if action=="approve":
            if previous and validity(row)!="active":
                raise ValueError("A substituição deve entrar em vigor agora para preservar a regra atual")
            official=consolidate(row,spec,previous)
            if d["replaced"]:
                replaced[d["replaced"]["id"]]=d["replaced"]
        else:
            official=dict(previous,validity="revoked",updated_by=row["updated_by"],updated_at=row["updated_at"])
        context.append((previous,official))
    for key,old in replaced.items():
        if validity(old) not in ("scheduled","active"):
            continue
        if validity(row)!="active" or (old.get("authority") or old["approved_by"]).casefold()!=row["approved_by"].casefold():
            raise ValueError("A substituição exige vigência imediata e alçada da decisão anterior")
        old_slots={(e["kind"],e["id"]) for e in list_effects(old)}
        if old_slots and old["area"]!=row["area"] and key in row.get("supersedes",[]):
            raise ValueError("Revise os efeitos na área dona antes da substituição")
        complete=old_slots<=slots and key not in row.get("amends",[])
        if key in row.get("supersedes",[]) and not complete:
            raise ValueError("Confira todos os efeitos da decisão anterior ou declare alteração parcial")
        if complete:
            update=transition(old,"supersede",by,reason,replacement=row["id"])
            rel="supersedes"
        else:
            event=dict(action="amend",by=by,reason=reason,at=row["updated_at"],decision=row["id"])
            update=dict(old,history=[*old["history"],event],updated_by=by,updated_at=row["updated_at"])
            rel="amends"
        row[rel]=list(dict.fromkeys([*row.get(rel,[]),key]))
        writes.append((old,update))
    return [*writes,*context]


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
        from work_layout import migration_guard
        migration_guard(root)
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
