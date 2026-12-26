"""Prévia sem efeitos. Nenhum caminho do relatório é autorização de escrita."""
from hashlib import sha256
from pathlib import Path
import json
import re

import journeys
import kanban
import task_queue as queue
from work_layout import checked, detect, snapshot
from registro_instalacao import read_record, MARKER

VIEWS = [".agents/"+view+"/index.html" for view in ("dashboard","brain","mundi")]
EXTRA = ["AGENTS.md","ZAIP-AIOS Brain.html","ZAIP-AIOS Dashboard.html",".codex/agents",
         ".local/zaip-aios/storage.json",".local/zaip-aios/meetings.json"]


def digest(raw):
    return sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value,sort_keys=True,ensure_ascii=False,indent=2)+"\n").encode()


def inventory(root):
    files={}
    for name in [".agents",*EXTRA]:
        base=checked(root/name)
        if not base.exists():
            continue
        stack=[base]
        while stack:
            p=checked(stack.pop())
            if p.is_dir():
                stack.extend(p.iterdir())
                continue
            rel=p.relative_to(root).as_posix()
            if p.name.endswith((".lock",".pyc")) or "__pycache__" in p.parts:
                continue
            raw=p.read_bytes()
            files[rel]=dict(size=len(raw),sha256=digest(raw))
    return dict(sorted(files.items()))


def metrics(data):
    cards=data["cards"]
    index=data["index"] or {}
    return dict(tasks=len(cards),attempts=sum(len(c["tentativas"]) for c in cards.values()),
                states={state:sum(c["estado"]==state for c in cards.values())
                        for state in sorted({c["estado"] for c in cards.values()})},
                journeys=sum(not j["parent"] for j in index.get("journeys",[])),
                subjourneys=sum(bool(j["parent"]) for j in index.get("journeys",[])),
                links=len(index.get("links",{})),history=len(index.get("history",[])))


def diagnose(root):
    layout=detect(root)
    files=inventory(root)
    previous,baseline,*_=read_record((root/MARKER).read_bytes() if MARKER in files else None,"6.1.0")
    state=snapshot(layout)
    blockers=[]
    for k,c in state["cards"].items():
        if c["estado"]==queue.ACTIVE or c.get("pendencia_memoria") or c.get("jornada_pendente"):
            blockers.append(k)
        link=(state["index"] or {}).get("links",{}).get(k,{})
        if c["estado"]==queue.READY and link.get("status")=="confirmed" and "criterios_herdados" not in c:
            if f".agents/work/tasks/{k}.json" in files:
                blockers.append("Revisar origem e alçada de "+k)
            else:
                try:
                    queue.approval(dict(queue.paths(root,upgrading=True),tasks=root/".agents/memories/tasks"),c)
                except (ValueError,OSError):
                    blockers.append("Revisar aprovação de "+k)
    for name in ("decision-pending.json","meeting-pending.json"):
        if checked(root/".local/zaip-aios"/name).exists():
            blockers.append(name)
    if ".agents/zaip-aios/context-migration.json" in files:
        blockers.append("context-migration")
    for name in files:
        if re.match(r"^\.agents/(memories|work)/tasks/",name) and not (
                name.endswith(".json") or Path(name).name.lower() in ("readme.md",".gitkeep")):
            blockers.append(name)
    paths=queue.paths(root,upgrading=True)
    docs={k:kanban.documents(paths[k+"s"],k,root) for k in ("prd","spec")}
    moves={name:name.replace("/memories/","/work/",1) for name in files
           if re.fullmatch(r"\.agents/memories/(tasks|journeys|subjourneys)/[^/]+\.json",name)}
    candidates=[name for name in files if name.endswith(".md") and
                (name.startswith(".agents/memories/decisions/") or
                 (name.startswith(".agents/context/") and re.search("decis|polic|regra",name,re.I))) and
                Path(name).name.lower()!="readme.md"]
    directories=[name for name in ("work","work/tasks","work/journeys","work/subjourneys","work/historical")
                 if checked(root/".agents"/name).is_dir()]
    report=dict(installed=previous,work=layout.version,sources=list(layout.sources),directories=directories,
                partial=bool(moves and layout.version or "work" in layout.sources and not layout.version
                             or previous and any(p not in files for p in VIEWS)),
                files=files,totals=metrics(state),moves=moves,candidates=candidates,
                documents={k:{key:d["arquivo"] for key,d in rows.items()} for k,rows in docs.items()},
                views={p:("missing" if p not in files else "registered" if baseline.get(p)==files[p]["sha256"]
                         else "preserve") for p in VIEWS},
                custom=[k for k,v in files.items() if k in baseline and baseline[k]!=v["sha256"]],
                blockers=blockers,undo="Verifique a cópia local e reverta pela revisão. Preserve mudanças posteriores.")
    report["revision"]=digest(encode(report))
    return report
