"""Análise curada. A mesma questão no mesmo recorte conserva sua identidade."""
from hashlib import sha256
import json
import posixpath
import re
from urllib.parse import unquote

import knowledge as k
from project_config import consultar
from retrieval import normalize
from storage import SENSITIVE
from task_queue import BACKLOG, exclusive, identifier, no_analysis_fields, now
from work_layout import document, migration_guard


def _key(prefix, *parts):
    data = json.dumps(parts, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return prefix + "-" + sha256(data.encode()).hexdigest()[:24]


def _text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Informe texto em " + field)
    decoded = unquote(unquote(value))
    if len(value) > 2000 or SENSITIVE.search(decoded) or "\0" in decoded:
        raise ValueError("Resuma sem credenciais ou material bruto em " + field)
    return " ".join(value.split())


def _entries(values, field):
    if not isinstance(values, list) or (not values and field != "conclusions"):
        raise ValueError("Informe uma lista em " + field)
    return list(dict.fromkeys(_text(v, field) for v in values))


def _meeting_ref(source):
    raw = unquote(unquote(source)).replace("\\", "/")
    if re.match(r"(?i)^https?://", raw):
        return None
    ref = posixpath.normpath(raw)
    if any(p.rstrip(" .").casefold() == "meetings" for p in raw.split("/")):
        match = (re.fullmatch(r"meetings/([\w-]+)", ref, re.I)
                 or re.fullmatch(r"\.agents/(?:memories|records)/meetings/([\w-]+)\.json", ref, re.I))
        if not match or ".." in raw.split("/"):
            raise ValueError("Use meetings/ID e indique a revisão")
        return identifier(match[1])


def _proposal(*, area, title, inquiry, sources, evidence, limits, interpretation, conclusions,
              meeting_id=None, meeting_revision=None, revision_of=None):
    if area not in k.AREAS:
        raise ValueError("Indique uma das seis áreas")
    inquiry = _text(inquiry, "inquiry")
    refs = _entries(sources, "sources")
    links = {}
    if meeting_id is not None or meeting_revision is not None:
        _text(meeting_revision, "meeting_revision")
        links = dict(meeting_id=identifier(meeting_id), meeting_revision=meeting_revision)
        refs.append("meetings/" + meeting_id)
    if revision_of is not None:
        links["revision_of"] = identifier(revision_of)
        refs.append("analyses/" + revision_of)
    for i, ref in enumerate(refs):
        source = _meeting_ref(ref)
        if source:
            if source != meeting_id:
                raise ValueError("Fonte de reunião sem ID e revisão correspondentes")
            refs[i] = "meetings/" + source
    refs = sorted(set(refs))
    key = _key("AN", area, inquiry.casefold(), refs, links)
    return dict(version=1, kind="analyses", id=key, area=area, title=_text(title, "title"),
                inquiry=inquiry, sources=refs, evidence=_entries(evidence, "evidence"),
                limits=_text(limits, "limits"), interpretation=_text(interpretation, "interpretation"),
                conclusions=_entries(conclusions, "conclusions"),
                status="completed" if conclusions else "inconclusive", **links)


def validate_record(root, row):
    """A leitura histórica verifica o vínculo sem trocar a revisão registrada pela atual."""
    no_analysis_fields(row)
    if row.get("items"):
        raise ValueError("Os resultados de uma análise são registros separados")
    fields = ("area", "title", "inquiry", "sources", "evidence", "limits", "interpretation", "conclusions",
              "meeting_id", "meeting_revision", "revision_of")
    expected = _proposal(**{key: row.get(key) for key in fields})
    if row.get("id") != expected["id"]:
        raise ValueError("O ID diverge da questão, área ou fonte da análise")
    if row.get("status", expected["status"]) != expected["status"]:
        raise ValueError("Estado da análise incompatível com as conclusões")
    if row.get("revision_of"):
        if "analyses/" + row["revision_of"] not in row["sources"]:
            raise ValueError("A fonte da revisão é obrigatória")
        check_revision(root, row)
    if "meeting_id" in row or "meeting_revision" in row:
        from meeting_analysis import validate_source
        if not root or not expected.get("meeting_id") or "meetings/" + expected["meeting_id"] not in row["sources"]:
            raise ValueError("Fonte da reunião ausente")
        validate_source(root, expected["meeting_id"], expected["meeting_revision"])


def check_item(row, parent, *, root=None):
    if root is not None and "meeting_id" in parent:
        from meeting_analysis import validate_source
        validate_source(root, parent["meeting_id"], parent["meeting_revision"], current=True)
    if row["kind"] == "learnings":
        result = normalize(_text(row.get("result"), "result"))
        if (not result or result in {"na", "n a", "pendente", "a confirmar", "inconclusivo", "hipotese"}
                or re.search(r"\b(sem (resultado|evidencia)|nao (demonstrad[oa]|comprovad[oa]|confirmad[oa])|resultado esperado)\b", result)
                or parent.get("conclusions") == [] or parent.get("status") == "inconclusive"):
            raise ValueError("Aprendizado exige resultado demonstrado")
        for field in ("scope", "caveats"):
            _text(row.get(field), field)


def _items(parent, items):
    if not isinstance(items, list):
        raise ValueError("Informe a lista de resultados")
    result = {}
    for item in items:
        if not isinstance(item, dict) or item.get("kind") not in k.DERIVED:
            raise ValueError("Tipo de resultado inválido")
        fields = {"result", "scope", "caveats"} if item["kind"] == "learnings" else set()
        if (set(item) - fields - {"kind", "title", "analysis_id"}
                or item.get("analysis_id", parent["id"]) != parent["id"]):
            raise ValueError("Campos ou analysis_id incompatíveis")
        title = _text(item.get("title"), "title")
        key = _key("RES", parent["id"], item["kind"], title.casefold())
        row = dict(version=1, id=key, kind=item["kind"], area=parent["area"], title=title,
                   analysis_id=parent["id"], sources=["analyses/" + parent["id"]],
                   **{field:_text(item.get(field), field) for field in sorted(fields)})
        check_item(row, parent)
        if result.setdefault(key, row) != row:
            raise ValueError("Resultados distintos disputam o mesmo ID")
    return list(result.values())


def _read(root, key):
    path = k.analysis_path(root, key)
    parent = document(path) if path.suffix == ".json" else dict(
        id=key, kind="analyses", text=path.read_text("utf8"), path=path.relative_to(root).as_posix())
    items = []
    rejected = []
    for path, kind, _ in k.record_paths(root, k.DERIVED, rejected_paths=rejected):
        try:
            row = document(path)
            if not isinstance(row, dict):
                raise ValueError("Resultado inválido")
        except (ValueError, OSError):
            rejected.append(path)
            continue
        if row.get("analysis_id") == key:
            if row.get("kind") != kind or row.get("id") != path.stem:
                raise ValueError("Identidade do resultado divergente")
            items.append(k.verify(row, root=root))
    return dict(id=key, mode="read", analysis=parent, items=items, pending=len(rejected), created=0, existing=1+len(items))


def check_revision(root, parent):
    key = parent.get("revision_of")
    if key:
        if key == parent["id"] or not root:
            raise ValueError("Revisão sem análise anterior")
        old = document(k.analysis_path(root, key))
        if old["area"] != parent["area"] or old.get("inquiry") != parent["inquiry"]:
            raise ValueError("Outra questão ou área exige análise independente")


def _execute(root, mode, parent, items):
    check_revision(root, parent)
    writes = []
    stamp = now()
    for row in [parent, *items]:
        path = k.target(root, row["kind"], row["id"])
        if row["kind"] in k.DERIVED:
            k.check_derived_slot(root, row["kind"], path.name)
        if path.exists():
            actual = k.verify(document(path), root=root)
            if {key:v for key,v in actual.items() if key not in (("created_at", "reviews") if row["kind"] in STATES else ("created_at",))} != row:
                raise ValueError("ID já registrado com conteúdo diferente. Confira a questão e a revisão")
            row.update(actual)
        else:
            writes.append(row)
    if "meeting_id" in parent:
        from meeting_analysis import validate_source
        validate_source(root, parent["meeting_id"], parent["meeting_revision"], current=bool(writes))
    if mode == "save" and writes:
        # Cada arquivo tem ID determinístico e criação exclusiva. Após uma falha
        # o mesmo pedido confere os arquivos existentes e grava apenas os restantes.
        for row in writes:
            row["created_at"] = stamp
            k.save(root, row)
        from dashboard import refresh_project
        refresh_project(root)
    return dict(id=parent["id"], mode=mode, analysis=parent, items=items,
                created=len(writes) if mode == "save" else 0,
                existing=1+len(items)-len(writes), pending=len(writes) if mode == "preview" else 0)


def prepare(*, mode="preview", authorized=False, id=None, items=None, **fields):
    """Valide o pedido antes de escrever a ata. O vínculo será verificado no projeto."""
    if mode not in ("preview", "save") or authorized is not (mode == "save"):
        raise ValueError("Use preview ou save com authorized=true somente para gravar")
    no_analysis_fields(fields)
    try:
        parent = _proposal(**fields)
    except TypeError as exc:
        raise ValueError("Confira os campos da análise") from exc
    if id is not None and id != parent["id"]:
        raise ValueError("O ID informado diverge da questão e da fonte")
    return parent, _items(parent, [] if items is None else items)


def analyze(root, *, mode="preview", authorized=False, id=None, items=None, **fields):
    if mode == "read":
        if fields or items is not None or authorized is not False:
            raise ValueError("Para leitura, informe apenas o ID")
        return _read(root, id)
    parent, children = prepare(mode=mode, authorized=authorized, id=id, items=items, **fields)
    if mode == "preview":
        return _execute(root, mode, parent, children)
    if not consultar(root)["ativo"]:
        raise ValueError("Projeto pausado")
    with exclusive(root, BACKLOG):
        if not consultar(root)["ativo"]:
            raise ValueError("Projeto pausado")
        migration_guard(root)
        return _execute(root, mode, parent, children)

# Estados de revisão não alteram o texto nem a chave de criação do resultado.
STATES = {
    "learnings": ("valid", "reviewing", "superseded", "invalidated"),
    "questions": ("open", "investigating", "answered", "archived"),
    "insights": ("proposed", "testing", "confirmed", "refuted", "inconclusive"),
}
FINAL = {"valid", "superseded", "invalidated", "answered", "confirmed", "refuted"}


def state_of(row):
    kind = row["kind"]
    state = STATES[kind][0]
    history = row.get("reviews", [])
    if not isinstance(history, list):
        raise ValueError("Histórico de revisão inválido")
    for index, event in enumerate(history):
        if (not isinstance(event, dict) or set(event) != {"state", "by", "at", "reason", "evidence"}
                or event["state"] not in STATES[kind] or event["state"] == state):
            raise ValueError("Transição inválida")
        for field in ("by", "at", "reason"):
            _text(event[field], field)
        from search_records import instant
        if index and instant(event["at"]) < instant(history[index - 1]["at"]):
            raise ValueError("Histórico de revisão fora de ordem")
        instant(event["at"])
        if event["state"] in FINAL or event["evidence"] != []:
            _entries(event["evidence"], "evidence")
        if state in FINAL and event["state"] in FINAL:
            raise ValueError("Reabra a investigação antes de mudar uma conclusão")
        state = event["state"]
    return state


def revision(row):
    return sha256(json.dumps(row, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def review_item(root, *, kind, id, analysis_id, state=None, expected=None, by=None, reason=None,
                evidence=None, authorized=False):
    if kind not in STATES:
        raise ValueError("Tipo de resultado inválido")

    def current():
        row = k.verify(document(k.target(root, kind, id)), root=root)
        if (row["kind"], row["id"], row["analysis_id"]) != (kind, id, analysis_id):
            raise ValueError("Confira o resultado e a análise de origem")
        return row

    def view(row):
        return dict(item=row, state=state_of(row), revision=revision(row))

    if state is None and authorized is False:
        return view(current())
    if authorized is not True:
        raise ValueError("Confirme a revisão")
    with exclusive(root, BACKLOG):
        if not consultar(root)["ativo"]:
            raise ValueError("Projeto pausado")
        row = current()
        event = dict(state=state, by=_text(by, "by"), reason=_text(reason, "reason"),
                     evidence=[] if evidence is None else _entries(evidence, "evidence") if evidence != [] else [],
                     at=now())
        history = row.get("reviews", [])
        if history and dict(history[-1], at=event["at"]) == event:
            return view(row)
        if expected != revision(row):
            raise ValueError("Revisão desatualizada")
        updated = dict(row, reviews=[*history, event])
        state_of(updated)
        k.save(root, updated, create=False)
    from dashboard import refresh_project
    refresh_project(root)
    return view(updated)

def compare_analyses(root, *, ids):
    if not isinstance(ids, list) or len(set(ids)) < 2:
        raise ValueError("Compare pelo menos duas análises diferentes")
    sources, observations, conclusions = {}, {}, {}
    for key in dict.fromkeys(ids):
        path = k.analysis_path(root, key)
        row = document(path) if path.suffix == ".json" else {}
        if "inquiry" not in row:
            raise ValueError("Compare fichas estruturadas com questão e evidência")
        for source in row["sources"]:
            label = source + ("@" + row["meeting_revision"] if source.startswith("meetings/") else "")
            sources.setdefault(label, []).append(key)
        for value in row["evidence"]:
            observations.setdefault(value, []).append(key)
        conclusions[key] = dict(conclusions=row["conclusions"], scope=row["area"], limits=row["limits"])
    return dict(sources=sources, evidence=observations, by_analysis=conclusions)

def results(root, *, kind=None, area=None, state=None, analysis_id=None, meeting_id=None,
            meeting_revision=None, start=None, end=None, page=1, size=25):
    """Paginar só depois de resolver origem e aplicar todo o recorte."""
    from datetime import date
    import migration_analyses
    if (type(page) is not int or page < 1 or type(size) is not int or not 1 <= size <= 100
            or kind is not None and kind not in STATES or area is not None and area not in k.AREAS):
        raise ValueError("Confira tipo, área, página e tamanho")
    lower = date.fromisoformat(start) if start else None
    upper = date.fromisoformat(end) if end else None
    if lower and upper and upper < lower:
        raise ValueError("Intervalo invertido")
    rows = []
    migration = migration_analyses.migrate(root)
    pending = len(migration["pending"]) + sum(
        dest.endswith(".json") and not (root / dest).exists() for dest in migration["moves"].values())
    rejected = []
    for path, collection, owner in k.record_paths(root, [kind] if kind else sorted(STATES), rejected_paths=rejected):
        try:
            row = k._read(root, path, collection, owner)
            origin = k.analysis_path(root, row["analysis_id"])
            parent = document(origin) if origin.suffix == ".json" else {}
            if collection == "learnings":
                check_item(row, parent)
            current = state_of(row)
            created = row.get("created_at") or parent.get("created_at")
            day = date.fromisoformat(created[:10]) if created else None
        except (OSError, ValueError, KeyError, TypeError):
            pending += 1
            continue
        if (area and area != row["area"] or state and state != current
                or analysis_id and analysis_id != row["analysis_id"]
                or meeting_id and meeting_id != parent.get("meeting_id")
                or meeting_revision and meeting_revision != parent.get("meeting_revision")
                or lower and (not day or day < lower) or upper and (not day or day > upper)):
            continue
        rows.append(dict(id=row["id"], kind=collection, title=row["title"], area=row["area"],
                         state=current, revision=revision(row), created_at=created,
                         analysis_id=row["analysis_id"], meeting_id=parent.get("meeting_id"),
                         meeting_revision=parent.get("meeting_revision")))
    rows.sort(key=lambda v: (v["created_at"] or "", v["kind"], v["id"]), reverse=True)
    offset = (page - 1) * size
    return dict(total=len(rows), page=page, pending=pending+len(rejected), items=rows[offset:offset+size],
                next_page=page+1 if offset+size < len(rows) else None)
