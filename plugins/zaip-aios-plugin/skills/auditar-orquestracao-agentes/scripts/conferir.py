"""Compare um plano do ZAIP-AIOS com eventos sanitizados, sem iniciar agentes."""
import argparse
import json
from pathlib import Path
import re


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError
    return result


def read(path):
    return json.loads(path.read_text("utf-8-sig"), object_pairs_hook=unique)


def token(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,120}", value)


def audit(plan, observed, agents):
    by_role = {a["role"]: a for a in agents}
    by_name = {a["name"]: a["role"] for a in agents}
    errors, gaps = [], []
    mode = plan["orchestration"]
    if mode not in ("Executive", "Direct", "Hierarchical"):
        raise ValueError
    if not observed.get("orchestration"):
        gaps.append("modo não observado")
    elif observed["orchestration"] != mode:
        errors.append("modo divergente")
    available = observed.get("disponiveis", [])
    if not isinstance(available, list) or not all(token(role) for role in available):
        raise ValueError
    if len(available) != len(set(available)):
        errors.append("papel duplicado no inventário do cliente")
    absent = sorted(by_role.keys() - set(available))
    if absent:
        gaps.append("papéis sem confirmação no cliente")
    complete = observed.get("completo") is True
    if not complete:
        gaps.append("histórico parcial")
    expected = set()
    for call in plan["chamadas_planejadas"]:
        role = call["agent_type"]
        if role in expected or call["task_name"] != by_role[role]["task_name"]:
            raise ValueError
        expected.add(role)
    parent = {}
    routed = set()
    if not isinstance(plan["rotas"], list) or not isinstance(plan["chamadas_planejadas"], list):
        raise ValueError
    for path in plan["rotas"]:
        if not isinstance(path, list) or len(path) not in (1, 3, 5) or path != path[::-1]:
            raise ValueError
        chain = [by_name[name] for name in path[1:len(path)//2+1]]
        routed.update(chain)
        if len(chain) == 2:
            parent[chain[1]] = chain[0]
    if expected != routed and (expected or plan.get("execucao") != "chat"):
        raise ValueError
    sessions, called, pending, returned, checked = {}, {}, set(), {}, {}
    events = observed.get("eventos")
    if not isinstance(events, list):
        raise ValueError
    for index, event in enumerate(events, 1):
        kind, key = event["tipo"], event["id"]
        if not token(key):
            raise ValueError
        if kind == "chamada":
            role = event.get("agent_type")
            if key in sessions:
                errors.append(f"ID repetido na etapa {index}")
                continue
            if not role:
                gaps.append(f"papel não informado na etapa {index}")
                continue
            if role not in expected:
                errors.append(f"chamada fora do plano na etapa {index}")
                continue
            if role in called:
                errors.append(f"nova sessão para papel já chamado na etapa {index}")
            if role in parent and parent[role] not in called:
                (errors if complete else gaps).append(f"diretor não observado antes da etapa {index}")
            if role not in available and observed.get("inventario_completo") is True:
                errors.append(f"papel fora do inventário na etapa {index}")
            agent = by_role[role]
            if "task_name" not in event and observed.get("suporta_task_name") is not False:
                gaps.append(f"nome da tarefa ausente na etapa {index}")
            for field in ("task_name", "nickname"):
                if field in event and event[field] != agent[field]:
                    errors.append(f"{field} divergente na etapa {index}")
            sessions[key] = role
            called[role] = key
            pending.add(key)
        elif kind not in ("retomada", "retorno", "validacao"):
            raise ValueError
        elif key not in sessions:
            (errors if complete else gaps).append(f"evento sem chamada na etapa {index}")
        elif kind == "retomada":
            if key in pending:
                errors.append(f"retomada antes do retorno na etapa {index}")
            pending.add(key)
        else:
            role = sessions[key]
            if key not in pending:
                (errors if complete else gaps).append(f"{kind} sem chamada pendente na etapa {index}")
                continue
            if not token(event.get("evidencia")):
                gaps.append(f"evidência ausente na etapa {index}")
            pending.discard(key)
            if kind == "validacao":
                if role not in parent.values():
                    errors.append(f"validação sem diretoria prevista na etapa {index}")
                checked[role] = index
            returned[role] = index
    for role in sorted(expected - called.keys()):
        (errors if complete else gaps).append(f"chamada não observada para {role}")
    for key in sorted(pending):
        gaps.append(f"retorno pendente para {sessions[key]}")
    for child, director in parent.items():
        if child in returned and checked.get(director, 0) <= returned[child]:
            gaps.append(f"validação pendente após {child}")
    return {"divergencias": errors, "pendencias": gaps, "sem_confirmacao": absent,
            "papeis_observados": sorted(called), "eventos": len(events)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plano", type=Path)
    parser.add_argument("observado", type=Path)
    args = parser.parse_args()
    try:
        roster = Path(__file__).resolve().parents[2] / "entender-projeto/assets/organograma.json"
        report = audit(read(args.plano), read(args.observado), read(roster)["agents"])
    except (OSError, ValueError, KeyError, AttributeError, TypeError, RecursionError):
        parser.exit(2, "Confira plano, organograma e eventos.\n")
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(1 if report["divergencias"] else 2 if report["pendencias"] else 0)
