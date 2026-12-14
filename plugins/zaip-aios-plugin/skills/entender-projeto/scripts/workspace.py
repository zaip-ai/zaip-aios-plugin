"""Partições de escrita de uma tarefa. Cada especialista recebe cópias, nunca escreve no destino."""
import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from evidence import digest, file
from task_queue import ACTIVE, BACKLOG, approval, atomic, exclusive, identifier, local, paths, read_cards


def validate(root, plan):
    if not isinstance(plan, dict) or not plan:
        raise ValueError("Informe responsáveis e arquivos.")
    owners = {}
    for worker, files in plan.items():
        identifier(worker)
        if not isinstance(files, list) or not files:
            raise ValueError("Informe arquivos específicos.")
        for name in files:
            source = file(root, name)
            if any(part.startswith(".") or part.casefold() in {"node_modules", "vendor"} for part in source.relative_to(root).parts):
                raise ValueError("Destino reservado.")
            key = name.casefold()
            if any(key == k or key.startswith(k + "/") or k.startswith(key + "/") for k in owners):
                raise ValueError(f"Escopos sobrepostos em {name}.")
            owners[key] = worker
    if len(set(w.casefold() for w in plan)) != len(plan):
        raise ValueError("Identidades ambíguas.")
    return owners


def integrated(root, card):
    marker = local(root / ".local/zaip-aios/work" / identifier(card["id"]) / "plan.json")
    state = json.loads(marker.read_bytes())
    expected = {n for names in card["partitions"].values() for n in names}
    if (state["revision"] != [card["escopo_aprovado"], card.get("spec_aprovada")]
            or state["plan"] != card["partitions"] or set(state.get("merged", {})) != expected):
        raise ValueError("Integração ou revisão pendente.")
    for worker, names in state["plan"].items():
        for name in names:
            value = state["merged"][name]
            if value != digest(file(root, name)) or value != digest(file(marker.parent / worker, name)):
                raise ValueError("Partição alterada. Revise e teste a integração novamente.")
    return state["merged"]


def execute(root, key, action, plan=None):
    from project_config import consultar
    if not consultar(root)["ativo"] or not consultar(root)["delegar"]:
        raise ValueError("Delegação desativada.")
    layout = paths(root)
    folder = local(root / ".local/zaip-aios/work" / identifier(key), True)
    marker = local(folder / "plan.json")
    with exclusive(root, BACKLOG):
        card = read_cards(layout)[key]
        approval(layout, card)
        if card["estado"] != ACTIVE:
            raise ValueError("Assuma a tarefa.")
        if not card.get("partitions") or plan is not None and plan != card["partitions"]:
            raise ValueError("Partições ausentes ou diferentes das aprovadas.")
        plan = card["partitions"]
        revision = [card["escopo_aprovado"], card.get("spec_aprovada")]
        if action == "prepare":
            if folder.exists():
                raise ValueError("Partições já preparadas. Confira o plano existente.")
            validate(root, plan)
            folder.parent.mkdir(exist_ok=True)
            try:
                atomic(local(folder.parent / ".gitignore"), b"*\n", create=True)
            except FileExistsError:
                pass
            state = {"revision": revision, "plan": plan, "base": {}}
            for worker, files in plan.items():
                for name in files:
                    src = file(root, name)
                    dest = file(folder / worker, name)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    state["base"][name] = digest(src) if src.exists() else None
                    if src.exists():
                        atomic(dest, src.read_bytes(), create=True)
            atomic(marker, json.dumps(state).encode(), create=True)
            return {"folder": str(folder.relative_to(root)), "workers": list(plan)}
        state = json.loads(marker.read_bytes())
        if state["revision"] != revision or state["plan"] != plan:
            raise ValueError("Escopo alterado.")
        validate(root, state["plan"])
        updates = []
        for worker, files in state["plan"].items():
            branch = local(folder / worker, True)
            unexpected = {p.relative_to(branch).as_posix() for p in branch.rglob("*") if p.is_file()} - set(files)
            if unexpected:
                raise ValueError(f"Arquivo fora da partição de {worker}.")
            for name in files:
                src, dest = file(branch, name), file(root, name)
                expected = state["base"][name]
                live = digest(dest) if dest.exists() else None
                if digest(src) == live:
                    continue
                if live != expected:
                    raise ValueError(f"Destino alterado em {name}. Reconcilie antes de integrar.")
                updates.append((name, src, dest, expected))
        if action == "review":
            state.pop("merged", None)
            state["reviewed"] = {name: digest(src) for name, src, _, _ in updates}
            atomic(marker, json.dumps(state).encode())
        if action == "merge":
            if "reviewed" not in state or any(state["reviewed"].get(name) != digest(src) for name, src, _, _ in updates):
                raise ValueError("Revise as cópias antes de integrar.")
            for name, src, dest, expected in updates:
                if (digest(dest) if dest.exists() else None) != expected:
                    raise ValueError(f"Alteração concorrente em {name}.")
                dest.parent.mkdir(parents=True, exist_ok=True)
                from hashlib import sha256
                data = src.read_bytes()
                if sha256(data).hexdigest() != state["reviewed"][name]:
                    raise ValueError("Cópia alterada após revisão.")
                atomic(dest, data, create=expected is None)
            state["merged"] = {n: digest(file(root, n)) for names in plan.values() for n in names}
            atomic(marker, json.dumps(state).encode())
        return {"action": action, "files": [u[0] for u in updates]}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=["prepare", "review", "merge"])
    cli.add_argument("id")
    cli.add_argument("--plan", type=Path)
    args = cli.parse_args()
    try:
        print(json.dumps(execute(Path.cwd(), args.id, args.action,
                                 json.loads(local(args.plan).read_bytes()) if args.plan else None)))
    except (ValueError, KeyError, OSError) as e:
        cli.exit(1, f"Partições: {e}\n")
