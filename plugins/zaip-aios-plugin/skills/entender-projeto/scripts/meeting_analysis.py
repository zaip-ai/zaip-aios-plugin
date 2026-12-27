"""Triagem transitória. O registro da reunião e a interpretação têm identidades distintas."""
from datetime import date, datetime

from documents import identity
from knowledge import target, verify
from meeting_sources import MODES
from retrieval import normalize
from storage import short
from task_queue import identifier, nonempty
from work_layout import document

VETOES = {
    "minutes_only": "minutes_only", "so ata": "minutes_only", "apenas ata": "minutes_only",
    "no_analysis": "no_analysis", "sem analise": "no_analysis",
    "read_only": "read_only", "leitura": "read_only", "somente leitura": "read_only", "so leitura": "read_only",
    "no_record": "no_record", "sem registro": "no_record",
}


def restrictions(vetoes):
    if vetoes is None:
        return set()
    if not isinstance(vetoes, (list, tuple)):
        raise ValueError("Informe uma lista de vetos")
    try:
        return {VETOES[normalize(v)] for v in vetoes}
    except (AttributeError, KeyError) as exc:
        raise ValueError("Veto desconhecido. Confira o pedido antes de registrar") from exc


def validate_source(root, meeting_id, revision, *, current=False):
    """Uma revisão passada comprova a referência, não a síntese nem a evidência da atual."""
    try:
        row = document(target(root, "meetings", identifier(meeting_id)))
        if not isinstance(row, dict) or row.get("kind") != "meetings":
            raise ValueError("Registro de reunião inválido")
        verify(row, root=root)
        if (row["id"] != meeting_id or row["mode"] not in MODES
                or not nonempty(row["summary"]) or len(row["sources"]) != 1
                or "MEET-" + identity(row["provider"], row["sources"][0])[4:] != meeting_id):
            raise ValueError("Identidade da ata divergente")
        date.fromisoformat(row["day"])
        datetime.fromisoformat(row["updated_at"])
        prior = row["previous_revisions"]
        if not isinstance(prior, list):
            raise ValueError("Histórico de revisões inválido")
        revisions = [row["revision"], *prior]
        if (any(short(r) != r for r in revisions) or len(set(revisions)) != len(revisions)
                or short(revision) != revision or revision not in revisions):
            raise ValueError("Revisão não comprovada pela ata")
        if row["revision"] == revision:
            return row
        if current:
            raise ValueError("A nova análise exige a revisão vigente da reunião")
        return {k: row[k] for k in ("version", "kind", "id", "provider", "sources")} | {
            "revision": revision, "historical": True}
    except (OSError, KeyError, TypeError, AttributeError) as exc:
        raise ValueError("Ata ausente ou incompleta. Confira a reunião e a revisão") from exc


def _excerpt(row, excerpt):
    text = normalize(short(excerpt))
    if len(text.split()) < 2:
        return False
    return any(f" {text} " in f" {normalize(s)} "
               for s in [row.get("summary", ""), *row.get("arguments", []),
                         *row.get("evidence", []), *row.get("commitments", [])])


def _recurring(root, row, previous, evidence):
    if not isinstance(previous, list) or len(previous) > 10:
        raise ValueError("Confira as referências de recorrência")
    if not previous or not any(_excerpt(row, ref) for ref in evidence):
        return False
    for item in previous:
        if not isinstance(item, dict) or set(item) != {"meeting_id", "revision", "evidence"}:
            raise ValueError("Indique reunião, revisão e trecho para conferir a recorrência")
        if item["meeting_id"] == row["id"]:
            continue
        prior = validate_source(root, item["meeting_id"], item["revision"], current=True)
        if (prior["day"] <= row.get("day", "") and _excerpt(prior, item["evidence"])
                and _excerpt(row, item["evidence"])):
            return True
    return False


def triage(root, row, signals=None, *, analysis=None, vetoes=()):
    """Avalie motivos declarados. O cargo, o título e as palavras da ata não servem de escala."""
    signals = {} if signals is None else signals
    high = ("consequence", "reach", "reversibility", "risk")
    fields = {*high, "reason", "change", "bottleneck", "uncertainty"}
    if (not isinstance(signals, dict) or signals.keys() - fields - {"recurrence", "evidence", "material"}
            or not isinstance(signals.get("material", False), bool)):
        raise ValueError("Informe apenas os indícios da triagem")
    detail = {key: short(signals[key]) for key in fields if key in signals}
    evidence = signals.get("evidence", [])
    if not isinstance(evidence, list) or len(evidence) > 30:
        raise ValueError("Informe evidências localizáveis em uma lista curta")
    evidence = [short(s) for s in evidence]
    neutral = {"nenhuma", "nenhum", "sem mudanca", "sem alteracao", "sem risco",
               "sem impacto", "sem duvida", "nao se aplica", "nao informado", "n a"}
    concrete = {k: normalize(v) for k, v in detail.items()
                if len(normalize(v)) > 2 and normalize(v) not in neutral}
    explained = len(concrete.get("reason", "").split()) > 1
    recurrence = not vetoes and _recurring(root, row, signals.get("recurrence", []), evidence)
    substantial = (signals.get("material") and all(k in concrete for k in high)
                   and len({concrete[k] for k in high}) == len(high)
                   and any(_excerpt(row, ref) for ref in evidence))
    operational = "change" in concrete and any(
        key in concrete and concrete[key] != concrete["change"] for key in ("bottleneck", "uncertainty"))
    if explained and substantial:
        importance, basis = "high", "material_risk"
    elif explained and (operational or recurrence):
        importance, basis = "moderate", "recurrence" if recurrence else "conduct"
    else:
        importance, basis = "low", "routine" if not signals else "unproven"
    reason = (detail["reason"] if importance != "low" else
              "Rotina sem questão a investigar." if not signals else
              "Falta um motivo concreto que comprove consequência, mudança de conduta ou recorrência.")
    requested = analysis is not None
    if requested and not isinstance(analysis, dict):
        raise ValueError("Informe os dados da análise em objeto separado")
    candidate = analysis or {}
    proof = candidate.get("evidence", [])
    sufficient = (isinstance(proof, list) and bool(proof) and all(map(nonempty, proof))
                  and all(nonempty(candidate.get(k)) for k in ("title", "area", "inquiry", "limits", "interpretation"))
                  and isinstance(candidate.get("conclusions"), list))
    recommend = importance != "low" and not vetoes
    return dict(importance=importance, reason=reason, basis=basis, recommend=recommend,
                requested=requested, sufficient=sufficient, vetoes=sorted(vetoes),
                analyze=(recommend or requested) and not vetoes)


def prepare(source, triage_result, analysis):
    if not triage_result["analyze"] or not triage_result["sufficient"]:
        return None
    payload = dict(analysis)
    for key, value in (("meeting_id", source["id"]), ("meeting_revision", source["revision"])):
        if payload.get(key, value) != value:
            raise ValueError("A análise aponta para outra reunião ou revisão")
        payload[key] = value
    payload.setdefault("sources", ["meetings/" + source["id"]])
    items = payload.get("items", [])
    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
        raise ValueError("Confira os resultados da análise")
    payload["items"] = [item for item in items if item.get("kind") != "learnings" or (
        payload["conclusions"] and all(nonempty(item.get(k)) for k in ("result", "scope", "caveats")))]
    from analysis import prepare as check
    check(**payload)
    return payload


def follow_up(root, result, assessment, payload, analysis):
    result["triage"] = assessment
    if not assessment["analyze"]:
        return result
    if not payload:
        result["analysis"] = dict(state="insufficient" if analysis is not None else "recommended",
                                  created=False)
        return result
    from analysis import analyze
    result["analysis"] = analyze(root, **payload)
    omitted = len(analysis.get("items", [])) - len(payload["items"])
    if omitted:
        result["omitted_learnings"] = omitted
    return result
