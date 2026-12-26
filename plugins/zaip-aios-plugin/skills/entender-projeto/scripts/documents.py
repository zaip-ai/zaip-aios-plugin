"""Contrato mínimo com o conector do host, sem cliente de rede nem credenciais próprias."""
from hashlib import sha256
import re
from urllib.parse import urlsplit, parse_qs

from knowledge import document, save, target
from retrieval import area_id
from storage import HOSTS, settings, safe_url, short
from task_queue import BACKLOG, exclusive, now


def capabilities(provider, available):
    if provider not in HOSTS or not isinstance(available, list):
        raise ValueError("Confira o provedor e as ferramentas disponíveis")
    prefix={"google":"google_drive", "onedrive":"onedrive", "icloud":"icloud_drive"}[provider]
    return {verb: any(t == prefix+"_"+verb or t.endswith("__"+prefix+"_"+verb) for t in available)
            for verb in ("search","fetch")}


def locate(root, available, query=None, folder=False):
    config=settings(root)
    provider=config["provider"]
    if not capabilities(provider,available)["search"]:
        return dict(action="manual",provider=provider)
    term=short(query or config["meeting_folder"])
    return dict(action="search",provider=provider,query=term,folder=bool(folder),
                within=config["folders"],root_first=not config["folders"],fetch_content=False)


def identity(provider,url):
    value=safe_url(provider,url)
    parts=urlsplit(value)
    key=value
    if provider=="google":
        match=re.search(r"/(?:d|folders)/([A-Za-z0-9_-]+)(?:/|$)",parts.path)
        key=match[1] if match else parse_qs(parts.query).get("id",[value])[0]
    return "DOC-" + sha256((provider+":"+key).encode()).hexdigest()[:24]


def reference(root, url, title, area, *, provider="google", revision=None, topics=None, available=True):
    url=safe_url(provider,url)
    key=identity(provider,url)
    path=target(root,"documents",key)
    if type(available) is not bool or (topics is not None and (not isinstance(topics,list) or len(topics)>12)):
        raise ValueError("Metadados inválidos")
    row=dict(version=1,kind="documents",id=key,title=short(title),area=area_id(area),provider=provider,
             url=url,revision=short(revision) if revision else None,topics=[short(v) for v in topics or []],
             status="available" if available else "unavailable")
    with exclusive(root,BACKLOG):
        old=document(path) if path.exists() else None
        if old:
            if identity(old["provider"],old["url"])!=key:
                raise ValueError("Referência divergente")
            if old["revision"]==row["revision"] and old["status"]==row["status"]:
                return dict(id=key,result="duplicate")
            row.update(history=[*old.get("history",[]),dict(at=old["updated_at"],revision=old["revision"],
                                                            status=old["status"])])
        row["updated_at"]=now()
        save(root,row,create=not old)
    return dict(id=key,result="changed" if old else "new",status=row["status"])


def consult(root,key,available,authorized=False):
    if authorized is not True:
        raise ValueError("A consulta exige um pedido autorizado")
    row=document(target(root,"documents",key))
    provider=row["provider"]
    url=safe_url(provider,row["url"])
    if row["id"]!=key or identity(provider,url)!=key or row["kind"]!="documents":
        raise ValueError("Referência inválida")
    if row["status"]!="available":
        return dict(action="check_access",id=key)
    if not capabilities(provider,available)["fetch"]:
        return dict(action="manual",provider=provider,id=key)
    return dict(action="fetch",url=url,provider=provider,download_raw_file=False)
