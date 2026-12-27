"""Escolhas humanas. A autoria declarada não autentica a identidade."""
from datetime import datetime, timezone
from authority import nome_decisor
from knowledge import verify, records
from search_records import instant
from task_queue import identifier, nonempty, now

RELATIONS = ("supersedes", "amends", "complements", "derived_from")
LIMITS = ("scope_entities", "environments", "applies_to")
IMPACT = ("low", "moderate", "high")


def assessed(metadata):
    """Impacto moderado é o padrão quando faltam dados, inclusive em registros legados."""
    value = metadata.get("impact", "moderate")
    if value in (None, "", "unconfirmed"):
        value = "moderate"
    if value not in IMPACT:
        raise ValueError("Impacto inválido")
    required = ("consequence", "reach", "reversibility", "impact_reason")
    evidence=metadata.get("evidence",[])
    if not isinstance(evidence,list) or not all(map(nonempty,evidence)):
        raise ValueError("Informe uma lista de evidências")
    if not all(nonempty(metadata.get(k)) for k in required) or not evidence:
        return "moderate"
    return value


def proposal(key, title, text, area, author, *, created_at=None, **metadata):
    if not all(map(nonempty, (text, author))):
        raise ValueError("Identifique proposta e autor")
    allowed = {"sources", "topics", "areas", "entities", "related", "owner", "deadline",
               "suggested", "impact", "alignment", "dependencies", "risk", "scope", "work_refs",
               "evidence", "impact_reason", "consequence", "reach", "reversibility", "waiting_cost",
               "journey", "classification", "lead_days", "authority", *RELATIONS, *LIMITS}
    if metadata.keys() - allowed:
        raise ValueError("Campos de proposta inválidos")
    metadata.setdefault("scope", "area")
    if metadata["scope"] not in ("area", "company") or (metadata["scope"] == "company" and area != "business"):
        raise ValueError("Escopo inválido")
    for field in (*LIMITS, "work_refs", "evidence", *RELATIONS):
        values = metadata.get(field, [])
        if not isinstance(values, list) or not all(map(nonempty, values)):
            raise ValueError("Informe listas de referências ou limites")
    seen = {key}
    for field in RELATIONS:
        refs = [identifier(v.removeprefix("decisions/")) for v in metadata.get(field, [])]
        if seen.intersection(refs) or len(refs) != len(set(refs)):
            raise ValueError("Relação reflexiva ou repetida")
        if refs:
            metadata[field] = refs
            seen.update(refs)
    if "journey" in metadata:
        identifier(metadata["journey"])
    if "authority" in metadata:
        nome_decisor(metadata["authority"])
    if metadata.get("classification","unconfirmed") not in (
            "delivery","suggestion","choice","evidence","instruction","unconfirmed"):
        raise ValueError("Classificação inválida")
    if "waiting_cost" in metadata and metadata["waiting_cost"] not in IMPACT:
        raise ValueError("Custo de espera inválido")
    if created_at:
        instant(created_at)
    metadata["impact"] = assessed(metadata)
    if metadata["impact"] == "moderate" and not nonempty(metadata.get("impact_reason")):
        metadata["impact_reason"] = "Impacto moderado por precaução. Faltam elementos para diferenciar os extremos."
    return verify(dict(version=1, kind="decisions", id=identifier(key), area=area, title=title,
                       original=text, created_by=author, created_at=created_at or now(), status="pending",
                       validity="inactive", history=[], **metadata))


def links(root, key):
    """Exiba os vínculos afirmados, sem conectar decisões por fonte compartilhada."""
    rows = {row["id"]:row for _,row in records(root, ["decisions"])}
    item = rows[identifier(key)]
    outgoing = {r:list(item.get(r, [])) for r in RELATIONS}
    incoming = {r:[] for r in RELATIONS}
    for other in rows.values():
        for rel in RELATIONS:
            if key in other.get(rel, []) or "decisions/"+key in other.get(rel, []):
                incoming[rel].append(other["id"])
    history = [dict(action="propose", at=item.get("created_at"), by=item.get("created_by"),
                    text=item.get("original")), *item.get("history", [])]
    return dict(id=key, area=item["area"], status=item["status"], outgoing=outgoing, incoming=incoming,
                history=history, sources=item.get("sources", []), work_refs=item.get("work_refs", []))


def validity(row, at=None):
    clock = at or datetime.now(timezone.utc)
    if row["status"] != "approved" or row["validity"] in ("inactive", "revoked", "superseded"):
        return row["validity"] if row["status"] == "approved" else "inactive"
    if row.get("expires_at") and instant(row["expires_at"]) <= clock:
        return "expired"
    return "scheduled" if instant(row["effective_at"]) > clock else "active"


def transition(row, action, actor, reason, *, effective_at=None, expires_at=None, replacement=None, amendment=None):
    verify(row)
    by, when = nome_decisor(actor), now()
    if not nonempty(reason) or row["kind"] != "decisions":
        raise ValueError("Justifique a alteração da proposta")
    out = row.copy()
    detail = {}
    if action in ("approve", "reject") and row["status"] == "pending":
        status = "approved" if action == "approve" else "rejected"
        out.update(status=status, **{status + "_at":when, status + "_by":by})
        if action == "approve":
            start = effective_at or when
            if expires_at and instant(expires_at) <= instant(start):
                raise ValueError("Fim de vigência incompatível")
            out.update(effective_at=start, expires_at=expires_at, validity="active", authority=by)
            out["validity"] = validity(out)
    elif action == "amend" and row["status"] == "pending" and nonempty(amendment):
        detail = dict(previous=row.get("text", row["original"]), text=amendment)
        out["text"] = amendment
    elif (action in ("revoke", "supersede") and row["status"] == "approved"
          and validity(row) in ("scheduled", "active")):
        if action == "supersede":
            if not replacement or identifier(replacement) == row["id"]:
                raise ValueError("Informe uma decisão substituta distinta")
            out.update(superseded_by=replacement)
            detail["replacement"] = replacement
        out.update(validity="revoked" if action == "revoke" else "superseded")
    else:
        raise ValueError("Transição de decisão inválida")
    event = dict(action=action, by=by, at=when, reason=reason, status=out["status"], validity=out["validity"], **detail)
    out.update(updated_at=when, updated_by=by, history=[*row["history"], event])
    return out
