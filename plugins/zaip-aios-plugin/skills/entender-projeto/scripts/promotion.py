"""Prévia humana de contexto. Apenas referências explícitas, sem leitura de originais."""
from authority import nome_decisor
from approval import pending, read, replay, list_effects, evidence_scope
from curators import require_owner
from decisions import validity
from effects import candidates, revision
from knowledge import MEMORY, records, target
from policies import consolidate, guard_scope, instant
from storage import short
from task_queue import BACKLOG, atomic, exclusive, identifier, nonempty, now, paths, read_cards, DONE
import json


def check_work(root, refs):
    if not isinstance(refs,list):
        raise ValueError("Indique uma lista de tarefas")
    layout=paths(root)
    result={}
    for ref in refs:
        if not isinstance(ref,str) or not ref.startswith("tasks/"):
            raise ValueError("Vínculo inválido com Work")
        key=identifier(ref.removeprefix("tasks/"))
        card=read_cards(layout,only=key)[key]
        result[ref]=dict(revision=revision(card),status=card["estado"],deadline=card.get("deadline"))
    return result


def preview(root, source, spec, evidence, authority, *, verified=False, durable=False,
            instruction=False, overlap_review=None):
    kind,key=source.split("/",1)
    if kind not in (*MEMORY,"decisions"):
        raise ValueError("Use uma memória ou decisão, nunca um recibo de tarefa")
    original=read(root,kind,key)
    if kind=="decisions" and (original.get("status")!="approved" or validity(original)!="active"):
        raise ValueError("A decisão precisa estar aprovada e vigente")
    if kind in MEMORY and (original.get("status") in ("pending","unavailable","rejected","draft","unconfirmed")
                            or not original.get("sources") and not original.get("url")):
        raise ValueError("Memória sem origem verificável ou com confirmação pendente")
    if not (verified is True and durable is True):
        raise ValueError("Confirme a evidência e sua utilidade duradoura")
    proof=short(evidence)
    name=nome_decisor(authority)
    if kind=="decisions" and (original.get("authority") or original["approved_by"]).casefold()!=name.casefold():
        raise ValueError("Alçada divergente da escolha confirmada")
    dest,item=spec["kind"],identifier(spec["id"])
    if dest not in ("facts","policies") or not nonempty(spec.get("text")):
        raise ValueError("Escolha conhecimento ou regra e indique o texto consolidado")
    if dest=="policies" and instruction is not True:
        raise ValueError("Confirme a instrução futura e a alçada para a regra")
    if dest=="facts" and instruction:
        raise ValueError("Uma conduta futura exige confirmação de regra")
    if not spec.get("review_at"):
        raise ValueError("Agende a revisão do contexto")
    instant(spec["review_at"])
    hashes,limits=evidence_scope(root,original) if kind=="decisions" else ({},{})
    if kind=="decisions" and "source_revisions" in original and hashes!=original["source_revisions"]:
        raise ValueError("As evidências da decisão mudaram. Solicite nova confirmação")
    guard_scope(original | limits,spec)
    work=check_work(root,spec.get("work_refs",[]))
    old=None
    if target(root,dest,item,original["area"]).exists():
        old=read(root,dest,item,original["area"])
        if old.get("current")!=source:
            raise ValueError("Use a revisão da regra ou uma decisão substituta para mudar a origem")
        guard_scope(old,spec | {k:spec.get(k,original.get(k,[])) for k in ("scope_entities","applies_to","environments")})
    overlaps=[r for r in candidates(root,original) if r["validity"] in ("active","scheduled")
              and (r["kind"],r["area"],r["id"])!=(dest,original["area"],item)]
    result=dict(source=source,source_revision=revision(original),source_revisions=hashes,limits=limits,
                area=original["area"],spec=spec,
                authority=name,evidence=proof,previous=old,overlaps=overlaps,work=work,
                durable=durable,verified=verified,instruction=instruction,overlap_review=overlap_review)
    return dict(result,revision=revision(result))


def commit(root,expected,writes):
    from work_layout import migration_guard
    migration_guard(root)
    if pending(root).exists():
        raise ValueError("Reconcilie a operação anterior")
    journal=dict(revision=expected,writes=writes,digest=revision(writes))
    atomic(pending(root),json.dumps(journal,allow_nan=False).encode(),create=True)
    return replay(root,expected)


def promote(root,expected,by,reason,authorized=False,**options):
    if authorized is not True or not nonempty(reason):
        raise ValueError("Exige confirmação humana e justificativa do efeito")
    with exclusive(root,BACKLOG):
        plan=preview(root,**options)
        if plan["revision"]!=expected:
            raise ValueError("Prévia desatualizada")
        if plan["overlaps"] and not nonempty(plan["overlap_review"]):
            raise ValueError("Consolide o assunto ou justifique a resolução de conflitos")
        source,spec=plan["source"],plan["spec"]
        original=read(root,*source.split("/",1))
        if revision(original)!=plan["source_revision"]:
            raise ValueError("A fonte mudou durante a leitura")
        actor=require_owner(root,dict(original,ref=source),by)
        if actor.casefold()!=plan["authority"].casefold():
            raise ValueError("A aprovação exige a autoridade da prévia")
        stamp=now()
        basis=dict(original | plan["limits"],approved_by=actor,approved_at=stamp,status="approved",
                   validity="active",effective_at=stamp,expires_at=original.get("expires_at"))
        official=consolidate(basis,spec,plan["previous"],source_ref=source)
        official.update(verification=plan["evidence"],source_revision=plan["source_revision"],
                        approval_reason=reason,overlap_review=plan["overlap_review"])
        writes=[]
        if original["kind"]=="decisions":
            slots=[s for s in list_effects(original) if (s["kind"],s["id"])!=(spec["kind"],spec["id"])]
            event=dict(action="promote",at=stamp,by=actor,reason=reason,effect=spec["kind"]+"/"+spec["id"],
                       instruction=plan["instruction"])
            updated=dict(original,effects=[*slots,spec],history=[*original["history"],event],
                         updated_at=stamp,updated_by=actor)
            updated.update(plan["limits"])
            if plan["source_revisions"]:
                updated["source_revisions"]=plan["source_revisions"]
            updated.pop("effect",None)
            if not slots:
                updated["effect"]=spec
            writes.append((original,updated))
        return commit(root,expected,[*writes,(plan["previous"],official)])


def link_preview(root,kind,area,key,task,practice=None):
    if kind not in ("policies","facts"):
        raise ValueError("Informe a regra ou o conhecimento afetado")
    row=read(root,kind,key,area)
    ref="tasks/"+identifier(task)
    work=check_work(root,[ref])
    result=dict(kind=kind,area=area,key=key,task=task,work=work,previous=row,
                practice=short(practice) if practice else None)
    return dict(result,revision=revision(result))


def link(root,expected,by,reason,authorized=False,**options):
    if authorized is not True or not nonempty(reason):
        raise ValueError("Confirme o vínculo e a justificativa")
    with exclusive(root,BACKLOG):
        plan=link_preview(root,**options)
        if plan["revision"]!=expected:
            raise ValueError("Prévia desatualizada")
        old=plan["previous"]
        actor=require_owner(root,dict(old,ref=old["kind"]+"/"+old["id"]),by)
        if (old.get("authority") or old["approved_by"]).casefold()!=actor.casefold():
            raise ValueError("Alçada divergente para registrar o aviso")
        event=dict(task=plan["task"],by=actor,at=now(),reason=reason)
        warnings=list(old.get("warnings",[]))
        if plan["practice"]:
            warnings.append("Prática divergente. Revisar antes de adotar: "+plan["practice"])
        updated=dict(old,work_refs=list(dict.fromkeys([*old.get("work_refs",[]),*plan["work"]])),
                     warnings=list(dict.fromkeys(warnings)),work_history=[*old.get("work_history",[]),event])
        return commit(root,expected,[(old,updated)])


def notices(root,task):
    from datetime import date
    ref="tasks/"+identifier(task)
    card=check_work(root,[ref])[ref]
    review=card["status"]==DONE or bool(card["deadline"] and date.fromisoformat(card["deadline"])<=date.today())
    affected=[dict(kind=r["kind"],id=r["id"],area=r["area"],title=r["title"],warnings=r.get("warnings",[]))
              for _,r in records(root,["facts","policies"]) if ref in r.get("work_refs",[])]
    return dict(task=task,affected=affected,review=bool(review and affected),adopted=False)
