"""Migração manual, retomável e reversível de dados. Instale as ferramentas antes."""
import re

from migration_plan import diagnose, digest, encode, inventory, metrics, collections, directories
from migration_convert import changes, MARK
import task_queue as q
import work_layout as work

HOME=".local/zaip-aios/migration-620"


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
    if not report["sources"] and not report["moves"] and not any(report["documents"].values()) and not report["candidates"]:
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


def commit(root,folder,revision,action,limit=None):
    report=check_backup(folder,revision)
    journal=folder/"journal.json"
    previous=work.document(q.local(journal)) if journal.exists() else {}
    # Retomar uma reversão interrompida não deve voltar a aplicar a migração.
    undo = action == "undo" or (action == "resume" and previous.get("undo") is True)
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
            protected = (name.startswith(".agents/work/") or (
                name.startswith((".agents/context/", ".agents/decisions/", ".agents/memories/"))
                and name.endswith(".json")))
            if protected and current.get(name)!=original.get(name):
                raise ValueError("Registro alterado. Reconcilie antes de reverter " + name)
            continue
        if current.get(name) not in {original.get(name),expected.get(name)}:
            raise ValueError("Alteração posterior. Preserve "+name)
        if not previous and current.get(name)!=original.get(name):
            raise ValueError("Revisão alterada antes da aplicação")
    pending=q.local(root/work.MIGRATION_PENDING)
    log=dict(created=stamp,revision=revision,after=hashes,undo=undo,started=q.now(),state="running")
    write(journal,encode(log))
    if not pending.exists():
        q.atomic(pending,encode(dict(revision=revision)),create=True)
    paths = directories(root)
    if not undo:
        for name in paths:
            q.local(root/".agents"/name,True).mkdir(parents=True,exist_ok=True)
    target=original if undo else expected
    order=sorted(desired,key=lambda k:(k==MARK,target.get(k) is None,k))
    applied=0
    for name in order:
        dest=root/name
        seen=signature(dest)
        if seen==target.get(name):
            continue
        if seen!=current.get(name):
            raise ValueError("Destino alterado durante a operação")
        if limit is not None and applied >= limit:
            log.update(state="paused",operations=applied,next_file=name)
            write(journal,encode(log))
            return {k:v for k,v in log.items() if k!="after"}
        if name==MARK and not undo:
            verify_data(root,report)
        if name not in target:
            # Apenas o original já copiado e validado ou o artefato criado nesta operação.
            if not undo and name in report["moves"]:
                moved=report["moves"][name]
                if signature(root/moved)!=target[moved]:
                    raise ValueError("Cópia alterada. Preserve a origem " + name)
            q.local(dest).unlink()
        else:
            raw=q.local(folder/"before"/name).read_bytes() if undo else desired[name]
            if digest(raw)!=target[name]:
                raise ValueError("Cópia divergente")
            write(dest,raw)
        if signature(dest)!=target.get(name):
            raise ValueError("Divergência após gravação")
        applied+=1
    if undo:
        for name in reversed(paths):
            directory=q.local(root/".agents"/name,True)
            if name not in report["directories"] and directory.is_dir() and not any(directory.iterdir()):
                directory.rmdir()
    after=verify_data(root,report)
    observed={name:v["sha256"] for name,v in inventory(root).items()}
    if any(observed.get(k)!=target.get(k) for k in desired) or (not undo and observed!=expected):
        raise ValueError("Inventário final divergente")
    log.update(state="restored" if undo else "applied",completed=q.now(),before=report["totals"],totals=after)
    write(journal,encode(log))
    if work.document(pending)!={"revision":revision}:
        raise ValueError("Revisão em andamento divergente")
    pending.unlink()
    return {k:v for k,v in log.items() if k!="after"}


def verify_data(root,report):
    data=work.snapshot(work.detect(root))
    totals=metrics(data)
    identities,counts,missing=collections(root,data,report["files"])
    if missing or any(identities.get(k)!=v for k,v in report["identities"].items()):
        raise ValueError("Identidade, histórico ou vínculo divergente")
    totals.update(counts)
    for key in ("tasks","states","attempts","history"):
        if report["totals"][key]!=totals[key]:
            raise ValueError("Alteração de "+key)
    return totals


def run(root,revision,authorized=False,action="apply",limit=None):
    if authorized is not True or action not in ("apply","resume","undo") or not re.fullmatch("[0-9a-f]{64}",revision):
        raise ValueError("Exige autorização, operação e revisão da prévia")
    if limit is not None and (type(limit) is not int or limit<1):
        raise ValueError("Indique um limite positivo de operações")
    folder=q.local(root/HOME/revision,True)
    with q.exclusive(root),q.exclusive(root,q.BACKLOG):
        pending=q.local(root/work.MIGRATION_PENDING)
        if pending.exists() and work.document(pending)!={"revision":revision}:
            raise ValueError("Conclua ou reverta a revisão pendente antes de iniciar outra")
        if not q.local(folder/"manifest.json").exists():
            if action=="undo" or pending.exists():
                raise ValueError("Backup ausente")
            if not prepare(root,folder,revision):
                return dict(state="unchanged",revision=revision)
        return commit(root,folder,revision,action,limit)
