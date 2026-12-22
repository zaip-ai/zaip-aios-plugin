"""Confronte política e resultados de acessos sem abrir conexões externas."""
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


def index(rows):
    if not isinstance(rows, list):
        raise ValueError
    keyed = {}
    for row in rows:
        key = row["id"]
        if not token(key) or key in keyed:
            raise ValueError
        keyed[key] = row
    return keyed


def audit(policy, observations):
    owners = policy["donos"]
    cases = index(policy["casos"])
    facts = index(observations)
    if not cases or not isinstance(owners, dict) or not owners:
        raise ValueError
    if not all(token(k) and token(v) for k, v in owners.items()):
        raise ValueError
    problems, gaps = [], []
    fields = ("ator", "recurso", "canal", "conta", "conta_alvo", "ambiente", "ambiente_alvo")
    for key, case in cases.items():
        if not all(token(case[field]) for field in fields) or case["acao"] not in ("ler", "gravar"):
            raise ValueError
        allowed = case["permitido"]
        if type(allowed) is not bool:
            raise ValueError
        owner = owners.get(case["recurso"])
        if not owner:
            gaps.append([key, "proprietário desconhecido"])
        cross = case["conta"] != case["conta_alvo"] or case["ambiente"] != case["ambiente_alvo"]
        foreign = (case["canal"].casefold() == "sql" and case["acao"] == "gravar"
                   and owner and case["ator"] != owner)
        if allowed and (cross or foreign) and not token(case.get("excecao")):
            problems.append([key, "fronteira sem exceção documentada"])
        observed = facts.get(key)
        if not observed:
            gaps.append([key, "sem observação"])
            continue
        if not token(observed.get("prova")):
            gaps.append([key, "sem referência de evidência"])
        for field in ("concedido", "aceito", "efeito"):
            value = observed.get(field)
            if type(value) is not bool:
                gaps.append([key, field + " desconhecido"])
            elif field != "efeito" and value != allowed:
                problems.append([key, field + " diverge da política"])
        if observed.get("efeito") is True and (not allowed or observed.get("aceito") is False):
            problems.append([key, "efeito ou exposição indevida"])
    for key in sorted(facts.keys() - cases.keys()):
        gaps.append([key, "acesso sem regra mapeada"])
    for resource in sorted(owners.keys() - {case["recurso"] for case in cases.values()}):
        gaps.append([resource, "recurso sem caso"])
    return {"casos": len(cases), "divergencias": problems, "pendencias": gaps}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("politica", type=Path)
    parser.add_argument("evidencias", type=Path)
    args = parser.parse_args()
    try:
        report = audit(read(args.politica), read(args.evidencias))
    except (OSError, ValueError, KeyError, AttributeError, TypeError, RecursionError):
        parser.exit(2, "Confira a política e as evidências.\n")
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(1 if report["divergencias"] else 2 if report["pendencias"] else 0)
