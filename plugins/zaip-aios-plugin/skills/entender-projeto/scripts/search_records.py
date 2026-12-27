"""Leitura por domínio. A busca de contexto nunca recorre ao histórico para preencher lacunas."""
from datetime import date, datetime, timezone
import json

from task_queue import DONE, atomic, identifier, local
import knowledge
from knowledge import MEMORY, verify
from work_layout import detect, document, journey_path, task_paths
from retrieval import area_id, normalize, tags, taxonomy, terms, RELATIONS


def instant(s):
    value = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if value.tzinfo is None:
        raise ValueError("Data sem fuso")
    return value


def _date(s):
    return date.fromisoformat(s) if len(s) == 10 else instant(s).date()


def _live(row, area, at):
    if row.get("scope", "area") not in ("area", "company"):
        raise ValueError("Escopo desconhecido")
    if row.get("scope") != "company" and area not in [row["area"], *row.get("areas", [])]:
        return False
    if row.get("status") != "approved" or row.get("validity") not in ("active", "scheduled"):
        return False
    if (not isinstance(row.get("approved_by"), str) or not row["approved_by"].strip()
            or not row.get("sources") or not isinstance(row.get("text"), str) or not row["text"].strip()):
        raise ValueError("Falta aprovação, texto ou fonte")
    if row.get("kind") == "policies" and row.get("level") not in ("mandatory", "default", "guideline"):
        raise ValueError("Nível de regra inválido")
    return ((not row.get("approved_at") or instant(row["approved_at"]) <= at)
            and instant(row["effective_at"]) <= at and
            (not row.get("expires_at") or instant(row["expires_at"]) > at))


def scope(row, vocab, activity, entity, environment):
    """False exclui, True confirma. Uma tupla indica dimensões por confirmar."""
    missing = []
    for field, dimension, value in (("scope_entities", "entities", entity),
                                    ("environments", "environments", environment),
                                    ("applies_to", "activities", activity)):
        values = row.get(field, [])
        if not isinstance(values, list) or any(not normalize(x) for x in values):
            raise ValueError("Escopo inválido")
        if values:
            aliases = vocab.get(dimension, {})
            def canonical(v):
                word = normalize(v)
                return aliases.get(word, word)
            if not value or not normalize(value):
                missing.append(field)
            elif canonical(value) not in {canonical(v) for v in values}:
                return False
    # No acervo antigo "entities" pode ser apenas etiqueta. Nunca converter
    # uma menção a piloto em permissão geral nem deduzir o seu escopo.
    if not row.get("scope_entities") and "piloto" in normalize(row["title"] + " " + row["text"]).split():
        missing.append("scope_entities")
    return tuple(missing) or True


def applicable(row, area, activity, at):
    """Compatibilidade de leitura com as exceções integrantes da política 6.1."""
    if not _live(row, area, at):
        return False
    if activity and row.get("applies_to") and normalize(activity) not in map(normalize, row["applies_to"]):
        return False
    return not any(e.get("area") == area and activity and normalize(e["activity"]) == normalize(activity)
                   and e.get("approved_by") and not e.get("rule_version")
                   and e.get("until") and instant(e["until"]) > at for e in row.get("exceptions", []))


def sources(root, domain):
    if domain == "work":
        layout = detect(root)
        for p in task_paths(layout).values():
            yield p, "tasks", None
        index = journey_path(layout)
        if index.exists():
            yield index, "journeys", None
        return
    kinds = {"context": ("policies", "facts"), "memories": MEMORY, "decisions": ("decisions",)}
    yield from knowledge.record_paths(root, kinds[domain])


def project(path, kind, area, *, root=None):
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
        verify(row, root=root)
    if row["kind"] != kind or row["id"] != path.stem or (area and area != row["area"]):
        raise ValueError("Identidade divergente")
    if kind in ("policies", "facts"):
        # Não mantenha cópias das versões anteriores na projeção vigente.
        row.pop("history", None)
        return [row]
    if kind in knowledge.DERIVED:
        row["derived_from"] = list(dict.fromkeys(["analyses/" + row["analysis_id"], *row.get("derived_from", [])]))
    keys = ("id", "title", "kind", "area", "areas", "topics", "entities", "status", "analysis_id", *RELATIONS)
    return [{k:row[k] for k in keys if k in row}]


def index(root, domain, refresh=False, *, issues=None):
    from context_index import source_stamp
    if domain not in ("context", "memories", "work", "decisions"):
        raise ValueError("Coleção inválida")
    if domain == "context" and local(root / ".local/zaip-aios/decision-pending.json").exists():
        raise ValueError("Reconcilie a decisão interrompida antes de usar políticas")
    cache = local(root / ".local/zaip-aios/index" / ("metadata-" + domain + ".json"))
    old = {}
    if domain != "context" and cache.exists() and not refresh:
        try:
            previous = document(cache)
            if previous.get("version") == 2 and isinstance(previous.get("entries"), dict):
                old = previous["entries"]
        except (ValueError, OSError):
            pass
    entries, rows, reads = {}, [], 0
    errors = (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError)
    try:
        for path, kind, area in sources(root, domain):
            key = path.relative_to(root).as_posix()
            try:
                stamp = source_stamp(path)
                entry = old.get(key)
                # A origem do derivado pode ter sumido sem alterar o arquivo filho.
                if (kind in knowledge.DERIVED or kind == "analyses" or not isinstance(entry, dict)
                        or entry.get("stamp") != stamp or not isinstance(entry.get("rows"), list)
                        or any(not isinstance(r, dict) or r.get("kind") != kind for r in entry["rows"])):
                    reads += 1
                    entry = dict(stamp=stamp, rows=project(path, kind, area, root=root))
                    if stamp != source_stamp(path):
                        raise ValueError("Fonte alterada durante a leitura")
                if domain != "context":
                    entries[key] = entry
                rows.extend(dict(r, path=key) for r in entry["rows"])
            except errors:
                if issues is None or refresh:
                    raise
                issues.append(dict(code="incomplete", path=key))
    except errors:
        if issues is None or refresh:
            raise
        issues.append(dict(code="incomplete", domain=domain))
    if refresh and domain != "context":
        local(cache.parent, True).mkdir(parents=True, exist_ok=True)
        ignore = local(cache.parent / ".gitignore")
        if not ignore.exists():
            atomic(ignore, b"*\n", create=True)
        atomic(cache, json.dumps(dict(version=2, entries=entries)).encode(), create=not cache.exists())
    return rows, reads


def _view(row, expand=False):
    item = {k:row[k] for k in ("id", "area", "kind", "title", "path", "status", "level", "rule_version",
                               "analysis_id") if k in row}
    item["title"] = item["title"][:200]
    if row.get("text"):
        origin = row["sources"][-1] if row.get("changes") else row.get("current") or row["sources"][-1]
        item.update(text=row["text"], sources=row["sources"] if expand else [origin])
        if not expand and row.get("kind") == "facts" and len(item["text"]) > 240:
            item.update(text=item["text"][:240] + "…", truncated=True)
    if expand:
        item.update({k:row[k] for k in ("effective_at", "expires_at", "review_at", "approved_by",
                     "scope", "scope_entities", "applies_to", "environments", *RELATIONS) if k in row})
    return item


def _work_warnings(root, row, at, alerts):
    for ref in row.get("work_refs", []):
        try:
            kind, key = ref.split("/", 1)
            if kind != "tasks" or root is None:
                raise ValueError("Vínculo ambíguo")
            card = document(task_paths(detect(root), only=identifier(key))[key])
            due = card.get("deadline")
            review = card["estado"] == DONE or (due and _date(due) <= at.date())
            alerts.append(dict(code="review_due" if review else "work_in_progress", id=row["id"], ref=ref))
        except (ValueError, OSError, TypeError, AttributeError, KeyError):
            alerts.append(dict(code="incomplete", id=row["id"], ref=ref))


def _identity(row):
    return row["kind"], row["area"], row["id"]


def _context(rows, vocab, area, at, activity, entity, environment, execution, alerts, root):
    """Retire conflitos antes de aplicar filtros, relevância e paginação."""
    from rule_review import exemption
    live, groups, blocked, references = [], {}, set(), set()
    inherited_titles = {}
    # Não trate uma expressão livre desconhecida como evidência de exclusão.
    # O teste vale só para a consulta, nunca amplia a alçada de uma exceção.
    aliases = vocab.get("activities", {})
    word = normalize(activity or "")
    actions = {normalize(a) for r in rows if r.get("kind") == "policies"
               and isinstance(r.get("applies_to"), list) for a in r["applies_to"] if isinstance(a, str)}
    unknown = word and word not in aliases and word not in actions
    for row in rows:
        try:
            if not _live(row, area, at):
                continue
            action = None if unknown and row["kind"] == "policies" else activity
            fit = scope(row, vocab, action, entity, environment)
            # "Publicar agora" também pode ser uma implantação. Inclua obrigações de
            # deploy na prévia, sem trocar a atividade usada para verificar exceções.
            if (fit is False and row["kind"] == "policies" and area == "technology"
                    and word in {"publicar agora", "publique agora"}):
                fit = scope(row, vocab, "deploy", entity, environment)
            if fit is False:
                continue
            if fit is not True:
                alerts.append(dict(code="scope_missing", id=row["id"], fields=list(fit), path=row.get("path")))
                continue
            if row.get("review_at") and _date(row["review_at"]) <= at.date():
                alerts.append(dict(code="review_due", id=row["id"]))
            for notice in row.get("warnings", []):
                alerts.append(dict(code="warning", id=row["id"], message=notice))
            if row.get("work_refs"):
                _work_warnings(root, row, at, alerts)
            for field in ("conflicts", "conflicts_with", "conflict"):
                refs = row.get(field)
                if refs:
                    alerts.append(dict(code="conflict", id=row["id"], path=row.get("path")))
                    blocked.add(_identity(row))
                    for ref in (refs if isinstance(refs, list) else [refs]):
                        if isinstance(ref, str):
                            references.add(ref if "/" in ref else row["kind"]+"/"+ref)
            if row.get("kind") == "policies" and execution:
                grant = exemption(row, at, **execution, entity=entity, environment=environment,
                                  activity=activity, area=area)
                if grant:
                    alerts.append(dict(code="exception", id=row["id"], source=grant["source"], until=grant["until"]))
                    continue
            # Mesmo objeto normativo no recorte consultado. Coincidir apenas
            # o tema ou a reunião de origem não comprova conflito.
            subject = normalize(row.get("conflict_key") or row.get("subject") or row["title"])
            group = groups.setdefault((row["kind"], subject), {})
            group.setdefault(" ".join(row["text"].split()), []).append(_identity(row))
            origin = row.get("current")
            if (not row.get("subject") and not row.get("conflict_key") and isinstance(origin, str)
                    and origin.startswith("decisions/")):
                inherited_titles[_identity(row)] = origin
            live.append(row)
        except (ValueError, TypeError, AttributeError, KeyError, OSError, IndexError):
            alerts.append(dict(code="incomplete", path=row.get("path"), id=row.get("id")))
    for versions in groups.values():
        if len(versions) > 1:
            ids = sorted(i for values in versions.values() for i in values)
            # Efeitos da mesma escolha podem herdar o título dela sem
            # disciplinar o mesmo assunto. Uma chave explícita prevalece.
            origins = {inherited_titles.get(i) for i in ids}
            if len(origins) == 1 and None not in origins and len(set(ids)) == len(ids):
                continue
            blocked.update(ids)
            alerts.append(dict(code="conflict", ids=["/".join(i) for i in ids]))
    return [row for row in live if _identity(row) not in blocked
            and row["kind"]+"/"+row["id"] not in references
            and "/".join(_identity(row)) not in references]


def lookup(rows, vocabulary, domain, area, query, *, activity=None, topic=None, entity=None,
           relation=None, limit=4, at=None, environment=None, page=1, expand=None, root=None,
           agent=None, task=None, journey=None, issues=()):
    if not 1 <= limit <= 50 or page < 1:
        raise ValueError("Limite de 1 a 50 e página a partir de 1")
    area = area_id(area)
    now = instant(at) if isinstance(at, str) else at or datetime.now(timezone.utc)
    if now.utcoffset() is None:
        raise ValueError("Data sem fuso")
    required, matches, alerts = [], [], list(issues)
    relations = {relation} if relation else set()
    if root is not None and relation:
        from context_index import reference_paths
        try:
            aliases = reference_paths(root, relation)
            relations.update(aliases)
            relations.update(name.removeprefix(".agents/") for name in aliases)
        except (OSError, ValueError):
            alerts.append(dict(code="incomplete", source="context"))
    if root is not None and relation and domain != "context":
        parts = relation.replace("\\", "/").split("/")
        if (parts[:3] == [".agents", "memories", "analyses"] and len(parts) == 5
                and parts[3] in knowledge.DERIVED and parts[4].endswith(".json")):
            try:
                if knowledge.resolved_result(root, *parts[3:]) == "/".join(parts):
                    relations.update(f".agents/{base}/{parts[3]}/{parts[4]}" for base in ("memories", "records"))
            except (ValueError, OSError):
                alerts.append(dict(code="incomplete", source="analysis"))
    wanted = terms(query, vocabulary)
    filters = tags(dict(topics=[topic] if topic else [], entities=[entity] if entity else []), vocabulary)
    scanned = len(rows)
    if domain == "context":
        execution = (dict(agent=agent, task=task, journey=journey, root=root, work_cache={})
                     if agent and (task or journey) else None)
        rows = _context(rows, vocabulary, area, now, activity, entity, environment, execution, alerts, root)
    for row in rows:
        if row.get("kind") in knowledge.DERIVED:
            try:
                knowledge.validate_origin(root, row)
            except ValueError:
                alerts.append(dict(code="incomplete", path=row.get("path")))
                continue
        if domain == "context" and row.get("level") == "mandatory":
            required.append(_view(row, row["id"] == expand))
            continue
        if domain != "context" and area not in [row["area"], *row.get("areas", [])]:
            continue
        metadata = tags(row, vocabulary)
        labels = [row["id"], row["title"], *metadata["topics"], *metadata["entities"]]
        if domain == "context":
            labels.extend([row["text"], *row.get("scope_entities", []), *row.get("applies_to", [])])
        hits = wanted & terms(" ".join(labels), vocabulary) if wanted else set()
        selected = (not wanted or bool(hits)) and (not relation or any(
            isinstance(ref, str) and ref.replace("\\", "/") in relations
            for k in RELATIONS for ref in row.get(k, [])))
        if filters["topics"] and not set(filters["topics"]) <= set(metadata["topics"]):
            selected = False
        # Em contexto o filtro de entidade representa o escopo de atuação.
        # Etiquetas podem melhorar o ranking, mas não excluir uma regra geral.
        tagged = bool(filters["entities"] and set(filters["entities"]) <= set(metadata["entities"]))
        if filters["entities"] and not tagged and domain != "context":
            selected = False
        if expand:
            selected = row["id"] == expand
        if selected:
            matches.append(((-len(hits), not tagged, row["id"], row.get("path", "")), row))
        elif domain == "context" and row["kind"] == "policies" and row.get("level") == "default":
            alerts.append(dict(code="default", **_view(row)))
    start = (page - 1) * limit
    ranked = [row for _, row in sorted(matches, key=lambda x:x[0])]
    visible = ranked[start:start+limit]
    if domain == "context":
        for i, row in enumerate(ranked):
            if not start <= i < start + limit and row["kind"] == "policies" and row.get("level") == "default":
                alerts.append(dict(code="default", **_view(row)))
    result = dict(domain=domain, required=required, matches=[_view(r, bool(expand)) for r in visible],
                  coverage=dict(scanned=scanned, matched=len(matches), omitted=len(matches)-len(visible)))
    if start + limit < len(ranked):
        result["next_page"] = page + 1
    if domain == "context" or alerts:
        result["warnings"] = alerts
        result["coverage"]["partial"] = any(w["code"] in ("incomplete", "scope_missing", "conflict") for w in alerts)
    result["estimated_tokens"] = (len(json.dumps(result, ensure_ascii=False)) + 3) // 4
    return result


def query_records(root, domain, area, query, refresh=False, **filters):
    issues = []
    try:
        vocab = taxonomy(root)
    except (ValueError, OSError, KeyError, TypeError, AttributeError):
        return dict(domain=domain, required=[], matches=[], warnings=[dict(code="incomplete", source="taxonomy")],
                    coverage=dict(partial=True, scanned=0, matched=0, omitted=0), read=0)
    rows, reads = index(root, domain, refresh, issues=issues)
    return dict(lookup(rows, vocab, domain, area, query, root=root, issues=issues, **filters), read=reads)
