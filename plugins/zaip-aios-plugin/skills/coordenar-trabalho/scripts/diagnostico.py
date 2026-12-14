"""Relatório agregado da fila local. Não lê conversas nem escreve no projeto."""
import argparse
from collections import Counter
import json
from pathlib import Path

STATES = ("Rascunho", "Pronto", "Em execução",
          "Verificação", "Concluído", "Bloqueado", "Cancelado", "Falhado")


def resumo(project):
    project = project.resolve(strict=True)
    folder = project / ".agents/memories/tasks"
    if not folder.is_dir() or folder.resolve() != folder:
        raise ValueError("Selecione um projeto preparado com fila local.")
    counts = Counter()
    invalid = 0
    for item in folder.glob("*.json"):
        try:
            if not item.is_file() or item.resolve() != item or item.stat().st_size > 2_000_000:
                raise ValueError
            data = json.loads(item.read_bytes())
            if not isinstance(data, dict) or data.get("id") != item.stem or data.get("estado") not in STATES:
                raise ValueError
            state = data["estado"]
            if state == "Em execução":
                attempts = data.get("tentativas")
                if not isinstance(attempts, list) or not attempts or not isinstance(attempts[-1], dict):
                    raise ValueError
                if attempts[-1].get("fase") == "Verificação":
                    state = "Verificação"
            counts[state] += 1
        except (OSError, ValueError, RecursionError):
            invalid += 1
    alerts = counts["Bloqueado"] + counts["Falhado"]
    step = ("Conferir registros inválidos ou maiores que 2 MB." if invalid else
            "Revisar bloqueios e falhas na fila." if alerts else
            "Conferir evidências antes do aceite." if counts["Verificação"] else
            "Revisar a fila com a equipe." if counts else "Definir a primeira entrega.")
    return {"tarefas": counts.total(), "por_estado": dict(sorted(counts.items())),
            "requerem_atencao": alerts, "nao_contabilizadas": invalid, "proximo_passo": step}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projeto", type=Path)
    args = parser.parse_args()
    print(json.dumps(resumo(args.projeto), ensure_ascii=False, indent=2))
