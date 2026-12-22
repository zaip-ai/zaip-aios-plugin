"""Ficha persistente e decisão de uma rodada. Só arquivos locais. Sem agendador."""
import argparse
import json
from pathlib import Path
import sys
from datetime import datetime, timezone

sys.dont_write_bytecode = True
from operation import checked, exclusive, key, need, number, required, plan, POLICY
from decision import screen, whatsapp_hold
import ledger
import continuity as store
import sqlite3


def opportunities(rows):
    ranked = []
    for row in rows:
        key(row["id"])
        if row.get("eligible") is not True:
            continue
        confidence, saturation = [number(row[k]) for k in ("confidence_bps", "saturation_bps")]
        need(max(confidence, saturation) <= 10000, "Confira confiança e saturação.")
        value = number(row["contribution"]) - number(row["cost"])
        days, effort = number(row["days"]), number(row["hours"])
        need(days and effort, "Prazo e esforço devem ser positivos.")
        score = value * confidence * (10000-saturation) / (10000**2 * days * effort)
        if score > 0:
            ranked.append({"id": row["id"], "score": round(score, 4)})
    return sorted(ranked, key=lambda r: (-r["score"], r["id"]))


def audit(d):
    sales = {}
    for row in d["payments"]:
        required(row, "provider", "account", "transaction", "currency")
        need(row["currency"] == d["currency"] and row["account"] == d["account"], "Conta ou moeda divergente.")
        identity = (row["provider"], row["account"], row["transaction"])
        values = (number(row["paid"]), number(row["refunded"]))
        need(values[1] <= values[0] and sales.setdefault(identity, values) == values,
             "Concilie divergências de pagamento antes de fechar.")
    net = sum(p-r for p, r in sales.values())
    costs = sum(number(d["costs"][k]) for k in ("ai", "messages", "production", "ads", "delivery", "fees"))
    return {"unique_payments": len(sales), "net": net, "costs": costs, "contribution": net-costs,
            "margin": (net-costs)/net if net else None, "reconciled": net == number(d["statement"]),
            "incremental": None}


def inspect_signals(data, rule, budget):
    """Os sinais são observações do agente. Esta triagem só restringe o escopo."""
    if data.get("pending"):
        return "reconcile"
    if data.get("outside_mandate") or (data.get("critical") and not (
            rule.get("containment_only") is True and data.get("containment") is True)):
        return "escalate"
    if rule.get("requires_marketing") is True and "marketing" not in data:
        return "blocked"
    if rule.get("containment_only") is True and data.get("containment") is not True:
        return "blocked"
    if data.get("changed") is not True:
        return "wait"
    if data.get("dependencies") or data.get("capacity_ok") is not True:
        return "blocked"
    veto = screen(rule,data)
    if veto:
        return veto
    if not data.get("action"):
        return "review"
    action = key(data["action"])
    cost = number(data["amount"])
    if (cost > budget or cost > rule["actions"].get(action, -1)
            or any(rule.get(k) != data.get(k) for k in ("account","destination","identity","brand","voice"))):
        return "escalate"
    return "verify-and-reserve"


def step(db, scope, now, records, config, rule, goal, pin, payload):
    state = store.head(db,scope,"round")
    identifier = rule["id"]
    required(payload, "event", "signal", "decision", "next", "owner", "source")
    need(all(len(payload[k])<=180 for k in ("signal","decision","next","owner","source")), "Use referências curtas.")
    key(payload["event"])
    need(state.get("status") not in ("closed","stopped"), "Campanha encerrada.")
    pending = [k for k,v in records.items() if v["state"] == "pending"]
    spent = ledger.spent(db,scope)
    budget = number(rule["campaign_budget"]) - spent
    margin = number(rule["min_margin_bps"])
    need(margin <= 10000, "Margem inválida.")
    signals = {**payload, "pending": pending}
    if payload.get("action") and (type(payload.get("margin_bps")) is not int or not margin <= payload["margin_bps"] <= 10000):
        signals["outside_mandate"] = True
    verdict = inspect_signals(signals, rule, budget)
    status = payload.get("status", "open")
    need(status in ("open", "closed", "stopped", "paused"), "Estado inválido.")
    if state.get("status") == "paused" and status != "paused":
        need(config["approval"] != state["approval"], "Retomada exige nova autorização.")
    if status != "open":
        need(not pending and not payload.get("action"), "Concilie antes de encerrar.")
        verdict = status
    if verdict == "verify-and-reserve":
        required(payload, "business_key")
    fields = ("event","signal","decision","next","owner","source","action","amount","business_key",
              "margin_bps","dependencies","experiment_id","expected","due")
    entry = {k:payload[k] for k in fields if k in payload}
    entry.update(screen=store.screen_id(payload),status=status,approval=config["approval"],verdict=verdict,
                 escalation=bool(payload.get("critical") or verdict=="escalate"),
                 routine=identifier,pin=pin,goal_version=store.stamp(goal),available=budget)
    revision = store.add(db,scope,now,rule,goal,"round",payload["event"],payload["event"],entry)
    result = {"escalation":entry["escalation"],"revision":revision,"verdict":verdict,"pending":pending[:3]}
    if payload.get("action") and (notice := whatsapp_hold(rule, payload)):
        result["aviso"] = notice
    return result


READ = {"show","history","integrity","summary"}
ARCHIVE = READ | {"validate","close","rebuild","ack","evaluate","learn"}
OWNERS = {"close":"John","validate":"Gabi","tomorrow":"Dave","learn":"Gabi"}


def authorize(rule,command,data):
    if command in READ or command=="ack":
        return
    need(rule["mode"] in ("Supervised","Autonomous","Executive"),"Modo sem escrita operacional.")
    grants = rule.get("operations",[])
    if command=="step":
        if data.get("status","open")!="open" or not data.get("action"):
            need("manage" in grants,"Gestão de campanha não autorizada.")
        else:
            need(data["action"] in rule["actions"],"Ação sem mandato.")
    else:
        need(command in grants,"Função interna sem mandato.")
    if command in OWNERS:
        need(rule["owner"]==OWNERS[command],"Responsável sem alçada.")
    if command not in ("rebuild","validate"):
        need(data["owner"]==rule["owner"],"Responsável divergente da política.")
    if command=="record":
        need(data["kind"] in ("action","failure","block","reversal","observation","hypothesis","attribution"),
             "Use o procedimento específico.")
        if data.get("receipt"):
            need(data["action"] in rule["actions"],"Efeito fora do mandato.")


def execute(root,config,identifier,pin,command,data,now,remaining=None):
    goal = plan(root,config,identifier,"check",pin,archive=command in ARCHIVE,now=now)["goal"]
    rule = next(r for r in config["routines"] if r["id"]==identifier)
    key(rule["campaign"])
    authorize(rule,command,data)
    try:
        with ledger.transaction(root) as db:
            result = store.run(db,root,config,rule,goal,command,data,now,
                lambda *args: step(*args,config,rule,goal,pin,data))
            return ledger.charge(db,rule,result,now,remaining)
    except ledger.Exhausted:
        return {"stop":"budget-review","next":"Pare. Não confirme leitura nem repita efeitos. Concilie pendências."}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=["show", "step", "opportunities", "audit", "record", "evaluate", "learn",
        "tomorrow", "ack", "validate", "close", "summary", "history", "integrity", "rebuild"])
    cli.add_argument("--project", type=Path)
    cli.add_argument("--id")
    cli.add_argument("--pin")
    cli.add_argument("--remaining",type=int)
    args = cli.parse_args()
    try:
        data = None if args.command in ("show","integrity","summary","rebuild") else json.load(sys.stdin)
        if args.command in ("opportunities", "audit"):
            out = {"opportunities": opportunities, "audit": audit}[args.command](data)
        else:
            if args.remaining is not None:
                need(args.remaining>=320,"Orçamento da rodada esgotado. Pare.")
            root = args.project.resolve(strict=True)
            with exclusive(root):
                need(json.loads(checked(root, ".agents/zaip-aios/setup.json").read_bytes())["enabled"] is True,
                     "Projeto pausado.")
                out = execute(root,json.loads(checked(root,POLICY).read_bytes()),key(args.id),args.pin,
                              args.command,data,datetime.now(timezone.utc),args.remaining)
                if args.command not in READ | {"ack","validate"} and not out.get("unchanged"):
                    from admin import refresh
                    refresh(root)
        sys.stdout.buffer.write((store.compact(out)+"\n").encode())
    except (sqlite3.Error, ValueError, KeyError, TypeError, OSError, AttributeError, IndexError) as exc:
        sys.exit(f"Campanha interrompida: {exc}")
