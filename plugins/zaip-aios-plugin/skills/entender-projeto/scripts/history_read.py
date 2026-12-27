"""Consulta pontual de resumos concluídos sem abrir as memórias e tarefas de origem."""
import re
from hashlib import sha256

from consolidation import historical
from task_queue import local
from work_layout import document


def summaries(root,domain,year,*,key=None,offset=0,limit=12):
    if type(year) is not int or not 1<=limit<=50 or offset<0:
        raise ValueError("Ano ou paginação inválidos")
    base=historical(root,dict(domain=domain,since=f"{year:04}-01-01"))
    if key is None:
        keys=[f.stem for f in sorted(base.glob("*.md")) if re.fullmatch(r"[0-9a-f]{24}",f.stem)]
        return dict(total=len(keys),keys=keys[offset:offset+limit])
    if not re.fullmatch(r"[0-9a-f]{24}",key):
        raise ValueError("Resumo inválido")
    raw=local(base/(key+".md")).read_text("utf8")
    items=raw.split("\n- ")
    return dict(period=items[0].strip(),total=len(items)-1,items=items[1+offset:1+offset+limit],
                mapping=(base/(key+".json")).relative_to(root).as_posix())


def verify_archive(root,query,expected):
    if not re.fullmatch("[0-9a-f]{64}",expected):
        raise ValueError("Revisão inválida")
    base=historical(root,query)
    name=expected[:24]
    mapping=document(local(base/(name+".json")))
    if mapping["revision"]!=expected or mapping["query"]!=query:
        raise ValueError("Histórico divergente")
    report=dict(verified=0,archived=0,bytes=0,summary_bytes=local(base/(name+".md")).stat().st_size,changed=[])
    for entry in mapping["entries"]:
        relative=entry["source"]
        if ".." in relative.split("/") or not relative.startswith(".agents/") or "\\" in relative or ":" in relative:
            raise ValueError("Caminho inválido")
        file=local(root/relative)
        if not file.exists():
            from archive_history import locations
            from knowledge import DERIVED
            from migration_analyses import backup
            origin,file=locations(root,query,expected,entry)
            kind,key=entry["ref"].split("/",1)
            if kind in DERIVED and relative!=origin.relative_to(root).as_posix():
                prior=backup(root,kind,key,entry["sha256"])
                if prior.exists():
                    file=prior
                elif origin.exists():
                    file=origin
            report["archived"]+=1
        if entry["ref"].startswith("journeys/"):
            from history_manual import candidates
            import json
            data=next((r for _,r,_,_,_ in candidates(root,"work") if r["kind"]+"/"+r["id"]==entry["ref"]),None)
            raw=json.dumps(data,ensure_ascii=False).encode()
        else:
            raw=file.read_bytes()
        if sha256(raw).hexdigest()!=entry["sha256"]:
            report["changed"].append(entry["ref"])
        else:
            report["verified"]+=1
        report["bytes"]+=len(raw)
    report["saved_read_bytes"]=report["bytes"]-report["summary_bytes"]
    return report
