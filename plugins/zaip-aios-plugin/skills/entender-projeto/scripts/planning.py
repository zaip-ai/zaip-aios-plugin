"""Sugere agrupamentos locais pelo resultado. Só uma confirmação altera o índice."""
from argparse import Namespace

import journeys
from retrieval import area_id, normalize
from task_queue import nonempty


def plan(root, objective, area, *, outcomes=1, distinct_stage=False, ongoing=False, task=None):
    if type(outcomes) is not int or outcomes < 1 or not nonempty(objective):
        raise ValueError("Informe objetivo e entregas")
    data = journeys.load(root)
    tokens = set(normalize(objective).split())
    rows = []
    for row in data["journeys"]:
        if row["state"] not in ("active", "draft") or area_id(row["area"]) != area_id(area):
            continue
        score = max(len(tokens & other) / len(tokens | other)
                    for other in (set(normalize(row[k]).split()) for k in ("name", "objective")))
        if score >= .45:
            rows.append(dict(id=row["id"], parent=row["parent"], name=row["name"], score=score))
    rows.sort(key=lambda row: (-row["score"],row["id"]))
    choice = rows[0] if rows and rows[0]["score"] == 1 and (len(rows)==1 or rows[1]["score"]<1) else None
    main = (choice["parent"] or choice["id"]) if choice else None
    child = choice["id"] if choice and choice["parent"] else None
    if rows and not choice:
        kind = "review"
    elif child or distinct_stage:
        kind = "subjourney"
    elif ongoing or outcomes > 1 or main:
        kind = "journey"
    else:
        kind = "independent"
    return dict(kind=kind, candidates=rows[:5], journey=main, subjourney=child, revision=journeys.revision(root),
                current=data["links"].get(task), suggested=True)


def regroup(root, key, expected, reason, *, main=None, child=None, secondary=None, authorized=False):
    if authorized is not True or not nonempty(reason) or (not main and (child or secondary)):
        raise ValueError("Confirme a reorganização e justifique")
    return journeys.run(root, Namespace(action="mover" if main else "separar",id=key, revisao=expected,
                        jornada=main,subjornada=child,secundaria=secondary or [],motivo=reason,aprovar=True))
