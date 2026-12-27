"""Um registro por identidade, com leitura das localizações anteriores da 6.1."""
import json
from pathlib import Path

from task_queue import atomic, identifier, local
from work_layout import checked, detect, document, snapshot, writable, migration_guard

AREAS = ("business", "product", "technology", "growth", "finance", "operations")
MEMORY = ("meetings", "documents", "insights", "learnings", "questions",
          "analyses", "conversations", "deliveries", "historical")
CONTEXT = {"policies": "rules", "facts": "knowledge"}
VERSION = 1


def folders(root):
    agents = detect(root).agents
    return [*(checked(agents / "context" / area / name) for area in AREAS for name in CONTEXT.values()),
            *(checked(agents / "decisions" / area) for area in AREAS),
            # Documents under memories are legacy, read-only sources.
            *(checked(agents / "memories" / kind) for kind in MEMORY if kind != "documents"),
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


def _locations(root, kind, area=None):
    """Pasta canônica primeiro. O escopo da decisão antiga consta apenas no JSON."""
    agents = Path(root).resolve() / ".agents"
    if kind in CONTEXT and area in AREAS:
        for name in (CONTEXT[kind], kind):
            yield agents / "context" / area / name, area
    elif kind == "decisions" and (area is None or area in AREAS):
        for owner in AREAS:
            yield agents / "decisions" / owner, owner
        yield agents / "memories" / kind, None
    elif kind in MEMORY:
        yield agents / "memories" / kind, None
    else:
        raise ValueError("Destino ou área inválida")


def _read(path, kind, owner):
    row = verify(document(local(path)))
    if row["id"] != path.stem or row["kind"] != kind or (owner and row["area"] != owner):
        raise ValueError("Registro em coleção incorreta")
    return row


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
            if kind == "decisions" and area and (owner or _read(path, kind, owner)["area"]) != area:
                raise ValueError("ID de decisão já pertence a outra área")
            matches.append(path)
    if len(matches) > 1:
        raise ValueError("ID duplicado. Conclua ou reconcilie a migração antes de editar")
    if matches:
        return matches[0]
    if kind == "decisions" and not area:
        raise FileNotFoundError("Decisão ausente. Informe a área dona para uma nova escolha")
    return dest


def verify(row):
    if type(row.get("version")) is not int or row["version"] != VERSION:
        raise ValueError("Versão de registro incompatível")
    identifier(row["id"])
    if row.get("area") not in AREAS or not isinstance(row.get("title"), str) or not row["title"].strip():
        raise ValueError("Área ou título inválido")
    for key in ("topics", "entities", "related", "depends_on", "supersedes", "sources", "areas"):
        values = row.get(key, [])
        if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
            raise ValueError("Metadados inválidos")
    if set(row.get("areas", [])) - set(AREAS):
        raise ValueError("Área secundária inválida")
    return row


def save(root, row, *, create=True):
    migration_guard(root)
    verify(row)
    path = (private_reference(root, row["id"]) if row["kind"] == "documents"
            else target(root, row["kind"], row["id"], row["area"]))
    local(path.parent, True).mkdir(exist_ok=True, parents=True)
    atomic(path, (json.dumps(row, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode(), create=create)
    return path


def record_paths(root, kinds):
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
                    key = identifier(path.stem).casefold()
                    if key in seen:
                        prior, previous_owner = seen[key]
                        if _read(prior, kind, previous_owner) != _read(path, kind, owner):
                            raise ValueError("Conflito entre cópias de " + path.stem)
                        continue
                    seen[key] = path, owner
            for path, owner in seen.values():
                yield path, kind, owner


def records(root, kinds):
    for path, kind, owner in record_paths(root, kinds):
        yield path, _read(path, kind, owner)


def validate(root):
    layout = detect(root)
    data = snapshot(layout)
    count = sum(1 for _ in records(root, (*MEMORY, "decisions", *CONTEXT)))
    return dict(version=layout.version, sources=layout.sources, tasks=len(data["cards"]),
                revision=data["revision"], records=count, mixed=layout.mixed)
