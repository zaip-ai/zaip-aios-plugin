"""Referências externas. Credenciais e conteúdo bruto ficam com o conector do usuário."""
import json
import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, unquote, urlencode

from task_queue import local, atomic

HOSTS = {"google": ("drive.google.com","docs.google.com"), "onedrive": ("onedrive.live.com","1drv.ms"),
         "icloud": ("icloud.com","www.icloud.com")}
DEFAULT = {"version":1,"provider":"google","meeting_folder":"Google Meet","folders":[]}


SENSITIVE = re.compile(
    r"(?i)(?:\b(?:bearer|basic)\s+\S+|(?:api.?key|token|password|secret|senha|authkey|signature|authorization|cookie|access.?key|credential|session.?id)\s*[:=]"
    r"|%PDF-|-----BEGIN|data:|(?:sk-|ghp_|github_pat_|AIza)[A-Za-z0-9_-]{16,}|eyJ[\w-]+\.[\w-]+\.[\w-]+)")


def short(value):
    if not isinstance(value,str) or len(value)>160 or not value.strip():
        raise ValueError("Metadado ausente ou extenso")
    decoded=unquote(unquote(value))
    if (any(ord(c)<32 for c in decoded) or SENSITIVE.search(decoded) or "://" in decoded
            or re.search(r"[A-Za-z0-9+/]{60,}",decoded)):
        raise ValueError("Use apenas metadados breves e sem segredos")
    return value.strip()


def safe_url(provider, value):
    if provider not in HOSTS or not isinstance(value,str) or len(value)>1500 or "\\" in value:
        raise ValueError("URL ou provedor inválido")
    if SENSITIVE.search(unquote(unquote(value))):
        raise ValueError("Use um link permanente sem segredos")
    parts=urlsplit(value)
    host=parts.hostname or ""
    if (parts.scheme != "https" or parts.netloc.lower()!=host or not parts.path.strip("/")
        or (host not in HOSTS[provider] and not (provider=="onedrive" and host.endswith(".sharepoint.com")))):
        raise ValueError("Use o link HTTPS do provedor configurado")
    if (parts.fragment or re.search(r"[\s\x00-\x1f]",value) or re.search(
            r"(?i)(?:token|password|secret|authorization|bearer|api[_-]?key|signature|authkey)\s*[:=]",
            unquote(unquote(value)))):
        raise ValueError("Remova credenciais, assinaturas e fragmentos do link")
    try:
        query = parse_qsl(parts.query, keep_blank_values=True, strict_parsing=True) if parts.query else []
    except ValueError:
        raise ValueError("Parâmetros inválidos no link") from None
    allowed = {"google":{"id","usp"},"onedrive":{"id","resid","cid"},"icloud":set()}[provider]
    if len(dict(query))!=len(query) or any(k not in allowed or not re.fullmatch(r"[\w.!-]+",v) for k,v in query):
        raise ValueError("Use uma referência permanente sem parâmetros de autorização")
    return urlunsplit(("https",host,parts.path,urlencode(sorted((k,v) for k,v in query if k!="usp")),""))


def configuration(root, provider="google", folders=None, meeting_folder=None, version=1,
                  account=None, purposes=None):
    if provider not in HOSTS or type(version) is not int or version != 1:
        raise ValueError("Configuração de armazenamento incompatível")
    if folders is None:
        folders=[]
    if not isinstance(folders,list):
        raise ValueError("Informe uma lista de URLs")
    name=meeting_folder or ("Google Meet" if provider=="google" else "Reuniões")
    if not isinstance(name,str) or not name.strip() or len(name)>120 or any(x in name for x in ("/","\\","=","\n")):
        raise ValueError("Informe o nome da pasta sem endereço")
    if purposes is None:
        purposes = {}
    if not isinstance(purposes, dict):
        raise ValueError("Use uma lista de pastas por finalidade")
    scopes = {}
    for purpose, urls in purposes.items():
        if not re.fullmatch(r"[a-z][a-z0-9_-]{0,49}", purpose) or not isinstance(urls, list) or not urls:
            raise ValueError("Finalidade ou pastas inválidas")
        scopes[purpose] = list(dict.fromkeys(safe_url(provider, url) for url in urls))
    return dict(version=1,provider=provider,meeting_folder=short(name),
                folders=list(dict.fromkeys(safe_url(provider,x) for x in folders)),
                account=short(account) if account is not None else None, purposes=scopes)


def settings(root, **changes):
    path=local(root / ".local/zaip-aios/storage.json")
    if changes:
        prior = settings(root)
        if changes.get("provider",prior["provider"]) != prior["provider"]:
            prior = {}
        config=configuration(root,**{**prior,**changes})
        local(path.parent,True).mkdir(parents=True,exist_ok=True)
        atomic(path,json.dumps(config,ensure_ascii=False,indent=2).encode(),create=not path.exists())
        return config
    if not path.exists():
        return configuration(root)
    return configuration(root,**json.loads(path.read_bytes()))
