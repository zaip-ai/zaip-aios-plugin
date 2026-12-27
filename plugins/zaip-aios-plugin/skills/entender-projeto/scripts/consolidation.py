"""Resumo histórico reproduzível. O Git preserva o conteúdo original."""
from pathlib import Path
import json

from effects import revision
from history_manual import candidates, diagnose, ensure_manual
from task_queue import BACKLOG, atomic, exclusive, local
from work_layout import document


def historical(root,query):
    if query.get("domain") not in ("work","memories"):
        raise ValueError("Domínio inválido")
    from datetime import date
    year=date.fromisoformat(query["since"]).year
    return local(root/".agents"/query["domain"]/"historical"/str(year),True)


def compact(value,limit):
    if isinstance(value,list):
        value=" · ".join(str(v) for v in value)
    return " ".join(str(value or "").split())[:limit]


def prepare(root,query,expected,manual):
    ensure_manual(manual)
    report=diagnose(root,manual=True,**query)
    if expected!=report["revision"] or not report["selected"]:
        raise ValueError("Recorte vazio ou desatualizado")
    by_path={(r["path"],r["ref"]):r for r in report["selected"]}
    details=[]
    for path,row,when,allowed,deep in candidates(root,query["domain"]):
        ref=row["kind"]+"/"+row["id"]
        key=(path.relative_to(root).as_posix(),ref)
        if key not in by_path:
            continue
        meta=by_path[key]
        result=row.get("result") or row.get("summary") or row.get("original") or row.get("text")
        details.append(dict(ref=ref,title=meta["title"],day=when[:10],result=compact(result,230),
                            source=meta["path"],sha256=meta["digest"],links=row.get("sources",[]),
                            related=row.get("related",[]),learnings=compact(row.get("learnings"),180)))
        if row.get("analysis_id"):
            details[-1]["analysis_id"]=row["analysis_id"]
    if len(details)!=len(by_path) or diagnose(root,manual=True,**query)["revision"]!=expected:
        raise ValueError("O recorte mudou durante a leitura")
    # O arquivo sintético e o mapa de rastreabilidade são separados para consulta econômica.
    lines=[f"# Histórico de {query['since']} a {query['until']}",""]
    for row in details:
        lines.append("- "+compact(row["ref"]+" · "+row["title"],190)+" — "+row["result"])
        if row["learnings"]:
            lines.append("  - Aprendizado · "+row["learnings"])
    text=("\n".join(lines)+"\n").encode()
    return report,details,text


def consolidate(root,query,expected,manual=False):
    with exclusive(root,BACKLOG):
        report,details,text=prepare(root,query,expected,manual)
        folder=historical(root,query)
        folder.mkdir(exist_ok=True,parents=True)
        base=expected[:24]
        mapping=dict(version=1,revision=expected,query=query,entries=details)
        for suffix,raw in [(".json",json.dumps(mapping,ensure_ascii=False,indent=2).encode()),(".md",text)]:
            path=local(folder/(base+suffix))
            if path.exists():
                if path.read_bytes()!=raw:
                    raise ValueError("Histórico modificado. Preserve a edição local")
            else:
                atomic(path,raw,create=True)
        return dict(path=path.relative_to(root).as_posix(),items=len(details),source_bytes=report["total_bytes"],
                    summary_bytes=len(text),saved_read_bytes=report["total_bytes"]-len(text),
                    mapping=path.with_suffix(".json").relative_to(root).as_posix())
