"""Diagnóstico de acervo encerrado. Todas as operações dependem de solicitação manual."""
from collections import Counter
from datetime import date
from hashlib import sha256
import json
import re

from effects import revision
from knowledge import records
from retrieval import normalize
from task_queue import local, paths, read_cards, DONE
from work_layout import detect, journey_path, task_paths, document
import journeys

VERBS = ("otimizar","arquivar","consolidar","resumir","sumarizar","diminuir","reduzir","compactar",
         "enxugar","limpar","organizar","sintetizar")
EXCLUDED = {"pending","draft","open","active","scheduled","blocked","backlog","in_progress"}


def requested(text):
    terms=set(normalize(text).split())
    if not terms.intersection(VERBS) or not terms.intersection({"tarefas","memorias","historico","jornadas","acervo"}):
        return False
    if terms.intersection({"agendar","automaticamente","automatico","rotina","mensal","anual","nao"}):
        return False
    return bool(terms.intersection({"historico","antigas","antigos","encerradas","acervo","arquivamento"}))


def ensure_manual(manual):
    if manual is not True:
        raise ValueError("O histórico exige pedido manual")


def candidates(root,domain):
    if domain=="work":
        layout=detect(root)
        cards=read_cards(paths(root))
        index=journeys.load(root)
        files=task_paths(layout)
        linked=set(index["links"]) | {d for c in cards.values() for d in c["depende"]}
        for key,card in cards.items():
            last=card["tentativas"][-1] if card["tentativas"] else {}
            eligible=card["estado"] in (DONE,"Cancelado") and not any(card.get(k) for k in
                       ("pendencia_memoria","jornada_pendente","mudanca_regra"))
            if card.get("validacao",{}).get("nivel")=="Critical" or card.get("encaminhamento",{}).get("pendente"):
                eligible=False
            closed=last.get("fim") or (card.get("movimentos") or [{}])[-1].get("em")
            yield files[key], dict(card,kind="tasks",title=card["escopo"],result=last.get("resultado"),
                        evidence=last.get("evidencias",{})),closed,eligible,key not in linked and not card["depende"]
        for group in index["journeys"]:
            key=group["id"]
            children={j["id"] for j in index["journeys"] if j["parent"]==key}
            linked={task for task,link in index["links"].items() if key in (link["journey"],link["subjourney"])}
            closed=all(j["state"] in ("done","archived") for j in index["journeys"] if j["id"] in children)
            closed=closed and all(cards.get(k,{}).get("estado") in (DONE,"Cancelado") for k in linked)
            yield journey_path(layout),dict(group,kind="journeys",title=group["name"],related=sorted(linked),
                    result=group["objective"]),group["updated"],closed and group["state"] in ("done","archived"),False
    elif domain=="memories":
        from migration_analyses import protected_analyses
        origins = protected_analyses(root)
        # Recibos Markdown têm referência no chat e nunca são retirados por esta operação.
        for kind in ("deliveries","analyses"):
            folder=local(root/".agents"/"memories"/kind,True)
            if not folder.exists():
                continue
            for path in sorted(folder.rglob("*.md")):
                parts=path.relative_to(folder).parts
                if len(parts)!=4 or not all(n.isdecimal() for n in parts[:3]):
                    continue
                day=date(*map(int,parts[:3])).isoformat()
                text=local(path).read_text("utf8")
                match=re.search(r"(?m)^Marco: ([A-Za-z0-9_-]+)$",text)
                if not match or not text.startswith(("# Entrega\n","# Análise\n")):
                    continue
                yield path,dict(kind=kind,id=path.stem,title=match[1],
                                result=text.split("\n\n",2)[-1]),day,True,False
        for path,row in records(root,["meetings","documents","learnings","insights","questions",
                                     "analyses","deliveries","conversations"]):
            kind=row["kind"]
            state=row.get("status")
            eligible=(kind=="meetings" and not row.get("questions") and not row.get("related")
                      or kind not in ("decisions","meetings","documents") and state in ("closed","done","archived"))
            deep = kind in ("analyses","insights","learnings","deliveries") and not row.get("related")
            if kind=="analyses" and (row["id"] in origins or None in origins):
                deep = False
            yield path,row,row.get("day") or row.get("updated_at") or row.get("created_at"),eligible,deep
    else:
        raise ValueError("Selecione memories ou work")


def diagnose(root,domain,since,until,*,manual=False,topic=None):
    ensure_manual(manual)
    start,end=date.fromisoformat(since),date.fromisoformat(until)
    if start>end or start.year!=end.year:
        raise ValueError("Selecione um período dentro do ano do resumo")
    selected=[]
    skipped=Counter()
    for path,row,when,allowed,deep in candidates(root,domain):
        if not allowed or not when:
            skipped["protected"]+=1
            continue
        if not start<=date.fromisoformat(when[:10])<=end:
            skipped["outside"]+=1
            continue
        if topic and normalize(topic) not in normalize(" ".join([row["title"],*row.get("topics",[])])):
            skipped["other_topic"]+=1
            continue
        raw=path.read_bytes() if row["kind"]!="journeys" else json.dumps(row,ensure_ascii=False).encode()
        selected.append(dict(ref=row["kind"]+"/"+row["id"],path=path.relative_to(root).as_posix(),
                             digest=sha256(raw).hexdigest(),size=len(raw),title=row["title"][:140],deep=deep))
    labels=Counter(normalize(r["title"]) for r in selected)
    query=dict(domain=domain,since=since,until=until,topic=topic)
    return dict(query=query,selected=selected,skipped=dict(skipped),total_bytes=sum(r["size"] for r in selected),
                repeated=sum(n-1 for n in labels.values()),revision=revision([query,selected]))
