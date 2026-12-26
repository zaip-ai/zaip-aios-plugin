"""Registros curados da edição 6.1. Apenas arquivos locais, com leitura por domínio."""
from datetime import datetime, timezone
import json
from pathlib import Path
import re

from task_queue import atomic, identifier, local
from work_layout import checked, detect, document, snapshot, writable

AREAS = ("business", "product", "technology", "growth", "finance", "operations")
MEMORY = ("decisions", "meetings", "documents", "insights", "learnings", "questions",
          "analyses", "conversations", "deliveries", "historical")
VERSION = 1


def folders(root):
    agents = detect(root).agents
    return [*(checked(agents / "context" / area / "policies") for area in AREAS),
            *(checked(agents / "memories" / kind) for kind in MEMORY),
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


def target(root, kind, key, area=None):
    agents = Path(root).resolve() / ".agents"
    if kind in ("policies", "facts") and area in AREAS:
        folder = agents / "context" / area / kind
    elif kind in MEMORY:
        folder = agents / "memories" / kind
    else:
        raise ValueError("Destino ou área inválida")
    return local(folder / (identifier(key) + ".json"))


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
    verify(row)
    path = target(root, row["kind"], row["id"], row["area"])
    local(path.parent, True).mkdir(exist_ok=True, parents=True)
    atomic(path, (json.dumps(row, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode(), create=create)
    return path


def records(root, kinds):
    for kind in kinds:
        for area in (AREAS if kind in ("facts", "policies") else [None]):
            folder = target(root, kind, "probe", area).parent
            for path in sorted(folder.glob("*.json")):
                row = verify(document(local(path)))
                if row["id"] != path.stem or row["kind"] != kind or (area and row["area"] != area):
                    raise ValueError("Registro em coleção incorreta")
                yield path, row


def validate(root):
    layout = detect(root)
    data = snapshot(layout)
    count = sum(1 for _ in records(root, (*MEMORY, "policies", "facts")))
    return dict(version=layout.version, sources=layout.sources, tasks=len(data["cards"]),
                revision=data["revision"], records=count, mixed=layout.mixed)
