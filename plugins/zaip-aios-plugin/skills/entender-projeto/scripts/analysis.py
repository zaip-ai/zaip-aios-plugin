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
              meeting_id=None, meeting_revision=None):
    if area not in k.AREAS:
        raise ValueError("Indique uma das seis áreas")
    inquiry = _text(inquiry, "inquiry")
    refs = _entries(sources, "sources")
    links = {}
    if meeting_id is not None or meeting_revision is not None:
        _text(meeting_revision, "meeting_revision")
        links = dict(meeting_id=identifier(meeting_id), meeting_revision=meeting_revision)
        refs.append("meetings/" + meeting_id)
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
              "meeting_id", "meeting_revision")
    expected = _proposal(**{key: row.get(key) for key in fields})
    if row.get("id") != expected["id"]:
        raise ValueError("O ID diverge da questão, área ou fonte da análise")
    if row.get("status", expected["status"]) != expected["status"]:
        raise ValueError("Estado da análise incompatível com as conclusões")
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
    for path, kind, _ in k.record_paths(root, k.DERIVED):
        row = document(path)
        if row.get("analysis_id") == key:
            if row.get("kind") != kind or row.get("id") != path.stem:
                raise ValueError("Identidade do resultado divergente")
            items.append(k.verify(row, root=root))
    return dict(id=key, mode="read", analysis=parent, items=items, created=0, existing=1+len(items))


def _execute(root, mode, parent, items):
    writes = []
    stamp = now()
    for row in [parent, *items]:
        path = k.target(root, row["kind"], row["id"])
        if row["kind"] in k.DERIVED:
            k.check_derived_slot(root, row["kind"], path.name)
        if path.exists():
            actual = k.verify(document(path), root=root)
            if {key:v for key,v in actual.items() if key != "created_at"} != row:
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
