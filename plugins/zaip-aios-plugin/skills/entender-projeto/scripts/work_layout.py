"""Contrato de leitura do trabalho. Não cria diretórios ou índices."""
from dataclasses import dataclass
import json
from pathlib import Path
import re

LEGACY = "memories"
WORK = "work"
CARD_FORMAT = "zaip-task-1"
JOURNEY_VERSION = 1
WORK_VERSION = 1
MIGRATION_PENDING = ".local/zaip-aios/migration-620/pending.json"


def unique(pairs):
    data = {}
    for name, value in pairs:
        if name in data:
            raise ValueError("Chave JSON repetida")
        data[name] = value
    return data


def checked(path):
    if (path.is_symlink() or path.resolve() != path
            or (path.exists() and not path.is_dir() and
                (not path.is_file() or path.stat().st_nlink != 1))):
        raise ValueError("Caminho de trabalho não é local e exclusivo")
    return path


def document(file):
    data = json.loads(checked(file).read_bytes(), object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ValueError("Esperado objeto JSON")
    return data


@dataclass(frozen=True)
class Layout:
    agents: Path
    sources: tuple[str, ...]
    version: int | None

    @property
    def mixed(self):
        return len(self.sources) == 2


def detect(root):
    """Ausência do marcador indica que não há uma migração confirmada para Work."""
    agents = checked(Path(root).resolve() / ".agents")
    marker = checked(agents / "work" / "layout.json")
    version = None
    if marker.exists():
        obj = document(marker)
        version = obj.get("version")
        if (obj.get("format") != "zaip-work" or type(version) is not int or version != WORK_VERSION):
            raise ValueError("Versão de Work desconhecida")
    sources = []
    for name in (LEGACY, WORK):
        folder = checked(agents / name)
        folders = [checked(folder / part) for part in ("tasks", "journeys", "subjourneys")]
        if any(path.exists() and not path.is_dir() for path in [folder, *folders]):
            raise ValueError("Diretório de trabalho inválido")
        if any(path.is_dir() for path in folders) or (name == WORK and version is not None):
            sources.append(name)
        index = checked(folder / "journeys" / "index.json")
        if index.exists():
            value = document(index).get("version")
            if type(value) is not int or value != JOURNEY_VERSION:
                raise ValueError("Versão de jornadas desconhecida")
    return Layout(agents, tuple(sources), version)


def task_sources(layout):
    """Inventarie os candidatos antes de mostrá-los. Não aprova, migra nem grava cards."""
    selected = {}
    by_id = {}
    for source in layout.sources:
        folder = checked(layout.agents / source / "tasks")
        if not folder.exists():
            continue
        for file in sorted(folder.iterdir()):
            checked(file)
            if file.name.casefold() in {"readme.md", ".gitkeep"} or file.match(".zaip-write-*.tmp"):
                continue
            if file.suffix != ".json" or not file.is_file():
                raise ValueError("Entrada de trabalho sem leitor")
            item = document(file)
            key = file.stem
            if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", key)
                    or item.get("id") != key or item.get("format") != CARD_FORMAT):
                raise ValueError(f"Identidade ou formato de tarefa inválido em {file.name}")
            canonical = json.dumps(item, sort_keys=True, separators=(",", ":"), allow_nan=False)
            previous = by_id.setdefault(key.casefold(), canonical)
            if previous != canonical:
                raise ValueError(f"Conflito entre fontes da tarefa {key}")
            # Mesmo conteúdo em dois formatos de apresentação ocupa uma única linha.
            if key not in selected or (source == WORK and layout.version == WORK_VERSION):
                selected[key] = file
    return selected


def directory(layout, kind):
    """Destino canônico. O marcador é o último passo da migração."""
    if kind not in {"tasks", "journeys", "subjourneys", "historical"}:
        raise ValueError("Coleção de trabalho desconhecida")
    return checked(layout.agents / (WORK if layout.version else LEGACY) / kind)


def migration_guard(root):
    if checked(Path(root).resolve() / MIGRATION_PENDING).exists():
        raise ValueError("Migração parcial. Retome ou reverta pela revisão original antes de editar.")


def writable(layout):
    """Escritores não devem bifurcar um registro durante transição."""
    migration_guard(layout.agents.parent)
    if (WORK in layout.sources and not layout.version) or (
            layout.version and any(checked(layout.agents / LEGACY / kind).is_dir()
                                   and any((layout.agents / LEGACY / kind).glob("*.json"))
                                   for kind in ("tasks", "journeys", "subjourneys"))):
        raise ValueError("Transição incompleta. Confira e reconcilie o trabalho antes de gravar.")
    return layout


def task_paths(layout, only=None):
    """Une as duas origens. Uma consulta por ID não percorre os demais cards."""
    if only is None:
        return task_sources(layout)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", only):
        raise ValueError("ID inválido")
    candidates = [checked(layout.agents / source / "tasks" / (only + ".json"))
                  for source in layout.sources]
    found = [path for path in candidates if path.exists()]
    if not found:
        raise FileNotFoundError(only)
    rows = [document(path) for path in found]
    if any(row.get("id") != only or row.get("format") != CARD_FORMAT for row in rows):
        raise ValueError("Identidade de tarefa inválida")
    return {only: choose(layout, found, rows, only)}


def choose(layout, paths, rows, label):
    canonical = {json.dumps(row, sort_keys=True, allow_nan=False) for row in rows}
    if len(canonical) != 1:
        raise ValueError(f"Conflito entre fontes de {label}")
    return paths[-1 if layout.version else 0]


def journey_path(layout):
    candidates = [checked(layout.agents / name / "journeys/index.json") for name in layout.sources]
    found = [path for path in candidates if path.exists()]
    if len(found) < 2:
        return found[0] if found else directory(layout, "journeys") / "index.json"
    return choose(layout, found, [document(p) for p in found], "jornadas")


def snapshot(layout):
    """Contrato único para conferência, migração e leitura dos relacionamentos."""
    from hashlib import sha256
    import journeys
    import task_queue
    index = journey_path(layout)
    raw = index.read_bytes() if index.exists() else None
    data = journeys.validate(json.loads(raw, object_pairs_hook=unique)) if raw is not None else None
    cards = {}
    for key, path in task_paths(layout).items():
        cards.update(task_queue.read_cards({"tasks": path.parent}, only=key))
    task_queue.graph(cards)
    if data and data["links"].keys() - cards.keys():
        raise ValueError("Vínculo sem tarefa no projeto")
    return dict(cards=cards, index=data, revision=sha256(raw).hexdigest() if raw is not None else "absent")
