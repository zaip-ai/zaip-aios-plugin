"""Diagnóstico somente leitura. Nunca infere acesso a arquivos pelo nome do aplicativo."""
import argparse
from pathlib import Path
import json
import os
import sys

sys.dont_write_bytecode = True
from task_queue import local


def inspect(root=None, readonly=False):
    if root is None or not root.is_dir():
        return {"state": "chat", "memory": False, "next": "Abra a pasta do projeto para salvar o contexto."}
    writable = not readonly and os.access(root, os.W_OK)
    agents = root / ".agents"
    config = local(agents / "zaip-aios/setup.json")
    required = ["AGENTS.md", ".agents/rules/zaip-workflow.md", ".agents/requirements/zaip-queue.md",
                ".agents/zaip-aios/version.md", ".local/zaip-aios/queue.lock", ".local/zaip-aios/backlog.lock"]
    required.extend(".agents/tools/" + name + ".py" for name in
                    "task_queue authority project_config conversation kanban recovery evidence workspace context_index environment".split())
    missing = [n for n in required if not local(root / n).is_file()]
    if not config.exists() and not (agents / "zaip-aios").exists():
        return {"state": "unconfigured", "memory": False, "next": "Instale o ZAIP-AIOS neste projeto."}
    try:
        settings = json.loads(config.read_bytes())
        if not isinstance(settings, dict) or type(settings.get("enabled")) is not bool:
            raise ValueError
        from project_config import consultar
        state = consultar(root)
    except (OSError, ValueError, KeyError, TypeError):
        return {"state": "partial", "memory": False, "next": "Confira setup.json antes de reparar."}
    if not state["ativo"]:
        return {"state": "paused", "memory": False}
    if missing:
        return {"state": "partial", "memory": False, "missing": missing, "next": "Atualize o projeto e repita o check-up."}
    return {"state": "ready" if writable else "read-only", "memory": writable, "next": "Faça o check-up para confirmar a instalação."}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path)
    cli.add_argument("--read-only", action="store_true")
    args = cli.parse_args()
    print(json.dumps(inspect(args.root.absolute() if args.root else None, args.read_only)))
