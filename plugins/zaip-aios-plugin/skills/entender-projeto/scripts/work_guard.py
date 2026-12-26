"""Revalide o destino e o escopo efetivo na mesma trava usada pela fila."""
from hashlib import sha256
import json

from work_layout import detect, directory, writable


def guard(layout):
    root = layout["tasks"].parents[2]
    if directory(writable(detect(root)), "tasks") != layout["tasks"]:
        raise ValueError("Destino alterado. Atualize a fila.")


def inherited(layout, card):
    import journeys
    data = journeys.load(layout["tasks"].parents[2])
    link = data["links"].get(card["id"], {})
    if link.get("status") != "confirmed":
        return None
    index = journeys.by_id(data["journeys"])
    rows = [index[k] for k in (link["journey"], link["subjourney"]) if k]
    if any(r["state"] == "draft" for r in rows):
        raise ValueError("Jornada em rascunho")
    scope = [(r["objective"], r["criteria"]) for r in rows]
    from brief import read
    for row in rows:
        extra = read(layout["tasks"].parents[2], row)
        if extra:
            scope.append(extra["details"])
    return sha256(json.dumps(scope, sort_keys=True).encode()).hexdigest()
