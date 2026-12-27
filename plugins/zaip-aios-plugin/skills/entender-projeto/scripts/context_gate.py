"""Consulta de pré-execução em leitura. Nunca concede autorização nem executa a skill."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path


def options(parser):
    parser.add_argument("--area", action="append", help="Adicionar uma área do projeto. Pode repetir.")
    parser.add_argument("--activity", help="Atividade cadastrada ou sinônimo. Omita na dúvida.")
    parser.add_argument("--entity", help="ID da entidade afetada.")
    parser.add_argument("--environment", help="Ambiente afetado.")
    parser.add_argument("--assunto", help="Buscar também conhecimento sobre este assunto específico.")


def walk(folder):
    from task_queue import local
    if local(folder, True).exists():
        for path in sorted(folder.iterdir()):
            if path.is_dir():
                yield from walk(local(path, True))
            elif path.suffix.lower() in (".md", ".json"):
                yield local(path)


def inventory(root, areas, kind, digest):
    """Toda regra pode ser empresarial. Conhecimento fica restrito às áreas solicitadas."""
    from knowledge import AREAS, CONTEXT
    from search_records import project
    from context_index import source_stamp
    folders = AREAS if kind == "policies" else areas
    rows, docs = {}, []
    for area in folders:
        for collection in (CONTEXT[kind], kind):
            for path in walk(root / ".agents/context" / area / collection):
                key = path.relative_to(root).as_posix()
                stamp = source_stamp(path)
                if path.suffix.lower() == ".md":
                    if area not in areas:
                        continue
                    docs.append((area, path))
                    if kind == "policies":
                        digest.update(key.encode())
                        digest.update(sha256(path.read_bytes()).digest())
                else:
                    row, = project(path, kind, area, root=root)
                    identity = area, row["id"].casefold()
                    if identity in rows:
                        if row != {k:v for k,v in rows[identity].items() if k != "path"}:
                            raise ValueError("Conflito entre cópias")
                        continue
                    rows[identity] = row
                    digest.update(key.encode())
                    digest.update(json.dumps(row, sort_keys=True).encode())
                    row["path"] = key
                if stamp != source_stamp(path):
                    raise ValueError("Fonte em alteração")
    return list(rows.values()), docs


def knowledge_matches(root, areas, topic, vocabulary, filters, digest, warnings):
    from context_index import parse, source_stamp, search
    from search_records import lookup
    from retrieval import terms, tags, normalize
    rows, docs = inventory(root, areas, "facts", digest)
    # Compare metadados locais antes de abrir vínculos de Trabalho. Inclua o
    # grupo completo de cada assunto selecionado para manter a detecção de conflitos.
    wanted = terms(topic, vocabulary)
    if not wanted:
        raise ValueError("Assunto insuficiente")
    def subject(r):
        return normalize(r.get("conflict_key") or r.get("subject") or r["title"])
    selected = set()
    for r in rows:
        meta = tags(r, vocabulary)
        fields = [r["id"], r["title"], r.get("text", ""), *meta["topics"], *meta["entities"],
                  *r.get("applies_to", []), *r.get("scope_entities", [])]
        if wanted & terms(" ".join(fields), vocabulary):
            selected.add(subject(r))
    rows = [r for r in rows if subject(r) in selected]
    candidates = {}
    for area in areas:
        report = lookup(rows, vocabulary, "context", area, topic, limit=3, root=root, **filters)
        warnings.extend(report.get("warnings", []))
        for item in report["matches"]:
            candidates[item["path"]] = item["id"]
        if report["coverage"].get("omitted"):
            warnings.append({"code":"more_facts", "area":area})
    entries = {}
    for area, path in docs:
        key = path.relative_to(root).as_posix()
        stamp = source_stamp(path)
        item = parse(path, area, stamp)
        if stamp != source_stamp(path) or item.get("truncated") or item.get("skipped"):
            warnings.append({"code":"incomplete", "path":key})
        digest.update(key.encode())
        digest.update(str(item.get("digest")).encode())
        entries[key] = item
    for key, lines in search(entries, topic, 4):
        candidates[key] = lines
    if len(candidates) > 3:
        warnings.append({"code":"more_facts"})
    return dict(list(candidates.items())[:3])


def inspect(root, slug, profile, args):
    from task_queue import local
    from retrieval import area_id, taxonomy
    from search_records import _context, _identity
    from work_layout import document
    mode, default = profile
    setup = local(root / ".agents/zaip-aios/setup.json")
    if not setup.exists():
        return {"modo":mode, "estado":"sem_setup"}
    enabled = document(setup)["enabled"]
    if enabled is False:
        return {"modo":mode, "estado":"inativo"}
    if (enabled is not True or local(root / ".local/zaip-aios/decision-pending.json").exists()
            or local(root / ".agents/zaip-aios/context-migration.json").exists()
            or not local(root / ".agents/context", True).exists()):
        raise ValueError("Setup ou decisão pendente")
    areas = list(dict.fromkeys([*default, *(area_id(a) for a in args.area or [])]))
    vocabulary = taxonomy(root)
    when = datetime.now(timezone.utc)
    activity = args.activity
    filters = dict(activity=activity, entity=args.entity, environment=args.environment)
    digest = sha256(json.dumps([slug, mode, areas, filters, args.assunto, vocabulary], sort_keys=True).encode())
    rows, docs = inventory(root, areas, "policies", digest)
    notices, active = [], {}
    for area in areas:
        for row in _context(rows, vocabulary, area, when, activity, args.entity, args.environment,
                            None, notices, root):
            active[_identity(row)] = row
    result = dict(modo=mode, areas=areas)
    pending = {w.get("path") for w in notices if w["code"] == "scope_missing"}
    rules = []
    for r in rows:
        if _identity(r) in active or (r["path"] in pending and r.get("level") == "mandatory"):
            item = {k:r[k] for k in ("id","level","text","path")}
            if r["path"] in pending:
                item["confirmar"] = {k:r[k] for k in ("applies_to","scope_entities","environments") if r.get(k)}
            rules.append(item)
    if rules:
        result["regras"] = rules
    if docs:
        result["ler"] = [p.relative_to(root).as_posix() for _,p in docs]
    # Uma fonte textual não comprova aprovação. Confira no documento antes da ação.
    unresolved = any(w["code"] in ("scope_missing","conflict","incomplete") for w in notices)
    if args.assunto and mode in ("selective", "required") and not unresolved:
        if not args.assunto.strip():
            raise ValueError("Assunto vazio")
        result["knowledge"] = knowledge_matches(root, areas, args.assunto, vocabulary,
                                                filters, digest, notices)
    elif args.assunto and not unresolved:
        notices.append({"code":"usar_consulta_especifica"})
    if mode == "required" and not result.get("knowledge") and not unresolved:
        notices.append({"code":"confirmar_fonte", "opcao":"--assunto"})
    if notices:
        result["avisos"] = list({json.dumps(w,sort_keys=True):w for w in notices}.values())
    if notices or docs or result.get("knowledge"):
        result["estado"] = "conferir"
    if any(w["code"] in ("scope_missing","conflict","incomplete","confirmar_fonte") for w in notices):
        result["estado"] = "pendente"
    if active or notices or docs or args.assunto:
        result["revisao"] = digest.hexdigest()[:20]
    return result


def attach(plan, table, slug, args, root=None):
    """Usado nas leituras de busca, rota, coordenação e retomada."""
    try:
        report = inspect(root or Path.cwd(), slug, table[slug], args)
    except (OSError, KeyError, ValueError, TypeError, AttributeError, RecursionError, ImportError, IndexError):
        report = {"estado":"pendente","avisos":[{"code":"incomplete"}]}
    plan["consulta"] = report
    if report.get("estado") in ("pendente", "inativo", "sem_setup"):
        plan["autoriza_efeitos"] = False
        if "chamadas_planejadas" in plan:
            plan.update(execucao="chat", chamadas_planejadas=[])
