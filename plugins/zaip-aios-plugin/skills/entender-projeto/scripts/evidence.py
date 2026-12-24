"""Verificações declarativas locais. Uma regra nunca executa o conteúdo de um arquivo."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import re
import unicodedata


LEVELS = ("Lite", "Default", "Critical")
ENVIRONMENTS = ("local", "homologacao", "producao")
HIGH_RISK = {"seguranca", "dados-criticos", "migracao", "cobranca", "autorizacao",
             "irreversivel", "reversao-complexa", "producao", "acao-externa",
             "contingencia", "contrato-entre-repositorios", "fila-persistente"}
CROSS_SCOPE = {"modulo", "modulos", "pacote", "areas"}
MODES = {"inspecao", "teste", "revisao", "integracao", "regressao", "contrato",
         "seguranca", "reversao", "conciliacao", "acessibilidade", "comparacao"}


def inferred_signals(scope, criteria):
    """Detecte operações de risco, sem tratar uma menção editorial como execução."""
    signals = set()
    action = (r"(?:(?:alter|mud|ajust|liber|configur|implement|adicion|cri|ativ|desativ|"
              r"process|integr|atualiz|grav|import|export|envi|rotacion|autoriz)(?:ar|e)|"
              r"bloquear|bloqueie|trocar|troque|corrigir|corrija|permitir|permita|conceder|conceda|revogar|revogue|"
              r"remover|remova|excluir|exclua|modificar|modifique|restringir|restrinja)")
    migration = r"(?:migrar|migre|migracao|migracoes)"
    billing = r"(?:cobrar|cobre|estornar|estorne|debitar|debite|reembolsar|reembolse)"
    deploy = r"(?:publicar|publique|implantar|implante|subir|suba|(?:fazer|faca|executar|execute) (?:o )?deploy)"
    retry = r"(?:reprocessar|reprocesse|reenfileirar|reenfileire|reexecutar|reexecute|repetir|repita|retentar|retente|reenviar|reenvie)"
    promote = r"(?:promover|promova|acionar|acione|ativar|ative|assumir|assuma|comutar|comute|executar|execute)"
    commands = rf"(?:{action}|{migration}|{billing}|{deploy}|{retry}|{promote}|apague|apagar)"
    editorial = (r"(?:texto|copy|legenda|rotulo|titulo|mensagem|redacao|grafia|documentacao|manual|guia|"
                 r"descricao|ortografia|erro de digitacao)")
    patterns = {
        "migracao": rf"\b{migration}\b.{{0,60}}\b(?:dados|base|banco|tabela\w*|registros|contas|clientes|schema\w*)\b",
        # “O teste cobre o botão” descreve cobertura, não uma ação de cobrança.
        "cobranca": rf"^\s*(?:(?:agora|tambem|apenas|so)\s+)*cobre\b|\b(?!cobre\b){billing}\b",
        "irreversivel": r"\b(?:irreversivel|irreversiveis|(?:apagar|apague|excluir|exclua) definitivamente|exclusao definitiva|sem reversao)\b",
        "producao": rf"\b{deploy}\b.{{0,40}}\bproducao\b",
        "modulos": r"\b(?:entre|varios|multiplos|dois|tres|\d+)\s+modulos\b",
        "areas": r"\b(?:entre|varias|multiplas|duas|tres|\d+)\s+areas\b",
        "pacote": r"\b(?:empacotar|empacote|(?:gerar|gere|montar|monte|validar|valide) (?:o )?pacote)\b",
    }
    objects = {
        "autorizacao": r"permissoes|permissao|autorizacao|autorizacoes|acessos?|privilegios|papeis|alcadas?|rbac|rls",
        "seguranca": r"seguranca|autenticacao|senhas?|credenciais|tokens? de acesso|segredos|oauth|mfa|firewall",
        "dados-criticos": r"dados (?:criticos|financeiros|pessoais|sensiveis|bancarios|de saude|de clientes)",
        "cobranca": r"cobrancas?|pagamentos?|faturamento|estornos?|reembolsos?|debitos?",
    }
    # A mudança pode ocorrer em código local. O alcance do risco independe
    # do ambiente em que a candidata será validada.
    risk_change = rf"(?:{action}|{retry}|aplicar|aplique|adotar|adote|reprocessamento|alteracao|mudanca|ajuste|implementacao|correcao|troca|modificacao)"
    persistence = r"(?:persistentes?|persistidas?|duravel|duraveis|redis|bullmq|rabbitmq|kafka|banco de dados|dlq|dead[ -]letter)"
    retry_policy = rf"(?:{retry}|reprocessamento|retr(?:y|ies)|backoff|retentativas?|novas? tentativas?|tentativas? de reenvio)"
    explanation = (r"^\s*(?:(?:por favor|apenas|so|somente|me|quero|preciso|entender|saber)\s+)*"
                   r"(?:explique|explicar|descreva|descrever|documente|documentar|esclareca|"
                   r"o que (?:e|significa)|como (?:funciona|fazer|posso|reprocessar|promover|alterar|configurar)|qual (?:a|o)|"
                   r"exemplo|explicacao|documentacao|duvida|hipotese|e se)\b")
    for text in (scope, *criteria):
        plain = unicodedata.normalize("NFKD", text.casefold()).encode("ascii", "ignore").decode()
        # O veto cobre infinitivos encadeados. Outro imperativo pode iniciar uma nova ordem.
        plain = re.sub(r"\be\s+(?=(?!\w+r\b)" + commands + r"\b)", ", ", plain)
        plain = re.sub(r"\b(?:sem(?! reversao)|nao|nunca|nem|nenhum|nenhuma)\b.*?(?=[,;.!?\n]|\b(?:mas|porem|depois)\b|$)", "", plain)
        # A intenção explicativa cobre os infinitivos coordenados na mesma
        # oração. Uma segunda ordem afirmativa já está em segmento próprio.
        segments = re.split(r"[,;.!?\n]|\b(?:mas|porem|depois)\s+(?=" + commands + r"\b)", plain)
        parts = (part for segment in segments if not re.match(explanation, segment)
                 for part in re.split(r"\b(?:e|ou)\s+(?=" + commands + r"\b)", segment))
        for part in parts:
            if re.search(r"\b(?:" + action + r"|revise|revisar|edite|editar)\s+(?:(?:so|apenas|somente|o|a|um|uma)\s+)*" + editorial + r"\b", part):
                continue
            for signal, pattern in patterns.items():
                if re.search(pattern, part):
                    signals.add(signal)
            for signal, target in objects.items():
                if re.search(r"\b" + action + r"\b.{0,70}\b(?:" + target + r")\b", part):
                    signals.add(signal)
            if re.search(rf"\b(?:{retry}|reprocessamento)\b.{{0,80}}\b(?:{objects['cobranca']}|faturas?|transacoes financeiras)\b", part):
                signals.add("cobranca")
            if re.search(rf"\b(?:{promote}|promocao|acionamento)\b.{{0,55}}\b(?:contingencia|failover|standby|replica secundaria|(?:servidor|vps|no|instancia) (?:de )?reserva)\b", part):
                signals.add("contingencia")
            change = re.search(rf"\b{risk_change}\b", part)
            if (change and re.search(r"\b(?:contratos?|schemas?|esquemas? de eventos?|interfaces? de api)\b", part)
                    and (re.search(r"\b(?:repositorios|repos|multi[ -]?repo|outro repositorio|inter[ -]?repositorios?)\b", part)
                         or len(re.findall(r"\b(?:repositorio|repo)\b", part)) >= 2)):
                signals.add("contrato-entre-repositorios")
            if ((change or re.match(r"^\s*(?:retry|retentativas?|backoff)\b", part))
                    and re.search(rf"\b{retry_policy}\b", part)
                    and re.search(r"\b(?:filas?|queues?|bullmq|rabbitmq|kafka|dlq)\b", part)
                    and re.search(rf"\b{persistence}\b", part)):
                signals.add("fila-persistente")
    return signals


def plan(level, signals, environment, authorization=None):
    """O risco define o piso da prova. O ambiente delimita a observação, sem autorizar efeitos."""
    signals = sorted(set(signals))
    if set(signals) - HIGH_RISK - CROSS_SCOPE or environment not in ENVIRONMENTS:
        raise ValueError("Ambiente ou sinal de risco desconhecido.")
    if environment != "local" and not specific(authorization):
        raise ValueError("Indique a autorização existente para conferir este ambiente.")
    if environment == "local" and authorization is not None:
        raise ValueError("A validação local dispensa autorização de ambiente externo.")
    expanded = bool(CROSS_SCOPE.intersection(signals))
    critical = bool(HIGH_RISK.intersection(signals)) or environment == "producao"
    level = level or ("Critical" if critical else "Default")
    if level not in LEVELS or (critical and level != "Critical") or (expanded and level == "Lite"):
        raise ValueError("Nível de validação insuficiente para o ambiente ou os sinais " + ", ".join(signals))
    minimum = 1 if level == "Lite" else 3 if level == "Critical" or expanded else 2
    return {"nivel": level, "sinais": signals, "ambiente": environment, "autorizacao": authorization,
            "minimo": minimum, "modalidades": 2 if level == "Critical" else minimum}


def proof_rules(policy):
    """Expanda os pisos do plano real sem devolver a autorização nem carregar provas."""
    level = policy["nivel"]
    result = {key: policy[key] for key in ("nivel", "ambiente", "sinais", "minimo", "modalidades")}
    result["teste_obrigatorio"] = level != "Lite"
    result["revisao_independente"] = level == "Critical"
    result["provas"] = (
        "Cubra cada critério no ambiente autorizado. Em validacoes, informe tipo, criterios, referencia, "
        "revisao SHA-256, ambiente, esperado, observado, resultado aprovado e lacunas. "
        "Use observações distintas, sem dados privados. Nunca publique para obter prova.")
    if level != "Lite":
        result["teste"] = "Inclua teste no ambiente do plano."
        if policy["ambiente"] != "local":
            result["teste"] += " Cubra cada critério além de inspeção ou revisão nesse ambiente."
    if level == "Critical":
        result["revisao"] = (
            "Cada referência e SHA-256 testados exigem revisão independente. Identifique revisor diferente "
            "de todos os executores e inclua o parecer JSON correspondente nas referências.")
    elif level == "Default" and policy["minimo"] == 2:
        result["ampliacao"] = "Módulos, pacote ou áreas exigem três verificações de tipos distintos."
    return result


def normalized(value):
    return " ".join(re.findall(r"\w+", value.casefold()))


def specific(value):
    return isinstance(value, str) and normalized(value) not in {
        "", "ok", "feito", "concluído", "aprovado", "passou", "sucesso", "funciona",
        "teste passou", "testes passaram", "tudo certo", "validado", "sem erros", "conforme esperado",
    }


PRIVATE_NOTE = re.compile(
    r"[\w.+-]+@[\w.-]+\.\w+|\b(?:\d[.\s()-]*){10,}\b|"
    r"\b(?:senha|password|token|api[_ -]?key|secret|segredo|authorization|cookie)\s*[:=]|"
    r"\b(?:bearer\s+\S+|sk-[\w-]{10,}|gh[pousr]_[\w-]{10,})|"
    r"-----BEGIN .*PRIVATE KEY|https?://\S*[@?]|(?:^|\s)(?:[a-z]:[\\/]|/(?:home|users)/|\.local[\\/])",
    re.IGNORECASE,
)


def short_notes(values, field):
    """Somente observações curtas e compartilháveis. Nunca ecoe o dado rejeitado."""
    if not isinstance(values, list) or len(values) > 8:
        raise ValueError(f"Use uma lista com até oito itens em {field}.")
    notes, seen = [], set()
    for value in values:
        if (not specific(value) or len(value.encode("utf8")) > 320
                or not value.isprintable() or PRIVATE_NOTE.search(value)):
            raise ValueError(f"Revise {field}. Use frases específicas e curtas, sem dados privados.")
        key = normalized(value)
        if (key in seen or len(key.split()) < 2 or key in {
                "n a", "sem lacuna", "sem lacunas", "sem pendências", "não há", "não se aplica",
                "nao se aplica", "nada a declarar", "não testado", "nao testado", "a definir"}):
            raise ValueError(f"Detalhe cada item de {field} ou use [] se não houver nenhum.")
        seen.add(key)
        notes.append(value.strip())
    return notes


def check_proofs(root, card, report, hashes):
    policy = card["validacao"]
    rows = report.get("validacoes")
    if not isinstance(rows, list) or len(rows) < policy["minimo"]:
        raise ValueError(f"Informe ao menos {policy['minimo']} verificações em validacoes.")
    observations = list(report["evidencias"].values())
    if not all(map(specific, observations)) or len(set(map(normalized, observations))) != len(observations):
        raise ValueError("Registre uma observação específica e distinta para cada critério.")
    modes, covered, target_modes, seen = set(), set(), set(), set()
    tested, reviewed = set(), set()
    refs = set(report["referencias"])
    required = {"tipo", "criterios", "referencia", "revisao", "ambiente", "esperado",
                "observado", "resultado", "lacunas"}
    for row in rows:
        if not isinstance(row, dict) or not required <= row.keys():
            raise ValueError("Verificação incompleta. Confira o exemplo no guia da fila.")
        mode, criteria, env = row["tipo"], row["criterios"], row["ambiente"]
        extras = {"revisor", "parecer"} if mode == "revisao" else set()
        if row.keys() != required | extras or mode not in MODES or row["resultado"] != "aprovado":
            raise ValueError("Modalidade ou campos inválidos, ou verificação sem aprovação.")
        if (not isinstance(criteria, list) or not criteria or len(set(criteria)) != len(criteria)
                or not set(criteria) <= set(card["criterios"])):
            raise ValueError("Vincule a verificação aos critérios exatos da tarefa.")
        if env not in {"local", policy["ambiente"]}:
            raise ValueError("Verificação fora do ambiente autorizado.")
        if not specific(row["esperado"]) or not specific(row["observado"]):
            raise ValueError("Descreva expectativa e resultado observado.")
        short_notes(row["lacunas"], "lacunas")
        observation = normalized(row["observado"])
        if observation in seen:
            raise ValueError("Verificação repetida. Cada observação deve comprovar um resultado próprio.")
        seen.add(observation)
        ref = row["referencia"]
        if ref not in refs or ref not in hashes or row["revisao"] != hashes[ref]:
            raise ValueError("Informe a referência local e o SHA-256 da revisão verificada.")
        if mode == "teste":
            tested.add((ref, row["revisao"]))
        if mode == "revisao":
            by, source = row["revisor"], row["parecer"]
            if not specific(by) or any(normalized(a["executor"]) == normalized(by) for a in card["tentativas"]):
                raise ValueError("A revisão independente exige outro responsável.")
            if source not in refs or source not in hashes or source == ref:
                raise ValueError("Inclua o parecer independente nas referências.")
            opinion = json.loads(file(root, source).read_bytes())
            if not isinstance(opinion, dict) or any(opinion.get(k) != row[k]
                                                    for k in ("revisor", "revisao", "resultado", "observado")):
                raise ValueError("O parecer não corresponde ao revisor, à revisão e ao resultado.")
            reviewed.add((ref, row["revisao"]))
        modes.add(mode)
        if env == policy["ambiente"]:
            target_modes.add(mode)
            if env == "local" or policy["nivel"] == "Lite" or mode not in {"inspecao", "revisao"}:
                covered.update(criteria)
    if covered != set(card["criterios"]):
        raise ValueError("Falta comprovar cada critério no ambiente solicitado.")
    if len(modes) < policy["modalidades"] or (policy["nivel"] != "Lite" and "teste" not in target_modes):
        raise ValueError("Confira as modalidades distintas e inclua o teste no ambiente solicitado.")
    if policy["nivel"] == "Critical" and not tested <= reviewed:
        raise ValueError("Critical exige revisão independente da candidata.")
    if changes(root, hashes):
        raise ValueError("Arquivo alterado durante a verificação.")


def proof_summary(card):
    if "validacao" not in card or card["estado"] != "Concluído":
        return {}
    last = card["tentativas"][-1]
    rows = last["validacoes"]
    policy = card["validacao"]
    signals = list(policy["sinais"])
    if policy["ambiente"] == "producao":
        signals.append("produção")
    reason = ", ".join(signals) if signals else {
        "Lite": "escopo delimitado", "Default": "validação padrão",
        "Critical": "revisão crítica solicitada"}[policy["nivel"]]
    return {"nivel": policy["nivel"], "ambiente": policy["ambiente"],
            "motivo_nivel": reason, "verificacoes": len(rows),
            "modalidades": sorted({row["tipo"] for row in rows}),
            "lacunas": sorted({gap for row in rows for gap in row["lacunas"]}),
            "alcance": {"local": "Local, sem homologação", "homologacao": "Homologação",
                        "producao": "Produção"}[policy["ambiente"]]}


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
                escopo=attempt["escopo_sha256"][:12], **proof_summary(card))


def statement(card, hashes, test, observations, references, validations=None):
    current = card["tentativas"][-1]
    if not isinstance(observations, dict) or observations.keys() != set(card["criterios"]):
        raise ValueError("Forneça as observações de todos os critérios.")
    report = dict(evidence=observations, refs=references,
                  checkpoints=[m for a in card["tentativas"] for m in a.get("marcos", [])],
                  id=card["id"], attempt=len(card["tentativas"]), started=current["inicio"],
                  executor=current["executor"], scope=card["escopo_aprovado"], spec=card.get("spec_aprovada"),
                  criteria=card["criterios"], files=hashes, decision="approve",
                  test=sha256(json.dumps(test, sort_keys=True).encode()).hexdigest() if test else None)
    if "validacao" in card:
        report["validacoes"] = validations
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
    data = statement(card, hashes, test, report.get("evidencias"), report.get("referencias"), report.get("validacoes"))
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
            validations = None
            if "validacao" in card:
                validations = observations["validacoes"]
                observations = observations["evidencias"]
                check_proofs(root, card, {"validacoes": validations, "evidencias": observations,
                                          "referencias": args.files}, hashes)
            data = statement(card, hashes, test, observations, args.files, validations)
            atomic(file(root, args.out), data, create=True)
            print(data.decode())
    except (OSError, KeyError, TypeError, ValueError) as exc:
        cli.exit(1, f"Revisão interrompida: {exc}\n")
