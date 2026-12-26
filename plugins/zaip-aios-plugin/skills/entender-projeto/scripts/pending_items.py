"""Fila virtual local. Uma recomendação não altera a prioridade da fila de execução."""
from collections import defaultdict

import journeys
import task_queue as queue
from effects import revision
from knowledge import records
from retrieval import area_id,normalize


def items(root):
    data=journeys.load(root)
    cards=queue.read_cards(queue.paths(root))
    rows=[]
    def add(kind, value, title, state, main=None):
        key=value["id"]
        fields=("owner","topics","deadline","impact","alignment","dependencies","risk","lead_days",
                "urgent","blocked","created_at","revisit_at","waiting_cost","impact_reason",
                "consequence","reach","reversibility","evidence")
        row={k:value[k] for k in fields if k in value}
        row.update(ref=kind+"/"+key, kind=kind, id=key, title=title, status=state,
                   area=area_id(value["area"]), journey=main, revision=revision(value))
        row.setdefault("created_at",value.get("criada_em") or value.get("created"))
        if kind=="tasks":
            waiting=[k for k in value["depende"] if k not in cards or cards[k]["estado"]!=queue.DONE]
            row.update(blocked=bool(waiting) or state==queue.BLOCKED, waiting=waiting)
        rows.append(row)

    for _,decision in records(root,["decisions"]):
        if decision["status"]=="pending":
            add("decisions",decision,decision["title"],"pending",decision.get("journey"))
    for group in data["journeys"]:
        if group["state"]=="draft":
            add("journeys",group,group["name"],"draft",group["parent"] or group["id"])
    for key,card in cards.items():
        link=data["links"].get(key,{})
        if (card["estado"] in (queue.DRAFT,queue.REFINED,queue.BLOCKED)
                or card.get("pendencia_memoria") or link.get("status")=="suggested"
                or card.get("encaminhamento",{}).get("pendente")):
            add("tasks",card,card["escopo"],card["estado"],link.get("journey"))
            rows[-1]["link_status"]=link.get("status")
            rows[-1]["revision"]=revision([card,link])
    return rows


def groups(rows,field):
    if field not in ("area","owner","topics","journey"):
        raise ValueError("Agrupe por área, responsável, tema ou jornada")
    groups=defaultdict(list)
    for row in rows:
        keys=row.get(field) if field=="topics" else [row.get(field)]
        for key in set(keys or [None]):
            groups[key or "indefinido"].append(row["ref"])
    return dict(groups)


def similarities(rows):
    same=defaultdict(list)
    for row in rows:
        same[(row["kind"],row["area"],normalize(row["title"]))].append(row["ref"])
    return dict(duplicates=[ids for ids in same.values() if len(ids)>1],
                suggested_groups={topic:ids for topic,ids in groups(rows,"topics").items()
                                  if topic!="indefinido" and len(ids)>1})
