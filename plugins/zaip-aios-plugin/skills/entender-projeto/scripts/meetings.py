"""Materialize o resumo por último. A retomada reutiliza as propostas e os rascunhos já gravados."""
from contextlib import nullcontext
from datetime import date
from hashlib import sha256

import journeys
import meeting_analysis as review
import task_queue as queue
from decisions import proposal
from evidence import inferred_signals, plan
from knowledge import records, save, target
from meeting_sources import config, inspect_source
from minutes import minutes, classify
from project_config import consultar
from retrieval import normalize, area_id
from storage import short
from work_layout import detect, document, writable


def token(prefix,*parts):
    return prefix+"-"+sha256("\0".join(normalize(v) for v in parts).encode()).hexdigest()[:20]


def item(data, meeting):
    if isinstance(data,dict):
        data={k:v for k,v in data.items() if v!=[] or not queue.analysis_field(k)}
    if not isinstance(data,dict) or data.keys()-{"text","criteria","owner","deadline","journey","subjourney","existing","scope_entities","applies_to","environments"}:
        raise ValueError("Ação inválida")
    label=short(data["text"])
    extra={}
    if data.get("deadline"):
        extra["deadline"]=date.fromisoformat(data["deadline"]).isoformat()
    if data.get("owner"):
        extra["owner"]=short(data["owner"])
    if data.get("subjourney") and not data.get("journey"):
        raise ValueError("Indique a jornada")
    if data.get("existing"):
        extra["existing"]=queue.identifier(data["existing"])
    return label,extra


def draft(meeting,label,extra,criteria):
    area=meeting["area"]
    if not isinstance(criteria,list) or not criteria:
        raise ValueError("Informe critérios de aceite propostos")
    criteria=list(dict.fromkeys(short(c) for c in criteria))
    key=token("TASK",meeting["id"],area,label)
    return dict(format="zaip-task-1",id=key,escopo=label,area=area,criterios=criteria,
                estado=queue.DRAFT,depende=[],spec=None,tentativas=[],sources=["meetings/"+meeting["id"]],
                topics=meeting["topics"],entities=meeting["entities"],origin="meeting",
                validacao=plan(None,inferred_signals(label,criteria),"local"),**extra)


def grouping(data,entry,area):
    """Prepare uma sugestão local sem criar grupos ativos ou alterar vínculos confirmados."""
    parent=None
    if not entry.get("journey"):
        return None
    main=None
    for field in ("journey","subjourney"):
        if not entry.get(field):
            break
        name=short(entry[field])
        matches=[j for j in data["journeys"] if j["parent"]==parent and j["state"] in ("active","draft")
                 and area_id(j["area"])==area and normalize(j["name"])==normalize(name)]
        if len(matches)>1:
            raise ValueError("Agrupamento ambíguo. Refine a sugestão")
        if matches:
            parent=matches[0]["id"]
        else:
            key=token("J",area,parent or "root",name)
            stamp=queue.now()
            group=dict(id=key,name=name,objective=name,criteria=["Refinar o resultado de "+name],
                       parent=parent,area=area,created=stamp,updated=stamp,state="draft")
            data["journeys"].append(group)
            journeys.remember(data,"meeting-draft",key,None,group)
            parent=key
        if field=="journey":
            main=parent
    return journeys.make_link(main,parent if parent!=main else None,[],"suggested","Sugestão de reunião")


def process(root,url,revision,summary=None,*,provider=None,mode=None,decisions=None,tasks=None,
            trigger="manual",authorized=False,signals=None,analysis=None,vetoes=None):
    limits=review.restrictions(vetoes)
    reading=bool(limits & {"read_only","no_record"})
    if reading or "minutes_only" in limits:
        decisions=tasks=None
    queue.no_analysis_fields([summary,decisions,tasks])
    options=config(root)
    if (not reading and authorized is not True) or (trigger!="manual" and trigger!=options["trigger"]):
        raise ValueError("Processamento não autorizado")
    with nullcontext() if reading else queue.exclusive(root,queue.BACKLOG):
        if not reading and not consultar(root)["ativo"]:
            raise ValueError("Projeto pausado")
        source=inspect_source(root,url,revision,provider)
        key=source["id"]
        if source["state"]=="processed":
            row=review.validate_source(root,key,source["revision"])
        elif isinstance(summary,dict):
            row=minutes(source,mode or options["mode"],**summary)
        else:
            raise ValueError("Informe a síntese da nova revisão")
        assessment=review.triage(root,row,signals,analysis=analysis,vetoes=limits)
        if reading:
            return dict(id=key,state="read_only",recorded=False,triage=assessment)
        payload=review.prepare(source,assessment,analysis)
        result=(dict(id=key,state="processed") if source["state"]=="processed"
                else _record(root,source,row,decisions,tasks))
    # A análise usa sua própria trava e reconfere a revisão após a gravação da ata.
    return review.follow_up(root,result,assessment,payload,analysis)


def select_link(candidates, wanted, default):
    if wanted:
        return wanted
    if len(candidates)>1:
        raise ValueError("Vínculo ambíguo. Confira a área e o escopo e informe existing.")
    return candidates[0] if candidates else default


def _record(root,source,row,decisions,tasks):
    key=source["id"]
    if not writable(detect(root)).version:
        raise ValueError("Migre para Work antes da importação")
    area=row["area"]
    old=document(target(root,"meetings",key)) if source["state"]=="changed" else {}
    if old:
        old=review.validate_source(root,key,old["revision"],current=True)
    # A ata anterior pode conter destaques legados sem análise comprovada.
    # Não os descarte nem invente uma origem ao atualizar a transcrição.
    queue.no_analysis_fields(old)
    row["previous_revisions"]=[*old.get("previous_revisions",[]),*([old["revision"]] if old else [])]
    row["related"]=old.get("related",[]).copy()
    if tasks:
        layout=queue.paths(root)
        cards=queue.read_cards(layout)
        before=journeys.revision(root)
        data=journeys.load(root)
        history=len(data["history"])
    existing={d["id"]:d for _,d in records(root,["decisions"])} if decisions else {}
    pending, drafts=[],[]
    for entry in decisions or []:
        label,extra=item(entry,row)
        wanted=extra.pop("existing",None)
        did=token("DEC",key,area,label)
        if wanted and wanted not in existing:
            raise ValueError("Proposta vinculada ausente")
        limits={k:entry.get(k,row.get(k,[])) for k in ("scope_entities","environments","applies_to")}
        for k,values in limits.items():
            if row.get(k) and (not values or not set(values)<=set(row[k])):
                raise ValueError("Escopo maior que o da reunião")
        if any(limits.values()):
            from effects import revision as digest
            did=token("DEC",did,digest(limits))
        def same_scope(d):
            return d["area"]==area and all(set(d.get(k,[]))==set(values) for k,values in limits.items())
        if wanted and not same_scope(existing[wanted]):
            raise ValueError("Proposta fora da área ou escopo da reunião")
        candidates=[k for k,d in existing.items() if same_scope(d) and d["status"]=="pending"
                    and normalize(d.get("text",d["original"]))==normalize(label)]
        match=select_link(candidates,wanted,did)
        if match not in existing:
            decision=proposal(did,label,label,area,"Reunião",topics=row["topics"],entities=row["entities"],
                              sources=["meetings/"+key],classification=classify(label)["classification"],
                              evidence=row["evidence"],**limits,**extra)
            existing[did]=decision
            pending.append(decision)
        row["related"].append("decisions/"+match)
    for entry in tasks or []:
        label,extra=item(entry,row)
        if {"scope_entities","applies_to","environments"}.intersection(entry):
            raise ValueError("Descreva os limites da tarefa em seus critérios de aceite")
        wanted=extra.pop("existing",None)
        if wanted and wanted not in cards:
            raise ValueError("Tarefa vinculada ausente")
        card=draft(row,label,extra,entry.get("criteria",["Confirmar resultado e teste no refinamento"]))
        if wanted and cards[wanted]["area"]!=area:
            raise ValueError("Tarefa fora da área da reunião")
        candidates=[k for k,c in cards.items() if c["area"]==area
                    and c["estado"] not in (queue.DONE,"Cancelado","Falhado")
                    and normalize(c["escopo"])==normalize(label)]
        match=select_link(candidates,wanted,card["id"])
        if match not in cards:
            cards[match]=card
            drafts.append(card)
        if match==card["id"] and match not in data["links"] and cards[match]["estado"]==queue.DRAFT:
            link=grouping(data,entry,area)
            if link:
                data["links"][match]=link
                journeys.remember(data,"meeting-link",match,None,link)
        row["related"].append("tasks/"+match)
    row["related"]=list(dict.fromkeys(row["related"]))
    if tasks:
        journeys.validate(data)
        queue.graph(cards)
    for decision in pending:
        save(root,decision)
    for card in drafts:
        queue.save(layout,card,create=True)
    if tasks and len(data["history"])>history:
        journeys.store(root,data,before)
    save(root,row,create=not old)
    from dashboard import refresh_project
    refresh_project(root)
    return dict(id=key,state=source["state"],pending=len(pending),drafts=len(drafts),related=row["related"])
