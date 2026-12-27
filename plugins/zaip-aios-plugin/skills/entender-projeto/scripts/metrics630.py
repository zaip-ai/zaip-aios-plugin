"""Contrato local dos painéis. Cada ID de tarefa conta uma vez, independentemente de vínculos."""
import hashlib
import json
from datetime import date, datetime, timezone, timedelta

ZONE = timezone(timedelta(hours=-3))


def day(value):
    if not value:
        return ""
    try:
        if len(value) == 10:
            return date.fromisoformat(value).isoformat()
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt.astimezone(ZONE).date().isoformat() if dt.tzinfo else ""
    except (TypeError, ValueError, AttributeError):
        return ""


def metrics(cards, decisions=(), *, start="", end="", area=""):
    items, choices = {}, {}
    for record, target in [(c,items) for c in cards] + [(d,choices) for d in decisions]:
        if record.get("kind") in {"journey", "subjourney", "journeys", "subjourneys"}:
            continue
        key = record["id"]
        item = dict(id=key, area=record.get("area") or "",
                    day=day(record.get("criada_em") or record.get("created_at")),
                    state=record.get("estado") or record.get("status") or "")
        if item["state"] in ("Cancelado", "Cancelada", "Rascunho"):
            item["excluded"] = item["state"]
        if target.setdefault(key,item) != item:
            raise ValueError("Registros divergentes para o mesmo ID")
    identity = json.dumps([items, choices], sort_keys=True, separators=(",", ":"))
    def selected(row):
        return ((not area or area == row["area"]) and (not (start or end) or
                bool(row["day"]) and (not start or row["day"] >= start) and (not end or row["day"] <= end)))
    visible = [items[key] for key in sorted(items) if selected(items[key])]
    excluded = {r["id"]:r["excluded"] for r in visible if "excluded" in r}
    scope = len(visible)-len(excluded)
    done = sum(row["state"] == "Concluído" for row in visible)
    return dict(revision=hashlib.sha256(identity.encode()).hexdigest(), timezone="UTC-03:00",
                tasks=visible, total=len(visible), scope=scope, excluded=excluded, done=done,
                percent=done*100//scope if scope else None,
                decisions=[choices[key] for key in sorted(choices) if selected(choices[key])])

def from_contents(contents):
    from brain_index import is_choice
    tasks, choices = [], []
    for path, body in contents.items():
        if not path.endswith(".json"):
            continue
        if path.startswith(("memories/tasks/", "work/tasks/")):
            tasks.append(json.loads(body))
        elif path.startswith(("memories/decisions/", "decisions/")):
            row = json.loads(body)
            if is_choice(path, row):
                choices.append(row)
    return metrics(tasks, choices)


def publish_pair(root, render, publish):
    from pathlib import Path
    from task_queue import local, atomic
    from tempfile import TemporaryDirectory
    target = local(root / ".agents/brain/index.html")
    pointer = local(root / ".local/dashboard/revision.css")
    previous = pointer.read_bytes()
    original = target.read_bytes()
    with TemporaryDirectory(dir=target.parent) as tmp:
        stage = Path(tmp) / "index.html"
        report = render(stage)
        if not stage.is_file() or report["revision"].encode() not in stage.read_bytes():
            raise ValueError("Brain incompleto. Os painéis anteriores foram preservados.")
        if target.read_bytes() != original or pointer.read_bytes() != previous:
            raise ValueError("Os painéis mudaram durante a atualização.")
        dashboard = local(root / ".agents/dashboard/index.html")
        shell = dashboard.read_bytes()
        committed = False

        def activate(css, read_snapshot):
            nonlocal committed
            if committed or pointer.read_bytes() != previous or target.read_bytes() != original:
                raise ValueError("Revisão alterada antes da publicação.")
            try:
                atomic(pointer, css, create=False)
                current = read_snapshot()["projectView"]["work610"]["indicators"]
                if (current != report or pointer.read_bytes() != css or
                        target.read_bytes() != original or dashboard.read_bytes() != shell):
                    raise ValueError("Os painéis mudaram durante a atualização.")
                stage.replace(target)
                committed = True
            except BaseException:
                if pointer.read_bytes() == css:
                    atomic(pointer, previous, create=False)
                raise

        publish(root, paired=report, activate=activate)
        if not committed:
            raise ValueError("A revisão do Dashboard não foi ativada.")
    return report


def main():
    import sys
    from pathlib import Path
    from task_queue import local, exclusive, BACKLOG
    import dashboard
    root = Path(__file__).resolve().parents[2]
    if Path(__file__).parent.name != "tools" or sys.argv[1:]:
        raise SystemExit("Execute zaip.py paineis na instalação do projeto.")
    sys.path.insert(0,str(local(root/".agents/brain",True)))
    import build
    with exclusive(root,BACKLOG):
        report = publish_pair(root, lambda destination: build.build(local=True, target=destination, paired=True),
                              dashboard.publish)
    print(report["revision"][:12],report["generated"])


if __name__ == "__main__":
    main()
