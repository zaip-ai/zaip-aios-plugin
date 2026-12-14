"""Fonte única de metas vigentes. Verificação independente do agendamento."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "entender-projeto/scripts"))
from task_queue import local, atomic, exclusive

FILE = ".agents/goals/goals.json"


def lookup(root, key, data=None, *, archive=False, now=None):
    if data is None:
        data = json.loads(local(root / FILE).read_bytes())
    items = data["goals"]
    ids = [item["id"] for item in items]
    if data["version"] != 1 or not re.fullmatch("[a-z0-9-]{2,60}", key) or ids.count(key) != 1:
        raise ValueError("Meta ausente, inválida ou ambígua.")
    goal = items[ids.index(key)]
    for field in ("owner", "metric", "unit", "source", "approval", "start", "end"):
        if not isinstance(goal[field], str) or not goal[field].strip():
            raise ValueError(f"Meta sem {field}.")
    if goal["status"] != "approved" or type(goal["target"]) is not int or goal["target"] < 0:
        raise ValueError("Meta sem aprovação ou valor válido.")
    start, end = datetime.fromisoformat(goal["start"]), datetime.fromisoformat(goal["end"])
    when = now or datetime.now(timezone.utc)
    if not start < end or when < start or (when >= end and not archive):
        raise ValueError("Meta fora de vigência.")
    return goal


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=["show", "create"])
    cli.add_argument("--project", type=Path, required=True)
    cli.add_argument("--id", required=True)
    args = cli.parse_args()
    try:
        root = args.project.resolve(strict=True)
        if args.action == "create":
            goal = json.load(sys.stdin)
            lookup(root, args.id, {"version": 1, "goals": [goal]})
            with exclusive(root):
                path = local(root / FILE)
                raw = path.read_bytes() if path.exists() else None
                data = json.loads(raw) if raw is not None else {"version": 1, "goals": []}
                data["goals"].append(goal)
                lookup(root, args.id, data)
                path.parent.mkdir(parents=True, exist_ok=True)
                if raw is not None and path.read_bytes() != raw:
                    raise ValueError("Arquivo de metas alterado.")
                atomic(path, (json.dumps(data, ensure_ascii=False, indent=2)+"\n").encode(), create=raw is None)
                sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ativar-operacao-autonoma/scripts"))
                from admin import refresh
                refresh(root)
        print(json.dumps(lookup(root, args.id)))
    except (ValueError, KeyError, OSError, TypeError, AttributeError, IndexError) as exc:
        sys.exit(f"Meta pendente: {exc}")
