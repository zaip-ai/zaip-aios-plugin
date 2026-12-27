"""Um registro por identidade, com leitura das localizações anteriores da 6.1."""
from datetime import date
import json
from pathlib import Path
import posixpath
import re

from task_queue import atomic, identifier, local
from work_layout import checked, detect, document, snapshot, writable, migration_guard

AREAS = ("business", "product", "technology", "growth", "finance", "operations")
DERIVED = ("insights", "learnings", "questions")
MEMORY = ("meetings", "documents", "analyses", *DERIVED, "conversations", "deliveries", "historical")
CONTEXT = {"policies": "rules", "facts": "knowledge"}
VERSION = 1


def folders(root):
    agents = detect(root).agents
    return [*(checked(agents / "context" / area / name) for area in AREAS for name in CONTEXT.values()),
            *(checked(agents / "decisions" / area) for area in AREAS),
            # Documents under memories are legacy, read-only sources.
            *(checked(_memory_folder(agents, kind)) for kind in MEMORY if kind != "documents"),
            *(checked(agents / "work" / kind) for kind in ("tasks", "journeys", "subjourneys", "historical"))]


def initialize(root):
    layout = detect(root)
    if layout.sources and not layout.version:
        raise ValueError("Projeto existente exige migração assistida")
    writable(layout)
    for path in folders(root):
        local(path, True).mkdir(exist_ok=True, parents=True)
    marker = layout.agents / "work/layout.json"
    if not marker.exists():
        atomic(marker, b'{"format":"zaip-work","version":1}\n', create=True)


def _memory_folder(agents, kind):
    folder = agents / "memories"
    return folder / "analyses" / kind if kind in DERIVED else folder / kind


def _locations(root, kind, area=None):
    """Pasta canônica primeiro. O escopo da decisão antiga consta apenas no JSON."""
    agents = Path(root).resolve() / ".agents"
    if kind in CONTEXT and area in AREAS:
        for name in (CONTEXT[kind], kind):
            yield agents / "context" / area / name, area
    elif kind == "decisions" and (area is None or area in AREAS):
        for owner in AREAS:
            yield agents / "decisions" / owner, owner
        yield _memory_folder(agents, kind), None
    elif kind in MEMORY:
        yield _memory_folder(agents, kind), None
    else:
        raise ValueError("Destino ou área inválida")


def _read(root, path, kind, owner):
    row = verify(document(local(path)), root=root)
    if row["id"] != path.stem or row["kind"] != kind or (owner and row["area"] != owner):
        raise ValueError("Registro em coleção incorreta")
    return row


def resolved_result(root, kind, name):
    """Resolva links pré-migração sem redirecionar fichas pendentes."""
    if kind not in DERIVED or name != identifier(Path(name).stem) + ".json":
        raise ValueError("Referência de resultado inválida")
    old = Path(".agents/memories") / kind / name
    new = old.parents[1] / "analyses" / kind / name
    if not local(root / old).exists() and local(root / new).is_file():
        _read(root, root / new, kind, None)
        return new.as_posix()
    return old.as_posix()


def private_reference(root, key):
    """Private by ID only. Never enumerate this directory in the shared index."""
    return local(Path(root) / ".local/zaip-aios/references/documents" / (identifier(key) + ".json"))


def target(root, kind, key, area=None):
    """Consulte um só ID. Escritas novas exigem área e não bifurcam cópias antigas."""
    name = identifier(key) + ".json"
    if kind == "documents":
        private = private_reference(root, key)
        if private.exists():
            return private
        legacy = local(Path(root) / ".agents/memories/documents" / name)
        return legacy if legacy.exists() else private
    dest = None
    matches = []
    for folder, owner in _locations(root, kind, area):
        path = local(folder / name)
        if dest is None and (kind != "decisions" or owner == area):
            dest = path
        if path.exists():
            if kind == "decisions" and area and (owner or _read(root, path, kind, owner)["area"]) != area:
                raise ValueError("ID de decisão já pertence a outra área")
            matches.append(path)
    if len(matches) > 1:
        raise ValueError("ID duplicado. Conclua ou reconcilie a migração antes de editar")
    if matches:
        return matches[0]
    if kind == "decisions" and not area:
        raise FileNotFoundError("Decisão ausente. Informe a área dona para uma nova escolha")
    return dest


def _dated(folder, depth=0, parts=()):
    """Visite apenas pastas de data válidas. Nunca siga atalhos no acervo."""
    if depth == 3:
        try:
            date(*map(int, parts))
        except ValueError:
            return
        yield folder, "_".join(parts) + "_"
        return
    pattern = r"[0-9]{4}" if not depth else r"[1-9][0-9]?"
    for child in folder.iterdir():
        if re.fullmatch(pattern, child.name):
            yield from _dated(local(child, True), depth+1, (*parts, child.name))


def _analysis(root, analysis_id):
    if not isinstance(analysis_id, str) or not analysis_id:
        raise ValueError("Informe analysis_id explícito")
    folder = local(Path(root) / ".agents/memories/analyses", True)
    if "." not in analysis_id:
        path = local(folder / (identifier(analysis_id) + ".json"))
        row = document(path)
        if row.get("kind") != "analyses" or row.get("id") != analysis_id:
            raise ValueError("Tipo ou ID da análise divergente")
        verify(row, root=root)
        return path
    # conversation.milestone_file grava Chat.Marco. O marco não é único
    # entre conversas e o prefixo de data não integra o ID.
    chat, marker = analysis_id.split(".", 1)
    identifier(chat)
    identifier(marker)
    matches = []
    for directory, prefix in _dated(folder):
        path = local(directory / (prefix + analysis_id + ".md"))
        if path.is_file():
            matches.append(path)
    if len(matches) != 1:
        raise ValueError("Análise Markdown ausente ou ambígua")
    path = matches[0]
    text = path.read_text("utf8")
    header = "# Análise\n\nChat: " + chat + "\nMarco: " + marker
    # Tanto a síntese quanto o registro individual incluem uma fonte.
    body = r"(?:Análise — \S[^\n]* \(\S[^\n]*\)|\S[^\n]* · \S[^\n]*)"
    from task_queue import AREAS as chat_areas
    pattern = re.escape(header) + r"(?:\nArea: (" + "|".join(map(re.escape, chat_areas)) + r"))?\n\n" + body + r"\n?"
    if chat.casefold() == "readme" or not re.fullmatch(pattern, text):
        raise ValueError("Recibo de análise inválido ou identidade divergente")
    return path


def analysis_path(root, analysis_id):
    """Resolva uma fonte existente pelo ID persistente e confira seu tipo."""
    try:
        return _analysis(root, analysis_id)
    except (OSError, KeyError, TypeError, AttributeError, RecursionError) as exc:
        raise ValueError("Análise inexistente, ilegível ou inválida") from exc


def normalized_reference(ref):
    """Interprete referências locais sem abrir arquivos indicados pelo remetente."""
    raw = ref.strip().replace("\\", "/")
    if re.match(r"(?i)^https?://", raw):
        return raw
    ref = posixpath.normpath(raw)
    parts = raw.split("/")
    if any(p.rstrip(" .").casefold() == "analyses" for p in parts):
        if ".." not in parts:
            if re.match(r"(?i)^\.agents/(?:memories|records)/analyses/", ref):
                return ".agents/memories/analyses/" + ref.split("/", 3)[3]
            if re.match(r"(?i)^analyses/", ref):
                return "analyses/" + ref.split("/", 1)[1]
        raise ValueError("Referência local à análise fora do formato do projeto")
    return ref


def validate_origin(root, row):
    from task_queue import no_analysis_fields
    if not isinstance(row, dict) or row.get("kind") not in DERIVED:
        raise ValueError("Tipo de derivado inválido")
    if root is None:
        raise ValueError("Verifique a análise no projeto de origem")
    no_analysis_fields(row)
    path = analysis_path(root, row.get("analysis_id"))
    for field in ("sources", "derived_from"):
        refs = row.get(field, [])
        if not isinstance(refs, list) or not all(isinstance(ref, str) for ref in refs):
            raise ValueError("Referências da análise inválidas")
        for ref in refs:
            ref = normalized_reference(ref)
            if ref.startswith("analyses/") and ref != "analyses/" + row["analysis_id"]:
                raise ValueError("Origem divergente de analysis_id")
            if ref.startswith(".agents/memories/analyses/") and ref != path.relative_to(root).as_posix():
                raise ValueError("Caminho divergente de analysis_id")
    return path


def verify(row, *, root=None):
    if not isinstance(row, dict) or not row.get("kind"):
        raise ValueError("Tipo de registro ausente")
    if row["kind"] in DERIVED:
        origin = validate_origin(root, row)
        if "reviews" in row:
            from analysis import state_of
            state_of(row)
        if row["kind"] == "learnings" and origin.suffix == ".json":
            parent = document(origin)
            if "inquiry" in parent:
                from analysis import check_item
                check_item(row, parent)
    elif "analysis_id" in row:
        raise ValueError("analysis_id pertence a insights, learnings ou questions")
    if type(row.get("version")) is not int or row["version"] != VERSION:
        raise ValueError("Versão de registro incompatível")
    identifier(row.get("id"))
    if row.get("area") not in AREAS or not isinstance(row.get("title"), str) or not row["title"].strip():
        raise ValueError("Área ou título inválido")
    for key in ("topics", "entities", "related", "depends_on", "supersedes", "sources", "areas"):
        values = row.get(key, [])
        if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
            raise ValueError("Metadados inválidos")
    if set(row.get("areas", [])) - set(AREAS):
        raise ValueError("Área secundária inválida")
    if row["kind"] == "analyses" and any(k in row for k in ("inquiry", "meeting_id", "meeting_revision")):
        from analysis import validate_record
        validate_record(root, row)
    return row


def check_derived_slot(root, kind, name):
    # A ficha pendente não é uma origem válida, mas ainda reserva seu ID.
    for collection in ("memories", "records"):
        legacy = local(Path(root) / ".agents" / collection / kind, True)
        if legacy.exists() and any(p.name.casefold() == name.casefold() for p in legacy.iterdir()):
            raise ValueError("ID pendente no legado. Reconcilie a migração antes de salvar")


def save(root, row, *, create=True):
    from task_queue import no_analysis_fields
    migration_guard(root)
    verify(row, root=root)
    path = (private_reference(root, row["id"]) if row["kind"] == "documents"
            else target(root, row["kind"], row["id"], row["area"]))
    previous = None if create else document(path)
    no_analysis_fields(row, previous)
    if row["kind"] == "analyses" and row.get("items") and row.get("items") != (previous or {}).get("items"):
        raise ValueError("Grave cada resultado separadamente com analysis_id")
    if row["kind"] in DERIVED:
        check_derived_slot(root, row["kind"], path.name)
        if row != previous:
            from analysis import check_item
            origin = analysis_path(root, row["analysis_id"])
            history = (previous or {}).get("reviews", [])
            if row.get("reviews", [])[:len(history)] != history:
                raise ValueError("Não altere revisões anteriores")
            def content(value):
                return {k: v for k, v in value.items() if k != "reviews"}
            review_only = previous and content(previous) == content(row)
            check_item(row, document(origin) if origin.suffix == ".json" else {}, root=None if review_only else root)
    elif row["kind"] == "analyses" and "meeting_id" in row:
        from meeting_analysis import validate_source
        validate_source(root, row["meeting_id"], row["meeting_revision"], current=True)
    local(path.parent, True).mkdir(exist_ok=True, parents=True)
    atomic(path, (json.dumps(row, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode(), create=create)
    return path


def record_paths(root, kinds, *, rejected_paths=None):
    """O índice lê somente os nomes. Uma migração parcial pode deixar duas cópias."""
    for kind in dict.fromkeys(kinds):
        for area in (AREAS if kind in CONTEXT else [None]):
            seen = {}
            for folder, owner in _locations(root, kind, area):
                if not local(folder, True).exists():
                    continue
                for path in sorted(folder.iterdir()):
                    if path.suffix != ".json":
                        continue
                    local(path)
                    try:
                        key = identifier(path.stem).casefold()
                    except ValueError:
                        if rejected_paths is None:
                            raise
                        rejected_paths.append(path)
                        continue
                    if key in seen:
                        prior, previous_owner = seen[key]
                        if _read(root, prior, kind, previous_owner) != _read(root, path, kind, owner):
                            raise ValueError("Conflito entre cópias de " + path.stem)
                        continue
                    seen[key] = path, owner
            for path, owner in seen.values():
                yield path, kind, owner


def records(root, kinds):
    for path, kind, owner in record_paths(root, kinds):
        yield path, _read(root, path, kind, owner)


def validate(root):
    layout = detect(root)
    data = snapshot(layout)
    count = sum(1 for _ in records(root, (*MEMORY, "decisions", *CONTEXT)))
    return dict(version=layout.version, sources=layout.sources, tasks=len(data["cards"]),
                revision=data["revision"], records=count, mixed=layout.mixed)
