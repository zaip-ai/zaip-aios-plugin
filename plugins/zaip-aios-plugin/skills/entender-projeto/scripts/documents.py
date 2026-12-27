"""Contrato mínimo com o conector do host, sem cliente de rede nem credenciais próprias."""
from hashlib import sha256
import re
from urllib.parse import urlsplit, parse_qs

from knowledge import document, private_reference, save, target
from retrieval import area_id
from storage import HOSTS, settings, safe_url, short
from task_queue import BACKLOG, exclusive, now


def capabilities(provider, available):
    if provider not in HOSTS or not isinstance(available, list):
        raise ValueError("Confira o provedor e as ferramentas disponíveis")
    prefix={"google":"google_drive", "onedrive":"onedrive", "icloud":"icloud_drive"}[provider]
    return {verb: any(t in (prefix+"_"+verb, "mcp__codex_apps__"+prefix+"_"+verb)
                      or t.endswith("__"+prefix+"_"+verb) for t in available)
            for verb in ("search","fetch")}


def locate(root, available, query=None, folder=False, purpose=None):
    config=settings(root)
    provider=config["provider"]
    if not capabilities(provider,available)["search"]:
        return dict(action="manual",provider=provider)
    term=short(query or config["meeting_folder"])
    purpose = purpose or ("meetings" if folder else "documents")
    within = config["purposes"].get(purpose, config["folders"])
    return dict(action="search",provider=provider,query=term,folder=bool(folder),
                within=within,root_first=not within,fetch_content=False,
                purpose=purpose,check_account=True,all_pages=True)


def identity(provider,url):
    value=safe_url(provider,url)
    parts=urlsplit(value)
    key=value
    if provider=="google":
        match=re.search(r"/(?:d|folders)/([A-Za-z0-9_-]+)(?:/|$)",parts.path)
        key=match[1] if match else parse_qs(parts.query).get("id",[value])[0]
    return "DOC-" + sha256((provider+":"+key).encode()).hexdigest()[:24]


def reference(root, url, title, area, *, provider=None, revision=None, topics=None, available=True):
    provider = provider or settings(root)["provider"]
    url=safe_url(provider,url)
    key=identity(provider,url)
    if type(available) is not bool or (topics is not None and (not isinstance(topics,list) or len(topics)>12)):
        raise ValueError("Metadados inválidos")
    row=dict(version=1,kind="documents",id=key,title=short(title),area=area_id(area),provider=provider,
             url=url,revision=short(revision) if revision else None,topics=[short(v) for v in topics or []],
             status="available" if available else "unavailable")
    with exclusive(root,BACKLOG):
        path=target(root,"documents",key)
        old=document(path) if path.exists() else None
        if old:
            if old.get("id")!=key or old.get("kind")!="documents" or identity(old["provider"],old["url"])!=key:
                raise ValueError("Referência divergente")
            if old["revision"]==row["revision"] and old["status"]==row["status"]:
                return dict(id=key,result="duplicate")
            row.update(history=[*old.get("history",[]),dict(at=old["updated_at"],revision=old["revision"],
                                                            status=old["status"])])
        row["updated_at"]=now()
        # The first revision of a legacy reference must leave its shared file untouched.
        save(root,row,create=not old or path!=private_reference(root,key))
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


def original(root, available, query, *, purpose="documents", account=None, pages=None,
             selected=None, revision=None, authorized=False, reading=None):
    """Valide metadados devolvidos pelo conector. Não aceite nem persista o conteúdo."""
    config = settings(root)
    provider = config["provider"]
    pending = dict(provider=provider, read=False)
    if not account or not config["account"] or short(account) != config["account"]:
        return dict(pending, action="check_account")
    plan = locate(root, available, query=short(query), purpose=short(purpose))
    if plan["action"] != "search":
        return {**pending, **plan}
    if not plan["within"]:
        return dict(pending, action="check_folders")
    if not pages:
        return {**pending, **plan}
    allowed = {identity(provider, link) for link in plan["within"]}
    cursors = dict.fromkeys(allowed)
    seen, found = set(), {}
    for page in pages:
        folder = identity(provider, page["folder"])
        cursor = page.get("cursor")
        if (page.get("account") != account or page.get("query") != plan["query"]
                or folder not in cursors or cursor != cursors[folder] or (folder,cursor) in seen
                or page.get("complete") is not True or "next" not in page
                or not isinstance(page.get("items"),list)):
            return dict(pending, action="incomplete")
        seen.add((folder,cursor))
        for item in page["items"]:
            key = identity(provider, item["url"])
            value = (safe_url(provider,item["url"]),short(item["revision"]),item.get("readable") is True)
            if key in found and found[key] != value:
                return dict(pending, action="check_revision")
            found[key] = value
        token = page["next"]
        if token is None:
            del cursors[folder]
        elif not isinstance(token,str) or not token or (folder,token) in seen:
            return dict(pending,action="incomplete")
        else:
            cursors[folder] = token
    if cursors:
        return dict(pending, action="next_page", remaining=len(cursors))
    if not found:
        return dict(pending, action="not_found")
    if not selected and len(found)==1:
        selected = next(iter(found))
    if selected not in found:
        return dict(pending, action="disambiguate", ids=sorted(found))
    url, actual, readable = found[selected]
    pending.update(id=selected,revision=actual)
    if revision is not None and actual != revision:
        return dict(pending,action="check_revision")
    if not readable or authorized is not True or not capabilities(provider,available)["fetch"]:
        return dict(pending,action="check_access")
    if reading is None:
        return dict(pending, action="fetch", url=url, download_raw_file=False)
    if (set(reading) != {"id","account","revision","complete"} or reading["account"] != account
            or reading["id"] != selected or reading["revision"] != actual or reading["complete"] is not True):
        return dict(pending, action="verify_read")
    return dict(pending,action="read",read=True)
