"""Ponto de execução isolado. Copiar para o diretório protegido, executar com python -I.
Não carrega scripts do projeto, não usa relógio nem caminhos recebidos na solicitação.
"""
import hashlib
import json
import re
import sqlite3
import sys
import unicodedata
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

HOME = Path(__file__).resolve().parent
DB = HOME / "secure.sqlite3"
SCHEMA = """
CREATE TABLE state(id INTEGER PRIMARY KEY CHECK(id=1), pub BLOB, policy TEXT, rev INTEGER, locks TEXT,
                   extra TEXT, tip TEXT, incident INTEGER);
CREATE TABLE audit(seq INTEGER PRIMARY KEY, body TEXT, digest TEXT);
CREATE TABLE effects(account TEXT, event TEXT, routine TEXT, campaign TEXT, channel TEXT, ts TEXT,
                     day TEXT, week TEXT, month TEXT, reserve INTEGER, actual INTEGER, proof TEXT,
                     request TEXT, adapter TEXT, PRIMARY KEY(account,event));
CREATE INDEX period ON effects(month,day);
CREATE INDEX pending ON effects(actual,account);
CREATE INDEX campaign ON effects(campaign);
"""
ALLOWED = {"pause", "publish", "message", "deliver", "update-crm", "test", "allocate", "refund", "offer"}
DIVISIONS = {"finance","operations","growth","technology","product","business"}


def now():
    return datetime.now(timezone.utc)


def require(value, msg):
    if not value:
        raise ValueError(msg)


def money(x):
    require(type(x) is int and 0 <= x < 10**15, "Valor inválido")
    return x


def raw(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def token(s):
    require(isinstance(s, str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,119}", s), "ID inválido")
    return s


def clock(t):
    return t.date().isoformat(), t.strftime("%G-W%V"), t.strftime("%Y-%m")


def read(root, name):
    path = root / ".agents" / name
    require(path.resolve(strict=True) == path and path.is_file() and path.stat().st_size <= 2**20,
            "Origem inválida")
    return path.read_bytes()


def sources(root):
    policy = json.loads(read(root, "policies/autonomy-policy.json"))
    goals = json.loads(read(root, "goals/goals.json"))
    return dict(project=str(root), policy=policy, goals=goals,
                mandate=sha(read(root, "policies/ceo-mandate.md")),
                pins={token(r["id"]):sha(read(root, "routines/"+r["id"]+".md"))
                      for r in policy["routines"] if r["enabled"] is True and r["actions"]})


def state(db):
    row = db.execute("SELECT * FROM state WHERE id=1").fetchone()
    require(row is not None, "Autoridade ausente")
    return dict(row)


def journal(db, kind, data):
    previous = state(db)["tip"]
    body = raw(dict(at=now().isoformat(),kind=kind,data=data))
    h = sha((previous+body).encode())
    db.execute("INSERT INTO audit(body,digest) VALUES(?,?)",(body,h))
    db.execute("UPDATE state SET tip=?",(h,))


def audit(db):
    tip = ""
    n = 0
    signed_policy = {}
    expected = {}
    rev = 0
    st = state(db)
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    key = Ed25519PublicKey.from_public_bytes(st["pub"])
    for body, digest in db.execute("SELECT body,digest FROM audit ORDER BY seq"):
        n += 1
        tip = sha((tip+body).encode())
        require(tip == digest,"Trilha divergente")
        event = json.loads(body)
        item = event["data"]
        if event["kind"]=="owner":
            cmd=item["command"]
            key.verify(bytes.fromhex(item["signature"]), b"ZAIP-502:"+raw(cmd).encode())
            require(cmd["revision"]==rev,"Ordem fora de sequência")
            rev+=1
            if cmd["op"]=="install":
                signed_policy=cmd["document"]
        elif event["kind"]=="reserve":
            order=item["order"]
            expected[(order["account"],order["event"])]=[raw(order),order["amount"],None,None]
        elif event["kind"]=="settle":
            expected[(item["account"],item["event"])][2:]=[item["actual_cost"],item["receipt"]]
    require(st["rev"]==rev and st["policy"]==raw(signed_policy),"Política divergente")
    for row in db.execute("SELECT account,event,request,reserve,actual,proof FROM effects"):
        require(expected.pop(tuple(row[:2]),None)==list(row[2:]),"Recibo divergente")
    require(not expected,"Recibo ausente")
    require(state(db)["tip"] == tip, "Trilha truncada")
    return dict(events=n,tip=tip)


def validate(doc):
    cfg = doc["policy"]
    require(raw(sources(Path(doc["project"]))) == raw({k:doc[k] for k in ("project","policy","goals","mandate","pins")}),
            "Projeto alterado após revisão")
    require(cfg["enabled"] is True and len({r["id"] for r in cfg["routines"]})==len(cfg["routines"]),
            "Política inválida")
    for k in ("daily","weekly","monthly"):
        money(cfg[k])
    require(not HOME.is_relative_to(Path(doc["project"])), "Executor dentro do projeto")
    require(doc["goals"]["version"]==1 and set(doc["grants"])==set(doc["pins"]), "Confira alçadas")
    require(money(doc["budget"])<=cfg["monthly"],"Orçamento superior ao limite absoluto")
    for channel,cap in doc["channels"].items():
        token(channel)
        money(cap)
    for r in cfg["routines"]:
        if r["id"] not in doc["grants"]:
            continue
        g = doc["grants"][r["id"]]
        require(r["mode"] in {"Executive","Autonomous","Supervised"} and len(r["actions"])==1
                and (r["sample"]=="custom" or "_run-" in r["sample"]), "Modo sem efeitos")
        require(g["verb"] in ALLOWED and g["division"] in DIVISIONS and g["channel"] in doc["channels"],
                "Operação não delegável")
        require(g["verb"]=="pause" or not r.get("containment_only"), "Apenas contenção")
        require(money(g["max_discount_bps"])<=10000,"Desconto inválido")
        money(g["max_refund"])
        money(r["campaign_budget"])
        money(r["min_margin_bps"])
        token(r["account"])
        token(r["campaign"])
        require(g["objects"] and all(token(x) for x in g["objects"]), "Objetos ausentes")
    require(re.fullmatch("[a-f0-9]{64}",doc["adapter"]), "Adaptador não homologado")


def control(db, signed):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.exceptions import InvalidSignature
    st = state(db)
    cmd = signed["command"]
    try:
        Ed25519PublicKey.from_public_bytes(st["pub"]).verify(bytes.fromhex(signed["signature"]),
                                                            b"ZAIP-502:"+raw(cmd).encode())
    except InvalidSignature:
        raise ValueError("Assinatura inválida") from None
    require(cmd["revision"]==st["rev"] and cmd["authority"]==sha(st["pub"])
            and now()<datetime.fromisoformat(cmd["expires"]), "Ordem vencida ou repetida")
    policy, locks, extra = [json.loads(st[k]) for k in ("policy","locks","extra")]
    op = cmd["op"]
    if op=="install":
        new = cmd["document"]
        validate(new)
        if policy:
            require(policy["project"]==new["project"] and all(policy["policy"][k]==new["policy"][k]
                    for k in ("business","currency")), "Mudança de empresa")
            require(not db.execute("SELECT 1 FROM effects WHERE actual IS NULL").fetchone(), "Concilie antes de trocar")
        policy, extra = new, {}
    elif op=="increase":
        require(policy and cmd["month"]==clock(now())[2] and money(cmd["delta"])>0, "Aumento inválido")
        require(cmd.get("business")==policy["policy"]["business"], "Empresa divergente")
        extra = dict(month=cmd["month"],delta=money(extra.get("delta",0) if extra.get("month")==cmd["month"] else 0)+cmd["delta"])
        require(extra["delta"]+policy["budget"]<=policy["policy"]["monthly"],"Revise limite absoluto e definição")
    elif op in ("pause","resume"):
        key = cmd["scope"]
        require(key in ("all","external","spend") or re.fullmatch(
                r"(owner|division|campaign|channel|routine):[^\s:]{1,100}",key),"Escopo inválido")
        if ":" in key:
            prefix,name = key.split(":",1)
            valid = {r.get({"owner":"owner","routine":"id","campaign":"campaign"}.get(prefix,prefix))
                     for r in policy["policy"]["routines"]}
            if prefix in ("division","channel"):
                valid = {g[prefix] for g in policy["grants"].values()}
            require(name in valid,"Alvo inexistente")
        if op=="pause":
            locks = sorted(set(locks)|{key})
        else:
            locks.remove(key)
    else:
        raise ValueError("Ordem desconhecida")
    db.execute("UPDATE state SET rev=rev+1,policy=?,locks=?,extra=?",(raw(policy),raw(locks),raw(extra)))
    journal(db,"owner",signed)
    result = {"revision":st["rev"]+1,"op":op}
    if op=="pause" and policy:
        db.commit()  # nunca desfazer uma pausa se o provedor falhar
        db.execute("BEGIN IMMEDIATE")
        result["remote"]="pending"
        if key in json.loads(state(db)["locks"]):
            try:
                proof = adapter(policy["adapter"])["contain"](key,policy["grants"])
                if proof and proof["confirmed"] is True:
                    result.update(remote="confirmed",proof=token(proof["receipt"]))
            except Exception:
                pass
            journal(db,"containment",dict(scope=key,**result))
    return result


def limits(db, st, doc, t):
    cfg = doc["policy"]
    extra = json.loads(st["extra"])
    slots = clock(t)
    amounts = {}
    for field,label,slot in zip(("day","week","month"),("daily","weekly","monthly"),slots):
        paid,held = db.execute(f"""SELECT coalesce(sum(actual),0),
          coalesce(sum(CASE WHEN actual IS NULL THEN reserve ELSE 0 END),0)
          FROM effects WHERE actual IS NULL OR {field}=?""",(slot,)).fetchone()
        cap = money(doc["budget"] if field=="month" else cfg[label]) + (extra["delta"] if field=="month" and extra.get("month")==slot else 0)
        amounts[label] = dict(limit=cap,paid=paid,held=held,free=cap-paid-held)
    return amounts


def status(db):
    st = state(db)
    doc = json.loads(st["policy"])
    result = dict(authority=sha(st["pub"]),revision=st["rev"],locks=json.loads(st["locks"]),
                  incident=bool(st["incident"]),as_of=now().isoformat(),tip=st["tip"])
    if doc:
        result.update(budget=limits(db,st,doc,now()),currency=doc["policy"]["currency"],business=doc["policy"]["business"],
                      policy_sha=sha(raw(doc["policy"]).encode()),goals_sha=sha(raw(doc["goals"]).encode()),
                      project=doc["project"],grants=doc["grants"])
        result["remote"] = [json.loads(v[0])["data"] for v in db.execute(
            "SELECT body FROM audit WHERE json_extract(body,'$.kind')='containment' ORDER BY seq DESC LIMIT 5")]
        result["recent"] = [dict(x) for x in db.execute(
            "SELECT routine,event,reserve,actual,proof,ts FROM effects ORDER BY rowid DESC LIMIT 30")]
    return result


def adapter(expected):
    # Only owner-installed code in the isolated directory. Compile the bytes actually hashed.
    source = (HOME/"provider.py").read_bytes()
    require(sha(source)==expected,"Adaptador divergente")
    namespace = {"__name__":"trusted_provider","__file__":str(HOME/"provider.py")}
    exec(compile(source,"provider.py","exec"),namespace)
    return namespace


def check_whatsapp(order, grant, quote=None):
    # Este executor protegido não importa código do projeto nem das skills.
    if order["verb"] == "pause":
        return
    records = (order, grant) if quote is None else (order, grant, quote)
    details = " ".join(str(data.get(key, "")) for data in records
                       for key in ("channel", "action", "destination", "provider", "connector"))
    labels = "".join(c for c in unicodedata.normalize("NFKD", details.casefold()) if c.isalnum())
    if not (any("whatsapp_api" in data for data in records)
            or re.search(r"whatsapp|baileys|wppconnect|venombot|evolutionapi", labels)
            or re.search(r"\b(?:zap|wpp|z-api)\b", details, re.I)):
        return
    require(grant.get("whatsapp_api") == "cloud-api"
            and (quote is None or quote.get("whatsapp_api") == "cloud-api")
            and not re.search(r"whatsappweb|baileys|wppconnect|venombot|unofficial|naooficial|extraoficial", labels),
            "WhatsApp suspenso. Recomende a Cloud API oficial. Avise sobre os riscos da API não oficial "
            "e aguarde insistência explícita após o aviso no chat. Não automatize a exceção.")


def authorize(db, req, t):
    require(set(req)=={"routine","event","object","amount","pin","action","account"}, "Pedido inesperado")
    st = state(db)
    doc = json.loads(st["policy"])
    require(doc and not st["incident"],"Autoridade ausente ou incidente financeiro")
    root = Path(doc["project"])
    require(json.loads(read(root,"zaip-aios/setup.json"))["enabled"] is True,"Setup pausado")
    validate(doc)
    cfg = doc["policy"]
    rid = token(req["routine"])
    g = doc["grants"][rid]
    r = next(x for x in cfg["routines"] if x["id"]==rid)
    require(doc["pins"][rid]==req["pin"] and req["account"]==r["account"] and
            req["action"] in r["actions"] and token(req["object"]) in g["objects"], "Fora do mandato")
    goals = [x for x in doc["goals"]["goals"] if x["id"]==r["goal_id"]]
    require(len(goals)==1 and goals[0]["status"]=="approved" and money(goals[0]["target"])>0
            and datetime.fromisoformat(goals[0]["start"])<=t<datetime.fromisoformat(goals[0]["end"])
            and t<datetime.fromisoformat(cfg["expires"]), "Vigência inválida")
    cost = money(req["amount"])
    event = token(req["event"])
    scopes = {"all","external","owner:"+r["owner"],"division:"+g["division"],"routine:"+rid,
              "channel:"+g["channel"],"campaign:"+r["campaign"]}
    if cost:
        scopes.add("spend")
    require(not scopes.intersection(json.loads(st["locks"])), "Pausa do proprietário")
    require(not db.execute("SELECT 1 FROM effects WHERE account=? AND (event=? OR actual IS NULL)",
                           (r["account"],event)).fetchone(),"Evento repetido ou conta com efeito incerto")
    require(cost<=money(r["actions"][req["action"]]),"Teto por ação")
    for field,scope,cap,period in (("campaign",r["campaign"],r["campaign_budget"],""),
                                   ("channel",g["channel"],doc["channels"][g["channel"]],
                                    " AND (actual IS NULL OR month=?)")):
        used = db.execute(f"SELECT coalesce(sum(coalesce(actual,reserve)),0) FROM effects WHERE {field}=?"+period,
                          (scope,clock(t)[2]) if period else (scope,)).fetchone()[0]
        require(used+cost<=cap,"Limite de campanha ou canal")
    budgets = limits(db,st,doc,t)
    require(cost<=min(v["free"] for v in budgets.values()),"Orçamento insuficiente")
    order = dict(req,**{k:r[k] for k in ("brand","identity","voice","destination","campaign")},
                 verb=g["verb"],channel=g["channel"],currency=cfg["currency"],business=cfg["business"])
    check_whatsapp(order, g)
    quote = adapter(doc["adapter"])["quote"](dict(order))
    check_whatsapp(order, g, quote)
    require(quote["eligible"] is True and quote["hard_cap"] is True and quote["event"]==event
            and quote["currency"]==cfg["currency"] and money(quote["worst"])==cost
            and r["min_margin_bps"]<=money(quote["margin_bps"])<=10000
            and money(quote["discount_bps"])<=g["max_discount_bps"]
            and money(quote["refund"])<=g["max_refund"]
            and (g["verb"]=="refund" or not quote["refund"])
            and 0< (datetime.fromisoformat(quote["expires"])-t).total_seconds()<=300,
            "Fonte, elegibilidade ou limite do canal indisponível")
    # Evidência complementar do fluxo local. A autorização vem sempre da política e do provedor protegidos.
    path=root/".local/zaip-aios/operations/history.sqlite3"
    require(path.resolve(strict=True)==path,"Histórico fora do escopo")
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True)) as history:
        history.execute("PRAGMA trusted_schema=OFF")
        require(history.execute("""SELECT 1 FROM receipts JOIN intents USING(ref)
            WHERE account=? AND event=? AND state='pending' AND digest=?""",
            (req["account"],event,sha(raw(req).encode()))).fetchone(),"Sem reserva local correspondente")
    expiry=min(datetime.fromisoformat(x) for x in (quote["expires"],cfg["expires"],goals[0]["end"]))
    order.update(quote=token(quote["id"]),expires=expiry.isoformat())
    return order,doc["adapter"],st["rev"]


def finish(db, row, result):
    if not result:
        return {"state":"pending"}
    cost = money(result["actual_cost"])
    receipt = token(result["receipt"])
    require(result["state"] in ("confirmed","not-applied") and result["event"]==row["event"]
            and result["account"]==row["account"] and (not cost or result["state"]=="confirmed"),
            "Sem prova do efeito")
    db.execute("UPDATE effects SET actual=?,proof=? WHERE account=? AND event=?",
               (cost,receipt,row["account"],row["event"]))
    if cost>row["reserve"]:
        db.execute("UPDATE state SET incident=1")
    journal(db,"settle",result)
    return dict(result,overrun=cost>row["reserve"])


def dispatch(db, req, reconcile=False):
    if not reconcile:
        t = now()
        order,provider,revision = authorize(db,req,t)
        db.execute("INSERT INTO effects VALUES(?,?,?,?,?,?,?,?,?,?,NULL,NULL,?,?)",
                   (order["account"],order["event"],order["routine"],order["campaign"],order["channel"],
                    t.isoformat(),*clock(t),order["amount"],raw(order),provider))
        journal(db,"reserve",dict(order=order,revision=revision))
        db.commit()  # crash from here on leaves the full exposure pending
        db.execute("BEGIN IMMEDIATE")
        require(state(db)["rev"]==revision and clock(now())==clock(t) and not state(db)["incident"],
                "Revisão ou período mudou. Concilie antes de prosseguir")
        doc=json.loads(state(db)["policy"])
        validate(doc)
        require(json.loads(read(Path(doc["project"]),"zaip-aios/setup.json"))["enabled"] is True,"Setup pausado")
    row = db.execute("SELECT * FROM effects WHERE account=? AND event=? AND actual IS NULL",
                     (token(req["account"]),token(req["event"]))).fetchone()
    require(row,"Reserva pendente ausente")
    order = json.loads(row["request"])
    api = adapter(row["adapter"])
    if not reconcile:
        require(clock(now())==clock(t) and now()<datetime.fromisoformat(order["expires"]), "Cotação vencida")
        api["apply"](dict(order))
    return finish(db,row,api["lookup"](dict(order)))


def run(op, data):
    with closing(sqlite3.connect(DB.as_uri()+"?mode=rw",uri=True,timeout=10)) as db:
        db.row_factory = sqlite3.Row
        with db:
            db.execute("BEGIN IMMEDIATE")
            if op=="control":
                return control(db,data)
            if op=="pulse":
                st=state(db)
                locks=json.loads(st["locks"])
                require(st["rev"] and not st["incident"] and "all" not in locks, "Operação suspensa")
                doc=json.loads(st["policy"])
                validate(doc)
                rid=token(data["routine"])
                r=next(x for x in doc["policy"]["routines"] if x["id"]==rid)
                g=doc["grants"].get(rid,{})
                scopes={"routine:"+rid,"owner:"+r["owner"],"campaign:"+r.get("campaign",""),
                        "division:"+g.get("division",""),"channel:"+g.get("channel","")}
                require(not scopes.intersection(locks) and r["enabled"] is True,"Escopo pausado")
                budget=limits(db,st,doc,now())
                return dict(rev=st["rev"],external=bool(g) and "external" not in locks,
                            free=0 if "spend" in locks else min(x["free"] for x in budget.values()))
            if op=="status":
                return status(db)
            if op=="audit":
                return audit(db)
            if op in ("execute","reconcile"):
                return dispatch(db,data,op=="reconcile")
            raise ValueError("Comando inválido")


if __name__=="__main__":
    try:
        require(sys.flags.isolated,"Use python -I no ambiente protegido")
        op, = sys.argv[1:]
        print(raw(run(op,{} if op in ("status","audit") else json.load(sys.stdin))))
    except Exception as exc:
        sys.exit("Bloqueado ou incerto. Confira o estado antes de prosseguir. "+(str(exc) if type(exc) is ValueError else ""))
