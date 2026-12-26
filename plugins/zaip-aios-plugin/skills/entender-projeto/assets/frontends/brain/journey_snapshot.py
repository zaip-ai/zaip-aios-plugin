"""Projeção das jornadas em uma única cópia offline, sem seguir citações ou ler conversas."""
from datetime import date, datetime
from hashlib import sha256
import json
from pathlib import Path
import re

from brain_index import normalize_text, queue_receipt, regular, is_choice, decision_approvals

INDEX = Path("memories/journeys/index.json")
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}")
KINDS = {"decision", "delivery", "correction", "release", "documentation"}


def text(value):
    return value.strip() if isinstance(value, str) else ""


def sequence(value):
    return value if isinstance(value, list) else []


def iso(value):
    value = text(value)
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return ""
    return value


def relative(value):
    path = text(value).replace("\\", "/").removeprefix(".agents/")
    if not path or ":" in path or any(not x or x.startswith(".") or x.endswith((" ", ".")) for x in path.split("/")):
        return ""
    return path


def distinct(pairs):
    values = {}
    for key, value in pairs:
        if key in values:
            raise ValueError("Campo ou ID duplicado no índice de jornadas.")
        values[key] = value
    return values


def empty(company, project):
    return dict(version=1, company=company, project=project, journeys=[], links={}, events=[], history=[])


def load(source):
    # Não importar ferramentas do cliente. O digest deve pertencer à mesma leitura do índice.
    from brain_index import work_marker
    marked = work_marker(source)
    indexes = []
    for section in (("work","memories") if marked else ("memories","work")):
        folder = source / section
        candidate = folder / "journeys/index.json"
        if regular(folder, True) and regular(candidate.parent, True) and regular(candidate):
            indexes.append(candidate)
        elif candidate.exists():
            raise ValueError("Índice de jornadas indireto.")
    if len(indexes)==2 and json.loads(indexes[0].read_bytes()) != json.loads(indexes[1].read_bytes()):
        raise ValueError("Índices divergentes")
    path = indexes[0] if indexes else source / INDEX
    for folder in (source, path.parent.parent, path.parent, path):
        try:
            folder.lstat()
        except FileNotFoundError:
            return empty("", source.parent.name), "absent"
        if not regular(folder, directory=folder != path):
            raise ValueError("Índice de jornadas em caminho indireto ou inválido.")
    raw = path.read_bytes()
    body = raw.decode("utf-8-sig")
    json.loads(body, object_pairs_hook=distinct)
    data = json.loads(normalize_text(path, body))
    if (not isinstance(data, dict) or data.get("version") != 1 or not text(data.get("project"))
            or not isinstance(data.get("company"), str) or not isinstance(data.get("links"), dict)
            or not all(isinstance(data.get(k), list) for k in ("journeys", "events", "history"))):
        raise ValueError("Índice de jornadas incompatível. Confira a versão e o projeto.")
    # A revisão continua sendo a do arquivo inteiro, inclusive dos marcos legados.
    data["events"] = [e for e in data["events"] if e.get("kind") not in ("rule", "update")]
    return data, sha256(raw).hexdigest()


def demo_index(contents):
    """Três projetos e duas frentes por objetivo da Oficina Aurora, todos fictícios."""
    from demo_data import PROJECTS
    index = empty("Oficina Aurora", "oficina-aurora")
    branches = [("Inscrição e vagas", "Comunicação e materiais"),
                ("Retirada e devolução", "Manutenção do acervo"),
                ("Agenda e temas", "Divulgação e participação")]
    for n, (_, name, objective) in enumerate(PROJECTS):
        keys = [f"DEMO-{n * 5 + j + 1:03d}" for j in range(5)]
        tasks = [json.loads(contents[f"memories/tasks/{key}.json"]) for key in keys]
        main = f"J-{n + 1}"
        for number, label, group in ((0, name, tasks), (1, branches[n][0], tasks[:2]), (2, branches[n][1], tasks[2:])):
            criteria = [t["criterios"][0] for t in group]
            index["journeys"].append(dict(
                id=f"{main}-{number}" if number else main, parent=main if number else None,
                name=label, area=group[0]["area"], state="active",
                objective=criteria[0] if number else objective, criteria=criteria,
                created=group[0]["criada_em"], updated=group[-1]["movimentos"][-1]["em"]))
        for j, key in enumerate(keys):
            branch = f"{main}-{1 if j < 2 else 2}"
            status = {"DEMO-014": "independent", "DEMO-015": "suggested"}.get(key, "confirmed")
            index["links"][key] = dict(journey=None if status == "independent" else main,
                                       subjourney=None if status == "independent" else branch, status=status,
                                       secondary=[], reason="Vínculo ilustrativo da Oficina Aurora.")
    return index


def validate(index):
    owners = {}
    for item in index["journeys"]:
        key = text(item.get("id"))
        if not ID.fullmatch(key) or key.casefold() in owners or not text(item.get("name")):
            raise ValueError("ID inválido, repetido ou sem nome no índice de jornadas.")
        owners[key.casefold()] = item
    nodes = {row["id"]: row for row in owners.values()}
    for node in nodes.values():
        parent = node.get("parent")
        if parent is not None and (parent not in nodes or nodes[parent].get("parent") is not None):
            raise ValueError("Subjornada sem jornada principal válida.")
        if parent and node.get("project", index["project"]) != nodes[parent].get("project", index["project"]):
            raise ValueError("Jornada e subjornada de projetos diferentes.")
    return nodes


def belongs(record, nodes, project, default):
    root, child = record.get("journey"), record.get("subjourney")
    return (root in nodes and not nodes[root].get("parent") and nodes[root].get("project", default) == project
            and (not child or (child in nodes and nodes[child].get("parent") == root)))


def work(path, task, index, nodes, warnings):
    key = task.get("id")
    if not ID.fullmatch(text(key)) or path not in (f"memories/tasks/{key}.json", f"work/tasks/{key}.json"):
        warnings.append(f"ID de tarefa divergente em {path}.")
        return
    company = text(task.get("empresa")) or text(task.get("company"))
    project = text(task.get("projeto")) or text(task.get("project")) or index["project"]
    if project != index["project"] or (company and index["company"] and company != index["company"]):
        warnings.append(f"{key} de outra empresa ou projeto. Vínculo não aplicado.")
        return
    title = text(task.get("escopo"))
    attempts = [a for a in sequence(task.get("tentativas")) if isinstance(a, dict)]
    attempt = attempts[-1] if attempts else {}
    state = text(task.get("estado"))
    history = [m for m in sequence(task.get("movimentos")) if isinstance(m, dict)]
    result = text(attempt.get("resultado")) or text(task.get("resultado"))
    evidence = attempt.get("evidencias") or task.get("evidencias") or {}
    items = ([f"{criterion} · {proof}" for criterion, proof in evidence.items() if text(proof)]
             if isinstance(evidence, dict) else [text(v) for v in sequence(evidence) if text(v)])
    references = list(dict.fromkeys(x for r in sequence(attempt.get("referencias")) if (x := relative(r))))
    started = (iso(attempt.get("inicio")) or any(m.get("estado") == "Em execução" and iso(m.get("em")) for m in history))
    planned = state in ("Rascunho", "Backlog", "Pronto")
    if not title or state == "Cancelado" or not (started or result or items or planned):
        return
    created = iso(task.get("criada_em")) or iso(attempt.get("inicio"))
    updated = (iso(attempt.get("fim")) or next((iso(m.get("em")) for m in reversed(history)
                                                if iso(m.get("em"))), "") or iso(attempt.get("inicio")) or created)
    link = index["links"].get(key, {})
    status = link.get("status", "unassigned")
    if (status not in ("confirmed", "suggested", "independent", "unassigned")
            or (status in ("confirmed", "suggested") and not belongs(link, nodes, project, index["project"]))):
        warnings.append(f"{key} precisa de revisão do projeto ou do vínculo.")
        link, status = {}, "unassigned"
    if planned and status != "confirmed":
        return
    if status in ("independent", "unassigned"):
        link = {"reason": link.get("reason")}
    # Referências externas são rótulos. Não abrir outro projeto nem somar seus marcos.
    secondary = []
    for value in sequence(link.get("secondary")):
        parts = text(value).split("/")
        if ((len(parts) == 2 and all(ID.fullmatch(part) for part in parts))
                or (value in nodes and nodes[value].get("project", index["project"]) == project)):
            secondary.append(value)
    def notes(*keys, historical=False):
        found = []
        # Aprendizados sobrevivem à retomada. Uma pendência antiga pode já ter sido resolvida.
        for source in [task, *(attempts if historical else [attempt])]:
            for name in keys:
                value = source.get(name)
                for line in value if isinstance(value, list) else [value]:
                    if text(line) and text(line) not in found:
                        found.append(text(line))
        return found

    return dict(id=key, title=title, planned=planned, objective=text(task.get("objetivo")) or text(task.get("objective")),
                area=text(task.get("area")), state=state, created=created, updated=updated,
                completed=iso(attempt.get("fim")) or next(
                    (iso(m.get("em")) for m in reversed(history) if m.get("estado") == "Concluído"), ""),
                company=company or index["company"], agent=text(attempt.get("executor")) or text(task.get("executor")), evidence=items,
                references=references, source=path, project=project, journey=link.get("journey"),
                subjourney=link.get("subjourney"), status=status, secondary=secondary,
                reason=text(link.get("reason")), criteria=[text(x) for x in sequence(task.get("criterios")) if text(x)],
                lessons=notes("lessons", "learnings", "aprendizados", "aprendizado", historical=True),
                blockers=notes("blockers", "bloqueios", "bloqueio") or ([result] if result and state == "Bloqueado" else []),
                pending=notes("pending", "pendencias", "pendencia"),
                nextSteps=notes("nextSteps", "proximos_passos", "proximo"),
                result=result)


def receipt_date(path):
    # A fila usa ano/mês/dia sem preenchimento. Aceite também nomes legados com zeros.
    match = re.search(r"(?:^|/)(\d{4})[/_](\d{1,2})[/_](\d{1,2})[/_]", path)
    if match:
        try:
            return date(*map(int, match.groups())).isoformat()
        except ValueError:
            pass
    return ""


def receipt(path, body):
    if not path.startswith(("memories/decisions/", "memories/deliveries/")) or not path.endswith(".md"):
        return
    chat = re.search(r"^Chat: ([\w-]+)$", body, re.M)
    mark = re.search(r"^Marco: ([\w-]+)$", body, re.M)
    area = re.search(r"^[AÁ]rea: ([\w-]+)$", body, re.M)
    if not chat or not mark:
        return
    title = body[mark.end():].partition("\n\n")[2].strip()
    if not title or queue_receipt(path, body):
        return
    kind = "decision" if path.startswith("memories/decisions/") else "delivery"
    if kind == "decision" and not re.search(r" · aprovação de \S", title):
        return
    label = title.splitlines()[0]
    if kind == "decision" and " · Cenário: " in label:
        label = label.partition(" · Cenário: ")[0]
    return dict(id=f"{chat[1]}:{mark[1]}", kind=kind, title=label, source=path,
                date=receipt_date(path), area=area[1] if area else "",
                agent="", evidence=[title], task=None, journey=None, subjourney=None)


def snapshot(data, contents, source, *, demo=False):
    """Trabalho documentado. Não percorre arestas, dependências nem arquivos citados."""
    index, revision = (demo_index(contents), "absent") if demo else load(source)
    nodes = validate(index)
    index["revision"] = revision
    warnings, tasks, milestones, receipts = [], {}, {}, {}
    for path, body in sorted(contents.items()):
        if path.startswith(("memories/tasks/","work/tasks/")) and path.endswith(".json"):
            task = json.loads(body)
            if demo:
                # Os três módulos da oficina pertencem ao mesmo projeto de demonstração.
                task["projeto"] = index["project"]
            row = work(path, task, index, nodes, warnings)
            if row:
                tasks[row["id"]] = row
        elif path.endswith(".json") and path.startswith(("decisions/", "memories/decisions/")):
            decision = json.loads(body)
            if not is_choice(path, decision):
                continue
            for approval in decision_approvals(decision):
                target = nodes.get(text(decision.get("journey")))
                child = nodes.get(text(decision.get("subjourney")))
                if target and target.get("parent"):
                    child, target = target, nodes.get(target["parent"])
                parent = target["id"] if target else None
                sub = child["id"] if child and parent and child.get("parent") == parent else None
                ref = f"decision:{decision['id']}:{approval['at']}"
                milestones["decision", ref] = dict(id=ref, kind="decision", title=text(decision.get("title")),
                    date=iso(approval["at"]), source=path, area=decision["area"], project=index["project"],
                    task=None, journey=parent, subjourney=sub, agent=text(approval["by"]), evidence=[path])
        elif path.endswith(".md") and path.startswith(("memories/decisions/", "memories/deliveries/")):
            if key := queue_receipt(path, body):
                receipts[path] = key
            elif record := receipt(path, body):
                record.update(project=index["project"])
                milestones.setdefault(("receipt", record["id"]), record)
    for row in tasks.values():
        if row["state"] != "Concluído" or not (row["result"] or row["evidence"]):
            continue
        key = row["id"]
        linked = row["status"] == "confirmed"
        milestones["delivery", key] = dict(
            id=f"delivery:{key}", task=key, kind="delivery", title=row["result"] or row["title"],
            source=row["source"], date=row["completed"], agent=row["agent"], evidence=row["evidence"],
            journey=row["journey"] if linked else None, subjourney=row["subjourney"] if linked else None,
            project=row["project"], area=row["area"])
    for key in index["links"]:
        if key not in tasks:
            warnings.append(f"{key} sem trabalho verificável nesta cópia.")
    receipt_ids = {row["source"]: key for key, row in milestones.items() if key[0] == "receipt"}
    used, signatures = set(), set()
    for event in index["events"]:
        event_id = text(event.get("id"))
        kind = event.get("kind")
        target = nodes.get(event.get("journey"), {})
        project = target.get("project", index["project"])
        if (not ID.fullmatch(event_id) or event_id.casefold() in used or kind not in KINDS
                or not text(event.get("title")) or not iso(event.get("date"))
                or not belongs(event, nodes, project, index["project"])):
            warnings.append("Marco sem identidade, data ou vínculo válido. Confira o índice.")
            continue
        used.add(event_id.casefold())
        ref = text(event.get("source"))
        path = relative(ref)
        if ref.startswith("id:") and ID.fullmatch(ref[3:]):
            task = tasks.get(ref[3:])
            path = task["source"] if task else ref
        if not path or path.startswith("memories/conversations/") or (
                path.startswith("memories/analyses/") and kind != "delivery"):
            warnings.append(f"{event_id} sem fonte adequada para um marco de trabalho.")
            continue
        if path in receipts and path.startswith("memories/decisions/"):
            warnings.append(f"{event_id} aponta para aprovação do cartão, sem decisão empresarial.")
            continue
        if kind == "decision" and path.startswith(("decisions/","memories/decisions/")) and path.endswith(".json"):
            # A jornada pode repetir o marco. Só o registro da escolha comprova a aprovação.
            matches = [m for m in milestones.values() if m["source"] == path and m["kind"] == "decision"]
            if len(matches) == 1 and not matches[0].get("journey"):
                matches[0].update(journey=event["journey"], subjourney=event.get("subjourney"))
            elif not matches:
                warnings.append(f"{event_id} sem aprovação de decisão comprovada.")
            continue
        task_id = receipts.get(path)
        if path.startswith(("memories/tasks/","work/tasks/")) and path.endswith(".json"):
            task_id = Path(path).stem
        task = tasks.get(task_id)
        if task_id and (not task or task["project"] != project):
            warnings.append(f"{event_id} sem tarefa no projeto informado.")
            continue
        if task and kind == "delivery":
            # O cartão e seu recibo descrevem a mesma conclusão. Preservar a evidência da fila.
            if ("delivery", task_id) not in milestones:
                warnings.append(f"{event_id} sem conclusão da tarefa.")
            continue
        # A tarefa é uma fonte, não o destino do marco. A jornada explícita é estável
        # inclusive após um ajuste do vínculo do cartão ou uma mudança de subjornada.
        if task and (task["status"] != "confirmed" or task["journey"] != event["journey"]
                     or task["subjourney"] != event.get("subjourney")):
            warnings.append(f"{event_id} preservado na jornada indicada. {task_id} é apenas a fonte.")
        signature = (event["journey"], event.get("subjourney"), kind, path, event["title"].strip())
        if signature in signatures:
            continue
        signatures.add(signature)
        key = receipt_ids.get(path, ("event", event_id))
        previous = milestones.get(key, {})
        if path.startswith("memories/decisions/") and not previous:
            warnings.append(f"{event_id} sem aprovação de decisão comprovada.")
            continue
        milestones[key] = dict(
            id=event_id, kind=kind, title=event["title"], source=path, date=event["date"], task=None,
            sourceTask=task_id,
            agent=text(event.get("agent")) or (task["agent"] if task else ""),
            evidence=previous.get("evidence") or [ref], area=previous.get("area") or target.get("area", ""),
            project=project, journey=event["journey"], subjourney=event.get("subjourney"))
    for key, record in list(milestones.items()):
        if not record["date"]:
            warnings.append(f"{record['id']} sem data válida. Confira a fonte do marco.")
            del milestones[key]
    data.update(journeyIndex=index, journeyRevision=revision,
                journeyWork=dict(tasks=list(tasks.values()), warnings=warnings,
                                 milestones=sorted(milestones.values(), key=lambda r: (r["date"], r["id"]))))
    return data
