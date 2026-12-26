"""Uma ficha por proposta. Autoria declarada não autentica a identidade do decisor."""
from datetime import datetime, timezone
from authority import nome_decisor
from knowledge import verify
from search_records import instant
from task_queue import identifier, nonempty, now


def proposal(key, title, text, area, author, **metadata):
    if not all(map(nonempty, (text, author))):
        raise ValueError("Identifique proposta e autor")
    allowed = {"sources", "topics", "areas", "entities", "related", "owner", "deadline",
               "suggested", "impact", "alignment", "dependencies", "risk"}
    if metadata.keys() - allowed:
        raise ValueError("Campos de proposta inválidos")
    return verify(dict(version=1, kind="decisions", id=identifier(key), area=area, title=title,
                       original=text, created_by=author, created_at=now(), status="pending",
                       validity="inactive", history=[], **metadata))


def validity(row, at=None):
    clock = at or datetime.now(timezone.utc)
    if row["status"] != "approved" or row["validity"] in ("inactive", "revoked", "superseded"):
        return row["validity"] if row["status"] == "approved" else "inactive"
    if row.get("expires_at") and instant(row["expires_at"]) <= clock:
        return "expired"
    return "scheduled" if instant(row["effective_at"]) > clock else "active"


def transition(row, action, actor, reason, *, effective_at=None, expires_at=None, replacement=None):
    verify(row)
    by, when = nome_decisor(actor), now()
    if not nonempty(reason) or row["kind"] != "decisions":
        raise ValueError("Justifique a alteração da proposta")
    out = row.copy()
    if action in ("approve", "reject") and row["status"] == "pending":
        status = "approved" if action == "approve" else "rejected"
        out.update(status=status, **{status + "_at":when, status + "_by":by})
        if action == "approve":
            start = effective_at or when
            if expires_at and instant(expires_at) <= instant(start):
                raise ValueError("Fim de vigência incompatível")
            out.update(effective_at=start, expires_at=expires_at, validity="active")
            out["validity"] = validity(out)
    elif (action in ("revoke", "supersede") and row["status"] == "approved"
          and validity(row) in ("scheduled", "active")):
        if action == "supersede":
            if not replacement or identifier(replacement) == row["id"]:
                raise ValueError("Informe uma decisão substituta distinta")
            out.update(superseded_by=replacement)
        out.update(validity="revoked" if action == "revoke" else "superseded")
    else:
        raise ValueError("Transição de decisão inválida")
    event = dict(action=action, by=by, at=when, reason=reason, status=out["status"], validity=out["validity"])
    out.update(updated_at=when, updated_by=by, history=[*row["history"], event])
    return out
