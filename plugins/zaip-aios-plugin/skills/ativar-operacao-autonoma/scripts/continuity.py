"""Histórico local esparso. Todas as mutações usam a trava do projeto e uma transação SQLite."""
import json
import sqlite3
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import ledger
from hashlib import sha256

from operation import checked, need, number, required, key, LEDGER

MONEY = ("sales", "recognized", "received", "refunds", "fees", "ads", "ai", "messages", "other")
KINDS = ("action", "failure", "reversal", "block", "observation", "hypothesis", "attribution",
         "learning", "evaluation", "plan", "round", "close")


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":"))


def stamp(value):
    return sha256(compact(value).encode()).hexdigest()[:24]


def instant(text):
    when = datetime.fromisoformat(text)
    need(when.utcoffset() is not None, "Falta fuso.")
    return when


def zone(name):
    if name.startswith("UTC") and len(name) == 9:
        return timezone(time.fromisoformat("00:00" + name[3:]).utcoffset())
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError:
        if name == "America/Sao_Paulo":
            return timezone(-timedelta(hours=3), "UTC-03:00")
        raise ValueError(f"Fuso {name} indisponível. Confirme o deslocamento UTC ou instale tzdata.")


def database(root):
    return ledger.open_store(root,initialize)


def screen_id(payload):
    fields = {k:payload[k] for k in ("marketing","experiment","experiment_id","proof",
                                    "channel","provider","connector","whatsapp_api") if k in payload}
    return stamp(fields) if fields else None


def initialize(root):
    path = checked(root, ".local/zaip-aios/operations/history.sqlite3")
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS journal(
          seq INTEGER PRIMARY KEY, scope TEXT, period TEXT, event TEXT, kind TEXT, subject TEXT,
          at TEXT, routine TEXT, version TEXT, body TEXT, UNIQUE(scope,event));
        CREATE INDEX IF NOT EXISTS by_period ON journal(scope,period,seq);
        CREATE INDEX IF NOT EXISTS by_subject ON journal(scope,subject,seq);
        CREATE INDEX IF NOT EXISTS by_scope ON journal(scope,seq);
        CREATE TABLE IF NOT EXISTS heads(scope TEXT, topic TEXT, seq INTEGER, PRIMARY KEY(scope,topic));
        CREATE TABLE IF NOT EXISTS seen(scope TEXT, routine TEXT, seq INTEGER, version TEXT, PRIMARY KEY(scope,routine));
        CREATE TABLE IF NOT EXISTS refs(id TEXT PRIMARY KEY, body TEXT);
    """)
    return db


def scope_id(config, rule):
    return stamp([config["business"],rule["account"],rule["goal_id"],rule["campaign"],config["currency"]])


def head(db, scope, topic):
    row = db.execute("SELECT body FROM heads JOIN journal USING(scope,seq) WHERE scope=? AND topic=?",
                     (scope,topic)).fetchone()
    return json.loads(row[0]) if row else {}


def check_round(db,scope):
    latest = db.execute("SELECT max(seq) FROM journal WHERE scope=? AND kind='round'",(scope,)).fetchone()[0]
    cache = db.execute("SELECT max(seq) FROM heads WHERE scope=? AND topic='round'",(scope,)).fetchone()[0]
    need(latest==cache,"Estado da campanha inconsistente. Audite e reconstrua antes de retomar.")


def last_round(db,scope):
    check_round(db,scope)
    last = head(db,scope,"round")
    need(last and db.execute("SELECT seq FROM heads WHERE scope=? AND topic='round'",(scope,)).fetchone()[0]
         == revision(db,scope),"Rodada desatualizada.")
    return last


def topic(kind, subject):
    if kind in ("round","plan","learning"):
        return kind
    if kind == "close":
        return "day:" + subject
    return "item:" + subject


def revision(db, scope):
    return db.execute("SELECT coalesce(max(seq),0) FROM journal WHERE scope=?", (scope,)).fetchone()[0]


def add(db, scope, when, rule, goal, kind, subject, event, data):
    ref = stamp(goal)
    db.execute("INSERT OR IGNORE INTO refs VALUES(?,?)", (ref,compact(goal)))
    cursor = db.execute("INSERT INTO journal(scope,period,event,kind,subject,at,routine,version,body) VALUES(?,?,?,?,?,?,?,?,?)",
                        (scope,when.strftime("%Y-%m"),event,kind,subject,when.isoformat(),rule["id"],ref,compact(data)))
    db.execute("INSERT OR REPLACE INTO heads VALUES(?,?,?)",(scope,topic(kind,subject),cursor.lastrowid))
    return cursor.lastrowid


def rebuild(db, scope):
    db.execute("DELETE FROM heads WHERE scope=?", (scope,))
    for r in db.execute("SELECT kind,subject,seq FROM journal WHERE scope=? ORDER BY seq", (scope,)):
        db.execute("INSERT OR REPLACE INTO heads VALUES(?,?,?)",(scope,topic(*r[:2]),r[2]))


def history(db, scope, options):
    size = min(30,number(options.get("limit",5)))
    need(size, "Limite positivo obrigatório.")
    sql = "SELECT * FROM journal WHERE scope=? AND seq>?"
    params = [scope,number(options.get("after",0))]
    for name in ("event","subject","kind","period","routine","version"):
        if options.get(name):
            sql += " AND " + name + "=?"
            params.append(options[name])
    if options.get("open"):
        sql += " AND seq IN (SELECT seq FROM heads WHERE scope=? AND topic LIKE 'item:%') AND kind IN ('action','reversal','failure','block','hypothesis')"
        params.append(scope)
    out = []
    fields = options.get("fields",["event","kind","subject","at","result"])
    need(isinstance(fields,list) and len(fields)<=20, "Selecione até 20 campos.")
    for row in db.execute(sql+" ORDER BY seq LIMIT ?", [*params,size+1]):
        if len(out) == size:
            return dict(items=out,after=out[-1]["seq"])
        item = {**json.loads(row["body"]),**dict(row)}
        if "goal" in fields:
            item["goal"] = json.loads(db.execute("SELECT body FROM refs WHERE id=?", (row["version"],)).fetchone()[0])
        out.append({"seq":row["seq"], **{k:item[k] for k in fields if k in item and k not in ("scope","body")}})
    return dict(items=out)


def finance_revision(db,scope):
    return db.execute("SELECT coalesce(max(seq),0) FROM journal WHERE scope=? AND kind='close'",(scope,)).fetchone()[0]


def revenue_splits(data):
    """Each dimension describes the same recognized amount, in minor units."""
    result = {}
    for field in ("by_channel", "by_product"):
        if field not in data:
            continue
        rows = data[field]
        need(isinstance(rows,dict) and len(rows)<=200,"Confira o detalhamento da receita.")
        total = number(data.get("recognized"))
        names = set()
        for label in rows:
            need(isinstance(label,str) and 0<len(label)<=72 and label.strip()==label and
                 label.isprintable() and label.casefold() not in names,"Confira os nomes de canais e produtos.")
            names.add(label.casefold())
        need(sum(number(n) for n in rows.values())<=total,"A distribuição excede a receita reconhecida.")
        if rows:
            result[field] = rows
    return result


def close_day(db, scope, now, config, rule, goal, data):
    day = date.fromisoformat(data["day"])
    cutoff = datetime.combine(day+timedelta(days=1),time(),now.tzinfo)
    first = instant(goal["start"]).astimezone(now.tzinfo).date()
    need(first<=day and cutoff<=instant(goal["end"]),"Dia fora da meta.")
    need(day.isoformat()==data["day"],"Use YYYY-MM-DD.")
    need(now>=cutoff and instant(data["cutoff"])==cutoff, "Confira virada do dia local.")
    required(data,"source","proof","owner","event")
    key(data["event"])
    need(len(data["proof"])<=160,"Use referência curta.")
    need(data["currency"]==config["currency"] and data["account"]==rule["account"], "Recorte incompatível.")
    need(data["owner"]=="John" and data["source"]==goal["source"], "Confira fonte e fechamento.")
    amounts = {k:number(data[k]) for k in MONEY if data.get(k) is not None}
    if data.get("capacity") is not None:
        amounts["capacity"] = number(data["capacity"])
    complete = (data.get("complete") is True and data.get("validated_by")=="Gabi" and
                all(k in amounts for k in MONEY) and data.get("statement")==amounts["received"]-amounts["refunds"])
    if data.get("complete"):
        need(complete, "Conciliação incompleta ou sem validação.")
    if all(k in amounts for k in MONEY):
        amounts["contribution"] = amounts["recognized"]-sum(amounts[k] for k in MONEY[3:])
        net = amounts["recognized"]-amounts["refunds"]
        amounts["margin"] = round(amounts["contribution"]/net,6) if net>0 else None
    prev = head(db,scope,"day:"+data["day"])
    body = dict(amounts, **{k:data[k] for k in ("day","owner","source","proof","cutoff","currency","account")},
                complete=complete, validated_by=data.get("validated_by"), statement=data.get("statement"))
    body.update(revenue_splits(data))
    if body == prev:
        return {"unchanged":True}
    need(not prev or data.get("replaces")==prev["proof"] and data["proof"]!=prev["proof"],
         "Correção exige referência anterior e nova prova.")
    need(not prev.get("complete") or complete, "Não rebaixe fechamento definitivo.")
    seq = add(db,scope,now,rule,goal,"close",data["day"],data["event"],body)
    return {"revision":seq,"close":body}


def totals(db,scope,first,last):
    values = [json.loads(r[0]) for r in db.execute(
        "SELECT body FROM heads JOIN journal USING(scope,seq) WHERE scope=? AND topic BETWEEN ? AND ? ORDER BY topic",
        (scope,"day:"+str(first),"day:"+str(last)))]
    valid = [r for r in values if r["complete"]]
    count = max(0,(last-first).days+1)
    result = dict(days=len(valid),missing=count-len(valid))
    if valid:
        result.update({k:sum(v[k] for v in valid) for k in (*MONEY,"contribution")})
        net = result["recognized"]-result["refunds"]
        result["margin"] = round(result["contribution"]/net,6) if net>0 else None
        result["last"] = valid[-1]["proof"]
    return result


def performance(db,scope,now,rule,goal):
    start = instant(goal["start"]).astimezone(now.tzinfo).date()
    end = (instant(goal["end"])-timedelta(microseconds=1)).astimezone(now.tzinfo).date()
    first = max(start,date.fromisoformat(rule.get("tracking_start",str(start))))
    last = min(end,now.date()-timedelta(days=1))
    result = totals(db,scope,first,last)
    metric = goal["metric"]
    if (result["days"] and metric in (*MONEY,"contribution") and
            (metric=="sales" or goal["unit"]==rule.get("money_unit","BRL"))):
        factor = 1 if metric=="sales" else number(rule.get("minor_units",100))
        need(factor>0,"Fator monetário inválido.")
        actual, target = result[metric],goal["target"]*factor
        result.update(actual=actual,target=target)
        if not result["missing"] and first==start:
            pace = actual/result["days"]
            forecast = round(pace*((end-first).days+1))
            result.update(balance=target-actual,pace=round(pace,2),forecast=forecast,deviation=forecast-target)
    return dict(total=result,week=totals(db,scope,max(first,last-timedelta(days=last.weekday())),last),
                month=totals(db,scope,max(first,last.replace(day=1)),last))


def observe(db,scope,now,rule,goal,records,data,command):
    kind = {"evaluate":"evaluation","learn":"learning","tomorrow":"plan"}.get(command,data.get("kind"))
    need(kind in KINDS and kind not in ("round","close"), "Tipo inválido.")
    required(data,"subject","event","owner","reason","next","proof")
    subject = key(data["subject"])
    previous = head(db,scope,"item:"+subject)
    if kind=="evaluation":
        need(previous.get("due") and instant(previous["due"])<=now and data.get("mature") is True,
             "Avaliação ainda imatura.")
        required(data,"result")
    if kind=="learning":
        need(previous.get("result") and previous.get("mature") and data.get("validated_by")=="Gabi",
             "Valide a avaliação antes de registrar aprendizado.")
        required(data,"result")
    if kind=="plan":
        report = performance(db,scope,now,rule,goal)["total"]
        need(data["owner"]=="Dave" and data["proof"]==report.get("last"), "Confira o fechamento usado por Dave.")
        required(data,"assignee","due")
        need(instant(data["due"])>now, "Prazo vencido.")
        data["priority"] = ("reconcile" if report["missing"] or "balance" not in report else
                            "review" if report["balance"]<=0 else "recover" if report["deviation"]<0 else "maintain")
    if kind in ("action","reversal","failure","block","hypothesis"):
        required(data,"expected","due")
        instant(data["due"])
    if data.get("receipt"):
        need(kind=="action" and ledger.row(db,data["receipt"])["routine"]==rule["id"],
             "Concilie o custo na rotina de origem.")
        ledger.reconcile_cost(db,scope,data["receipt"],data["action"],data.get("actual_cost"),data["proof"])
    if data.get("actual_cost") is not None:
        number(data["actual_cost"])
    if kind=="action":
        required(data,"action")
        need(not (data.get("internal") is True and data.get("receipt")),"Ação interna não altera recibos.")
        need(data.get("internal") is True or data.get("receipt"),"Ação externa requer recibo.")
    allowed = ("action","experiment","decision","receipt","pending","owner","reason","proof","expected","due",
               "actual_cost","result","next","critical","mature","validated_by","assignee","priority","internal")
    body = {k:data[k] for k in allowed if k in data}
    need(all(type(v) in (str,int,bool) and len(str(v))<=180 for v in body.values()), "Use IDs e notas curtas.")
    if kind=="plan":
        body["goal_version"]=stamp(goal)
        body["finance_revision"]=finance_revision(db,scope)
    if previous.get("due") and not previous.get("mature"):
        need(kind in ("evaluation","learning","plan"),"Resolva a pendência antes de reutilizar o ID.")
    if head(db,scope,topic(kind,subject))==body:
        return {"unchanged":True}
    seq = add(db,scope,now,rule,goal,kind,subject,key(data["event"]),body)
    return dict(revision=seq,priority=body.get("priority"))


def snapshot(db,scope,now,rule,goal,records):
    seq = revision(db,scope)
    seen = db.execute("SELECT seq,version FROM seen WHERE scope=? AND routine=?", (scope,rule["id"])).fetchone()
    cursor = seen[0] if seen else 0
    result = dict(revision=seq,goal=goal["id"],version=stamp(goal),target=goal["target"],end=goal["end"])
    pending = [k for k,v in records.items() if v["state"]=="pending"]
    if pending:
        result.update(stop="reconcile",pending=pending[:3],pending_count=len(pending))
    last = head(db,scope,"round")
    result["status"] = last.get("status","open")
    today = now.date()
    alerts = []
    if rule.get("close_time"):
        previous = today-timedelta(days=1)
        yesterday = head(db,scope,"day:"+str(previous))
        if (previous>=instant(goal["start"]).astimezone(now.tzinfo).date()
                and now.time()>=time.fromisoformat(rule["close_time"]) and not yesterday.get("complete")):
            alerts.append("missing-close:"+str(previous))
        if yesterday.get("complete"):
            result["yesterday"] = {k:yesterday.get(k) for k in ("contribution","capacity","proof")}
        closing = db.execute("""SELECT subject,body FROM heads JOIN journal USING(scope,seq)
            WHERE scope=? AND topic LIKE 'day:%' AND json_extract(body,'$.complete')=1
            ORDER BY topic DESC LIMIT 1""",(scope,)).fetchone()
        if closing:
            result["close"] = json.loads(closing[1])["proof"]
        first = rule.get("tracking_start",instant(goal["start"]).astimezone(now.tzinfo).date().isoformat())
        expected = (previous-date.fromisoformat(first)).days + int(now.time()>=time.fromisoformat(rule["close_time"]))
        done = db.execute("""SELECT count(*) FROM heads JOIN journal USING(scope,seq)
            WHERE scope=? AND topic BETWEEN ? AND ? AND json_extract(body,'$.complete')=1""",
            (scope,"day:"+first,"day:"+str(previous))).fetchone()[0]
        if expected>done:
            alerts.append("gaps:"+str(expected-done))
    rows = db.execute("""SELECT subject,body FROM heads JOIN journal USING(scope,seq)
        WHERE scope=? AND topic LIKE 'item:%' AND kind IN ('action','reversal','failure','block','hypothesis')
        AND (json_extract(body,'$.critical')=1 OR julianday(json_extract(body,'$.due'))<=julianday(?))
        ORDER BY seq""",(scope,(now+timedelta(hours=1)).isoformat())).fetchall()
    if rows:
        result["due"] = [r[0] for r in rows[:5]]
        result["due_count"] = len(rows)
        if len(rows)>5 or any(json.loads(r[1]).get("critical") for r in rows):
            alerts.append("review-pending")
    if last.get("escalation"):
        alerts.append("escalate:"+last["event"])
    if alerts:
        result.update(stop="review",alerts=alerts)
    if seq!=cursor:
        result["after"] = cursor
        result["changes"] = [r[0] for r in db.execute(
            "SELECT event FROM journal WHERE scope=? AND seq>? ORDER BY seq DESC LIMIT 4",(scope,cursor))]
    plan = head(db,scope,"plan")
    if plan:
        if plan.get("finance_revision")!=finance_revision(db,scope) or (rule.get("close_time") and plan["proof"]!=result.get("close")) or plan["goal_version"]!=stamp(goal) or instant(plan["due"])<=now:
            result.setdefault("alerts",[]).append("replan")
            result["stop"]="review"
        result["plan"] = {k:plan.get(k) for k in ("priority","assignee","due","next","proof")}
    elif last:
        result["next"] = last["next"]
    if seen and seen[1]!=stamp(goal):
        result["goal_changed"] = True
    if "stop" not in result and seq==cursor and seen and seen[1]==stamp(goal) and not alerts and not pending and not rows:
        result["unchanged"] = True
    return result


def bounded(result,rule):
    # Um byte UTF-8 por token é um limite superior conservador para BPE com bytes.
    limit = number(rule.get("context_budget",1800))
    need(limit>=320, "Orçamento mínimo 320.")
    if len(compact(result).encode())+1<=limit:
        return result
    return {"stop":"budget-review","revision":result.get("revision"),"pending_count":result.get("pending_count",0),
            "due_count":result.get("due_count",0),"alerts":len(result.get("alerts",[])),
            "next":"Consulte pendências e histórico paginado antes de prosseguir."}


def run(db,root,config,rule,goal,command,data,now,round_fn):
    scope = scope_id(config,rule)
    now = now.astimezone(zone(config["timezone"])) if rule.get("close_time") else now
    records = ledger.pending(db,scope)
    if command in ("show","step"):
        check_round(db,scope)
    if command=="show":
        state = snapshot(db,scope,now,rule,goal,records)
        if now>=instant(goal["end"]):
            state.update(stop="expired-goal")
            state.pop("unchanged",None)
        return state
    if command=="history":
        if data.get("pending_receipts"):
            keys = sorted(k for k,v in records.items() if v["state"]=="pending" and k>data.get("after",""))
            return {"pending":keys[:3],"more":len(keys)>3}
        return history(db,scope,data)
    if command=="summary":
        return performance(db,scope,now,rule,goal)
    if command in ("integrity","rebuild"):
        if command=="rebuild":
            rebuild(db,scope)
        expected = {}
        for row in db.execute("SELECT kind,subject,seq FROM journal WHERE scope=? ORDER BY seq",(scope,)):
            expected[topic(*row[:2])] = row[2]
        actual = dict(db.execute("SELECT topic,seq FROM heads WHERE scope=?",(scope,)))
        return dict(integrity=db.execute("PRAGMA quick_check").fetchone()[0],consistent=expected==actual,
                    revision=revision(db,scope),pending=sum(v["state"]=="pending" for v in records.values()))
    need(data["revision"]==revision(db,scope),"Estado alterado. Retome a leitura.")
    if command=="ack":
        need(data["version"]==stamp(goal),"Meta alterada.")
        db.execute("INSERT OR REPLACE INTO seen VALUES(?,?,?,?)",(scope,rule["id"],data["revision"],stamp(goal)))
        return {"ack":data["revision"]}
    if command=="validate":
        proposal = data["proposal"]
        required(data,"proof")
        need(proposal["owner"]=="John" and proposal["complete"] is True and
             proposal["validated_by"]=="Gabi" and proposal["source"]==goal["source"] and
             proposal["account"]==rule["account"] and proposal["currency"]==config["currency"],
             "Proposta de fechamento divergente.")
        from operation import plan
        pin = plan(root,config,rule["id"],"preview",archive=True,now=now)["sha256"]
        revenue_splits(proposal)
        token = stamp([goal,proposal])
        db.execute("INSERT OR REPLACE INTO validations VALUES(?,?,?,?,?,?)",
                   (scope,token,rule["id"],pin,data["proof"],now.isoformat()))
        return {"validated":token}
    if command=="close":
        if data.get("complete"):
            approval = db.execute("SELECT * FROM validations WHERE scope=? AND digest=?",
                                  (scope,stamp([goal,data]))).fetchone()
            need(approval and approval["routine"]!=rule["id"],"Validação de Gabi ausente ou desatualizada.")
            from operation import plan
            plan(root,config,approval["routine"],"check",approval["pin"],archive=True,now=now)
        return close_day(db,scope,now,config,rule,goal,data)
    if command=="step":
        if head(db,scope,"round").get("status") in ("closed","stopped"):
            raise ValueError("Campanha encerrada.")
        if data.get("action") and rule.get("containment_only") is not True and not any(v["state"]=="pending" for v in records.values()):
            current = snapshot(db,scope,now,rule,goal,records)
            if any(a.startswith(("gaps:", "missing-close:", "review-pending","replan")) for a in current.get("alerts",[])):
                data["outside_mandate"] = True
        return round_fn(db,scope,now,records)
    return observe(db,scope,now,rule,goal,records,data,command)
