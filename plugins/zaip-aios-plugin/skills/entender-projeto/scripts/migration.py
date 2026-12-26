"""Migração manual, retomável e reversível de dados. Instale as ferramentas antes."""
import re

from migration_plan import diagnose, digest, encode, inventory, metrics
from migration_convert import changes, MARK
import task_queue as q
import work_layout as work

HOME=".local/zaip-aios/migration-610"


def write(path,raw):
    q.local(path.parent,True).mkdir(parents=True,exist_ok=True)
    q.atomic(path,raw,create=not path.exists())


def signature(path):
    return digest(path.read_bytes()) if q.local(path).exists() else None


def check_backup(folder,revision):
    report=work.document(q.local(folder/"manifest.json"))
    if report.pop("revision")!=revision or digest(encode(report))!=revision:
        raise ValueError("Manifesto de backup divergente")
    report["revision"]=revision
    original=folder/"before"
    q.local(original,True)
    if inventory(original)!=report["files"]:
        raise ValueError("Backup divergente")
    return report


def prepare(root,folder,revision):
    report=diagnose(root)
    if report["revision"]!=revision or report["blockers"]:
        raise ValueError("Prévia desatualizada ou projeto bloqueado")
    if report["work"] and not report["moves"]:
        return False
    if not report["sources"] and not any(report["documents"].values()) and not report["candidates"]:
        raise ValueError("Nenhum acervo para migrar")
    for name,entry in report["files"].items():
        raw=q.local(root/name).read_bytes()
        if digest(raw)!=entry["sha256"]:
            raise ValueError("Origem alterada")
        dest=folder/"before"/name
        if signature(dest) not in (None,entry["sha256"]):
            raise ValueError("Backup parcial divergente")
        if not dest.exists():
            write(dest,raw)
    if inventory(root)!=report["files"]:
        raise ValueError("Origem alterada durante backup")
    write(folder/"manifest.json",encode(report))
    check_backup(folder,revision)
    return True


def commit(root,folder,revision,undo):
    report=check_backup(folder,revision)
    journal=folder/"journal.json"
    previous=work.document(q.local(journal)) if journal.exists() else {}
    if undo and not previous:
        raise ValueError("Operação não iniciada")
    stamp=previous.get("created") or q.now()
    plan=dict(report,project=root.name)
    desired=changes(folder/"before",plan,stamp)
    hashes={k:digest(v) if v is not None else None for k,v in desired.items()}
    if previous and (previous.get("revision")!=revision or previous.get("after")!=hashes):
        raise ValueError("Diário incompatível")
    original={name:meta["sha256"] for name,meta in report["files"].items()}
    expected=dict(original)
    for k,v in hashes.items():
        if v is None:
            expected.pop(k,None)
        else:
            expected[k]=v
    before=inventory(root)
    current={name:v["sha256"] for name,v in before.items()}
    # Uma alteração posterior na própria migração exige conciliação antes do primeiro efeito.
    for name in set(current)|set(original)|set(desired):
        if name not in desired and undo:
            if name.startswith(".agents/work/") and current.get(name)!=original.get(name):
                raise ValueError("Trabalho novo. Reconcilie antes de reverter.")
            continue
        if current.get(name) not in {original.get(name),expected.get(name)}:
            raise ValueError("Alteração posterior. Preserve "+name)
        if not previous and current.get(name)!=original.get(name):
            raise ValueError("Revisão alterada antes da aplicação")
    log=dict(created=stamp,revision=revision,after=hashes,undo=undo,started=q.now(),state="running")
    write(journal,encode(log))
    if not undo:
        for name in ("tasks","journeys","subjourneys","historical"):
            q.local(root/".agents/work"/name,True).mkdir(parents=True,exist_ok=True)
    target=original if undo else expected
    order=sorted(desired,key=lambda k:(k==MARK,target.get(k) is None,k))
    for name in order:
        dest=root/name
        seen=signature(dest)
        if seen==target.get(name):
            continue
        if seen!=current.get(name):
            raise ValueError("Destino alterado durante a operação")
        if name==MARK and not undo:
            verify_data(root,report)
        if name not in target:
            # Apenas o original já copiado e validado ou o artefato criado nesta operação.
            q.local(dest).unlink()
        else:
            raw=q.local(folder/"before"/name).read_bytes() if undo else desired[name]
            if digest(raw)!=target[name]:
                raise ValueError("Cópia divergente")
            write(dest,raw)
        if signature(dest)!=target.get(name):
            raise ValueError("Divergência após gravação")
    if undo:
        for name in ("work/tasks","work/journeys","work/subjourneys","work/historical","work"):
            folder=q.local(root/".agents"/name,True)
            if name not in report["directories"] and folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
    after=verify_data(root,report)
    observed={name:v["sha256"] for name,v in inventory(root).items()}
    if any(observed.get(k)!=target.get(k) for k in desired) or (not undo and observed!=expected):
        raise ValueError("Inventário final divergente")
    log.update(state="restored" if undo else "applied",completed=q.now(),before=report["totals"],totals=after)
    write(journal,encode(log))
    return {k:v for k,v in log.items() if k!="after"}


def verify_data(root,report):
    data=work.snapshot(work.detect(root))
    totals=metrics(data)
    for key in ("tasks","states","attempts","history"):
        if report["totals"][key]!=totals[key]:
            raise ValueError("Alteração de "+key)
    return totals


def run(root,revision,authorized=False,action="apply"):
    if authorized is not True or action not in ("apply","resume","undo") or not re.fullmatch("[0-9a-f]{64}",revision):
        raise ValueError("Exige autorização, operação e revisão da prévia")
    folder=q.local(root/HOME/revision,True)
    with q.exclusive(root),q.exclusive(root,q.BACKLOG):
        if not q.local(folder/"manifest.json").exists():
            if action=="undo":
                raise ValueError("Backup ausente")
            if not prepare(root,folder,revision):
                return dict(state="unchanged",revision=revision)
        return commit(root,folder,revision,action=="undo")
