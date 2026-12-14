"""Recibos indexados e controle de recuperação sob a trava do projeto."""
from contextlib import contextmanager, closing
from datetime import datetime, timezone
import json
import uuid
import sqlite3

from operation import atomic, checked, digest, encode, key, need, number, required, LEDGER

MARK = ".agents/policies/operations-checkpoint.json"
DB = ".local/zaip-aios/operations/history.sqlite3"
RECOVER = "Histórico ausente ou divergente. Suspenda efeitos e restaure o banco e o marco da mesma revisão."
SCHEMA = """
CREATE TABLE IF NOT EXISTS control(uid TEXT PRIMARY KEY, rev INTEGER, token TEXT, legacy TEXT);
CREATE TABLE IF NOT EXISTS receipts(
    ref TEXT PRIMARY KEY, scope TEXT, routine TEXT, account TEXT, action TEXT, event TEXT,
    reserved INTEGER, actual INTEGER, state TEXT, proof TEXT, currency TEXT, pin TEXT,
    daily TEXT, weekly TEXT, monthly TEXT, updated TEXT, campaign TEXT, goal TEXT);
CREATE INDEX IF NOT EXISTS journal_kind ON journal(scope,kind,seq);
CREATE INDEX IF NOT EXISTS receipts_currency ON receipts(currency);
CREATE INDEX IF NOT EXISTS receipts_scope ON receipts(scope,state);
CREATE INDEX IF NOT EXISTS receipts_daily ON receipts(state,daily);
CREATE INDEX IF NOT EXISTS receipts_weekly ON receipts(state,weekly);
CREATE INDEX IF NOT EXISTS receipts_monthly ON receipts(state,monthly);
CREATE INDEX IF NOT EXISTS receipts_event ON receipts(account,event,action);
CREATE TABLE IF NOT EXISTS changes(
    seq INTEGER PRIMARY KEY, ref TEXT, at TEXT, state TEXT, actual INTEGER, proof TEXT);
CREATE INDEX IF NOT EXISTS per_receipt ON changes(ref,seq);
CREATE TABLE IF NOT EXISTS readings(routine TEXT PRIMARY KEY, since INTEGER, used INTEGER);
CREATE TABLE IF NOT EXISTS validations(
    scope TEXT, digest TEXT, routine TEXT, pin TEXT, proof TEXT, at TEXT, PRIMARY KEY(scope,digest));
"""


def clock():
    return datetime.now(timezone.utc).isoformat()


def row(db, ref):
    return db.execute("SELECT * FROM receipts WHERE ref=?", (ref,)).fetchone()


def record_change(db, ref):
    db.execute("INSERT INTO changes(ref,at,state,actual,proof) SELECT ref,updated,state,actual,proof FROM receipts WHERE ref=?", (ref,))


def insert(db, ref, item, account):
    need(item["state"] in ("pending","not-applied","confirmed"),"Estado de recibo inválido.")
    db.execute("INSERT INTO receipts VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
               (ref,item.get("scope"),item["id"],account,item["action"],item["event"],number(item["amount"]),
                None,item["state"],item.get("receipt"),item["currency"],item["pin"],
                item["daily"],item["weekly"],item["monthly"],clock(),item.get("campaign"),item["goal"]))
    record_change(db,ref)


def migrate(db, legacy):
    if not legacy.exists():
        return None
    raw = legacy.read_bytes()
    for ref,item in json.loads(raw).items():
        insert(db,ref,item,None)
    return digest(raw)


def state(db):
    control = db.execute("SELECT uid,rev,token FROM control").fetchone()
    need(control,RECOVER)
    uid,rev,token = control
    return dict(uid=uid, revision=rev, token=token,
                last=db.execute("SELECT coalesce(max(seq),0) FROM journal").fetchone()[0],
                receipt=db.execute("SELECT coalesce(max(seq),0) FROM changes").fetchone()[0])


def open_store(root,init):
    path, mark, old = (checked(root,n) for n in (DB,MARK,LEDGER))
    exists = path.is_file() and path.stat().st_size>0
    need(exists or not (mark.exists() or path.exists()),RECOVER)
    if not exists and old.exists():
        # Na 5.0.0 só operações avulsas podiam ter recibos sem um banco de campanha.
        need(all(not r.get("campaign") and not r.get("scope") for r in json.loads(old.read_bytes()).values()),RECOVER)
    if exists:
        with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as probe:
            tables = {r[0] for r in probe.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            need("journal" in tables and ("control" in tables)==mark.exists(),RECOVER)
            if mark.exists():
                need({"control","receipts","changes","heads","refs","readings","seen","validations"}<=tables,RECOVER)
                need(state(probe) in json.loads(mark.read_bytes())["valid"],RECOVER)
                if old.exists():
                    need(probe.execute("SELECT legacy FROM control").fetchone()[0] is not None,
                         "Recibos legados inesperados. Confira a migração.")
    db = init(root)
    try:
        if not mark.exists():
            with db:
                db.executescript("BEGIN IMMEDIATE;"+SCHEMA)
                db.execute("INSERT INTO control VALUES(?,0,?,?)",(uuid.uuid4().hex,uuid.uuid4().hex,migrate(db,old)))
                stamp = state(db)
            mark.parent.mkdir(parents=True,exist_ok=True)
            atomic(mark,encode(dict(valid=[stamp])),create=True)
        return db
    except BaseException:
        db.close()
        raise


@contextmanager
def transaction(root):
    from continuity import database
    db = database(root)
    mark = checked(root,MARK)
    try:
        db.execute("BEGIN IMMEDIATE")
        before = state(db)
        need(before in json.loads(mark.read_bytes())["valid"],RECOVER)
        yield db
        if db.total_changes:
            db.execute("UPDATE control SET rev=rev+1, token=?", (uuid.uuid4().hex,))
            after = state(db)
            # Se houver interrupção no commit, só as duas imagens da transição são aceitas.
            atomic(mark,encode(dict(valid=[before,after])))
            db.commit()
            atomic(mark,encode(dict(valid=[after])))
        else:
            db.commit()
    finally:
        db.close()


def pending(db,scope):
    return {r["ref"]:dict(r) for r in db.execute(
        "SELECT ref,state,reserved AS amount FROM receipts WHERE scope=? AND state='pending'",(scope,))}


def spent(db,scope):
    return db.execute("""SELECT coalesce(sum(coalesce(actual,reserved)),0) FROM receipts
                         WHERE scope=? AND state IN ('pending','confirmed')""",(scope,)).fetchone()[0]


def reconcile_cost(db,scope,ref,action,amount,proof):
    r = row(db,ref)
    need(r and r["scope"]==scope and r["action"]==action and r["state"]=="confirmed","Recibo divergente.")
    if amount is not None:
        need(r["actual"] in (None,number(amount)),"Custo já conciliado. Revise o comprovante.")
        if r["actual"] is None:
            db.execute("UPDATE receipts SET actual=?,updated=? WHERE ref=?",(amount,clock(),ref))
            db.execute("INSERT INTO changes(ref,at,state,actual,proof) VALUES(?,?,?,?,?)",
                       (ref,clock(),"actual",amount,proof))


def totals(db):
    result = {s:dict(count=0,amount=0) for s in ("pending","confirmed","not-applied")}
    for r in db.execute("SELECT state,count(*),sum(coalesce(actual,reserved)) FROM receipts GROUP BY state"):
        result[r[0]]=dict(count=r[1],amount=r[2])
    return result


def settle(db,identifier,ref,data):
    r = row(db,ref)
    required(data,"receipt")
    need(r and r["routine"]==identifier and r["state"]=="pending","Reserva ausente ou conciliada.")
    need(data["state"] in ("confirmed","not-applied"),"Estado incerto deve continuar pendente.")
    actual = data.get("actual_cost")
    if actual is not None:
        number(actual)
        need(data["state"]=="confirmed" or actual==0,"Concilie o custo da falha.")
    db.execute("UPDATE receipts SET state=?,actual=?,proof=?,updated=? WHERE ref=?",
               (data["state"],actual,data["receipt"],clock(),ref))
    record_change(db,ref)
    return dict(reservation=ref,status=data["state"],overrun=actual is not None and actual>r["reserved"])


def caps(db,config,amount):
    need(not db.execute("SELECT 1 FROM receipts WHERE actual>reserved LIMIT 1").fetchone(),
         "Custo superior à reserva. Suspenda e reconcilie com o proprietário.")
    today = datetime.now(timezone.utc).date()
    iso = today.isocalendar()
    buckets = dict(daily=today.isoformat(),weekly=f"{iso.year}-W{iso.week:02}",monthly=today.strftime("%Y-%m"))
    need(not db.execute("SELECT 1 FROM receipts WHERE currency<? OR currency>? LIMIT 1",(config["currency"],)*2).fetchone(),
         "Concilie a mudança de moeda.")
    for period,bucket in buckets.items():
        total = db.execute(f"""SELECT coalesce(sum(coalesce(actual,reserved)),0) FROM receipts
            WHERE state='pending' OR (state='confirmed' AND {period}=?)""",(bucket,)).fetchone()[0]
        need(total+amount<=config[period],f"Teto {period} excedido.")
    return buckets

def charge(db,rule,output,now=None,remaining=None):
    """Janela móvel a partir da primeira consulta. IDs e horários vêm da política e do relógio."""
    from continuity import compact
    limit = number(rule.get("context_budget",1800))
    seconds = number(rule.get("round_minutes",15))*60
    need(seconds>=60 and limit>=320,"Confira a janela e o orçamento da rotina.")
    now = int((now or datetime.now(timezone.utc)).timestamp())
    item = db.execute("SELECT since,used FROM readings WHERE routine=?",(rule["id"],)).fetchone()
    since,used = (now,0) if not item or now>=item[0]+seconds else item
    cost = len(compact(output).encode())+1
    if used+cost>limit or (remaining is not None and cost>remaining):
        raise Exhausted("Orçamento da rodada esgotado. Pare sem confirmar ou repetir efeitos.")
    db.execute("INSERT OR REPLACE INTO readings VALUES(?,?,?)",(rule["id"],since,used+cost))
    return output


class Exhausted(ValueError):
    pass
