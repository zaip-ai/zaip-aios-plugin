"""Índice descartável de metadados. As fontes de autoridade são sempre relidas."""
from datetime import datetime, timezone
import json

from task_queue import atomic, local
from knowledge import AREAS, MEMORY, target, verify
from work_layout import detect, document, journey_path, task_paths
from retrieval import area_id, normalize, tags, taxonomy, RELATIONS


def instant(s):
    value = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if value.tzinfo is None:
        raise ValueError("Data sem fuso")
    return value


def applicable(row, area, activity, at):
    if row.get("scope") != "company" and area not in [row["area"], *row.get("areas", [])]:
        return False
    if row.get("status") != "approved" or not row.get("approved_by") or not row.get("sources"):
        return False
    if row.get("validity") not in ("active", "scheduled") or instant(row["effective_at"]) > at:
        return False
    if row.get("expires_at") and instant(row["expires_at"]) <= at:
        return False
    actions = {normalize(v) for v in row.get("applies_to", [])}
    # Sem atividade específica, preserve todas as restrições potenciais.
    if activity and actions and normalize(activity) not in actions:
        return False
    return not any(e.get("area", area) == area and activity and normalize(e["activity"]) == normalize(activity)
                   and e.get("approved_by") and (not e.get("until") or instant(e["until"]) > at)
                   for e in row.get("exceptions", []))


def sources(root, domain):
    if domain == "context" and local(root / ".local/zaip-aios/decision-pending.json").exists():
        raise ValueError("Reconcilie a decisão interrompida antes de usar políticas")
    if domain == "work":
        layout = detect(root)
        for p in task_paths(layout).values():
            yield p, "tasks", None
        index = journey_path(layout)
        if index.exists():
            yield index, "journeys", None
        return
    kinds = ("policies", "facts") if domain == "context" else MEMORY
    for kind in kinds:
        for area in (AREAS if domain == "context" else [None]):
            folder = local(target(root, kind, "probe", area).parent, True)
            if folder.exists():
                for file in sorted(folder.glob("*.json")):
                    yield local(file), kind, area


def project(path, kind, area):
    row = document(path)
    if kind == "journeys":
        from journeys import validate
        return [dict(id=j["id"], kind=kind, title=j["name"], area=area_id(j["area"]),
                     status=j["state"], related=[j["parent"]] if j["parent"] else [])
                for j in validate(row)["journeys"]]
    if kind == "tasks":
        row = dict(row, kind=kind, title=row["escopo"], area=area_id(row["area"]),
                   status=row["estado"], depends_on=row["depende"])
    else:
        verify(row)
    if row["kind"] != kind or row["id"] != path.stem or (area and area != row["area"]):
        raise ValueError("Identidade divergente")
    if area:
        return [row]
    keys = ("id", "title", "kind", "area", "areas", "topics", "entities", "status", *RELATIONS)
    return [{k:row[k] for k in keys if k in row}]


def index(root, domain, refresh=False):
    from context_index import source_stamp
    if domain not in ("context", "memories", "work"):
        raise ValueError("Coleção inválida")
    cache = local(root / ".local/zaip-aios/index" / ("metadata-" + domain + ".json"))
    old = {}
    if domain != "context" and cache.exists() and not refresh:
        try:
            previous = document(cache)
            if previous.get("version") == 1 and isinstance(previous.get("entries"), dict):
                old = previous["entries"]
        except (ValueError, OSError):
            pass
    entries, rows, reads = {}, [], 0
    for path, kind, area in sources(root, domain):
        key = path.relative_to(root).as_posix()
        stamp = source_stamp(path)
        entry = old.get(key)
        if not isinstance(entry, dict) or entry.get("stamp") != stamp or not isinstance(entry.get("rows"), list):
            entry = dict(stamp=stamp, rows=project(path, kind, area))
            reads += 1
            if stamp != source_stamp(path):
                raise ValueError("Fonte alterada durante a leitura")
        entries[key] = entry
        rows.extend(dict(r, path=key) for r in entry["rows"])
    if refresh and domain != "context":
        local(cache.parent, True).mkdir(parents=True, exist_ok=True)
        ignore = local(cache.parent / ".gitignore")
        if not ignore.exists():
            atomic(ignore, b"*\n", create=True)
        atomic(cache, json.dumps(dict(version=1, entries=entries)).encode(), create=not cache.exists())
    return rows, reads


def lookup(rows, vocabulary, domain, area, query, *, activity=None, topic=None, entity=None,
           relation=None, limit=4, at=None):
    if not 1 <= limit <= 50:
        raise ValueError("Limite fora de 1 a 50")
    area = area_id(area)
    now = at or datetime.now(timezone.utc)
    required, matches = [], []
    terms = set(normalize(query).split())
    filters = tags(dict(topics=[topic] if topic else [], entities=[entity] if entity else []), vocabulary)
    for row in rows:
        if domain == "context":
            if not applicable(row, area, activity, now):
                continue
            if row.get("level") == "mandatory":
                required.append({k:row[k] for k in ("id", "title", "path", "text", "sources", "level")})
                continue
        elif area not in [row["area"], *row.get("areas", [])]:
            continue
        metadata = tags(row, vocabulary)
        if any(set(vals) - set(metadata[key]) for key, vals in filters.items()):
            continue
        if relation and not any(relation in row.get(k, []) for k in RELATIONS):
            continue
        labels = [row["id"], row["title"], *metadata["topics"], *metadata["entities"]]
        hits = terms & set(normalize(" ".join(labels)).split())
        if terms and not hits:
            continue
        item = {k:row[k] for k in ("id", "area", "kind", "title", "path", "status", "level") if k in row}
        item["title"] = item["title"][:200]
        matches.append(((-len(hits), row["id"], row["path"]), item))
    result = dict(domain=domain, required=required, matches=[p for _, p in sorted(matches, key=lambda x:x[0])[:limit]],
                  coverage=dict(scanned=len(rows), matched=len(matches), omitted=max(0, len(matches)-limit)))
    result["estimated_tokens"] = (len(json.dumps(result, ensure_ascii=False)) + 3) // 4
    return result


def query_records(root, domain, area, query, refresh=False, **filters):
    rows, reads = index(root, domain, refresh)
    return dict(lookup(rows, taxonomy(root), domain, area, query, **filters), read=reads)
