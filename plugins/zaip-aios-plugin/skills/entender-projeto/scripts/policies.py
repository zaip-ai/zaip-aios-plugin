"""Consolidação temática e escopo de decisões humanas."""
from decisions import instant, validity, LIMITS, assessed
from knowledge import verify, AREAS
from task_queue import identifier, nonempty

LEVELS = ("mandatory", "default", "guideline")


def guard_scope(source, spec):
    """Etiquetas de busca não conferem cobertura a um piloto."""
    from retrieval import normalize
    description=" ".join(source.get(key) or "" for key in ("title","summary","original","text"))
    if "piloto" in normalize(description+" "+spec.get("text","")).split() and not (
            spec.get("scope_entities") or source.get("scope_entities")):
        raise ValueError("Indique a equipe comprovada do piloto")
    if spec.get("scope","area")=="company" and source.get("scope")!="company":
        raise ValueError("Escopo corporativo não comprovado")
    if not isinstance(spec.get("areas",[]),list) or set(spec.get("areas",[]))-set(source.get("areas",[])):
        raise ValueError("Área fora da evidência")
    for key in LIMITS:
        before=source.get(key,[])
        after=spec.get(key,before)
        if not isinstance(after,list) or not all(map(nonempty,after)) or (
                before and (not after or set(after)-set(before))):
            raise ValueError("Não amplie o escopo comprovado")


def consolidate(decision, spec, previous=None, *, source_ref=None):
    """Produz o texto oficial apenas para uma aprovação com data e origem."""
    if decision.get("status") != "approved" or validity(decision) not in ("active", "scheduled"):
        raise ValueError("Proposta sem aprovação válida")
    kind, key = spec["kind"], identifier(spec["id"])
    if kind not in ("policies", "facts") or not nonempty(spec.get("text")):
        raise ValueError("Defina o efeito em contexto")
    fields = {"id","kind","text","level","scope","areas","exceptions","review_at","work_refs","practice","subject",
              "impact","impact_reason","reach","consequence","reversibility","evidence",*LIMITS}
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
    actions, exceptions = spec.get("applies_to", decision.get("applies_to",[])), spec.get("exceptions", [])
    if kind=="facts" and exceptions:
        raise ValueError("Conhecimento não tem exceções normativas")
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
    source = source_ref or "decisions/" + decision["id"]
    authority=prior.get("authority") or prior.get("approved_by") or decision["approved_by"]
    if authority.casefold()!=decision["approved_by"].casefold():
        raise ValueError("A mudança exige a autoridade da versão anterior")
    if prior:
        guard_scope(prior, spec | {k:spec.get(k,decision.get(k,[])) for k in LIMITS})
    row = {k:decision[k] for k in ("area", "approved_by", "approved_at", "effective_at", "expires_at",
                                   "status", "validity", "title", "topics", "entities") if k in decision}
    row.update(version=1, kind=kind, id=key, text=spec["text"], scope=scope, level=level, exceptions=approved,
               applies_to=actions, areas=spec.get("areas", []), reviewed_at=decision["approved_at"], review_at=spec.get("review_at"),
               authority=authority, rule_version=prior.get("rule_version",1)+1 if prior else 1,
               scope_entities=spec.get("scope_entities",decision.get("scope_entities",[])),
               environments=spec.get("environments",decision.get("environments",[])),
               sources=list(dict.fromkeys([*prior.get("sources", []), source])), current=source)
    row["history"]=[*prior.get("history",[])]
    if prior:
        row["history"].append({k:v for k,v in prior.items() if k!="history"})
    row["work_refs"]=list(dict.fromkeys([*prior.get("work_refs",[]),*spec.get("work_refs",[])]))
    row["warnings"]=list(prior.get("warnings",[]))
    if "subject" in spec or "subject" in prior:
        from storage import short
        row["subject"]=short(spec.get("subject",prior.get("subject")))
    if spec.get("practice"):
        from storage import short
        row["warnings"].append("Prática divergente. Revisar antes de adotar: "+short(spec["practice"]))
    if "impact" in spec:
        row["impact"]=assessed(spec)
        row.update({k:spec[k] for k in ("impact_reason","consequence","reach","reversibility","evidence") if k in spec})
    return verify(row)
