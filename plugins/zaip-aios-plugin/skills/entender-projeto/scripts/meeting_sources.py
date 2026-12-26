"""Descoberta de transcrições por intermédio do conector do host."""
from datetime import date
import json

from documents import identity, locate
from knowledge import document, target
from storage import safe_url, settings, short
from task_queue import atomic, local

MODES = {"economic":1200, "balanced":3200, "complete":5200}


def config(root, *, trigger=None, mode=None, authorized=False):
    path=local(root/".local/zaip-aios/meetings.json")
    data=document(path) if path.exists() else dict(version=1,trigger="manual",mode="balanced")
    change=trigger is not None or mode is not None
    if change and authorized is not True:
        raise ValueError("Confirme a configuração das reuniões")
    if trigger is not None:
        data["trigger"]=trigger
    if mode is not None:
        data["mode"]=mode
    if (data.get("version")!=1 or data["trigger"] not in ("manual","scheduled","event")
            or data["mode"] not in MODES):
        raise ValueError("Modo de reunião incompatível")
    if change:
        local(path.parent,True).mkdir(exist_ok=True,parents=True)
        atomic(path,json.dumps(data).encode(),create=not path.exists())
    return data


def discover(root,available,*,name=None,trigger="manual",since=None,until=None):
    options=config(root)
    if trigger!="manual" and trigger!=options["trigger"]:
        raise ValueError("Processamento automático desativado")
    if (since or until) and (trigger!="manual" or not since or not until or
                            date.fromisoformat(since)>date.fromisoformat(until)):
        raise ValueError("Indique o período em um pedido manual")
    result=locate(root,available,query=name,folder=True)
    return dict(result,trigger=trigger,mode=options["mode"],since=since,until=until,only_changes=not since)


def inspect_source(root,url,revision,provider=None):
    provider=provider or settings(root)["provider"]
    link=safe_url(provider,url)
    key="MEET-"+identity(provider,link)[4:]
    path=target(root,"meetings",key)
    old=document(path) if path.exists() else None
    rev=short(revision)
    if old and (old["id"]!=key or old["kind"]!="meetings" or old["provider"]!=provider):
        raise ValueError("Identidade divergente")
    prior=[old["revision"],*old.get("previous_revisions",[])] if old else []
    return dict(id=key,url=link,provider=provider,revision=rev,
                state="processed" if rev in prior else "changed" if old else "new")
