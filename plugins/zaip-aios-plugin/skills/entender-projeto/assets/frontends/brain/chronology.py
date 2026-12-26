"""Primeira evidência dos nós atuais e diferenças históricas sem textos antigos."""
from datetime import datetime
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
import subprocess

from brain_index import queue_receipt, ROOTS, SOURCE, allowed, documents, index_bodies, normalize_text, read, supported
from change_history import Changes
from brain_index import is_choice, decision_approvals


def local(value):
    """A linha do tempo usa o relógio local da máquina que gerou o HTML."""
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if stamp.tzinfo:
            return stamp.astimezone().replace(tzinfo=None).isoformat(timespec="seconds")
    except (TypeError, ValueError, AttributeError, OverflowError):
        pass


def git(*args, input_data=None):
    # Offline mesmo em clones parciais. Nunca gravar o histórico no disco.
    return subprocess.run(
        ["git", "--no-pager", *args], cwd=SOURCE.parent, input=input_data,
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True, timeout=40,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0"},
    ).stdout


def history(visible):
    """Dois processos Git. Primeiro os deltas, depois os blobs dos caminhos vigentes."""
    try:
        log = git("log", "--first-parent", "--reverse", "--raw", "-z", "--no-renames",
                  "--no-abbrev", "--format=COMMIT,%H,%cI", "--", *(".agents/" + root for root in ROOTS))
        changes = []
        oids = set()
        fields = iter(log.split(b"\0"))
        for field in fields:
            if field.startswith(b"COMMIT,"):
                _, sha, date = field.decode().split(",")
                changes.append((local(date), sha[:10], {}))
            elif field.lstrip().startswith(b":"):
                path = next(fields).decode("utf-8", "replace").removeprefix(".agents/")
                parts = path.split("/")
                if (parts[0] not in ROOTS or not all(map(allowed, parts))
                        or not supported(Path(path))):
                    continue
                _, mode, _, oid, _ = field.split()
                if mode not in (b"100644", b"100755"):
                    changes[-1][2][path] = None
                    continue
                # Os arquivos ausentes ficam apenas no inventário por ID opaco.
                # Nunca leia seus blobs, nem mesmo em memória.
                if path in visible:
                    oids.add(oid)
                changes[-1][2][path] = oid
        stream = BytesIO(git("cat-file", "--batch", input_data=b"\n".join(sorted(oids)) + b"\n")
                         if oids else b"")
        blobs = {}
        while header := stream.readline():
            oid, kind, length = header.split()
            if kind != b"blob":
                return
            blobs[oid] = stream.read(int(length))
            stream.read(1)
        if blobs.keys() != oids:
            return
    except (OSError, subprocess.SubprocessError, ValueError, StopIteration):
        return

    working = {}
    for at, ref, delta in changes:
        for path, oid in delta.items():
            if oid is None:
                working.pop(path, None)
            elif path not in visible:
                working[path] = oid.decode()
            elif path.endswith(".png"):
                working[path] = sha256(blobs[oid]).hexdigest()
            else:
                body = blobs[oid].decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
                try:
                    body = normalize_text(Path(path), body)
                except ValueError:
                    # Assim como no índice atual, ignore tarefas JSON ilegíveis.
                    working.pop(path, None)
                    continue
                if path.startswith("context/business/"):
                    # Antes da consolidação, parte das definições ocupava linhas de tabela.
                    body = re.sub(r"(?m)^\| (DEC-\d{3,}) \| (.+?) \|\s*$", r"- \1 — \2", body)
                working[path] = body
        if at and delta:
            yield at, ref, working.copy()


def revisions(contents, mark, event, connect, now):
    changes = Changes(contents)
    for at, ref, version in history(contents):
        if at > now:
            continue
        # Um destino ausente ainda pode ser citado por um documento vigente.
        # Use somente um marcador para reconhecer a referência no índice antigo.
        graph = index_bodies((path, body if path in contents else "{}")
                             for path, body in version.items())
        batch = changes.observe(graph, version, at, ref)
        for item in graph["nodes"]:
            mark(item["id"], at, "git", ref)
        for key in batch["updated"]:
            event(key, at, "revision", ref)
        for a, b in graph["links"]:
            connect(a, b, at, "git", ref)
    return changes


def delivered(contents, nodes, mark, event, connect):
    """O recibo comprova a versão entregue apenas se os bytes forem idênticos."""
    files = dict(documents(SOURCE))
    digests = {}
    for path, body in contents.items():
        if not path.startswith(("memories/tasks/","work/tasks/")) or not path.endswith(".json"):
            continue
        task = json.loads(body)
        ref = Path(path).stem
        if task.get("id") != ref:
            continue
        for attempt in task.get("tentativas", []):
            at = local(attempt.get("fim"))
            if not at or attempt.get("estado") != "Concluído":
                continue
            for name, digest in attempt.get("hashes", {}).items():
                key = name.removeprefix(".agents/")
                if (key == name or key not in contents or key not in files
                        or not key.endswith((".md", ".json", ".css"))):
                    continue
                if key not in digests:
                    file = files[key]
                    digests[key] = (sha256(file.read_bytes()).hexdigest()
                                    if read(file) == contents[key] else None)
                if not digest or digests[key] != digest:
                    continue
                mark(key, at, "record", ref)
                event(key, at, "delivery", ref)
                connect(path, key, at, "record", ref)
                for node in nodes.values():
                    if node["path"] == key and "endLine" in node:
                        mark(node["id"], at, "record", ref)
                        connect(key, node["id"], at, "record", ref)


TASK_EVENTS = {
    "Pronto": "approval", "Em execução": "work", "Verificação": "check",
    "Bloqueado": "blocker", "Concluído": "delivery",
}


def records(contents, mark, event, connect):
    tasks = {}
    for path, body in contents.items():
        if path.startswith(("memories/tasks/","work/tasks/")) and path.endswith(".json"):
            task = json.loads(body)
            ref = Path(path).stem
            if ref != task.get("id"):
                continue
            mark(path, local(task.get("criada_em")), "record", ref)
            actions = {}
            for movement in task.get("movimentos", []):
                kind = TASK_EVENTS.get(movement.get("estado"))
                at = local(movement.get("em"))
                if at and kind:
                    actions[kind] = at
                    event(path, at, kind, ref)
            tasks[ref] = (path, actions, task.get("registro_memoria") or {})
        elif path.endswith(".json") and path.startswith(("memories/","context/","decisions/")):
            row = json.loads(body)
            if at := local(row.get("created_at") or row.get("approved_at")):
                mark(path, at, "record", row.get("id",""))
            if is_choice(path, row):
                for approval in decision_approvals(row):
                    at = local(approval["at"])
                    mark(path, at, "record", row["id"])
                    event(path, at, "decisionApproval", row["id"])
                for step in row.get("history") or []:
                    if isinstance(step, dict) and step.get("action") in ("reject","amend","revoke","supersede"):
                        event(path, local(step.get("at")), step["action"], row["id"])
        elif path.startswith("memories/conversations/") and body.startswith("---\n{"):
            header = json.loads(body.splitlines()[1])
            mark(path, local(header.get("registrada_em")), "record", "")
    for path, body in contents.items():
        if not path.startswith(("memories/decisions/", "memories/deliveries/")):
            continue
        ref = queue_receipt(path, body)
        if ref not in tasks:
            continue
        task_path, actions, receipt = tasks[ref]
        chat = receipt.get("conversa")
        if not chat or f"\nChat: {chat}\n" not in body:
            continue
        kind = "approval" if path.startswith("memories/decisions/") else "delivery"
        at = actions.get(kind)
        if not at:
            continue
        mark(path, at, "record", ref)
        event(path, at, kind, ref)
        connect(path, task_path, at, "record", ref)
        conversation = receipt.get("arquivo", "").removeprefix(".agents/")
        if conversation in contents:
            connect(path, conversation, at, "record", ref)
            event(conversation, at, kind, ref)


def enrich(data, contents, *, demo=False):
    now = datetime.now().isoformat(timespec="seconds")
    data["asOf"] = now
    nodes = {node["id"]: node for node in data["nodes"]}
    edges = {tuple(sorted(link)): {} for link in data["links"]}
    for node in nodes.values():
        node.update(since=now, origin="snapshot", ref="", events=[])

    def mark(key, at, origin, ref):
        if key in nodes and at and at <= now and (at < nodes[key]["since"] or nodes[key]["origin"] == "snapshot"):
            nodes[key].update(since=at, origin=origin, ref=ref)

    def event(key, at, kind, ref):
        if key in nodes and at and at <= now:
            item = dict(at=at, kind=kind, ref=ref)
            if item not in nodes[key]["events"]:
                nodes[key]["events"].append(item)

    def connect(a, b, at, origin, ref):
        link = edges.get(tuple(sorted((a, b))))
        if link is not None and at and at <= now and at >= max(nodes[a]["since"], nodes[b]["since"]):
            if not link or at < link["since"]:
                link.update(since=at, origin=origin, ref=ref)

    records(contents, mark, event, connect)
    if demo:
        changes = Changes(contents)
    else:
        changes = revisions(contents, mark, event, connect, now)
        delivered(contents, nodes, mark, event, connect)
    for node in nodes.values():
        node["events"] = sorted((item for item in node["events"] if item["at"] >= node["since"]),
                                key=lambda item: (item["at"], item["kind"], item["ref"]))
    data["linkHistory"] = [edges[tuple(sorted(link))] or dict(since=now, origin="snapshot", ref="")
                           for link in data["links"]]
    changes.finish(data, contents)
