"""Teste local autorizado pela linha de comando. Nenhum comando é carregado da memória."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import re
import time

sys.dont_write_bytecode = True
from task_queue import atomic, exclusive, local, paths, identifier, read_cards, approval, BACKLOG, ACTIVE
from evidence import file, digest, changes


def latest(card, name):
    return next((a[name] for a in reversed(card["tentativas"]) if name in a), None)


def target_spec(target):
    if not isinstance(target, dict) or not all(isinstance(v, str) for v in target.values()):
        raise ValueError("Destino inválido.")
    repo = target.get("repo", "")
    if not re.fullmatch(r"[\w-]+/[A-Za-z0-9_-][A-Za-z0-9_.-]*", repo, re.ASCII):
        raise ValueError("Use organização/repositório.")
    if set(target) == {"repo", "ref", "sha"}:
        if (not re.fullmatch(r"(heads|tags)/[\w.-]+(/[\w.-]+)*", target["ref"], re.ASCII)
                or any(s in (".", "..") for s in target["ref"].split("/"))
                or not re.fullmatch(r"[a-f0-9]{40}", target["sha"])):
            raise ValueError("Referência ou SHA inválido.")
        return "git/ref/" + target["ref"]
    if (set(target) == {"repo", "tag", "asset", "sha256"}
            and all(re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", target[k]) for k in ("tag", "asset"))
            and re.fullmatch(r"[a-f0-9]{64}", target["sha256"])):
        return "releases/tags/" + target["tag"]
    raise ValueError("Informe uma referência Git ou anexo de release com hash.")


def reconcile(target):
    endpoint = target_spec(target)
    def get(path):
        try:
            response = subprocess.run(["gh", "api", "--hostname", "github.com", "--method", "GET",
                                       "repos/" + target["repo"] + "/" + path],
                                      capture_output=True, stdin=subprocess.DEVNULL, check=True, timeout=15)
            data = json.loads(response.stdout)
            if isinstance(data, dict):
                return data
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
        raise ValueError("Consulta inconclusiva. Mantenha a reserva e verifique acesso e destino.")
    data = get(endpoint)
    if "ref" in target:
        obj = data.get("object")
        if data.get("ref") == "refs/" + target["ref"] and isinstance(obj, dict):
            if obj.get("type") == "tag" and re.fullmatch("[a-f0-9]{40}", str(obj.get("sha"))):
                tag = get("git/tags/" + obj["sha"])
                obj = tag.get("object") if tag.get("sha") == obj["sha"] else None
            if isinstance(obj, dict) and obj.get("type") == "commit" and obj.get("sha") == target["sha"]:
                return target["sha"]
    elif data.get("tag_name") == target["tag"] and data.get("draft") is False:
        matches = [a for a in data.get("assets", []) if isinstance(a, dict) and a.get("name") == target["asset"]]
        if (len(matches) == 1 and matches[0].get("state") == "uploaded"
                and matches[0].get("digest") == "sha256:" + target["sha256"]):
            return target["sha256"]
    raise ValueError("Destino divergente ou sem hash. Não repita a ação.")


def checkpoint(root, card, report):
    key = identifier(report["passo"]).casefold()
    action = report.get("acao", "local")
    target = report.get("destino")
    if target is not None:
        if action != "reservar":
            raise ValueError("Defina o destino ao reservar.")
        target_spec(target)
    if action not in ("conciliar", "local", "reservar", "confirmar", "nao_aplicada"):
        raise ValueError("Ação desconhecida.")
    previous = [m for a in card["tentativas"] for m in a.get("marcos", []) if m["passo"] == key]
    before = previous[-1]["acao"] if previous else None
    if before in ("reservar", "confirmar") and action in ("reservar", "local"):
        raise ValueError("Efeito pendente ou já confirmado. Consulte o destino.")
    if action in ("confirmar", "nao_aplicada") and before != "reservar":
        raise ValueError("Nenhum efeito reservado.")
    pending = previous[-1].get("destino") if before == "reservar" else None
    if pending and action in ("confirmar", "nao_aplicada"):
        raise ValueError("Use conciliar para o destino reservado.")
    if action == "conciliar":
        if not pending:
            raise ValueError("Falta reserva com destino.")
        observed = reconcile(pending)
        target, action = pending, "confirmar"
        report = {"resultado": "GitHub " + observed}
    if not isinstance(report.get("resultado"), str) or not report["resultado"].strip():
        raise ValueError("Informe a observação no destino.")
    files = report.get("arquivos", [])
    if not isinstance(files, list):
        raise ValueError("Informe uma lista de arquivos.")
    mark = dict(passo=key, acao=action, resultado=report["resultado"],
                hashes={n: digest(file(root, n)) for n in files})
    if target:
        mark.update(destino=target, verificado_em=datetime.now(timezone.utc).isoformat() if pending else None)
    card["tentativas"][-1].setdefault("marcos", []).append(mark)
    return mark


def resume(root, card):
    marks = [m for a in card["tentativas"] for m in a.get("marcos", [])]
    states = {m["passo"]: m for m in marks}
    hashes = {k: v for m in marks for k, v in m["hashes"].items()}
    test = latest(card, "teste")
    return {"id": card["id"], "estado": card["estado"], "ultimo": marks[-1]["resultado"] if marks else None,
            "alterados": changes(root, hashes), "pendentes": [k for k, v in states.items() if v["acao"] == "reservar"],
            "confirmados": [k for k, v in states.items() if v["acao"] == "confirmar"],
            "teste_valido": bool(test and test["ok"] and not changes(root, test["files"]))}


def record_path(root, key):
    return local(root / ".local" / "zaip-aios" / "runs" / (identifier(key) + ".json"))


def record(root, card):
    path = record_path(root, card["id"])
    if not path.exists():
        return None
    data = json.loads(path.read_bytes())
    if data["scope"] == card.get("escopo_aprovado") and data["spec"] == card.get("spec_aprovada"):
        return data


def auto_fix(root, card, name, original, guard):
    """Só publique bytes idênticos à versão autorizada no escopo."""
    if any(x.startswith(".") for x in name.split("/")):
        raise ValueError("Reparo automático limitado a arquivos de entrega.")
    expected = {r["sha256"] for r in card.get("checks", {}).values() if r["file"] == name and "sha256" in r}
    if len(expected) != 1 or original in expected:
        raise ValueError("O reparo exige um hash aprovado e divergente.")
    path = file(root, name)
    if path.stat().st_size > 4 * 1024 * 1024:
        raise ValueError("Arquivo acima do limite para autorreparo.")
    raw = path.read_bytes()
    def options():
        clean = raw.removeprefix(b"\xef\xbb\xbf").replace(b"\r\n", b"\n")
        yield "normalize", clean
        yield "newline", clean.rstrip(b"\n") + b"\n"
        if name.endswith(".json"):
            try:
                data = json.loads(clean)
                for indent in [2, 4, None]:
                    for sort in [False, True]:
                        encoded = json.dumps(data, ensure_ascii=False, indent=indent, sort_keys=sort).encode()
                        yield "json", encoded
                        yield "json", encoded + b"\n"
            except (ValueError, UnicodeError, RecursionError):
                pass
        if (root / ".git").exists():
            def git(*args):
                return subprocess.run(["git", "cat-file", *args], cwd=root, capture_output=True,
                                      timeout=min(5, guard()), stdin=subprocess.DEVNULL)
            size = git("-s", "HEAD:" + name)
            if not size.returncode and int(size.stdout) <= 4 * 1024 * 1024:
                blob = git("blob", "HEAD:" + name)
                if not blob.returncode:
                    yield "git", blob.stdout
    for strategy, candidate in options():
        if hashlib.sha256(candidate).hexdigest() in expected:
            if hashlib.sha256(raw).hexdigest() != original or digest(file(root, name)) != original:
                raise ValueError("Arquivo editado durante a análise.")
            return strategy, raw, candidate
    raise ValueError("Nenhuma estratégia reproduziu os bytes aprovados.")


def run(args):
    root = Path.cwd()
    layout = paths(root)
    with exclusive(root, BACKLOG):
        card = read_cards(layout)[identifier(args.id)]
        approval(layout, card)
        if card["estado"] != ACTIVE:
            raise ValueError("Assuma a tarefa antes de testar.")
    from project_config import consultar
    if not consultar(root)["ativo"]:
        raise ValueError("Projeto pausado.")
    if resume(root, card)["pendentes"]:
        raise ValueError("Confirme os efeitos pendentes antes de testar ou corrigir.")
    if not 1 <= args.seconds <= 3600 or not 1 <= args.attempts <= 5:
        raise ValueError("Use 1–3600 segundos e 1–5 tentativas.")
    def argv(raw):
        cmd = json.loads(raw)
        if not isinstance(cmd, list) or not cmd or not all(isinstance(v, str) and v for v in cmd):
            raise ValueError("Informe o comando como lista JSON.")
        return cmd

    test = argv(args.test)
    repair = argv(args.repair) if args.repair else None
    def snapshot():
        return {name: digest(file(root, name)) for name in args.file}

    def guard():
        if not consultar(root)["ativo"]:
            raise ValueError("Projeto pausado.")
        with exclusive(root, BACKLOG):
            current = read_cards(layout)[card["id"]]
            approval(layout, current)
            if resume(root, current)["pendentes"]:
                raise ValueError("Há efeitos pendentes.")
            if (current["estado"] != ACTIVE or len(current["tentativas"]) != len(card["tentativas"])
                    or current["escopo_aprovado"] != card["escopo_aprovado"]
                    or current.get("spec_aprovada") != card.get("spec_aprovada")
                    or current["tentativas"][-1]["inicio"] != card["tentativas"][-1]["inicio"]):
                raise ValueError("Tentativa encerrada ou trocada.")
        seconds = deadline - time.monotonic()
        if seconds <= 0:
            raise ValueError("Prazo encerrado.")
        return seconds

    def invoke(cmd):
        seconds = guard()
        completed = subprocess.run(cmd, stdin=subprocess.DEVNULL, timeout=seconds,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, shell=False)
        return completed.returncode, hashlib.sha256(completed.stdout).hexdigest()

    if any(name.casefold().startswith((".agents/tools/", ".git/")) for name in args.file):
        raise ValueError("Separe os artefatos de teste do estado do executor.")
    deadline = time.monotonic() + args.seconds
    path = record_path(root, args.id)
    past = record(root, card)
    signature = hashlib.sha256(json.dumps(test).encode()).hexdigest()
    if past and past["ok"] and past["command"] == signature and past["files"] == snapshot() and args.reuse:
        return {"ok": True, "reused": True}
    result = dict(scope=card["escopo_aprovado"], spec=card.get("spec_aprovada"),
                  command=signature, ok=False, files=snapshot(), steps=[])
    def save():
        atomic(path, json.dumps(result, sort_keys=True).encode(), create=not path.exists())
    seen = set()
    save()
    auto = getattr(args, "auto", None)
    if auto and (auto not in args.file or repair or args.attempts < 2):
        raise ValueError("Informe --auto com um --file testado, sem --repair e com ao menos duas tentativas.")
    for i in range(args.attempts):
        before = snapshot()
        code, output = invoke(test)
        after = snapshot()
        result.update(files=after)
        step = {"attempt": i+1, "code": code, "output": output, "at": datetime.now(timezone.utc).isoformat()}
        result["steps"].append(step)
        if before != after:
            result["reason"] = "Entradas mudaram durante o teste."
        elif not code:
            result["ok"] = True
        elif (code, output) in seen:
            result["reason"] = "Falha repetida. Mude a estratégia."
        elif auto:
            guard()
            strategy, raw, candidate = auto_fix(root, card, auto, before[auto], guard)
            step.update(strategy=strategy, original=before[auto], candidate=hashlib.sha256(candidate).hexdigest())
            save()
            guard()
            if snapshot() != before:
                raise ValueError("Entradas mudaram antes da correção.")
            path_auto = file(root, auto)
            atomic(path_auto, candidate)
            try:
                expected = {**before, auto: step["candidate"]}
                code, output = invoke(test)
                result["steps"].append(dict(attempt=i+2, code=code, output=output, at=datetime.now(timezone.utc).isoformat()))
                guard()
                if code or snapshot() != expected:
                    result["reason"] = "Reteste falhou ou entradas divergentes."
                else:
                    result.update(ok=True, files=expected)
                    save()
            finally:
                if not result["ok"]:
                    if digest(file(root, auto)) != step["candidate"]:
                        raise ValueError("Edição concorrente preservada. Revise o arquivo.")
                    atomic(path_auto, raw)
                    step["rolled_back"] = True
                    save()
        elif repair and i+1 < args.attempts:
            seen.add((code, output))
            save()
            step["repair"], step["repair_output"] = invoke(repair)
            save()
            if not step["repair"]:
                continue
            result["reason"] = "Correção falhou."
        else:
            result["reason"] = "Teste falhou ou limite atingido."
        save()
        break
    return {"ok": result["ok"], "attempts": len(result["steps"]), "reason": result.get("reason")}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("id")
    cli.add_argument("--test", required=True)
    cli.add_argument("--auto", help="Arquivo autorizado com SHA-256 aprovado")
    cli.add_argument("--repair")
    cli.add_argument("--file", action="append", required=True)
    cli.add_argument("--attempts", type=int, default=1)
    cli.add_argument("--seconds", type=int, default=60)
    cli.add_argument("--reuse", action="store_true")
    try:
        opts = cli.parse_args()
        root = Path.cwd()
        directory = record_path(root, opts.id).parent
        directory.mkdir(exist_ok=True)
        try:
            atomic(local(directory / ".gitignore"), b"*\n", create=True)
        except FileExistsError:
            pass
        name = ".local/zaip-aios/runs/" + identifier(opts.id) + ".lock"
        try:
            atomic(local(root / name), b"0", create=True)
        except FileExistsError:
            pass
        with exclusive(root, name):
            answer = run(opts)
        print(json.dumps(answer))
        sys.exit(0 if answer["ok"] else 2)
    except (OSError, ValueError, TypeError, KeyError, subprocess.TimeoutExpired) as e:
        cli.exit(1, f"Teste interrompido: {e}\n")
