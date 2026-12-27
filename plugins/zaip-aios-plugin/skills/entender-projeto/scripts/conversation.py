"""Memória do projeto. O Markdown é um resumo e o índice local comprova os recibos."""
import argparse
from datetime import date
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
from authority import aprovador, conferir_memoria
from task_queue import no_analysis_fields
from task_queue import dated_path, markdown_path, AREAS, BACKLOG, atomic, emit, exclusive, identifier, local, nonempty, now, paths, strings

FORMAT = "zaip-conversation-2"
OPEN = "zaip-chat-aberto-1"
LEGACY = "zaip-conversation-1"
LIMIT = 4096
DIRECT_LIMIT = 1700
MISSING = "[Primeiro pedido indisponível na sessão.]"


def digest(data):
    return sha256(data).hexdigest()


def encoded(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()


def brief(text, limit):
    line = " ".join(text.split())
    data = line.encode()
    if len(data) <= limit:
        return line
    return data[:limit - 3].decode("utf8", "ignore").rstrip() + "…"


def checked(text, limit, field):
    if not nonempty(text):
        raise ValueError(f"Campo obrigatório: {field}")
    line = " ".join(text.split())
    if len(line.encode()) > limit:
        raise ValueError(f"Resuma {field} em até {limit} bytes UTF-8 e referencie a fonte.")
    return line


def header(data):
    start, line, end, body = data.decode("utf8").replace("\r\n", "\n").split("\n", 3)
    if start != "---" or end != "---":
        raise ValueError("Markdown incompatível. Original preservado.")
    return json.loads(line), body


def blank(key):
    return {"id": key, "registrada_em": now(), "area": "", "assunto": "", "pedido_hash": None,
            "sintese": "", "tasks": [], "entregaveis": [], "fontes": {}, "fila": {}, "recentes": []}


def chat_id(key):
    if identifier(key).casefold() == "readme":
        raise ValueError("ID reservado para o guia.")
    return key


def conversation_identity(path):
    if path.parent.name == "conversations":
        return path.parent, chat_id(path.stem)
    folder = path.parents[3]
    prefix = "_".join(path.relative_to(folder).parts[:3]) + "_"
    if folder.name != "conversations" or not path.stem.startswith(prefix):
        raise ValueError(f"Caminho de conversa inválido: {path}")
    return folder, chat_id(path.stem[len(prefix):])


FOLDERS = {"decisoes": "decisions", "entregas": "deliveries", "analises": "analyses"}
KINDS = {"decisoes": "Decisão", "entregas": "Entrega", "analises": "Análise"}


def milestone(state, kind, key, timestamp, text, task=None, *, area):
    identifier(key)
    items = state.setdefault("marcos", {}).setdefault(kind, {})
    # O arquivo é um recibo do primeiro registro. O estado vigente fica na fonte da entrega.
    if key not in items and any(existing.casefold() == key.casefold() for existing in items):
        raise ValueError(f"ID de marco com grafia ambígua: {key}")
    # A área é a do marco, mesmo quando o chat abrange vários assuntos.
    # Marcos antigos mantêm o formato original, sem inferir uma área atual.
    entry = items.setdefault(key, {"dia": timestamp[:10], "texto": brief(text, 600), "area": area})
    if task is not None:
        entry.setdefault("task", identifier(task))
    return kind, key, entry


def approval_folder(memory, task):
    """A fila pertence a Work. Marcos sem tarefa continuam com a história do chat."""
    return memory.parent / "work/approvals" if task else memory / "historical/milestones"


def milestone_file(chat, kind, key, entry):
    folder, owner = conversation_identity(chat)
    ids = [owner]
    if "task" in entry:
        ids.append(identifier(entry["task"]))
    ids.append(identifier(key))
    path = dated_path(folder.parent / FOLDERS[kind], entry["dia"], ".".join(ids))
    if kind == "decisoes":
        memory = folder.parent
        current = dated_path(approval_folder(memory, "task" in entry), entry["dia"], ".".join(ids))
        legacy = dated_path(memory / "receipts", entry["dia"], ".".join(ids))
        existing = [candidate for candidate in (current, legacy, path) if candidate.exists()]
        if len(existing) > 1:
            raise ValueError("Mais de uma cópia do marco. Confira a migração das autorizações.")
        path = existing[0] if existing else current
    area = f"\nArea: {entry['area']}" if "area" in entry else ""
    body = f"# {KINDS[kind]}\n\nChat: {owner}\nMarco: {key}{area}\n\n{entry['texto']}\n"
    return path, body.encode()


def sync_milestones(chat, items, write=False):
    for kind, key, entry in items:
        path, data = milestone_file(chat, kind, key, entry)
        if path.exists():
            if path.read_bytes().replace(b"\r\n", b"\n") != data:
                raise ValueError(f"Recibo de marco divergente: {path}")
        elif write:
            path.parent.mkdir(parents=True, exist_ok=True)
            atomic(path, data, create=True)


def all_milestones(state):
    return [(kind, key, entry) for kind, group in state.get("marcos", {}).items()
            for key, entry in group.items()]


def opening(key, timestamp):
    meta = {"formato": OPEN, "id": key, "registrada_em": timestamp}
    return b"---\n" + encoded(meta) + b"\n---\n# Conversa iniciada\n"


def start_conversation(root, key):
    from project_config import consultar
    with exclusive(root, BACKLOG):
        if not consultar(root)["ativo"]:
            return {"ativo": False}
        timestamp = now()
        folder = paths(root)["conversations"]
        path = markdown_path(folder, key, timestamp)
        created = not path.exists()
        if created:
            path.parent.mkdir(parents=True, exist_ok=True)
            atomic(path, opening(key, timestamp), create=True)
            from dashboard import refresh_project
            refresh_project(root)
        return {"id": key, "arquivo": path.relative_to(root).as_posix(), "criado": created}


def remember_request(state, request):
    if request is None or request == MISSING:
        return
    if not nonempty(request):
        raise ValueError("Primeiro pedido inválido.")
    value = digest(request.replace("\r\n", "\n").encode())
    if state["pedido_hash"] not in (None, value):
        raise ValueError("Primeiro pedido divergente. Confira o ID do chat.")
    state["pedido_hash"] = value


def event_data(event):
    proof = {"task": identifier(event["task"]), "tipo": event["tipo"],
             "sha256": digest(encoded(dict(sorted(event.items()))))}
    if "entregavel" in event:
        proof["entregavel"] = event["entregavel"]
    return proof


def add_event(state, event_id, event):
    identifier(event_id)
    proof = event_data(event)
    prev = state["fila"].get(event_id)
    if prev is not None:
        if prev != proof:
            raise ValueError("Evento da fila divergente.")
        return
    state["fila"][event_id] = proof
    for field, value in (("tasks", proof["task"]), ("entregaveis", proof.get("entregavel"))):
        if value and value not in state[field]:
            state[field].append(value)
    excerpt = brief(event["texto"], 250)
    state["recentes"] = (state["recentes"] + [f"- {proof['tipo']} · {proof['task']} — {excerpt}"])[-3:]


def legacy_state(key, data, meta, body):
    prefix = "## Primeiro pedido\n\n"
    if not body.startswith(prefix):
        raise ValueError("Primeiro pedido legado ilegível.")
    fence, _, rest = body[len(prefix):].partition("\n")
    if not re.fullmatch(r"`{3,}", fence):
        raise ValueError("Delimitador legado inválido.")
    request, end, content = rest.partition("\n" + fence + "\n\n")
    if not end:
        raise ValueError("Primeiro pedido legado incompleto.")
    state = blank(key)
    state.update(registrada_em=meta["registrada_em"], area=meta["area"], assunto=brief(meta["assunto"], 180),
                 tasks=list(meta["tasks"]), entregaveis=list(meta["entregaveis"]), legado=digest(data))
    remember_request(state, request)
    events = meta.get("fila", {})
    suffix = ("\n## Registros da fila\n\n" + "\n\n".join(
        f"### {e['tipo']} · {e['task']}\n\n{e['texto']}" for e in events.values()) + "\n") if events else ""
    if not content.endswith(suffix.replace("\r\n", "\n")):
        raise ValueError("Seção da fila legada alterada. Reconcilie antes de compactar.")
    content = content.removesuffix(suffix.replace("\r\n", "\n"))
    parts = []
    for title, budget in (("Resumo", 620), ("Decisões", 340), ("Retomada", 340)):
        match = re.search(r"^## " + title + r"\s*\n(.*?)(?=^## |\Z)", content, re.M | re.S)
        if match and match[1].strip():
            parts.append("## " + title + "\n\n" + brief(match[1], budget))
    state["sintese"] = "\n\n".join(parts)
    for eid, event in events.items():
        add_event(state, eid, event)
    return state


def directory(path):
    return local(path.parent / ".indices" / path.stem, True)


def markdown(state, slot, index_hash):
    meta = {k: state[k] for k in ("id", "registrada_em", "area", "assunto")}
    meta.update(formato=FORMAT, indice=slot, sha256=index_hash)
    body = [state["sintese"] or "## Resumo\n\n" + (state["assunto"] or "Conversa de trabalho.")]
    if state.get("diretos"):
        body.append("## Marcos recentes\n\n" + "\n".join(state["diretos"]))
    if state.get("retomada"):
        body.append("## Retomada atual\n\n" + state["retomada"])
    if state.get("contexto_pendente"):
        body.append("Contexto pendente · " + state["contexto_pendente"]["marco"])
    if state["tasks"]:
        body.append("Tasks recentes: " + ", ".join(state["tasks"][-3:]))
    if state["recentes"]:
        body.append("## Fila recente\n\n" + "\n".join(state["recentes"]))
    if "legado" in state:
        body.append(f"Original preservado em `.indices/{state['id']}/original.utf8`.")
    data = b"---\n" + encoded(meta) + b"\n---\n" + ("\n\n".join(body) + "\n").encode()
    if len(data) > LIMIT and state.get("diretos"):
        # Os textos dos marcos continuam disponíveis no índice e nos recibos.
        return markdown({**state, "diretos": state["diretos"][1:]}, slot, index_hash)
    if len(data) > LIMIT:
        raise ValueError(f"Resumo acima de {LIMIT} bytes UTF-8. Condense o texto e referencie a fonte.")
    return data


def load_state(path, data):
    _, key = conversation_identity(path)
    if data is None:
        return blank(key), None
    meta, body = header(data)
    if meta["id"] != key:
        raise ValueError("ID divergente na conversa.")
    if meta["formato"] == OPEN:
        if opening(key, meta["registrada_em"]) != data.replace(b"\r\n", b"\n"):
            raise ValueError("Registro inicial alterado. Confira o arquivo antes de atualizar.")
        state = blank(key)
        state["registrada_em"] = meta["registrada_em"]
        return state, None
    if meta["formato"] == LEGACY:
        return legacy_state(key, data, meta, body), None
    slot = meta.get("indice")
    if meta["formato"] != FORMAT or type(slot) is not int or slot not in (0, 1):
        raise ValueError("Formato de memória incompatível.")
    raw = local(directory(path) / f"{slot}.json").read_bytes()
    h = digest(raw)
    if h != meta["sha256"]:
        raise ValueError("Índice da memória diverge do resumo. Recupere o par de arquivos.")
    state = json.loads(raw)
    if state["id"] != key or markdown(state, slot, h) != data.replace(b"\r\n", b"\n"):
        raise ValueError("Resumo alterado. Reconcilie a edição antes de gravar.")
    return state, slot


def prepare(path, old, state, slot):
    raw = encoded(state)
    h = digest(raw)
    if slot is not None and header(old)[0]["sha256"] == h:
        return path, old, old, None, None
    target = 0 if slot is None else 1 - slot
    return path, old, markdown(state, target, h), (target, raw), old if old and slot is None and header(old)[0]["formato"] == LEGACY else None


def write_queue_event(path, old, data, index, backup, items=()):
    if (local(path).read_bytes() if path.exists() else None) != old:
        raise ValueError("A memória da conversa mudou. Releia antes de gravar.")
    sync_milestones(path, items)
    if index is None:
        sync_milestones(path, items, write=True)
        return
    folder = directory(path)
    folder.mkdir(parents=True, exist_ok=True)
    if backup is not None:
        original = local(folder / "original.utf8")
        if not original.exists():
            atomic(original, backup, create=True)
        if original.read_bytes() != backup:
            raise ValueError("Original legado divergente. Preserve as duas revisões.")
    slot, raw = index
    dest = local(folder / f"{slot}.json")
    atomic(dest, raw, create=not dest.exists())
    if dest.read_bytes() != raw:
        raise ValueError("Falha na verificação do índice de memória.")
    if (local(path).read_bytes() if path.exists() else None) != old:
        raise ValueError("A memória mudou durante a gravação do índice.")
    atomic(path, data, create=old is None)
    if local(path).read_bytes() != data:
        raise ValueError("Falha na verificação do resumo gravado.")
    sync_milestones(path, items, write=True)


def prepare_queue_event(folder, key, event_id, event, first_request):
    no_analysis_fields(event)
    timestamp = event.get("data") or now()
    path = markdown_path(folder, key, timestamp)
    old = path.read_bytes() if path.exists() else None
    state, slot = load_state(path, old)
    if old is None:
        state["registrada_em"] = timestamp
    if not state["area"]:
        state.update(area=event["area"], assunto=brief(event["assunto"], 180))
    remember_request(state, first_request)
    add_event(state, event_id, event)
    kind = "entregas" if event["tipo"] == "Entrega" else "decisoes"
    item = milestone(state, kind, event_id, timestamp, event["task"] + " · " + event["texto"],
                     task=event["task"], area=event["area"])
    return (*prepare(path, old, state, slot), [item])


def summarize(root, state, record):
    no_analysis_fields(record)
    area = record["area"]
    if area not in AREAS:
        raise ValueError("Área ausente no mapa.")
    topic = checked(record["assunto"], 180, "assunto")
    lines = ["## Resumo\n\n" + checked(record["resumo"], 700, "resumo")]
    tasks = record.get("tasks", [])
    if not strings(tasks):
        raise ValueError("Informe uma lista de IDs de tasks.")
    ids = []
    items = []
    timestamp = now()
    for item in record.get("decisoes", []):
        lines.append("Decisão — " + checked(item["texto"], 320, "decisão") + " (" + checked(item["por"], 160, "aprovação") + ")")
        key = item.get("id", digest(encoded([item["texto"], item["por"]]))[:24])
        receipt = lines[-1]
        if "ficha" in item:
            choice = checked(item["texto"] + " · escopo " + checked(item["escopo"], 120, "escopo"), 320, "texto")
            details = decision_details(item["ficha"])
            if details.get("substitui", "").casefold() == key.casefold():
                raise ValueError("A decisão substituída precisa de outro ID.")
            author = aprovador(item["por"], item.get("tipo_aprovador", "humano"),
                              item.get("delegacao"), item.get("situacao", "local"))
            receipt = decision_line(choice, details, author,
                                    checked(item["fonte"], 200, "fonte"), item.get("vigencia"))
            prior = state.get("marcos", {}).get("decisoes", {}).get(key)
            if prior and prior["texto"] != receipt:
                raise ValueError("Decisão já registrada com outro conteúdo. Vincule uma nova decisão.")
            lines[-1] = "Decisão — " + choice
        items.append(milestone(state, "decisoes", key, timestamp, receipt, area=area))
    for item in record.get("analises", []):
        conclusion = checked(item["conclusao"], 400, "conclusão")
        source = checked(item["fonte"], 200, "fonte")
        line = f"Análise — {conclusion} ({source})"
        lines.append(line)
        items.append(milestone(state, "analises", item["id"], timestamp, line, area=area))
    # Preserve entradas textuais do formato antigo durante uma nova síntese.
    # Nenhuma delas comprova por si só uma análise nem cria uma ficha.
    for line in state.get("sintese", "").split("\n\n"):
        if line.startswith(("observado — ", "inferido — ", "proposto — ")) and line not in lines:
            lines.append(line)
    for item in record.get("entregaveis", []):
        key = identifier(item["id"])
        if key in ids or item["estado"] not in ("entregue", "aprovado", "aguarda aprovação"):
            raise ValueError("ID repetido ou estado inválido no entregável.")
        ids.append(key)
        if ("arquivo" in item) and ("texto" in item):
            raise ValueError("Informe uma fonte ou um texto por entrega.")
        entry = f"{key} — {checked(item['titulo'], 160, 'título')} ({item['estado']})"
        if "arquivo" in item:
            dest = Path(item["arquivo"])
            if dest.anchor or ".." in dest.parts or not local(root / dest).is_file():
                raise ValueError("Informe um arquivo existente do projeto.")
            entry += " · " + dest.as_posix()
            state["fontes"][key] = dest.as_posix()
        else:
            state["fontes"].pop(key, None)
        lines.append(entry)
        items.append(milestone(state, "entregas", key, timestamp, entry, area=area))
    if nonempty(record.get("retomada")):
        lines.append("## Retomada\n\n" + checked(record["retomada"], 400, "retomada"))
    if len({(kind, key) for kind, key, _ in items}) != len(items):
        raise ValueError("ID repetido na mesma categoria de marco.")
    if not (items or nonempty(record.get("retomada"))):
        raise ValueError("Sem resultado durável. Consulta em leitura.")
    summary = "\n\n".join(lines)
    if len(summary.encode()) > DIRECT_LIMIT:
        raise ValueError(f"Condense a síntese em até {DIRECT_LIMIT} bytes. Agrupe resultados e referencie a fonte.")
    state["tasks"] = list(dict.fromkeys([*state["tasks"], *map(identifier, tasks)]))
    state["entregaveis"] = list(dict.fromkeys([*state["entregaveis"], *ids]))
    state.pop("diretos", None)
    state.pop("retomada", None)
    state.update(area=area, assunto=topic, sintese=summary)
    return items


def record_conversation(root, key, revision, record=None):
    from project_config import consultar
    with exclusive(root, BACKLOG):
        if record is not None and local(root / ".agents/zaip-aios/setup.json").exists() and not consultar(root)["ativo"]:
            return {"ativo": False}
        timestamp = now()
        path = markdown_path(paths(root)["conversations"], key, timestamp)
        old = path.read_bytes() if path.exists() else None
        if old is None and (revision or record is None):
            raise ValueError("Conversa ausente.")
        state, slot = load_state(path, old)
        if old is None:
            state["registrada_em"] = timestamp
        opened = old is not None and slot is None and header(old)[0]["formato"] == OPEN
        if opened and record is None:
            return {"id": key, "arquivo": path.relative_to(root).as_posix(), "revisao": digest(old), "bytes": len(old)}
        if record is not None:
            if state.get("contexto_pendente"):
                raise ValueError("Reconcilie a decisão de contexto pendente antes de consolidar.")
            if old is not None and not opened and {"tasks", "decisoes", "entregaveis"} - record.keys():
                raise ValueError("Envie a síntese consolidada com tasks, decisoes e entregaveis.")
            remember_request(state, record.get("primeiro_pedido"))
            items = summarize(root, state, record)
        else:
            items = all_milestones(state)
        plan = prepare(path, old, state, slot)
        if plan[2] != old and old is not None and revision != digest(old) and not (opened and revision is None):
            raise ValueError("Releia a conversa e use o SHA-256 vigente em --revisao.")
        write_queue_event(*plan, items)
        from dashboard import refresh_project
        refresh_project(root)
        return {"id": key, "arquivo": path.relative_to(root).as_posix(), "revisao": digest(plan[2]), "bytes": len(plan[2])}


def count_files(root, day):
    layout = paths(root)
    totals = {}
    for kind in ("conversations", *FOLDERS.values(), "prds", "specs", "tasks"):
        folder = layout[kind]
        if kind == "decisions":
            folder = approval_folder(root / ".agents/memories", False)
        ext = "json" if kind == "tasks" else "md"
        flat = sum(p.is_file() and p.name.casefold() != "readme.md" for p in folder.glob(f"*.{ext}"))
        pattern = f"[0-9]*/*/*/*.{ext}"
        if day is not None:
            parts = (str(day.year), str(day.month), str(day.day))
            pattern = "/".join(parts) + "/" + "_".join(parts) + f"_*.{ext}"
        dated = sum(p.is_file() for p in folder.glob(pattern))
        if kind == "decisions":
            work = approval_folder(root / ".agents/memories", True)
            approvals = sum(p.is_file() for p in work.glob(pattern))
            for legacy in ("receipts", "decisions"):
                for path in (root / ".agents/memories" / legacy).glob(pattern):
                    if path.is_file():
                        if path.stem.count(".") == 2:
                            approvals += 1
                        else:
                            dated += 1
            totals["approvals"] = {"quantidade":approvals, "sem_data_no_nome":0}
            totals["milestones"] = {"quantidade":dated, "sem_data_no_nome":flat}
            from knowledge import records
            count = sum(day is None or row.get("created_at", "")[:10] == day.isoformat()
                        for _,row in records(root, ["decisions"]))
            totals[kind] = {"quantidade":count,"sem_data_no_nome":0}
            continue
        totals[kind] = {"quantidade": dated + (flat if day is None else 0), "sem_data_no_nome": flat}
    return totals


def audit(root):
    layout = paths(root)
    report = {"limite_bytes_conversa": LIMIT, "conversas": 0, "somente_abertas": 0, "bytes": 0, "fora_do_limite": [],
              "legadas": [], "invalidas": [], "maior_md_por_area": {}}
    with exclusive(root, BACKLOG):
        for path in sorted(layout["conversations"].rglob("*.md")):
            if path.name.lower() == "readme.md":
                continue
            size = local(path).stat().st_size
            report["conversas"] += 1
            report["bytes"] += size
            if size > LIMIT:
                report["fora_do_limite"].append(path.name)
            try:
                data = path.read_bytes()
                state, slot = load_state(path, data)
                if state.get("contexto_pendente"):
                    raise ValueError("Decisão de contexto pendente.")
                for item in all_milestones(state):
                    file, expected = milestone_file(path, *item)
                    if file.read_bytes().replace(b"\r\n", b"\n") != expected:
                        raise ValueError(f"Recibo de marco divergente: {file}")
                if slot is not None and "legado" in state:
                    original = local(directory(path) / "original.utf8")
                    if digest(original.read_bytes()) != state["legado"]:
                        raise ValueError("Cópia da memória legada divergente.")
                if slot is None and header(data)[0]["formato"] == OPEN:
                    report["somente_abertas"] += 1
                elif slot is None:
                    report["legadas"].append({"id": path.stem, "bytes": size, "revisao": digest(data)})
            except (ValueError, OSError, KeyError, TypeError, AttributeError):
                report["invalidas"].append(path.name)
        from context_index import context_folders, markdown_sources
        folders = context_folders(layout)
        folders.update({layout[k]: k for k in ("prds","specs")})
        largest = {}
        for folder, area in folders.items():
            for path in markdown_sources(folder, folders):
                size = path.stat().st_size
                largest[area] = max(largest.get(area, (-1,"")), (size, path.relative_to(root).as_posix()))
        report["maior_md_por_area"] = {area: {"arquivo": name, "bytes": size}
                                       for area, (size,name) in largest.items()}
    return report


def situation(root, key, *, quick=False):
    """Consulta pontual sem criar arquivos, inclusive travas."""
    path = markdown_path(paths(root)["conversations"], key, now())
    if not path.exists():
        return {"id": key, "estado": "ausente"}
    if quick:
        # Só a prévia de retomada. Nunca confirma marcos, conclusão ou integridade da fila.
        with local(path).open("rb") as stream:
            data = stream.read(2 * LIMIT + 1)
        if len(data) > 2 * LIMIT:
            raise ValueError("Resumo grande. Use status sem --rapido.")
        meta, body = header(data)
        if meta["id"] != key or meta["formato"] not in (OPEN, LEGACY, FORMAT):
            raise ValueError("Cabeçalho incompatível com o chat solicitado.")
        return {"id": key, "estado": "prévia", "verificado": False,
                "arquivo": path.relative_to(root).as_posix(), "resumo": body.strip(),
                "aviso": "Para conferir índice e recibos use status sem --rapido."}
    data = path.read_bytes()
    state, slot = load_state(path, data)
    items = all_milestones(state)
    sync_milestones(path, items)
    missing = [k for kind, k, entry in items if not milestone_file(path, kind, k, entry)[0].exists()]
    if local(path).read_bytes() != data:
        raise ValueError("Conversa em atualização. Repita a consulta.")
    result = {"id": key, "estado": "registrada" if slot is not None else
              ("aberta" if header(data)[0]["formato"] == OPEN else "legada"),
              "arquivo": path.relative_to(root).as_posix(), "revisao": digest(data),
              "marcos": len(items), "area": state["area"], "assunto": state["assunto"],
              "retomada": state.get("retomada", ""), "tasks": state["tasks"][-3:]}
    if missing or state.get("contexto_pendente"):
        result.update(estado="pendente", recibos_ausentes=missing,
                      contexto_pendente=state.get("contexto_pendente"))
    return result


def decision_details(item):
    """A ficha aprovada complementa o texto, sem alterar o formato dos recibos antigos."""
    if not isinstance(item, dict) or set(item) - {"cenario", "motivo", "rever_se", "substitui"}:
        raise ValueError("Confira os campos da ficha de decisão.")
    fields = {k: checked(item.get(k), n, k) for k, n in
              (("cenario", 160), ("motivo", 160), ("rever_se", 120), ("substitui", 80))
              if k in item or k in ("cenario", "motivo")}
    if "substitui" in fields:
        identifier(fields["substitui"])
    return fields


def decision_line(summary, fields, author, source, validity=None):
    # A última linha contém todo o marco, inclusive as condições de revisão.
    if not re.fullmatch(r"[^·]+ · escopo [^·]+(?: · vigência [^·]+)?", summary):
        raise ValueError("Informe o escopo e reserve o separador · para os campos da ficha.")
    if validity is not None:
        validity = checked(validity, 60, "vigencia")
    if not source or not author:
        raise ValueError("A ficha requer escopo e fonte da aprovação.")
    for value in [*fields.values(), author, source, validity or ""]:
        if "·" in value:
            raise ValueError("O separador · é reservado na ficha.")
    line = summary + " · Cenário: " + fields["cenario"] + " · Motivo: " + fields["motivo"]
    for field, label in (("rever_se", "Rever se"), ("substitui", "Substitui")):
        if field in fields:
            line += " · " + label + ": " + fields[field]
    line += " · aprovação de " + author + " · Fonte: " + source
    if validity:
        line += " · vigência " + checked(validity, 60, "vigencia")
    return checked(line, 600, "ficha completa")


def decision_text(item):
    """A apresentação humana é derivada na leitura, sem outra cópia em disco."""
    head = " · ".join(item[key] for key in ("marco", "data", "area") if key in item)
    if "texto" in item:
        return head + "\n" + item["texto"]
    lines = [head, item["decisao"]]
    for field, label in (("escopo", "Onde se aplica"), ("cenario", "Contexto"),
                         ("motivo", "Por quê"), ("vigencia", "Vigência"),
                         ("rever_se", "Rever se"), ("substitui", "Substitui"),
                         ("aprovado_por", "Aprovação"), ("fonte", "Fonte"), ("chat", "Conversa")):
        if field in item:
            if field == "aprovado_por" and item.get("tipo_aprovador") == "agente":
                lines.append("Aprovação — Agente de IA: " + item[field])
                lines.append("Delegação — " + item["delegacao"])
                lines.append("Alçada — declarada no recibo. Confira o mandato vigente antes de agir.")
            else:
                lines.append(label + " — " + item[field])
    return "\n".join(lines)


def decision_sources(root, ref):
    """Confere apenas o marco indicado e o índice ativo do chat associado."""
    item = decision_receipt(root, ref, full=True)
    key = item["marco"]
    receipt = decision_path(root, ref)
    chat = receipt.stem.split("_", 3)[-1].rsplit(".", 1)[0]
    path = markdown_path(paths(root)["conversations"], chat_id(chat), now())
    if not path.exists():
        raise ValueError("Resumo de origem ausente. Confira a fonte antes de refatorar.")
    data = local(path).read_bytes()
    state, slot = load_state(path, data)
    entry = state.get("marcos", {}).get("decisoes", {}).get(key)
    if slot is None or not entry or "task" in entry:
        raise ValueError("O índice ativo não comprova este marco de decisão empresarial.")
    expected, body = milestone_file(path, "decisoes", key, entry)
    if receipt != expected or receipt.read_bytes().replace(b"\r\n", b"\n") != body:
        raise ValueError("Recibo divergente da memória da conversa.")
    if (local(path).read_bytes() != data or state.get("contexto_pendente")
            or decision_receipt(root, ref, full=True) != item):
        raise ValueError("Memória em atualização. Confira o chat antes de prosseguir.")
    return dict(registro=item, recibo=receipt.relative_to(root).as_posix(), chat=chat,
                arquivo=path.relative_to(root).as_posix(), revisao=digest(data),
                assunto=state.get("assunto", ""), sintese=state.get("sintese", ""),
                aviso="Resumo local do chat. Confira a fala original antes de atribuir aprovação.")


def decision_path(root, ref):
    """Resolva o caminho exato de um marco, inclusive referências anteriores à migração."""
    relative = Path(ref)
    prefix = approval_folder(Path(".agents/memories"), False)
    old = (Path(".agents/memories/decisions"), Path(".agents/memories/receipts"))
    if (relative.anchor or ".." in relative.parts or ":" in str(ref)
            or Path(*relative.parts[:-4]) not in (*old, prefix) or relative.suffix != ".md"):
        raise ValueError("Informe o caminho relativo de um recibo de decisão.")
    year, month, day = relative.parts[-4:-1]
    stamp = date(int(year), int(month), int(day)).isoformat()
    name = relative.stem.removeprefix("_".join([year, month, day]) + "_")
    if name.count(".") != 1:
        raise ValueError("Use uma decisão empresarial, sem o ID adicional de uma tarefa.")
    chat, key = name.split(".")
    ident = chat_id(chat) + "." + identifier(key)
    path = dated_path(root / Path(*relative.parts[:-4]), stamp, ident)
    if path != root / relative:
        raise ValueError("Recibo de decisão inválido.")
    if not path.exists() and any(relative.is_relative_to(p) for p in old):
        path = dated_path(root / prefix, stamp, ident)
    if path.stat().st_size > 2048:
        raise ValueError("Recibo de decisão inválido.")
    return path


def decision_receipt(root, ref, full=False):
    """Lê um recibo explícito. Não infere vigência nem procura substituições em outros chats."""
    path = decision_path(root, ref)
    chat, key = path.stem.split("_", 3)[-1].split(".")
    stamp = date(*map(int, path.parts[-4:-1])).isoformat()
    body = path.read_text("utf8")
    header_text, _, line = body.rstrip("\n").rpartition("\n\n")
    header_lines = header_text.splitlines()
    if (header_lines[:4] != ["# Decisão", "", "Chat: " + chat, "Marco: " + key]
            or not line or "\n" in line or len(header_lines) not in (4, 5)):
        raise ValueError("Confira o recibo e o marco de decisão.")
    result = dict(marco=key, data=stamp)
    if len(header_lines) == 5:
        area = header_lines[4].removeprefix("Area: ")
        if area not in AREAS:
            raise ValueError("Área da decisão desconhecida.")
        result["area"] = area
    choice, sep, detail = line.partition(" · Cenário: ")
    if not sep or " · Motivo: " not in detail or " · escopo " not in choice:
        return dict(result, formato="legado", texto=line)
    explanation, approval = detail.split(" · aprovação de ", 1)
    scenario, reason, *extra = explanation.split(" · ")
    author, source, *validity = approval.split(" · ")
    source = source.removeprefix("Fonte: ")
    action, scope = choice.split(" · escopo ", 1)
    scope, _, start = scope.partition(" · vigência ")
    fields = dict(cenario=scenario, motivo=reason.removeprefix("Motivo: "))
    for field in extra:
        label, value = field.split(": ", 1)
        fields[{"Rever se": "rever_se", "Substitui": "substitui"}[label]] = value
    effective = validity[0].removeprefix("vigência ") if validity else None
    if decision_line(choice, decision_details(fields), author, source, effective) != line:
        raise ValueError("Ficha de decisão inconsistente.")
    result.update(decisao=action, escopo=scope, **fields)
    if effective or start:
        result["vigencia"] = effective or start
    if full:
        result.update(chat=chat, aprovado_por=author, fonte=source)
        if author.startswith("Agente de IA: ") and " | " in author:
            name, ref = author.removeprefix("Agente de IA: ").split(" | ", 1)
            result.update(aprovado_por=name, tipo_aprovador="agente", delegacao=ref, alcada="declarada")
        elif author.startswith("Humano: "):
            result.update(aprovado_por=author.removeprefix("Humano: "), tipo_aprovador="humano")
    else:
        del result["cenario"]
    return result


def increment(root, args):
    from project_config import consultar
    from task_queue import context_change
    if not consultar(root)["ativo"]:
        return {"ativo": False}
    fields = getattr(args, "ficha", None)
    scope = getattr(args, "escopo", None)
    if fields is None and any(hasattr(args, k) for k in ("tipo_aprovador", "delegacao", "situacao")):
        raise ValueError("Use a ficha de decisão com escopo, cenário e motivo para indicar o decisor.")
    if fields is not None and args.tipo != "decisao":
        raise ValueError("Ficha exclusiva de decisão aprovada.")
    if args.tipo != "decisao" and (args.aprovado_por or args.contexto):
        raise ValueError("Apenas decisões confirmadas podem atualizar o contexto.")
    if args.arquivo and args.fonte:
        raise ValueError("Indique --arquivo ou --fonte, não ambos.")
    if args.tipo != "entrega" and args.arquivo:
        raise ValueError("--arquivo exige uma entrega.")
    if args.tipo != "retomada" and not args.area:
        raise ValueError("Informe --area conforme o mapa.")
    if args.contexto:
        if not all((args.anterior, args.vigencia, args.revisao_contexto, args.fonte)):
            raise ValueError("Informe --anterior, --vigencia, --revisao-contexto e --fonte.")
    elif any((args.anterior, args.vigencia if fields is None else None, args.revisao_contexto)):
        raise ValueError("Indique a fonte da área em --contexto.")
    summary = checked(args.resumo, 320, "resumo")
    source = checked(args.fonte, 200, "fonte") if args.fonte else ""
    if args.tipo == "analise" and not source:
        raise ValueError("Análise exige --fonte.")
    if args.tipo == "decisao":
        approver = checked(args.aprovado_por, 100, "aprovado-por")
        if fields is not None:
            if scope is not None:
                summary = checked(summary + " · escopo " + checked(scope, 120, "escopo"), 320, "resumo")
            fields = decision_details(fields)
            approver = aprovador(approver, getattr(args, "tipo_aprovador", "humano"),
                                  getattr(args, "delegacao", None), getattr(args, "situacao", "local"))
            decision = decision_line(summary, fields, approver, source, args.vigencia)
    preview = getattr(args, "prever_alcada", False)
    agent = getattr(args, "tipo_aprovador", "humano") == "agente"
    if preview and not agent:
        raise ValueError("A prévia de alçada exige uma decisão por agente com ficha.")
    if agent:
        # Vincular também o destino e o conteúdo anterior para impedir reaproveitar
        # o mesmo aval em outra fonte. Prévia sem escrita ou alteração do chat.
        name, ref = approver.removeprefix("Agente de IA: ").split(" | ", 1)
        mandate = dict(id=ref, agente=name, area=args.area, situacao=getattr(args, "situacao", "local"),
                       decisao_sha256=digest(encoded([decision, args.contexto, args.anterior, args.revisao_contexto])))
        if preview:
            return {"previa": mandate, "autoriza_efeitos": False}
    if args.arquivo:
        relative = Path(args.arquivo)
        if relative.anchor or ".." in relative.parts or ":" in str(relative) or not local(root / relative).is_file():
            raise ValueError("Informe um arquivo existente do projeto.")
        source = checked(relative.as_posix(), 200, "arquivo")
    payload = {k: v for k, v in vars(args).items() if k not in ("id", "marco", "revisao", "comando", "revisao_contexto")}
    fingerprint = digest(encoded(payload))
    event = identifier(args.marco or "M-" + fingerprint[:24])
    if fields and fields.get("substitui", "").casefold() == event.casefold():
        raise ValueError("A decisão substituída precisa de outro ID.")
    with exclusive(root, BACKLOG):
        if not consultar(root)["ativo"]:
            return {"ativo": False}
        layout = paths(root)
        stamp = now()
        path = markdown_path(layout["conversations"], args.id, stamp)
        old = path.read_bytes() if path.exists() else None
        state, slot = load_state(path, old)
        if args.revisao and (old is None or digest(old) != args.revisao):
            raise ValueError("Revisão divergente. Releia o resumo.")
        events = state.setdefault("incrementos", {})
        previous = events.get(event)
        if previous and previous != fingerprint:
            raise ValueError("ID já registrado com outro conteúdo. Use um novo marco.")
        pending = state.get("contexto_pendente")
        if pending and pending["marco"] != event:
            raise ValueError("Reconcilie primeiro a decisão " + pending["marco"])
        area = args.area or state["area"]
        if not area:
            raise ValueError("Informe --area no primeiro registro.")
        verified = None
        if agent and args.contexto and (not previous or pending):
            verified = conferir_memoria(local(layout["rules"] / "ceo-mandate.md"), mandate)
        if not previous:
            if any(k.casefold() == event.casefold() for k in events) or any(
                    k.casefold() == event.casefold() for _, k, _ in all_milestones(state)):
                raise ValueError("ID em uso. Escolha outro --marco.")
            if old is None:
                state["registrada_em"] = stamp
            state.update(area=area, assunto=brief(summary, 150))
            events[event] = fingerprint
            if args.tipo == "retomada":
                state["retomada"] = summary
            else:
                kind = {"decisao": "decisoes", "analise": "analises", "entrega": "entregas"}[args.tipo]
                text = summary
                if args.tipo == "decisao":
                    text += " · aprovação de " + approver
                if source:
                    text += " · " + source
                if args.contexto:
                    text += " · vigência " + checked(args.vigencia, 60, "vigencia")
                if fields is not None:
                    text = decision
                if len(text.encode()) > 600:
                    raise ValueError("Condense o marco para até 600 bytes, incluindo a fonte.")
                milestone(state, kind, event, stamp, text, area=area)
                if args.tipo == "entrega":
                    if event in state["entregaveis"]:
                        raise ValueError("Entrega já existente. Confira o ID.")
                    state["entregaveis"].append(event)
                    if args.arquivo:
                        state["fontes"][event] = source
                line = KINDS[kind] + " · " + brief(summary + " · " + event if fields else text, 240)
                state["diretos"] = (state.get("diretos", []) + [line])[-3:]
            if args.encerrar_retomada:
                state.pop("retomada", None)
        if args.contexto and (not previous or pending):
            change = {"arquivo": args.contexto, "revisao": args.revisao_contexto,
                      "anterior": args.anterior, "vigente": f"{summary} (Fonte: {source}. Vigência: {args.vigencia}.)"}
            target, new = context_change(layout, {"area": area}, change, pending and pending["sha256"])
            state["contexto_pendente"] = {"marco": event, "arquivo": args.contexto, "sha256": digest(new)}
        path.parent.mkdir(parents=True, exist_ok=True)
        plan = prepare(path, old, state, slot)
        items = [item for item in all_milestones(state) if item[1] == event]
        write_queue_event(*plan, items)
        if state.get("contexto_pendente"):
            if local(target).read_bytes() != new:
                if digest(target.read_bytes()) != args.revisao_contexto:
                    raise ValueError("Contexto alterado. Reconcilie a decisão pendente.")
                atomic(target, new)
            if local(target).read_bytes() != new:
                raise ValueError("Não foi possível confirmar o contexto.")
            state, slot = load_state(path, plan[2])
            del state["contexto_pendente"]
            write_queue_event(*prepare(path, plan[2], state, slot))
        raw = local(path).read_bytes()
        saved, _ = load_state(path, raw)
        if saved["incrementos"].get(event) != fingerprint:
            raise ValueError("Marco não confirmado.")
        result = {"id": args.id, "marco": event, "novo": not previous,
                  "arquivo": path.relative_to(root).as_posix(), "revisao": digest(raw)}
        if agent:
            result["alcada"] = "declarada"
            if verified:
                result.update(alcada="conferida", regra_sha256=verified)
        if items:
            receipt, expected = milestone_file(path, *items[0])
            if receipt.read_bytes().replace(b"\r\n", b"\n") != expected:
                raise ValueError("Recibo não confirmado.")
            result["recibo"] = receipt.relative_to(root).as_posix()
            from dashboard import refresh_project
            refresh_project(root)
        return result


def incremental_cli():
    from project_config import consultar
    cli = argparse.ArgumentParser(description="Registrar um marco ou conferir uma conversa sem alterar o projeto.")
    cli.add_argument("comando", choices=["status", "registrar", "decisao"])
    cli.add_argument("--id", default=os.environ.get("CODEX_THREAD_ID"))
    if sys.argv[1] == "decisao":
        cli.add_argument("--recibo", required=True)
        cli.add_argument("--fontes", action="store_true", help="Validar este marco no chat e incluir a síntese local.")
        cli.add_argument("--completa", action="store_true", help="Inclui cenário, fonte, aprovação e chat.")
        cli.add_argument("--humana", action="store_true", help="Apresenta a decisão completa em português.")
    if sys.argv[1] == "status":
        cli.add_argument("--rapido", action="store_true", help="Apenas o resumo, sem validar recibos.")
    if sys.argv[1] == "registrar":
        cli.add_argument("--tipo", choices=["decisao", "analise", "entrega", "retomada"], required=True)
        cli.add_argument("--area", choices=AREAS)
        cli.add_argument("--resumo", required=True)
        cli.add_argument("--marco", help="ID estável opcional. Sem ele, deriva dos dados enviados.")
        cli.add_argument("--fonte", help="Obrigatória em análises e mudanças de contexto.")
        cli.add_argument("--aprovado-por", help="Nome confirmado de quem decidiu, usuário ou agente.")
        cli.add_argument("--tipo-aprovador", choices=("humano", "agente"), default=argparse.SUPPRESS)
        cli.add_argument("--prever-alcada", action="store_true", default=argparse.SUPPRESS,
                         help="Mostrar campos do mandato sem gravar a decisão.")
        cli.add_argument("--delegacao", default=argparse.SUPPRESS, help="Referência ao mandato do agente.")
        cli.add_argument("--situacao", default=argparse.SUPPRESS, help="Use reservada para decisão humana exclusiva.")
        cli.add_argument("--arquivo", help="Caminho da entrega relativo ao projeto.")
        cli.add_argument("--revisao", help="SHA-256 esperado da conversa.")
        cli.add_argument("--encerrar-retomada", action="store_true")
        cli.add_argument("--contexto", help="Markdown da decisão, relativo à área. Só para mudança aprovada.")
        cli.add_argument("--anterior", help="Trecho único a substituir pela decisão.")
        cli.add_argument("--vigencia")
        for field in ("cenario", "motivo", "escopo", "rever-se", "substitui"):
            cli.add_argument("--" + field, default=argparse.SUPPRESS)
        cli.add_argument("--revisao-contexto", help="SHA-256 da fonte lida.")
    args = cli.parse_args()
    try:
        root = Path.cwd()
        if not consultar(root)["ativo"]:
            emit({"ativo": False})
            return
        if args.comando == "decisao":
            if args.fontes:
                if args.humana or args.completa:
                    cli.error("Use --fontes sem --completa ou --humana.")
                emit(decision_sources(root, args.recibo))
                return
            item = decision_receipt(root, args.recibo, args.completa or args.humana)
            print(decision_text(item) if args.humana else encoded(item).decode("utf8"))
            return
        chat_id(args.id)
        if args.comando == "status":
            emit(situation(root, args.id, quick=args.rapido))
        else:
            if args.tipo == "retomada" and args.encerrar_retomada:
                cli.error("Encerre a pendência junto com o próximo resultado.")
            details = {key: vars(args).pop(key) for key in ("cenario", "motivo", "rever_se", "substitui")
                       if hasattr(args, key)}
            if details or hasattr(args, "escopo"):
                args.escopo = checked(getattr(args, "escopo", None), 120, "escopo")
                args.ficha = decision_details(details)
            emit(increment(root, args))
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        cli.exit(1, f"Conversa: {exc}\n")


def main():
    if sys.argv[1:2] in (["status"], ["registrar"], ["decisao"]):
        return incremental_cli()
    cli = argparse.ArgumentParser(description=__doc__, epilog="Use registrar --help para gravar um marco ou status para conferir o chat.")
    cli.add_argument("--id", default=os.environ.get("CODEX_THREAD_ID"))
    cli.add_argument("--revisao", type=str.lower)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--iniciar", action="store_true", help="Criar uma vez o registro mínimo do chat.")
    mode.add_argument("--contar", action="store_true", help="Contar os registros pelos nomes de arquivo.")
    cli.add_argument("--data", type=date.fromisoformat, help="Data UTC no formato AAAA-MM-DD para --contar.")
    mode.add_argument("--auditar", action="store_true", help="Inventariar tamanhos e integridade em leitura.")
    mode.add_argument("--compactar", action="store_true", help="Converter um resumo legado pelo ID e revisão.")
    args = cli.parse_args()
    try:
        if args.data and not args.contar:
            cli.error("--data exige --contar.")
        if args.contar:
            emit(count_files(Path.cwd(), args.data))
        elif args.iniciar:
            emit(start_conversation(Path.cwd(), args.id))
        elif args.auditar:
            report = audit(Path.cwd())
            emit(report)
            if any(report[k] for k in ("legadas", "invalidas", "fora_do_limite")):
                raise SystemExit(2)
        else:
            emit(record_conversation(Path.cwd(), args.id, args.revisao, None if args.compactar else json.load(sys.stdin.buffer)))
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as exc:
        cli.exit(1, f"Conversa: {exc}\n")


if __name__ == "__main__":
    main()
