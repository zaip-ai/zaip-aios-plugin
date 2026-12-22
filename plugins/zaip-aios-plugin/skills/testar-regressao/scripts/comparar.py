"""Compare duas execuções locais sem carregar código do projeto."""
import argparse
import json
from pathlib import Path
import re


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Chave duplicada.")
    return result


def identifier(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,120}", value)


def load(path):
    data = json.loads(path.read_text("utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(data, dict) or set(data) != {"versao", "suite", "casos"}:
        raise ValueError("Informe versao, suite e casos.")
    if not identifier(data["versao"]) or not identifier(data["suite"]):
        raise ValueError("Use identificadores técnicos.")
    cases = data["casos"]
    if not isinstance(cases, dict) or not cases:
        raise ValueError("Sem casos.")
    for key, runs in cases.items():
        if not identifier(key) or not isinstance(runs, list) or not runs:
            raise ValueError("Caso sem ID ou sem resultados.")
        for run in runs:
            if not isinstance(run, str) or not re.fullmatch(r"ok|pulado|falha:[A-Za-z0-9_.-]{1,120}", run):
                raise ValueError("Resultado desconhecido.")
    return data


def classify(before, after):
    if not before or not after or len(before) != len(after) or "pulado" in before + after:
        return "incompleto"
    if len(set(before)) > 1 or len(set(after)) > 1:
        return "instável"
    if before[0] == "ok":
        return "preservado" if after[0] == "ok" else "regressão"
    if after[0] == "ok":
        return "corrigido"
    return "falha anterior" if before[0] == after[0] else "falha diferente"


def compare(base, candidate):
    if base["suite"] != candidate["suite"]:
        raise ValueError("Suítes diferentes.")
    left, right = base["casos"], candidate["casos"]
    cases = {key: classify(left.get(key), right.get(key)) for key in sorted(left.keys() | right.keys())}
    states = set(cases.values())
    code = 0
    if states & {"regressão", "falha anterior", "falha diferente"}:
        code = 1
    elif states & {"incompleto", "instável"}:
        code = 2
    return code, {"base": base["versao"], "candidata": candidate["versao"], "suite": base["suite"], "casos": cases}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("candidata", type=Path)
    args = parser.parse_args()
    try:
        status, report = compare(load(args.base), load(args.candidata))
    except (OSError, ValueError, RecursionError):
        parser.exit(2, "Confira os arquivos, o formato e a identificação da suíte.\n")
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(status)
