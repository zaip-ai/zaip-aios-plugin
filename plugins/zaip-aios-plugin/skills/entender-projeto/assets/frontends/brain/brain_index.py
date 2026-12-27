"""Índice local do Brain para compor uma cópia HTML privada e independente."""
import json
import os
import posixpath
import re
import stat
import unicodedata
from datetime import date, datetime
from hashlib import sha256
from pathlib import Path
from urllib.parse import unquote, urlsplit, parse_qs

SOURCE = Path(__file__).resolve().parents[1]
ROOTS = ("decisions", "context", "memories", "goals", "policies", "work")

# Projeção para navegação. Contextos gerais ficam em Business e contratos em Finanças.
AREAS = {
    "technology": "technology development architecture infrastructure data-engineering security integrations",
    "growth": "growth marketing sales channels data crm tracking",
    "product": "product design branding experience retention media prds specs",
    "finance": "finance governance legal compliance accounting contracts policies",
    "operations": "operations administration people customer-success support implementation documents goals",
    "business": "business general geral",
}
AREA = {name: key for key, names in AREAS.items() for name in names.split()}
CHAT_AREAS = set(AREA) - {"general", "geral", "policies", "goals", "prds", "specs"}
# Mesmo critério de propriedade de scripts/brain.py. Não redefinir uma DEC
# ao encontrá-la citada no título de uma matriz operacional.
ENTRY = re.compile(r"^(#{2,3}|-) (DEC-\d{3,}(?:/\d{3,})*) [·—] (.*)")
EVENT = re.compile(r"^([A-Z][A-Z0-9-]*-\d+) · (.*)", re.M)
PRIVATE = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)"
    r"|\b(?:password|senha|token|api[_-]?key|secret|authorization)['\"]?[ \t]*[:=][^\n]+"
    r"|(?:sk-[\w-]{20,}|gh[pousr]_[\w-]{20,}|github_pat_[\w-]{20,}|Bearer\s+[\w.=-]{10,})"
    r"|[a-z]+://[^/\s]+:[^/\s]+@",
    re.I | re.S,
)


def regular(path, directory=False):
    """Não atravessar links, junções do Windows nem arquivos com outros nomes."""
    try:
        info = path.lstat()
    except OSError:
        return False
    if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        return False
    if directory:
        return stat.S_ISDIR(info.st_mode)
    return stat.S_ISREG(info.st_mode) and info.st_nlink == 1


def allowed(name):
    return bool(name) and not name.startswith(".") and not name.endswith((" ", ".")) \
        and not re.search(r"[:\\/\x00]", name)


def supported(path):
    """Caminho relativo à raiz .agents, incluindo a seção."""
    # A autorização já é exibida na tarefa. O comprovante técnico não é outro nó.
    if path.is_relative_to("work/approvals"):
        return False
    if path.suffix == ".json":
        return bool(re.fullmatch(
            r"(?:(?:memories|work)/tasks|memories/(?:decisions|meetings|documents|insights|learnings|questions|analyses|deliveries|historical|conversations)"
            r"|memories/analyses/(?:insights|learnings|questions)"
            r"|decisions/(?:business|technology|product|growth|finance|operations)"
            r"|context/(?:business|technology|product|growth|finance|operations)/(?:policies|facts|rules|knowledge))/[\w-]+\.json",
            path.as_posix()))
    return (path.suffix == ".md" or path in (Path("context/product/design/tokens.css"),
                                             Path("context/product/knowledge/design/tokens.css"))
            or (path.is_relative_to("context/media") and path.suffix == ".png"))


def work_marker(root):
    folder = root / "work"
    path = folder / "layout.json"
    if not regular(folder, True) or not path.exists():
        return False
    if not regular(path):
        raise ValueError("Marcador de Work inválido")
    data = json.loads(path.read_bytes())
    if data.get("format") != "zaip-work" or data.get("version") != 1:
        raise ValueError("Versão incompatível de Work")
    return True


def documents(root):
    """Lista positiva. Não empacota controles internos nem o diretório .local."""
    if not regular(root, directory=True):
        return
    marked = work_marker(root)
    seen = {}
    for section in (("work", *ROOTS[:-1]) if marked else ROOTS):
        folder = root / section
        if not regular(folder, directory=True):
            continue
        for base, dirs, names in os.walk(folder):
            dirs[:] = sorted(d for d in dirs if allowed(d) and regular(Path(base) / d, True))
            for name in sorted(names):
                path = Path(base) / name
                if not allowed(name) or not regular(path):
                    continue
                if supported(path.relative_to(root)):
                    if path.suffix == ".json" and (section in ("decisions", "context")
                            or path.parent.name in ("tasks", "decisions")):
                        group = "decisions" if section == "decisions" else path.parent.name
                        group = {"rules":"policies", "knowledge":"facts"}.get(group, group)
                        key = (group, path.stem.casefold(), path.parent.parent.name if section == "context" else "")
                        previous = seen.setdefault(key, path)
                        if previous != path:
                            if json.loads(previous.read_bytes()) != json.loads(path.read_bytes()):
                                raise ValueError(f"Cópias divergentes para {group}/{path.stem}")
                            continue
                    yield path.relative_to(root).as_posix(), path


def read(path):
    return normalize_text(path, path.read_text(encoding="utf-8-sig"))


def normalize_text(path, body):
    """Aplique a mesma máscara e representação JSON à cópia e à versão em memória."""
    if path.suffix == ".json":
        def mask(value):
            if isinstance(value, dict):
                return {k: "[protegido]" if PRIVATE.search(f"{k}:x") else mask(v)
                        for k, v in value.items()}
            if isinstance(value, list):
                return [mask(v) for v in value]
            return PRIVATE.sub("[protegido]", value) if isinstance(value, str) else value
        if "analyses" in path.parts or "meetings" in path.parts:
            try:
                row = json.loads(body, object_pairs_hook=unique_fields)
                if not isinstance(row, dict):
                    raise ValueError("Objeto de análise inválido")
            except ValueError:
                # Do not embed unparsed JSON that may still contain private fields.
                row = {"unverified": True}
        else:
            row = json.loads(body)
        return json.dumps(mask(row), indent=2, ensure_ascii=False)
    return PRIVATE.sub("[protegido]", body)


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Chave JSON repetida")
    return fields


def queue_receipt(name, body):
    """Um ID citado no texto não basta para identificar um recibo da fila."""
    chat = re.search(r"^Chat: ([\w-]+)$", body, re.M)
    event = re.search(r"^Marco: ([\w-]+)$", body, re.M)
    if not chat or not event:
        return None
    content = body[event.end():].partition("\n\n")[2]
    # Marcos diretos vinculados depois da entrega preservam o texto original.
    # A identidade vem do caminho completo, conferido com o chat e o marco.
    if (name.startswith("memories/deliveries/") and body.startswith("# Entrega\n\nChat: ")
            and re.fullmatch(r"M-[0-9a-f]{24}", event[1]) and content.strip()):
        match = re.fullmatch(r"\d{4}_\d{1,2}_\d{1,2}_" + re.escape(chat[1])
                             + r"\.([a-zA-Z0-9][\w-]{0,79})\." + re.escape(event[1]), Path(name).stem)
        if match:
            return match[1]
    row = re.match(r"([a-zA-Z0-9][\w-]{0,79}) · (.+)", content)
    if not row:
        return None
    # Formatos da fila, data prefixada ou nome curto do acervo de demonstração.
    stem = Path(name).stem
    if stem == row[1] or stem.endswith(f"{chat[1]}.{row[1]}.{event[1]}"):
        return row[1]


def metadata(path, body, task_areas):
    parts = path.split("/")
    kind = "context"
    area = parts[0]
    heading = re.search(r"^# (.+)", body, re.M)
    title = heading[1] if heading else Path(path).stem
    if path.endswith(".json") and parts[1] != "tasks":
        row = json.loads(body)
        area = row.get("area") or (parts[1] if parts[0] == "context" else "operations")
        title = row.get("title") or title
        kind = "context" if parts[0] == "context" else "memory"
        if is_choice(path, row):
            kind = "decision"
        elif parts[0] == "decisions":
            raise ValueError("Decisão com identidade divergente")
        return dict(path=path, title=title[:180], area=AREA.get(area,"operations"), type=kind,
                    domain=parts[0], collection=parts[-2], businessArea=area)
    if area == "context":
        area = parts[1] if len(parts) > 2 else "business"
        if area == "documents":
            area = "contracts" if parts[2] == "contracts" else "business"
        if area in AREAS and path.endswith(".md"):
            # A coleção identifica o documento, não comprova aprovação nem vigência.
            explicit = len(parts) > 3 and parts[2] in ("rules", "knowledge")
            collection = parts[2] if explicit else (
                "rules" if path in ("context/technology/development/plugin-policy.md",
                                    "context/finance/governance/policies.md") else "knowledge")
            extra = dict(domain="context", collection=collection, businessArea=area)
            tail = parts[3:-1] if explicit else parts[2:-1]
            if tail and AREA.get(tail[0]) == area and tail[0] != area:
                extra["subarea"] = tail[0]
            return dict(path=path, title=title[:180], area=area, type=kind, **extra)
    elif area in ("memories","work"):
        # O caminho de uma proposta, uma ata ou um recibo não comprova aprovação.
        kind = "memory"
        area = parts[1]
        if path.endswith(".json"):
            task = json.loads(body)
            kind = "task"
            area = task.get("area", area)
            title = f"{Path(path).stem} · {task.get('escopo', 'Tarefa')}"
        elif parts[1] == "conversations" and body.startswith("---\n{"):
            header = json.loads(body.splitlines()[1])
            title = header.get("assunto") or title
            area = header.get("area", area)
        elif task_id := queue_receipt(path, body):
            kind = "memory"  # A aprovação do cartão não é decisão empresarial.
            title = next((line for line in body.splitlines() if line.startswith(task_id + " · ")),
                         body.split("\n\n", 2)[-1].strip().split("\n", 1)[0])
            area = task_areas.get(task_id, area)
        elif parts[1] == "decisions" and body.startswith("# Decisão\n\nChat: "):
            choice = body.rpartition("\n\n")[2].strip()
            if " · Cenário: " in choice and " · aprovação de " in choice:
                title = choice.partition(" · escopo ")[0]
        if field := re.search(r"^[AÁ]rea: ([\w-]+)", body, re.M):
            area = field[1]
    return dict(path=path, title=title[:180], area=AREA.get(area, "operations"), type=kind)


def is_choice(path, row):
    return (path.endswith(".json") and path.startswith(("decisions/", "memories/decisions/"))
            and row.get("kind") == "decisions" and row.get("id") == Path(path).stem
            and row.get("area") in AREAS and row.get("status") in ("approved", "rejected", "pending")
            and (path.startswith("memories/") or Path(path).parent.name == row["area"]))


def decision_approvals(row):
    """Uma aprovação pode aparecer tanto no cabeçalho quanto no histórico."""
    seen = set()
    for event in (row.get("history") or []) + [dict(action="approve", at=row.get("approved_at"),
                                                       by=row.get("approved_by"))]:
        if (isinstance(event, dict) and event.get("action") == "approve" and event.get("by")
                and event.get("at") and event["at"] not in seen):
            seen.add(event["at"])
            yield event


DERIVED = ("insights", "learnings", "questions")
EMBEDDED = set(("insight insights learning learnings lesson lessons aprendizado aprendizados aprendizagem "
                "aprendizagens licao licoes question questions pergunta perguntas questao questoes duvida duvidas").split())


def embedded_derivative(value, parent=""):
    if isinstance(value, list):
        return any(embedded_derivative(v) for v in value)
    if isinstance(value, dict):
        for key, child in value.items():
            if parent == "evidencias" and isinstance(child, str):
                continue
            plain = unicodedata.normalize("NFKD", key.strip().casefold())
            field = "".join(c for c in plain if not unicodedata.combining(c))
            if (field in EMBEDDED and child != []) or embedded_derivative(child, key):
                return True
    return False


def consistent_origin(row, source):
    if not source or embedded_derivative(row):
        return False
    for field in ("sources", "derived_from"):
        refs = row.get(field, [])
        if not isinstance(refs, list) or not all(isinstance(ref, str) for ref in refs):
            return False
        for ref in refs:
            raw = ref.strip().replace("\\", "/")
            if re.match(r"(?i)^https?://", raw):
                continue
            parts = raw.casefold().split("/")
            if not any(part.rstrip(" .") == "analyses" for part in parts):
                continue
            if ".." in parts:
                return False
            ref = posixpath.normpath(raw)
            if re.match(r"(?i)^\.agents/(?:memories|records)/analyses/", ref):
                if "memories/analyses/" + ref.split("/",3)[3] != source:
                    return False
            elif not re.match(r"(?i)^analyses/", ref) or ref.split("/",1)[1] != row["analysis_id"]:
                return False
    return True


def analysis_record(name, body):
    """Mirror knowledge.verify in standalone snapshots, including past revisions."""
    path = Path(name)
    try:
        row = json.loads(body, object_pairs_hook=unique_fields)
        if (not isinstance(row, dict) or type(row.get("version")) is not int or row["version"] != 1
                or row.get("id") != path.stem or row.get("kind") != path.parent.name
                or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", path.stem) or Path(path.stem).is_reserved()
                or row.get("area") not in AREAS or not isinstance(row.get("title"), str) or not row["title"].strip()):
            return None
        for field in ("topics", "entities", "related", "depends_on", "supersedes", "sources", "areas"):
            values = row.get(field, [])
            if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
                return None
        if set(row.get("areas", [])) - set(AREAS):
            return None
        return row
    except (TypeError, ValueError):
        return None


def brief(value, limit=2000):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= limit and "\0" not in value


def meeting_source(doc):
    """Check the archived minutes locally. Never follow the source URL."""
    if not doc:
        return False
    try:
        provider = doc["provider"]
        hosts = {"google": ("docs.google.com", "drive.google.com"), "onedrive": ("onedrive.live.com", "1drv.ms"),
                 "icloud": ("icloud.com", "www.icloud.com")}
        if (doc.get("mode") not in ("economic", "balanced", "complete") or not brief(doc["summary"], 5200)
                or len(doc["sources"]) != 1 or not isinstance(doc["previous_revisions"], list)):
            return False
        date.fromisoformat(doc["day"])
        datetime.fromisoformat(doc["updated_at"])
        revisions = [doc["revision"], *doc["previous_revisions"]]
        if (not all(brief(v,160) and v.strip()==v and "://" not in v for v in revisions)
                or len(set(revisions)) != len(revisions)):
            return False
        key = doc["sources"][0]
        url = urlsplit(key)
        host = url.hostname or ""
        if (url.scheme != "https" or not url.path.strip("/") or url.netloc != host or url.fragment
                or (host not in hosts[provider] and not (provider=="onedrive" and host.endswith(".sharepoint.com")))):
            return False
        if provider == "google":
            match = re.search(r"/(?:d|folders)/([A-Za-z0-9_-]+)(?:/|$)",url.path)
            key = match[1] if match else parse_qs(url.query).get("id",[key])[0]
        return doc["id"] == "MEET-" + sha256((provider+":"+key).encode()).hexdigest()[:24]
    except (ValueError,KeyError,TypeError):
        return False


def analysis_details(row, meetings):
    """Return projected metadata, or None for an unverified structured analysis."""
    if not any(k in row for k in ("inquiry", "meeting_id", "meeting_revision")):
        return {}
    for field in ("inquiry", "interpretation", "limits"):
        if not brief(row.get(field)):
            return None
    for field in ("sources", "evidence", "conclusions"):
        values = row.get(field)
        if not isinstance(values,list) or (not values and field != "conclusions") or not all(map(brief,values)):
            return None
    status = "completed" if row["conclusions"] else "inconclusive"
    if row.get("status",status) != status:
        return None
    info = dict(analysisStatus=status)
    key = row.get("meeting_id")
    for ref in row["sources"]:
        raw = ref.strip().replace("\\","/")
        if re.match(r"(?i)^https?://",raw):
            continue
        if any(p.rstrip(" .").casefold()=="meetings" for p in raw.split("/")):
            m = re.fullmatch(r"meetings/([\w-]+)",posixpath.normpath(raw),re.I)
            if not m or m[1]!=key or ".." in raw.split("/"):
                return None
    if "meeting_id" in row or "meeting_revision" in row:
        if not brief(key,80) or "meetings/"+key not in row["sources"] or key not in meetings:
            return None
        doc = meetings[key]
        rev = row.get("meeting_revision")
        if rev not in [doc["revision"], *doc["previous_revisions"]]:
            return None
        info.update(meetingOrigin="memories/meetings/"+key+".json", meetingRevision=rev,
                    meetingCurrent=doc["revision"])
    return info


def verified_learning(row, parent):
    if not parent.get("analysisStatus") or row["kind"] != "learnings":
        return True
    if parent["analysisStatus"] == "inconclusive" or not all(brief(row.get(k)) for k in ("result","scope","caveats")):
        return False
    plain = unicodedata.normalize("NFKD",row["result"].casefold())
    result = " ".join(re.findall(r"[a-z0-9]+","".join(c for c in plain if not unicodedata.combining(c))))
    return bool(result and result not in {"na","n a","pendente","a confirmar","inconclusivo","hipotese"}
                and not re.search(r"\b(sem resultado|nao demonstrad[oa]|resultado esperado|nao confirmad[oa])\b",result))


def analysis_sources(entries):
    """Index canonical IDs only. A second receipt is ambiguous even if malformed."""
    sources, details, meetings = {}, {}, {}
    for name, body in entries:
        if re.fullmatch(r"memories/meetings/[\w-]+\.json",name):
            doc = analysis_record(name,body)
            if meeting_source(doc):
                meetings[doc["id"]] = doc
    for name, body in entries:
        if not name.startswith("memories/analyses/"):
            continue
        path = Path(name)
        if path.suffix == ".json" and len(path.parts) == 3:
            row = analysis_record(name, body)
            if row and "analysis_id" not in row:
                info = analysis_details(row,meetings)
                if info is not None:
                    sources[path.stem] = name
                    details[name] = info
            continue
        m = re.fullmatch(r"memories/analyses/([0-9]{4})/([1-9][0-9]?)/([1-9][0-9]?)/\1_\2_\3_"
                         r"([A-Za-z0-9][A-Za-z0-9_-]{0,79})\.([A-Za-z0-9][A-Za-z0-9_-]{0,79})\.md", name)
        if not m:
            continue
        try:
            date(int(m[1]), int(m[2]), int(m[3]))
        except ValueError:
            continue
        key = m[4] + "." + m[5]
        header = f"# Análise\n\nChat: {m[4]}\nMarco: {m[5]}"
        report = r"(?:Análise — \S[^\n]* \(\S[^\n]*\)|\S[^\n]* · \S[^\n]*)"
        pattern = re.escape(header) + r"(?:\nArea: (" + "|".join(sorted(CHAT_AREAS)) + r"))?\n\n" + report + r"\n?"
        valid = m[4].casefold() != "readme" and not any(Path(v).is_reserved() for v in (m[4], m[5])) and re.fullmatch(pattern, body)
        sources[key] = name if valid and key not in sources else None
    return sources, details


def index(root):
    def local_documents():
        for name, path in documents(root):
            try:
                yield name, "" if path.suffix == ".png" else read(path)
            except (OSError, UnicodeError, ValueError, AttributeError):
                continue
    return index_bodies(local_documents())


def context_aliases(paths, inventory):
    """Reconheça apenas rotas inequívocas para arquivos presentes no índice."""
    candidates = {}
    for path in paths:
        parts = path.split("/")
        if (len(parts) < 4 or parts[0] != "context" or parts[1] not in AREAS
                or parts[2] not in ("knowledge", "rules") or not path.endswith((".md", ".css"))):
            continue
        owner, tail = parts[1], parts[3:]
        old = {"/".join(["context", owner, *tail])}
        if owner == "operations" and len(tail) == 1:
            prior = {"project-sources.md":"fontes-do-projeto.md", "team-setup.md":"configuracao-equipes.md"}
            if tail[0] in prior:
                old.update("context/operations/" + base + prior[tail[0]] for base in ("", "knowledge/"))
        if len(tail) > 1 and AREA.get(tail[0]) == owner:
            old.add("/".join(["context", *tail]))
            if tail[0] == "contracts":
                old.add("/".join(["context", "documents", *tail]))
        for name in old | {p.removeprefix("context/") for p in old}:
            if name.casefold() not in inventory:
                candidates.setdefault(name, set()).add(path)
    return {name:next(iter(values)) for name, values in sorted(candidates.items()) if len(values) == 1}


def index_bodies(entries):
    """Aplique as mesmas regras de nós e referências à cópia e às revisões Git."""
    files, nodes = [], []
    bodies, tasks, chats, decisions = {}, {}, {}, {}
    edges, relations = set(), set()
    task_files, records = {}, {}
    decision_ids = set()
    # Ler tarefas antes dos demais registros para classificar entregas sem área.
    ordered = sorted(entries, key=lambda pair: not pair[0].endswith(".json"))
    analyses, details = analysis_sources(ordered)
    for name, body in ordered:
        path = Path(name)
        source = None
        if name.startswith("memories/analyses/") and len(path.parts) == 3 and path.suffix == ".json" and path.stem not in analyses:
            files.append(dict(path=name, title=path.stem, area="operations", type="memory", unverified=True))
            continue
        if name.startswith("memories/") and (path.parts[1] in DERIVED or
                path.parts[1] == "analyses" and path.parts[2] in DERIVED):
            row = analysis_record(name, body) if len(path.parts) == 4 and path.suffix == ".json" else None
            if row and path.parts[1] == "analyses" and isinstance(row.get("analysis_id"), str):
                source = analyses.get(row["analysis_id"])
            if not consistent_origin(row, source) or not verified_learning(row, details.get(source,{})):
                # Keep the original file available for review without a node or inferred links.
                files.append(dict(path=name, title=path.stem, area="operations", type="memory", unverified=True))
                continue
        try:
            item = metadata(name, body, tasks)
        except (OSError, UnicodeError, ValueError, AttributeError):
            continue
        item.update(details.get(name,{}))
        if item.get("meetingOrigin"):
            meeting = item["meetingOrigin"]
            relations.add((name, meeting, "meeting_revision"))
            edges.add(tuple(sorted((name, meeting))))
        if source:
            item["analysisOrigin"] = source
            relations.add((name, source, "analysis_id"))
            edges.add(tuple(sorted((name, source))))
        bodies[name] = body
        files.append(item)
        nodes.append(dict(item, id=name, line=1))
        if name.endswith(".json"):
            group = "decisions" if name.startswith("decisions/") else path.parent.name
            for alias in {"rules": ("rules","policies"), "knowledge": ("knowledge","facts"),
                          "policies": ("rules","policies"), "facts": ("knowledge","facts")}.get(group, (group,)):
                records.setdefault(alias + "/" + path.stem, []).append(name)
            if item["type"] == "decision":
                decisions[path.stem] = name
            if path.parent.name == "tasks":
                tasks[path.stem] = item["area"]
                task_files[path.stem] = name
        if name.startswith("memories/") and name.endswith(".md"):
            group = path.parts[1]
            ref = re.sub(r"^\d{4}_\d{1,2}_\d{1,2}_", "", path.stem)
            if group == "conversations":
                chats[ref] = name
            if group != "decisions":
                # Recibos de aprovação da fila não são fontes de escolhas homônimas.
                records.setdefault(group + "/" + ref, []).append(name)
        if name.endswith(".json"):
            continue
        if not name.startswith("context/"):
            continue
        lines = body.splitlines()
        for number, line in enumerate(lines, 1):
            entry = ENTRY.match(line)
            if not entry or (entry[1] != "-" and path.parent.as_posix() not in (
                    "context/business", "context/business/knowledge", "context/business/rules")):
                continue
            key = entry[2]
            if key in decisions:
                edges.add((name, decisions[key]))
                continue
            if key in decision_ids:
                edges.add((name, key))
                continue
            decision_ids.add(key)
            # Store source boundaries, not a duplicate or truncated Markdown body.
            end = number
            heading = entry[1] != "-"
            while end < len(lines):
                following = lines[end]
                if heading:
                    if re.match(r"^#{1," + str(len(entry[1])) + r"}\s", following):
                        break
                elif following.strip() and not following.startswith(("  ", "\t")):
                    break
                end += 1
            while end > number and not lines[end - 1].strip():
                end -= 1
            nodes.append(dict(id=key, path=name, title=f"{key} · {entry[3]}",
                              area=item["area"], type="decision", line=number, endLine=end))
            edges.add((name, key))
            for number_id in key[4:].split("/"):
                decisions[number_id] = key

    # Preserve references in unchanged facts and Markdown after moving a derivative.
    # Never redirect a real old file, or point to a child without a verified origin.
    inventory = {name.casefold() for name, _ in ordered}
    aliases = context_aliases(bodies, inventory)
    for item in files:
        if not item.get("analysisOrigin"):
            continue
        path = item["path"]
        old = path.replace("memories/analyses/", "memories/", 1)
        if old.casefold() not in inventory:
            aliases[old] = path
            aliases[old.replace("memories/", "records/", 1)] = path

    def corrected(key):
        normalized = posixpath.normpath(key.strip().replace("\\", "/").split("#", 1)[0]).removeprefix(".agents/")
        if normalized in bodies:
            return normalized
        return aliases.get(normalized, key)

    # Arestas reais de referência e de pertencimento, sem vizinhos artificiais.
    for name, body in bodies.items():
        targets = set()
        if name.endswith(".json"):
            row = json.loads(body)
            for field in ("sources", "related", "current", "work_refs", "supersedes", "amends", "evidence",
                          "complements", "derived_from", "superseded_by", "depends_on", "depende"):
                values = row.get(field) or []
                for key in values if isinstance(values, list) else [values]:
                    if not isinstance(key, str):
                        continue
                    key = corrected(key.removeprefix(".agents/"))
                    if key not in bodies and re.fullmatch(r"memories/decisions/[\w-]+\.json", key):
                        key = "decisions/" + Path(key).stem
                    if "/" not in key:
                        if field in ("supersedes", "amends", "complements", "derived_from", "superseded_by"):
                            key = "decisions/" + key
                        elif field in ("work_refs", "depends_on", "depende"):
                            key = "tasks/" + key
                    ids = records.get(key, ())
                    other = key if key in bodies else ids[0] if len(ids) == 1 else None
                    if other == details.get(name,{}).get("meetingOrigin"):
                        continue  # The revision-specific edge already carries this source.
                    if other and other != name:
                        targets.add(other)
                        relations.add((name, other, field))
            if name.startswith(("decisions/", "memories/", "context/")) and Path(name).parent.name != "tasks":
                # Text, co-occurrence in a meeting or a shared source never establish a causal edge.
                edges.update(tuple(sorted((name, target))) for target in targets)
                continue
        for href in re.findall(r"\]\(([^)#\n]+)", body):
            href = unquote(href).replace("\\", "/")
            target = (href.removeprefix(".agents/") if href.startswith(".agents/") else
                      posixpath.normpath(posixpath.join(posixpath.dirname(name), href)))
            if target not in bodies and target not in aliases and name.startswith("context/"):
                # Links relativos de versões anteriores eram relativos ao diretório sem a coleção.
                original = re.sub(r"^(context/[^/]+)/(?:knowledge|rules)/", r"\1/", name)
                candidate = posixpath.normpath(posixpath.join(posixpath.dirname(original), href))
                if candidate in aliases or candidate in bodies:
                    target = candidate
            targets.add(target)
        targets.update(re.findall(r"\.agents/([\w./-]+\.(?:md|json|css))", body))
        for task in re.findall(r"\b[A-Z][A-Z0-9-]*-\d+\b", body):
            if task in tasks:
                targets.add(task_files[task])
        for chat in re.findall(r"^(?:Chat: )([a-f0-9-]+)", body, re.M):
            if chat in chats:
                targets.add(chats[chat])
        edges.update(tuple(sorted((name, target))) for target in map(corrected, targets)
                     if target in bodies and target != name)
        for key in re.findall(r"\bDEC-(\d{3,})", body):
            if key in decisions:
                edges.add((name, decisions[key]))
    return dict(files=sorted(files, key=lambda f: f["path"]), nodes=nodes, links=sorted(edges), aliases=aliases,
                relations=sorted(relations))
