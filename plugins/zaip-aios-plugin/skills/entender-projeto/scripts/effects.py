"""Sugestões consultivas e diferença a apresentar antes da decisão humana."""
from hashlib import sha256
import json

from knowledge import records
from retrieval import normalize


def suggest(*, durable=False, recurring=False, obligation=False, risk=False, standalone=True, work=False):
    effects = ["memory"]
    if standalone and (recurring or obligation or risk):
        effects.append("policy")
    elif standalone and durable:
        effects.append("context")
    if work:
        effects.append("work")
    return effects


def candidates(root, decision):
    topics = {normalize(t) for t in decision.get("topics", [])}
    for _, item in records(root, ["policies"]):
        if (item.get("scope") == "company" or decision["area"] in [item["area"], *item.get("areas", [])]):
            if topics.intersection(normalize(t) for t in item.get("topics", [])):
                yield dict(id=item["id"], area=item["area"], title=item["title"], text=item["text"],
                           current=item.get("current"), validity=item["validity"])


def revision(value):
    return sha256(json.dumps(value, ensure_ascii=False, allow_nan=False,
                             sort_keys=True, separators=(",", ":")).encode()).hexdigest()
