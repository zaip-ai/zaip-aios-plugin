"""Painel local e relatórios sob demanda. Nunca inicia um serviço ou agendamento."""
import argparse
from base64 import b64encode
import json
import sqlite3
import sys
from contextlib import closing
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.dont_write_bytecode=True
from operation import local as local_path, checked, need, atomic, exclusive, POLICY, digest, number, required, SKILLS
import continuity as c
import ledger
import dashboard

BASE = ".local/zaip-aios/dashboard/"
KEYS = "owner signal decision reason source next expected due action verdict proof result amount escalation complete day contribution recognized refunds received margin currency business_key internal receipt".split()


def load(root,name,default):
    path=checked(root,name)
    return json.loads(path.read_bytes()) if path.exists() else default


def snapshot(root,security=None,limit=80,period=None):
    cfg=load(root,POLICY,{})
    rules=cfg.get("routines",[])
    now=datetime.now(timezone.utc)
    # O modelo inativo vem sem fuso. A exibição não altera a política do executor.
    incomplete = cfg.get("enabled") is False and cfg.get("timezone") == ""
    display_zone = "UTC+00:00" if incomplete else cfg.get("timezone", "UTC+00:00")
    zone=c.zone(display_zone)
    local=now.astimezone(zone)
    goals=load(root,".agents/goals/goals.json",{"goals":[]})
    alerts=[]
    if incomplete:
        alerts.append("Horários em UTC. Configure o fuso antes de ativar a operação.")
    secure=security or {}
    if secure:
        need(secure["project"]==str(root) and secure["policy_sha"]==digest(c.compact(cfg).encode()) and
             secure["goals_sha"]==digest(c.compact(goals).encode()),"Painel e executor divergentes")
        if not 0<=(now-c.instant(secure["as_of"])).total_seconds()<=300:
            alerts.append("Leitura do executor desatualizada")
        if secure["incident"]:
            alerts.append("Custo acima da reserva. Executor bloqueado")
        for remote in secure.get("remote",[]):
            if remote["remote"]=="pending" and remote["scope"] in secure["locks"]:
                alerts.append("Pausa remota sem prova · "+remote["scope"])
    elif cfg:
        alerts.append("Sem confirmação do executor protegido")
    policy_enabled=cfg.get("enabled") is True
    enabled=load(root,".agents/zaip-aios/setup.json",{}).get("enabled") is True and cfg.get("enabled") is True
    data=dict(business=cfg.get("business",root.name),at=local.isoformat(timespec="minutes"),enabled=enabled,policyEnabled=policy_enabled,
              currency=cfg.get("currency","BRL"),alerts=alerts,security=secure,goals=goals["goals"],
              routines=[],events=[],receipts=[],reports={},requests=[],agents=sorted(
              profile["name"] for profile in json.loads((SKILLS/"entender-projeto/assets/organograma.json").read_bytes())["agents"]))
    roster=json.loads((SKILLS/"entender-projeto/assets/organograma.json").read_bytes())
    data["team"]=[{k:p[k] for k in ("name","title","tribe","squad")} for p in roster["agents"]]
    data["squads"]={p["id"]:p["name"] for p in roster["squads"]}
    data["timezone"]=display_zone
    data["skills"]=sum(1 for f in SKILLS.glob("*/SKILL.md"))
    for g in goals["goals"]:
        if g.get("status")!="approved" or not c.instant(g["start"])<=now<c.instant(g["end"]):
            alerts.append("Meta fora de vigência · "+g["id"])
    for r in rules:
        grant=secure.get("grants",{}).get(r["id"],{})
        data["routines"].append(dict(id=r["id"],owner=r["owner"],mode=r["mode"],enabled=r["enabled"],
            account=r["account"],campaign=r.get("campaign"),goal=r["goal_id"],schedule=r["schedule"],
            division=grant.get("division"),channel=grant.get("channel"),last=None,events=0))
    requests=local_path(root/BASE/"requests",directory=True)
    if requests.is_dir():
        for file in sorted(requests.glob("*.json")):
            req=load(root,BASE+"requests/"+file.name,{})
            if req.get("month")==now.strftime("%Y-%m") and req.get("revision")==secure.get("revision"):
                data["requests"].append(req)
    path=checked(root,ledger.DB)
    if not path.exists():
        need(not checked(root,ledger.MARK).exists(),ledger.RECOVER)
        return data
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as db:
        db.row_factory=sqlite3.Row
        db.execute("BEGIN")
        need(ledger.state(db) in load(root,ledger.MARK,{})["valid"],ledger.RECOVER)
        if period:
            start=(local.date()-timedelta(days=period-1)).isoformat()
            subset=[dict(x) for x in db.execute("SELECT at,kind,routine FROM journal WHERE period>=?",
                    ((local.date()-timedelta(days=period+1)).strftime("%Y-%m"),))
                    if c.instant(x["at"]).astimezone(zone).date().isoformat()>=start]
            data["summary"]={k:sum(x["kind"]==k for x in subset) for k in c.KINDS}
        for row,r in zip(data["routines"],rules):
            latest=db.execute("SELECT count(*),max(at) FROM journal WHERE routine=?",(r["id"],)).fetchone()
            row.update(events=latest[0],last=latest[1])
            if r.get("heartbeat_minutes") and r["enabled"] and enabled and (
                    not latest[1] or now-c.instant(latest[1])>timedelta(minutes=number(r["heartbeat_minutes"]))):
                alerts.append("Sem atividade recente · "+r["id"])
            if "campaign" not in r:
                continue
            scope=c.scope_id(cfg,r)
            if scope in data["reports"]:
                continue
            g=next((g for g in goals["goals"] if g["id"]==r["goal_id"]),None)
            if not g:
                alerts.append("Falta meta · "+r["id"])
                continue
            report=c.performance(db,scope,local,r,g)
            # Only the final revision of each closing. Distinct scopes stay separate.
            days=[]
            for rec in db.execute("""SELECT body FROM heads JOIN journal USING(scope,seq)
                        WHERE scope=? AND topic LIKE 'day:%' ORDER BY topic""",(scope,)):
                closed=json.loads(rec[0])
                days.append({k:closed.get(k) for k in ("day","recognized","received","sales","refunds",
                             "proof","source","complete","currency","contribution","margin")})
                if closed.get("complete"):
                    days[-1].update(c.revenue_splits(closed))
            data["reports"][scope]=dict(campaign=r["campaign"],goal=g["id"],account=r["account"],
                        days=days,factor=r.get("minor_units",100),**report)
            last=c.head(db,scope,"round")
            if last.get("escalation"):
                alerts.append("Revisar · "+last["event"])
            if r.get("close_time") and report["total"].get("missing"):
                alerts.append("Fechamento incompleto · "+r["campaign"])
        # Keep the historical goal even when the policy has since changed.
        goal_ids={r["id"]:json.loads(r["body"]).get("id") for r in db.execute("SELECT id,body FROM refs")}
        for item in db.execute("SELECT seq,at,event,kind,routine,subject,version,body FROM journal ORDER BY seq DESC LIMIT ?",(limit,)):
            body=json.loads(item["body"])
            data["events"].append(dict(seq=item["seq"],at=item["at"],event=item["event"],kind=item["kind"],
                routine=item["routine"],subject=item["subject"],goal=goal_ids.get(item["version"]),**{k:body[k] for k in KEYS if k in body and isinstance(body[k],(str,int,float,bool))}))
        data["counts"]=ledger.totals(db)
        if data["counts"]["pending"]["count"]:
            alerts.append("Reservas pendentes · "+str(data["counts"]["pending"]["count"]))
        data["receipts"]=[dict(x) for x in db.execute("""SELECT ref,event,routine,reserved,actual,state,proof,updated
            FROM receipts ORDER BY (state='pending') DESC,updated DESC LIMIT ?""",(-1 if limit<0 else 80,))]
        # The action references a receipt by ref, not by the reservation event ID.
        by_ref={(r["routine"],r["ref"]):r for r in data["receipts"]}
        for event in data["events"]:
            receipt=by_ref.get((event["routine"],event.get("receipt")))
            if receipt:
                event["_receipt"]=receipt
    return data


def page_template():
    base=Path(__file__).resolve().parents[1]/"assets"
    files=base/"dashboard"
    def image(name):
        return b64encode((files/name).read_bytes()).decode("ascii")
    # Miniaturas locais do organograma. O arquivo de origem pode ter outro nome.
    images=json.loads((files/"portraits.json").read_bytes())
    roster=json.loads((SKILLS/"entender-projeto/assets/organograma.json").read_bytes())
    portraits={p["name"]:images.get(Path(p.get("portrait") or "").name) for p in roster["agents"]}
    directory=json.loads((files/"profiles.json").read_bytes())
    from kanban import DOCUMENT_COLUMNS
    from registro_instalacao import package_version
    team=dict(team=[{k:p[k] for k in ("name","title","tribe","squad")} for p in roster["agents"]],
              squads={p["id"]:p["name"] for p in roster["squads"]}, states=DOCUMENT_COLUMNS,
              skills=sum(1 for f in SKILLS.glob("*/SKILL.md")),docs=dashboard.PROJECT_DOCS,version=package_version())
    code="\n".join((files/f).read_text("utf8") for f in
                    ("rebuild.js","archive.js","core.js","overview.js","trace.js","operation.js","settings.js","insights.js","app.js"))
    html = (base/"admin.html").read_text("utf8").replace(
        "__LOGO__",image("logo_novo_azul.png")).replace("__ICON__",image("icone_final.png")).replace(
        "__FAVICON__",image("favicon.png")).replace(
        "__STYLE__",(files/"dashboard.css").read_text("utf8")).replace("__SCRIPT__",code).replace(
        "__TEAM__",json.dumps(team,ensure_ascii=True).replace("<",r"\u003c")).replace(
        "__AGENT_DIRECTORY__",json.dumps(directory,ensure_ascii=True,separators=(",",":")).replace("<",r"\u003c")).replace(
        "__PORTRAITS__",json.dumps(portraits,ensure_ascii=True).replace("<",r"\u003c"))

    from hashlib import sha256
    return html.replace("__TEMPLATE__",sha256(html.encode()).hexdigest())


def render(root,security=None,limit=80,version=None):
    data=snapshot(root,security,-1)
    count=len(data["events"])
    dashboard.publish(root,data,page_template(),version)
    entry=checked(root,dashboard.ENTRY)
    if not entry.exists():
        atomic(entry,dashboard.SHORTCUT,create=True)
    return dict(file=".agents/dashboard/index.html",events=count,alerts=len(data["alerts"]))


def refresh(root):
    # Called under the project lock only after a successful journal/receipt commit.
    try:
        if checked(root,".agents/dashboard/index.html").exists():
            status=load(root,BASE+"executor.json",None)
            try:
                render(root,status)
            except ValueError:
                render(root)
    except Exception:
        # Never turn a completed effect into a retry because the dashboard failed.
        print("Atualize o painel. Não repita a ação.",file=sys.stderr)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=["render","daily","weekly","alerts","request"])
    parser.add_argument("--project",type=Path,required=True)
    parser.add_argument("--status",type=Path)
    parser.add_argument("--limit",type=int,default=80)
    args=parser.parse_args()
    root=args.project.resolve(strict=True)
    need(1<=args.limit<=500,"Use 1 a 500 eventos")
    st=json.loads(args.status.read_text("utf-8-sig")) if args.status else load(root,BASE+"executor.json",None)
    with exclusive(root):
        if args.command=="render":
            output=render(root,st,args.limit)
            path=checked(root,BASE+"executor.json")
            atomic(path,c.compact(st).encode(),create=not path.exists())
            return output
        if args.command=="request":
            from operation import key
            data=json.load(sys.stdin)
            required(data,"reason","fallback","expected","risk","owner","id")
            need(st and money_request(data,st) and 0<=(datetime.now(timezone.utc)-c.instant(st["as_of"])).total_seconds()<=300 and not snapshot(root,st)["security"]["incident"],"Confira a revisão e a verba")
            body={k:data[k] for k in ("id","reason","fallback","expected","risk","owner","delta")}
            body.update(month=datetime.now(timezone.utc).strftime("%Y-%m"),revision=st["revision"])
            file=checked(root,BASE+"requests/"+key(body["id"])+".json")
            file.parent.mkdir(parents=True,exist_ok=True)
            atomic(file,c.compact(body).encode(),create=True)
            render(root,st)
            return dict(status="proposta sem autorização",id=body["id"])
        period={"daily":1,"weekly":7}.get(args.command)
        data=snapshot(root,st,5,period)
        if not period:
            return dict(alerts=data["alerts"][:5],total=len(data["alerts"]))
        return dict(days=period,at=data["at"],events=data["summary"] if "summary" in data else {},
                    alerts=data["alerts"][:5],alert_count=len(data["alerts"]),budget=(st or {}).get("budget"),
                    results=[dict(campaign=r["campaign"],total=r["total"]) for r in list(data["reports"].values())[:3]],
                    campaigns=len(data["reports"]),recent=[x["event"] for x in data["events"]])


def money_request(data,st):
    return number(data["delta"])>0 and len(c.compact(data).encode())<=1200 and "monthly" in st["budget"]


if __name__=="__main__":
    try:
        print(c.compact(main()))
    except (KeyError,ValueError,TypeError,OSError,sqlite3.Error) as exc:
        sys.exit(f"Painel indisponível: {exc}")
