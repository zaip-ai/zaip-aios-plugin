"""Ordenação explicável de pendências. Valores declarados vão de zero a cinco."""
from datetime import date, timedelta
from pending_items import items, groups, similarities

WEIGHTS={"urgency":30,"impact":25,"alignment":20,"dependencies":15,"risk":10}


def rank(row,today):
    safe=None
    urgency=None
    if row.get("deadline"):
        lead=row.get("lead_days",0)
        if type(lead) is not int or lead<0:
            raise ValueError("Antecedência inválida")
        safe=date.fromisoformat(row["deadline"])-timedelta(days=lead)
        days=(safe-today).days
        urgency=5 if days<=0 else 4 if days<=2 else 3 if days<=7 else 2 if days<=14 else 1
    scores={k:row.get(k) for k in WEIGHTS}
    scores["urgency"]=urgency
    if row.get("blocked"):
        scores["dependencies"]=5
    if any(type(v) not in (int,float) or not 0<=v<=5 for v in scores.values() if v is not None):
        raise ValueError("Use notas de zero a cinco")
    present={k:v for k,v in scores.items() if v is not None}
    # O prazo desconhecido não vira uma penalização. Separe notas faltantes de zero.
    denominator=sum(WEIGHTS[k] for k in present)
    score=round(20*sum(WEIGHTS[k]*v for k,v in present.items())/denominator,2) if present else None
    age=(today-date.fromisoformat(row["created_at"][:10])).days if row.get("created_at") else None
    return dict(row,score=score,scores=scores,safe_date=safe.isoformat() if safe else None,
                critical=bool(row.get("urgent") or (safe and safe<=today)),aged=age is not None and age>=30)


def prioritize(rows, today):
    ordered=[rank(row,today) for row in rows]
    return sorted(ordered,key=lambda v:(not v["critical"],-(v["score"] if v["score"] is not None else -1),
                  v["safe_date"] or "9999-12-31",not v["aged"],v["ref"]))


def digest(root,group="owner",owner=None,offset=0,limit=15):
    from curators import settings, responsible
    if not 1<=limit<=50 or offset<0:
        raise ValueError("Paginação inválida")
    rules=settings(root)
    rows=items(root)
    for row in rows:
        row["approver"]=responsible(rules,row)
        row["owner"]=row.get("owner") or row["approver"]
    today=date.today()
    selected=[r for r in rows if (not owner or owner in (r["owner"],r["approver"]))
              and (not r.get("revisit_at") or r["revisit_at"]<=today.isoformat() or r.get("urgent"))]
    ordered=prioritize(selected,today)
    page=ordered[offset:offset+limit]
    return dict(total=len(ordered),items=page,groups=groups(page,group),signals=similarities(ordered),
                offset=offset,weights=WEIGHTS)
