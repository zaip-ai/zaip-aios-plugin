"""Verificações declarativas locais. Uma regra nunca executa o conteúdo de um arquivo."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import re


def file(root, name):
    from task_queue import local
    if not isinstance(name, str) or not name or ":" in name or "\\" in name or "\\x00" in name:
        raise ValueError("Use caminho local com /.")
    p = Path(name)
    if p.anchor or any(x in ("", ".", "..") or x.rstrip(" .") != x or Path(x).is_reserved()
                       for x in name.split("/")):
        raise ValueError("Caminho fora do projeto.")
    return local(root / p)


def digest(path):
    with path.open("rb") as f:
        h = sha256()
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
        return h.hexdigest()


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.links.append(value)


def validate(root, card, rules):
    if not isinstance(rules, dict) or not rules or not rules.keys() <= set(card["criterios"]):
        raise ValueError("Vincule cada verificação a um critério existente.")
    for rule in rules.values():
        if not isinstance(rule, dict) or set(rule) - {"file", "sha256", "contains", "links", "json", "test", "review"}:
            raise ValueError("Regra inválida.")
        file(root, rule.get("file"))
        if "sha256" in rule and not re.fullmatch("[a-f0-9]{64}", str(rule["sha256"])):
            raise ValueError("SHA-256 inválido.")
        if "contains" in rule and (not isinstance(rule["contains"], str) or not rule["contains"].strip()):
            raise ValueError("Texto de teste vazio.")
        if "review" in rule:
            reviewer = rule["review"]
            if (not isinstance(reviewer, dict) or set(reviewer) != {"by", "key"}
                    or not isinstance(reviewer["by"], str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", reviewer["by"])
                    or not isinstance(reviewer["key"], str)
                    or not re.fullmatch(r"ssh-ed25519 [A-Za-z0-9+/]{68}", reviewer["key"])):
                raise ValueError("Informe o revisor e sua chave pública Ed25519 sem comentário.")
        for flag in ("links", "json", "test"):
            if flag in rule and rule[flag] is not True:
                raise ValueError("A verificação deve ser verdadeira.")


def verify(root, card, references, run=None):
    rules = card.get("checks", {})
    if rules:
        validate(root, card, rules)
    hashes = {}
    for ref in references:
        if re.match(r"^(https?://|id:)", ref) or re.fullmatch(r"[\w-]+", ref):
            continue
        name = ref.removeprefix("arquivo:").replace("\\", "/")
        hashes[name] = digest(file(root, name))
    for key, rule in rules.items():
        name = rule["file"]
        path = file(root, name)
        if name not in hashes:
            raise ValueError(f"Inclua {name} nas referências de {key}.")
        if rule.get("sha256", hashes[name]) != hashes[name]:
            raise ValueError(f"Versão divergente em {key}.")
        if rule.get("test"):
            if not run or not run.get("ok") or run.get("files", {}).get(name) != hashes[name]:
                raise ValueError(f"Execute o teste da versão atual de {name}.")
            for target, original in run["files"].items():
                if digest(file(root, target)) != original:
                    raise ValueError(f"Teste desatualizado em {target}.")
                hashes[target] = original
        if rule.keys() & {"contains", "json", "links"}:
            text = path.read_text("utf-8-sig")
            if rule.get("contains", "") not in text:
                raise ValueError(f"Conteúdo ausente em {key}.")
            if rule.get("json"):
                json.loads(text)
            if rule.get("links"):
                parser = Links()
                parser.feed(text)
                parser.close()
                for link in parser.links:
                    url = urlsplit(link)
                    if url.scheme or url.netloc or not url.path:
                        continue
                    target = (root if url.path.startswith("/") else path.parent) / unquote(url.path.lstrip("/"))
                    import os
                    target = Path(os.path.abspath(target))
                    name2 = target.relative_to(root).as_posix()
                    hashes[name2] = digest(file(root, name2))
    return hashes


def changes(root, hashes):
    result = []
    for name, value in hashes.items():
        try:
            if value == digest(file(root, name)):
                continue
        except (ValueError, OSError):
            pass
        result.append(name)
    return result


def compact(card):
    attempt = card["tentativas"][-1]
    receipt = card.get("registro_memoria", {})
    return dict(id=card["id"], estado=card["estado"], executor=attempt["executor"],
                tentativa=len(card["tentativas"]), resultado=attempt["resultado"], proximo=attempt["proximo"],
                referencias=attempt.get("referencias", []), evidencias=attempt.get("evidencias", {}),
                evento=receipt.get("evento"), arquivo=receipt.get("arquivo"),
                checks=len(card.get("checks", {})), arquivos=len(attempt.get("hashes", {})),
                escopo=attempt["escopo_sha256"][:12])


def statement(card, hashes, test, observations, references):
    current = card["tentativas"][-1]
    if not isinstance(observations, dict) or observations.keys() != set(card["criterios"]):
        raise ValueError("Forneça as observações de todos os critérios.")
    report = dict(evidence=observations, refs=references,
                  checkpoints=[m for a in card["tentativas"] for m in a.get("marcos", [])],
                  id=card["id"], attempt=len(card["tentativas"]), started=current["inicio"],
                  executor=current["executor"], scope=card["escopo_aprovado"], spec=card.get("spec_aprovada"),
                  criteria=card["criterios"], files=hashes, decision="approve",
                  test=sha256(json.dumps(test, sort_keys=True).encode()).hexdigest() if test else None)
    return json.dumps(report, separators=(",", ":"), sort_keys=True).encode()


def reviews(root, card, hashes, test, signatures, report):
    import subprocess
    from tempfile import TemporaryDirectory
    expected = {}
    for rule in card.get("checks", {}).values():
        if "review" in rule:
            by, key = rule["review"]["by"], rule["review"]["key"]
            if any(a["executor"].strip().casefold() == by.casefold() for a in card["tentativas"]):
                raise ValueError("O executor não pode revisar sua própria entrega.")
            if expected.setdefault(by, key) != key:
                raise ValueError("Chaves divergentes para o revisor.")
    if not isinstance(signatures, dict) or signatures.keys() != expected.keys():
        raise ValueError("Informe as assinaturas de todos os revisores aprovados.")
    if not expected:
        return {}
    if set(signatures.values()).intersection(hashes):
        raise ValueError("Separe as assinaturas dos arquivos testados.")
    data = statement(card, hashes, test, report.get("evidencias"), report.get("referencias"))
    receipts = {}
    with TemporaryDirectory() as folder:
        signers = Path(folder) / "signers"
        proof = Path(folder) / "signed"
        for by, key in expected.items():
            signers.write_bytes(f"{by} {key}\n".encode())
            src = file(root, signatures[by])
            if src.stat().st_size > 8192:
                raise ValueError("Assinatura inválida.")
            proof.write_bytes(src.read_bytes())
            try:
                subprocess.run(["ssh-keygen", "-Y", "verify", "-f", str(signers), "-I", by,
                                "-n", "zaip-task-review", "-s", str(proof)], input=data,
                               capture_output=True, check=True, timeout=10)
            except subprocess.SubprocessError:
                raise ValueError("Assinatura inválida ou revisão desatualizada.")
            receipts[signatures[by]] = digest(proof)
    if changes(root, {**hashes, **receipts}):
        raise ValueError("Revisão alterada durante a conferência.")
    return receipts


if __name__ == "__main__":
    import argparse
    import recovery
    from task_queue import paths, read_cards, approval, identifier, ACTIVE, atomic, exclusive, BACKLOG
    cli = argparse.ArgumentParser(description="Prepare uma revisão. Confira o conteúdo antes de assinar.")
    cli.add_argument("id")
    cli.add_argument("files", nargs="+")
    cli.add_argument("--out", required=True)
    cli.add_argument("--proof", required=True)
    args = cli.parse_args()
    root = Path.cwd()
    try:
        from project_config import consultar
        if not consultar(root)["ativo"]:
            raise ValueError("Projeto pausado.")
        with exclusive(root, BACKLOG):
            layout = paths(root)
            card = read_cards(layout)[identifier(args.id)]
            approval(layout, card)
            if card["estado"] != ACTIVE:
                raise ValueError("Assuma a tarefa.")
            test = recovery.record(root, card)
            hashes = verify(root, card, args.files, test)
            if card.get("partitions"):
                from workspace import integrated
                hashes.update(integrated(root, card))
            if test:
                if not test["ok"] or changes(root, test["files"]):
                    raise ValueError("Teste pendente.")
                hashes.update(test["files"])
            observations = json.loads(file(root, args.proof).read_bytes())
            data = statement(card, hashes, test, observations, args.files)
            atomic(file(root, args.out), data, create=True)
            print(data.decode())
    except (OSError, KeyError, TypeError, ValueError) as exc:
        cli.exit(1, f"Revisão interrompida: {exc}\n")
