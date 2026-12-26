"""Consolidação temática e escopo de decisões humanas."""
from decisions import instant, validity
from knowledge import verify, AREAS
from task_queue import identifier, nonempty

LEVELS = ("mandatory", "default", "guideline")


def consolidate(decision, spec, previous=None):
    """Produz o texto oficial apenas para uma aprovação com data e origem."""
    if decision.get("status") != "approved" or validity(decision) not in ("active", "scheduled"):
        raise ValueError("Proposta sem aprovação válida")
    kind, key = spec["kind"], identifier(spec["id"])
    if kind not in ("policies", "facts") or not nonempty(spec.get("text")):
        raise ValueError("Defina o efeito em contexto")
    fields = {"id", "kind", "text", "level", "scope", "areas", "exceptions", "applies_to", "review_at"}
    if spec.keys() - fields:
        raise ValueError("Campo de política inválido")
    level, scope = spec.get("level", "default"), spec.get("scope", "area")
    if level not in LEVELS or scope not in ("area", "company") or (kind == "facts" and level != "default"):
        raise ValueError("Nível ou escopo inválido")
    if scope == "company" and decision["area"] != "business":
        raise ValueError("Política corporativa pertence a Business")
    if kind == "policies" and not decision.get("topics"):
        raise ValueError("Indique um tema da política")
    if spec.get("review_at"):
        instant(spec["review_at"])
    actions, exceptions = spec.get("applies_to", []), spec.get("exceptions", [])
    if not isinstance(actions, list) or not all(map(nonempty, actions)) or not isinstance(exceptions, list):
        raise ValueError("Atividades ou exceções inválidas")
    approved = []
    for exc in exceptions:
        if (not isinstance(exc, dict) or exc.keys() - {"area", "activity", "reason", "until"}
                or exc.get("area") not in AREAS or not nonempty(exc.get("activity")) or not nonempty(exc.get("reason"))):
            raise ValueError("Exceção sem escopo ou motivo")
        if exc.get("until"):
            instant(exc["until"])
        approved.append(dict(exc, approved_by=decision["approved_by"]))
    prior = previous or {}
    if prior and (prior["id"],prior["kind"],prior["area"]) != (key,kind,decision["area"]):
        raise ValueError("Outra fonte de contexto")
    source = "decisions/" + decision["id"]
    row = {k:decision[k] for k in ("area", "approved_by", "approved_at", "effective_at", "expires_at",
                                   "status", "validity", "title", "topics", "entities") if k in decision}
    row.update(version=1, kind=kind, id=key, text=spec["text"], scope=scope, level=level, exceptions=approved,
               applies_to=actions, areas=spec.get("areas", []), review_at=spec.get("review_at"),
               sources=list(dict.fromkeys([*prior.get("sources", []), source])), current=source)
    return verify(row)
