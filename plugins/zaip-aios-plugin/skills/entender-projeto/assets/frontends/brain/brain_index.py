"""Índice local do Brain para compor uma cópia HTML privada e independente."""
import json
import os
import posixpath
import re
import stat
from pathlib import Path
from urllib.parse import unquote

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
            r"|decisions/(?:business|technology|product|growth|finance|operations)"
            r"|context/(?:business|technology|product|growth|finance|operations)/(?:policies|facts|rules|knowledge))/[\w-]+\.json",
            path.as_posix()))
    return (path.suffix == ".md" or path == Path("context/product/design/tokens.css")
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
        return json.dumps(mask(json.loads(body)), indent=2, ensure_ascii=False)
    return PRIVATE.sub("[protegido]", body)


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


def index(root):
    def local_documents():
        for name, path in documents(root):
            try:
                yield name, "" if path.suffix == ".png" else read(path)
            except (OSError, UnicodeError, ValueError, AttributeError):
                continue
    return index_bodies(local_documents())


def index_bodies(entries):
    """Aplique as mesmas regras de nós e referências à cópia e às revisões Git."""
    files, nodes = [], []
    bodies, tasks, chats, decisions = {}, {}, {}, {}
    edges, relations = set(), set()
    task_files, records = {}, {}
    decision_ids = set()
    # Ler tarefas antes dos demais registros para classificar entregas sem área.
    for name, body in sorted(entries, key=lambda pair: not pair[0].endswith(".json")):
        path = Path(name)
        try:
            item = metadata(name, body, tasks)
        except (OSError, UnicodeError, ValueError, AttributeError):
            continue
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
            if not entry or (entry[1] != "-" and path.parent.name != "business"):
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
                    key = key.removeprefix(".agents/")
                    if key not in bodies and re.fullmatch(r"memories/decisions/[\w-]+\.json", key):
                        key = "decisions/" + Path(key).stem
                    if "/" not in key:
                        if field in ("supersedes", "amends", "complements", "derived_from", "superseded_by"):
                            key = "decisions/" + key
                        elif field in ("work_refs", "depends_on", "depende"):
                            key = "tasks/" + key
                    ids = records.get(key, ())
                    other = key if key in bodies else ids[0] if len(ids) == 1 else None
                    if other and other != name:
                        targets.add(other)
                        relations.add((name, other, field))
            if name.startswith(("decisions/", "memories/", "context/")) and path.parent.name != "tasks":
                # Text, co-occurrence in a meeting or a shared source never establish a causal edge.
                edges.update(tuple(sorted((name, target))) for target in targets)
                continue
        for href in re.findall(r"\]\(([^)#\n]+)", body):
            targets.add(posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(href))))
        targets.update(re.findall(r"\.agents/([\w./-]+\.(?:md|json))", body))
        for task in re.findall(r"\b[A-Z][A-Z0-9-]*-\d+\b", body):
            if task in tasks:
                targets.add(task_files[task])
        for chat in re.findall(r"^(?:Chat: )([a-f0-9-]+)", body, re.M):
            if chat in chats:
                targets.add(chats[chat])
        edges.update(tuple(sorted((name, target))) for target in targets
                     if target in bodies and target != name)
        for key in re.findall(r"\bDEC-(\d{3,})", body):
            if key in decisions:
                edges.add((name, decisions[key]))
    return dict(files=sorted(files, key=lambda f: f["path"]), nodes=nodes, links=sorted(edges),
                relations=sorted(relations))
