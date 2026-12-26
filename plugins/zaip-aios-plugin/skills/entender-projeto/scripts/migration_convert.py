"""Conversão aditiva de planos. Nunca infere autoridade a partir do texto antigo."""
import json
import re
from pathlib import Path
from retrieval import area_id

import journeys
import kanban
import task_queue as queue
from decisions import proposal
from knowledge import AREAS
from migration_plan import digest, encode
from work_layout import detect, snapshot

MARK=".agents/work/layout.json"


def classify(source, raw, when):
    text=raw.decode("utf-8-sig")
    text=text.replace("\r\n","\n")
    header=re.search(r"^Chat: ([\w-]+)\nMarco: ([\w-]+)$",text,re.M)
    if header:
        stem=re.sub(r"^\d{4}_\d{1,2}_\d{1,2}_","",Path(source).stem)
        if re.fullmatch(re.escape(header[1])+r"\.[\w-]+\."+re.escape(header[2]),stem):
            return None
    evidence=re.search(r" · aprovação de ([^·\n]+) · Fonte: ([^·\n]+)",text)
    tags=["legacy","review"]
    if re.search(r"substitu[ií]d|revogad|obsolet",text,re.I):
        tags.append("superseded-candidate")
    if evidence or (re.search(r"aprovad[ao] por .+",text,re.I) and re.search(r"\d{4}-\d\d-\d\d",text)):
        tags.append("approval-evidence")
    else:
        tags.append("missing-evidence")
    if re.search(r"deve|sempre|nunca|proibid|obrigat|vigente",text,re.I):
        tags.append("policy-candidate")
    if re.search("conflito|contradi",text,re.I):
        tags.append("conflict")
    area=next((x for x in AREAS if "/"+x+"/" in source),"business")
    title=next((s.lstrip("# ").strip() for s in text.splitlines() if s.startswith("# ") and s.strip("# ")),"Decisão anterior")
    if header:
        field=re.search(r"^Area: ([\w-]+)$",text,re.M)
        if field:
            try:
                area=area_id(field[1])
            except ValueError:
                tags.append("review-area")
        if evidence:
            title=text.strip().splitlines()[-1].partition(" · escopo ")[0] or title
    key="LEGACY-"+digest(source.encode())[:20]
    row=proposal(key,title[:160],"Conferir a fonte histórica antes de consolidar.",area,"Migração 6.2",created_at=when,
                 sources=[source],topics=tags,suggested="policy" if "policy-candidate" in tags else "review")
    if evidence:
        row["legacy_approval"]=dict(by=evidence[1].strip(),source=evidence[2].strip())
    return row


def changes(root, report, when):
    data=snapshot(detect(root))
    out={}
    for old,new in report["moves"].items():
        original=(root/old).read_bytes()
        if new in report["files"]:
            if json.loads(original)!=json.loads((root/new).read_bytes()):
                raise ValueError("Cópias divergentes")
        else:
            out[new]=original
        out[old]=None
    if not report["convert_work"]:
        # Projetos 6.1 já tiveram PRDs e Specs convertidos. Não duplique sua hierarquia.
        index = data["index"]
        if index and any(e["source"] in report["moves"] for e in index["events"]):
            for event in index["events"]:
                event["source"] = report["moves"].get(event["source"],event["source"])
            out[".agents/work/journeys/index.json"] = encode(journeys.validate(index))
        return out
    index=data["index"] or dict(version=1,company="",project=report["project"],journeys=[],links={},events=[],history=[])
    old_nodes=journeys.by_id(index["journeys"])
    def group(source, key, parent=None):
        code="LEG-"+digest(source.encode())[:15]
        if code in old_nodes:
            raise ValueError("ID de jornada em colisão")
        index["journeys"].append(dict(id=code,name=key,parent=parent,state="draft",
            objective="Refinar "+source,criteria=["Conferir critérios no documento de origem"],
            area="business",created=when,updated=when))
        return code
    roots={k:group(v,k) for k,v in report["documents"]["prd"].items()}
    layout=queue.paths(root,upgrading=True)
    children={}
    for k,v in kanban.documents(layout["specs"],"spec",root).items():
        parent=roots.get(v.get("prd"))
        if not parent:
            parent=group(v["arquivo"]+"#root","Revisar "+k)
        children[k]=(parent,group(v["arquivo"],k,parent))
    for key,card in data["cards"].items():
        link=index["links"].get(key)
        if not link and card["spec"] in children:
            main,child=children[card["spec"]]
            index["links"][key]=journeys.make_link(main,child,[],"suggested","Vínculo de Spec a revisar")
        if card["estado"]==queue.READY and link and link["status"]=="confirmed" and "criterios_herdados" not in card:
            if ".agents/work/tasks/"+key+".json" in report["files"]:
                raise ValueError("Origem ambígua de tarefa pronta")
            queue.approval(dict(layout,tasks=root/".agents/memories/tasks"),card)
            scope=[(old_nodes[k]["objective"],old_nodes[k]["criteria"]) for k in
                   (link["journey"],link["subjourney"]) if k]
            card["criterios_herdados"]=digest(json.dumps(scope,sort_keys=True).encode())
            out[".agents/work/tasks/"+key+".json"]=encode(card)
    for event in index["events"]:
        path=event["source"]
        event["source"]=report["moves"].get(path,path)
    out[".agents/work/journeys/index.json"]=encode(journeys.validate(index))
    for name in report["candidates"]:
        row=classify(name,(root/name).read_bytes(),when)
        if row:
            dest=".agents/decisions/"+row["area"]+"/"+row["id"]+".json"
            if dest in report["files"] or dest in out or "decisions/"+row["id"] in report["identities"]:
                raise ValueError("Proposta de origem já existente. Reconcilie antes de migrar.")
            out[dest]=encode(row)
    out[MARK]=encode(dict(format="zaip-work",version=1))
    return out
