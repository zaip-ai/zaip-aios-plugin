"""Planeja e confere uma rotina opcional do Codex. Sem rede, agendador ou processo residente."""
import argparse
import sqlite3
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
SKILLS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILLS / "entender-projeto/scripts"))
from task_queue import local, atomic, exclusive
sys.path.insert(0, str(SKILLS / "definir-metas-empresariais/scripts"))
from goals import lookup

SAMPLES = SKILLS / "entender-projeto/assets/routines"
POLICY = ".agents/policies/autonomy-policy.json"
LEDGER = ".agents/memories/operations/receipts.json"
LEVELS = ("Advisory", "Assisted", "Supervised", "Autonomous", "Executive")


def need(ok, why):
    if not ok:
        raise ValueError(why)


def key(value):
    need(isinstance(value, str) and re.fullmatch("[a-z0-9][a-z0-9-]{1,58}", value), "Use ID estável em inglês, minúsculas e hífens.")
    return value


def number(value):
    need(type(value) is int and value >= 0, "Use inteiros não negativos em unidades mínimas da moeda.")
    return value


def digest(raw):
    return sha256(raw).hexdigest()


def encode(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def checked(root, relative):
    path = root / relative
    need(path.resolve().is_relative_to(root), "Destino fora do projeto.")
    return local(path)


def required(data, *fields):
    for name in fields:
        v = data.get(name)
        need(isinstance(v, str) and v.strip() and v == v.strip() and v.isprintable(), f"Confira {name}.")


def definition(config, identifier):
    key(identifier)
    required(config, "business", "timezone", "currency", "expires", "approval")
    need(re.fullmatch("[A-Z]{3}", config["currency"]), "Moeda inválida.")
    need(datetime.fromisoformat(config["expires"]) > datetime.now(timezone.utc), "Política vencida.")
    for field in ("daily", "weekly", "monthly"):
        number(config[field])
    rules = config["routines"]
    ids = [key(r["id"]) for r in rules]
    need(len(ids) == len(set(ids)) and identifier in ids, "ID ausente ou repetido.")
    rule = rules[ids.index(identifier)]
    required(rule, "goal_id", "sample", "owner", "source", "account", "schedule", "destination", "stop", "mode", "scope")
    need(rule["mode"] in LEVELS and type(rule["enabled"]) is bool, "Modo ou estado inválido.")
    samples = {p.stem: p for p in SAMPLES.glob("*.md") if p.name.casefold() != "readme.md"}
    need(identifier != "process-queue", "ID reservado.")
    if rule["sample"] == "custom":
        # Exige pedido próprio, sem herdar autorização de um exemplo.
        skill = key(rule["skill"])
        need((SKILLS / skill / "SKILL.md").is_file() and skill != "ativar-operacao-autonoma",
             "Escolha uma skill de execução disponível.")
        work = rule["scope"]
    else:
        need(rule["sample"] in samples, "Modelo ausente.")
        sample = samples[rule["sample"]].read_text("utf8")
        skill = re.search(r"Skill · `([a-z0-9-]+)`", sample)[1]
        work = sample.split("\n\n")[2]
        need((SKILLS / skill / "SKILL.md").is_file(), "Skill do modelo ausente.")
        if "<!-- zaip:execution-example -->" not in sample:
            need(rule["actions"] == {}, "Exemplo de análise. Efeitos externos proibidos.")
        else:
            required(rule, "campaign", "brand", "voice", "identity")
    if "campaign" in rule:
        for option in ("requires_marketing","containment_only"):
            need(type(rule.get(option,False)) is bool,"Use booleanos para controles.")
        name = key(rule["campaign"])
        number(rule["campaign_budget"])
        need(number(rule.get("round_minutes",15))>0,"Janela inválida.")
        grants = rule.get("operations",[])
        need(isinstance(grants,list) and set(grants)<=set("manage record evaluate close validate tomorrow learn rebuild".split()),
             "Permissões internas inválidas.")
        need(not grants or rule["mode"] in LEVELS[2:], "Modo apenas consultivo.")
        if rule["sample"] != "custom" and "<!-- zaip:execution-example -->" not in sample:
            need(not grants,"Exemplo de análise não concede escrita operacional.")
        need(number(rule.get("context_budget",1800))>=320,"Orçamento mínimo 320.")
        if rule.get("close_time"):
            from continuity import zone
            from datetime import time
            resolved = zone(config["timezone"])
            if getattr(resolved,"key",None) is None and config["timezone"]=="America/Sao_Paulo":
                work += " Fuso IANA indisponível. Confirme UTC-03:00 fixo para São Paulo antes de aprovar."
            time.fromisoformat(rule["close_time"])
            need(rule.get("money_unit","BRL")==config["currency"],"Confira a unidade monetária da meta.")
        need(number(rule["min_margin_bps"]) <= 10000, "Margem inválida.")
        for peer in rules:
            if peer.get("campaign") == name:
                need(all(peer[k] == rule[k] for k in ("account","goal_id","campaign_budget","min_margin_bps")),
                     "Regras da campanha divergentes.")
        work += " Siga campaign.md da skill ativar-operacao-autonoma. Execute campaign.py show, trate pendências e siga continuity.md. Registre só mudanças e confirme a leitura com ack."
    if rule["actions"]:
        from decision import guarded
        need(not rule.get("requires_marketing") or rule.get("campaign"),"Marketing exige triagem.")
        need(not guarded(skill) or rule.get("campaign"),"Ação comercial exige campanha e triagem.")
        required(rule, "brand", "voice", "identity")
    for effect, cap in rule["actions"].items():
        key(effect)
        need(effect == skill, "Ação divergente da skill aprovada.")
        number(cap)
        need((SKILLS / effect / "SKILL.md").is_file(), "Ação fora do catálogo.")
        need(rule["mode"] in LEVELS[2:], "Modo sem efeitos.")
    summary = {k: config[k] for k in ("business", "timezone", "currency", "daily", "weekly",
                                       "monthly", "expires", "approval")}
    # O cadastro vincula os termos ao conteúdo aprovado. Ligamento e pausa são chaves separadas.
    terms = {**summary, "rule": {k: v for k, v in rule.items() if k != "enabled"}}
    text = (f"# {identifier}\n<!-- zaip:managed -->\n\nRotina ZAIP: {identifier}\n\n"
            f"Use `{skill}`. {work}\n\n"
            "Confira setup, política e mandato. Efeito externo só via gate.py isolado, jamais pelo conector direto. Limite-se a uma rodada. "
            "Restrições do modelo prevalecem. Sem fonte confiável, pare. "
            "Só informe novidade material, decisão ou falha no destino aprovado.\n\n"
            "```json\n" + encode(terms).decode() + "```\n")
    return rule, text.encode()


def plan(root, config, identifier, command, pin=None, *, archive=False, now=None):
    rule, raw = definition(config, identifier)
    goal = lookup(root, rule["goal_id"], archive=archive, now=now)
    # Mudanças de meta exigem novo pin e nova assinatura do proprietário.
    contract = {"goal_sha256": digest(encode(goal))}
    raw += b"\n```json\n" + encode(contract) + b"```\n"
    path = checked(root, f".agents/routines/{identifier}.md")
    result = {"id": identifier, "goal": goal, "file": path.relative_to(root).as_posix(),
              "sha256": digest(raw), "schedule": rule["schedule"], "timezone": config["timezone"]}
    if command == "preview":
        return {**result, "definition": raw.decode(), "status": "prévia"}
    need(pin == result["sha256"], "Escopo diferente da prévia aprovada.")
    if command == "prepare" and not path.exists():
        need(path.parent.is_dir(), "Prepare a pasta do projeto.")
        atomic(path, raw, create=True)
    need(path.read_bytes() == raw, "Definição alterada. Reconcilie antes de prosseguir.")
    if command == "prepare":
        return {**result, "status": "arquivo preparado, sem cadastro"}
    need(config["enabled"] is True and rule["enabled"] is True, "Operação pausada.")
    return {**result, "status": "definição conferida", "mode": rule["mode"]}


def transact(root, config, args, payload):
    import ledger
    import continuity as store
    from decision import screen, whatsapp_hold
    identifier = args.id
    action = key(payload["action"])
    required(payload, "account", "event")
    identity = digest(encode([payload["account"],action,payload["event"]]))
    with ledger.transaction(root) as db:
        if args.command=="settle":
            # Conciliação de efeito anterior não depende do saldo de leitura nem da vigência da meta.
            return ledger.settle(db,identifier,identity,payload)
        current = plan(root,config,identifier,"check",args.pin)
        rule = next(r for r in config["routines"] if r["id"]==identifier)
        if notice := whatsapp_hold(rule, payload):
            raise ValueError(notice)
        need(action in rule["actions"] and all(rule[k]==payload.get(k) for k in
             ("account","destination","brand","voice","identity")),"Fora da alçada.")
        need(not ledger.row(db,identity),"Evento já reservado.")
        if rule.get("campaign"):
            need(not db.execute("SELECT 1 FROM receipts WHERE account=? AND event=?",
                 (payload["account"],payload["event"])).fetchone(),"Efeito já registrado em outra rotina.")
        amount = number(payload["amount"])
        need(amount<=rule["actions"][action],"Limite por ação excedido.")
        scope = None
        if rule.get("campaign"):
            scope = store.scope_id(config,rule)
            last = store.last_round(db,scope)
            need(last["status"]=="open" and last["goal_version"]==store.stamp(current["goal"])
                 and last["pin"]==args.pin and last["verdict"]=="verify-and-reserve"
                 and last["routine"]==identifier and last["business_key"]==payload["event"]
                 and last["action"]==action and last["amount"]==amount,"Reavalie a rodada antes de reservar.")
            need(not screen(rule,payload) and last.get("screen")==store.screen_id(payload),
                 "Revalide elegibilidade e evidências da rodada.")
            need(not ledger.pending(db,scope),"Concilie a reserva pendente.")
            need(ledger.spent(db,scope)+amount<=rule["campaign_budget"],"Teto da campanha excedido.")
        buckets = ledger.caps(db,config,amount)
        item = dict(id=identifier,action=action,amount=amount,state="pending",scope=scope,event=payload["event"],
                    campaign=rule.get("campaign"),goal=rule["goal_id"],pin=args.pin,currency=config["currency"],**buckets)
        ledger.insert(db,identity,item,payload["account"])
        result = dict(reservation=identity,status="pending",authorized=False)
        if "object" in payload:
            need(isinstance(payload["object"],str) and re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9._-]{0,119}",payload["object"]),
                 "Objeto inválido.")
            result["request"] = dict(routine=identifier,account=payload["account"],event=payload["event"],
                                     object=payload["object"],amount=amount,pin=args.pin,action=action)
            db.execute("CREATE TABLE IF NOT EXISTS intents(ref TEXT PRIMARY KEY, digest TEXT)")
            db.execute("INSERT INTO intents VALUES(?,?)",(identity,digest(store.compact(result["request"]).encode())))
        return ledger.charge(db,rule,result) if scope else result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["list", "preview", "prepare", "check", "reserve", "settle", "status"])
    p.add_argument("--project", type=Path, required=True)
    p.add_argument("--id")
    p.add_argument("--pin")
    a = p.parse_args()
    root = a.project.resolve(strict=True)
    if a.command == "list":
        return {"examples": sorted(f.stem for f in SAMPLES.glob("*.md") if f.name.casefold() != "readme.md"), "scheduler": "não consultado"}
    if a.command == "status":
        import ledger
        with exclusive(root), ledger.transaction(root) as db:
            return ledger.totals(db)
    key(a.id)
    need(json.loads(checked(root, ".agents/zaip-aios/setup.json").read_bytes())["enabled"] is True,
         "Projeto desativado.")
    if a.command in ("reserve", "settle"):
        payload = json.load(sys.stdin)
        with exclusive(root):
            need(json.loads(checked(root, ".agents/zaip-aios/setup.json").read_bytes())["enabled"] is True,
                 "Projeto desativado.")
            result = transact(root, json.loads(checked(root, POLICY).read_bytes()), a, payload)
            from admin import refresh
            refresh(root)
            return result
    config = json.loads(checked(root,POLICY).read_bytes())
    if a.command == "prepare":
        with exclusive(root):
            result = plan(root,json.loads(checked(root,POLICY).read_bytes()),a.id,a.command,a.pin)
            from admin import refresh
            refresh(root)
            return result
    result = plan(root,config,a.id,a.command,a.pin)
    rule = next(r for r in config["routines"] if r["id"]==a.id)
    if a.command=="check" and rule.get("campaign"):
        import ledger
        with exclusive(root), ledger.transaction(root) as db:
            return ledger.charge(db,rule,result)
    return result


if __name__ == "__main__":
    try:
        sys.stdout.buffer.write((json.dumps(main(),ensure_ascii=False,separators=(",",":"))+"\n").encode())
    except (sqlite3.Error, KeyError, OSError, AttributeError, ValueError, TypeError, IndexError) as exc:
        sys.exit(f"Operação interrompida: {exc}")
