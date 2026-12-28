"""Projeção local. Só os escritores do projeto atualizam o HTML, sem serviço residente."""
from contextlib import ExitStack
from datetime import datetime, timezone
from hashlib import sha256
import configparser
import json
from pathlib import Path
import re
import stat
import sys
import time

from task_queue import atomic, exclusive, local, paths, read_cards

BASE = ".agents/dashboard/"
ENTRY = "ZAIP-AIOS Dashboard.html"
SHORTCUT = b"""<!doctype html>
<html lang="pt-BR"><meta charset="utf-8"><title>Dashboard Zaip</title>
<meta http-equiv="refresh" content="0;url=.agents/dashboard/index.html?v=6.3.0-b200f3a041836236">
<a href=".agents/dashboard/index.html?v=6.3.0-b200f3a041836236">Abrir painel do ZAIP-AIOS</a></html>
"""
TAG = '<script type="application/json" id="data">'
OLD_TEMPLATE = "7bd728850231d2ceacac64ad55576d591f490af9769fadaf110ea1899c27b884"


def github(root):
    # No network, subprocess, tokens or URLs from an arbitrary host.
    try:
        cfg = configparser.RawConfigParser(strict=False, allow_no_value=True)
        cfg.read_string(local(root / ".git/config").read_text("utf-8-sig"))
        url = cfg.get('remote "origin"', "url").strip().removesuffix(".git")
        match = re.fullmatch(r"(?:https://github\.com/|(?:ssh://)?git@github(?:\.com|-[\w-]+)[:/])([\w-]+/[A-Za-z0-9_][\w.-]*)/?",url)
        return match[1] if match else None
    except (OSError, ValueError, configparser.Error, AttributeError):
        return None


def contents(path, size):
    with local(path).open("r",encoding="utf-8-sig") as f:
        return f.read(size)


def compact_fields(value, names):
    return {k:value[k][:800] for k in names.split() if isinstance(value.get(k),str)}


def document(root, row,cache=None):
    path = local(root / row["arquivo"])
    text = cache.get(path,lambda p:p.read_text("utf-8-sig"))[:32769] if cache else contents(path, 32769)
    title = re.search(r"(?m)^#\s+(.+)", text)
    due = re.search(r"(?im)^(?:Prazo|Due|Deadline):\s*(\d{4}-\d\d-\d\d)", text)
    row.update(title=title[1][:180] if title else row["id"], body=text[:32768],
               truncated=len(text)>32768, due=due[1] if due else None,
               at=datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat())


def task(row, card, folder, root):
    attempts = []
    for t in card["tentativas"]:
        attempt = compact_fields(t,"executor inicio fim estado fase atividade resultado proximo motivo")
        attempt["proof"] = {k:str(v)[:800] for k,v in t.get("evidencias",{}).items()}
        attempt["refs"] = [str(f)[:400] for f in t.get("referencias",[])]
        attempts.append(attempt)
    moves = card.get("movimentos",[])
    last = (attempts or [{}])[-1]
    # Earlier queue records only dated their attempts.
    at = (moves or [{}])[-1].get("em") or last.get("fim") or last.get("inicio") or card.get("criada_em")
    row.update(title=card["escopo"][:220],body=card["escopo"][:4096],owner=card.get("owner") or (attempts or [{}])[-1].get("executor"),
               arquivo=(folder/(row["id"]+".json")).relative_to(root).as_posix(),
               created=card.get("criada_em"),at=at,
               due=card.get("deadline") or card.get("prazo") or card.get("due"),priority=card.get("prioridade") or card.get("risk"),
               criteria=card["criterios"],attempts=attempts,moves=moves,
               decision=compact_fields(card.get("decisao") or {},"por resultado fundamento"),
               chat=card.get("registro_memoria",{}).get("conversa"))


def memory(root, path, kind):
    text = contents(path, 4097)
    truncated = len(text) > 4096
    text = text[:4096]
    stem = re.sub(r"^\d{4}_\d{1,2}_\d{1,2}_", "", path.stem)
    at = datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat()
    # Git checkouts do not preserve modification times. Keep a dated milestone
    # on its recorded day without inventing an exact time after a clone.
    prefix = re.match(r"^(\d{4})_(\d{1,2})_(\d{1,2})_", path.name)
    if prefix and tuple(path.parts[-4:-1]) == prefix.groups():
        recorded = datetime(*map(int, prefix.groups())).date().isoformat()
        if recorded != at[:10]:
            at = recorded
    chat = task_id = status = None
    if kind=="conversations":
        # Use the saved subject, not raw user messages, internal indices or conversation logs.
        meta = json.loads(text.split("\n",2)[1]) if text.startswith("---\n{") else {}
        chat = meta.get("id",stem)
        at = meta.get("registrada_em",at)
        summary = str(meta.get("assunto") or chat)[:600]
        truncated = False
        if meta.get("formato") == "zaip-chat-aberto-1":
            status = "Rascunho"
        elif meta.get("registrada_em"):
            status = "Registrado"
    else:
        prefix = re.match(r"^# [^\n]+\n+Chat: ([\w-]+)\nMarco: ([\w-]+)(?:\nArea: [\w-]+)?\n+",text)
        if prefix:
            chat = prefix[1]
            status = "Registrado"
            if stem.startswith(chat+".") and stem.endswith("."+prefix[2]) and stem.count(".")==2:
                task_id = stem.split(".")[1]
            text = text[prefix.end():]
        if not task_id:
            links = set(re.findall(r"(?im)^(?:Task|Tarefa|Task-ID):[ \t]*([\w-]+)[ \t]*$", text))
            if len(links) == 1:
                task_id = links.pop()
        summary = text.strip() or stem
    return dict(kind=kind, file=path.relative_to(root).as_posix(), text=summary, truncated=truncated,
                at=at, chat=chat, task=task_id, status=status)


STACK = ".agents/zaip-aios/stack.json"


def settings(root):
    cfg = local(root / ".agents/zaip-aios/setup.json").read_bytes()
    stack = local(root / STACK)
    raw = stack.read_bytes() if stack.exists() else b""
    profile = compact_fields(json.loads(cfg),"profile")
    items = []
    if raw:
        try:
            items = validate_stack(json.loads(raw))
        except (TypeError, ValueError):
            items = None
    versions = {}
    # Only pinned package names and versions. Never include URLs or index credentials.
    try:
        pins = contents(root/"requirements.txt",65536)
        for line in pins.splitlines():
            match = re.fullmatch(r"([A-Za-z0-9][\w.-]{0,63})==([0-9][\w.+-]{0,39})",line.strip())
            if match and len(versions)<32:
                versions["pip · "+match[1]]=match[2]
    except (OSError,ValueError):
        pass
    for name in (".node-version",".python-version"):
        try:
            value=contents(root/name,64).strip()
            if re.fullmatch(r"v?[\d.]+",value):
                versions[name]=value
        except (OSError,ValueError):
            pass
    try:
        package=json.loads(contents(root/"package.json",262144))
        for dep in ("typescript","next","react","vite","astro","vue","hono","bullmq"):
            version = (package.get("dependencies",{}) or {}).get(dep) or (package.get("devDependencies",{}) or {}).get(dep)
            if isinstance(version,str) and re.fullmatch(r"[~^v\d.*-]{1,40}",version):
                versions[dep]=version
    except (AttributeError,TypeError,ValueError,OSError):
        pass
    try:
        version=contents(root/".agents/zaip-aios/version.md",128).split("Versão: ")[1].splitlines()[0]
    except (OSError,ValueError,IndexError):
        version=None
    from velocidade import KEY, permission
    setup = json.loads(cfg)
    return dict(**profile,delegate=setup.get("delegate"),**{KEY: permission(setup)},
                orchestration=setup.get("orchestration","Executive"), stack=items,version=version,
                fingerprint=sha256(str(root).encode()+b"\0"+cfg+b"\0"+raw).hexdigest(),
                versions=versions,python=sys.version.split()[0])


def validate_stack(items):
    if not isinstance(items,list) or len(items)>32:
        raise ValueError("Confira a lista de tecnologias.")
    for item in items:
        if not isinstance(item,list) or len(item)!=4 or not all(isinstance(x,str) and len(x)<=140 and
                x.isprintable() for x in item) or not item[0].strip() or not item[1].strip():
            raise ValueError("Confira a função e a tecnologia.")
    return items


def context_index(root, warnings):
    """Index local names and dates only. File contents stay in their source folders."""
    from context_index import context_metadata
    base = root / ".agents/context"
    folders, files, pending = [], [], [base]
    incomplete = False
    while pending:
        folder = pending.pop()
        try:
            children = sorted(local(folder, True).iterdir(), key=lambda x: x.name.casefold())
        except FileNotFoundError:
            continue
        except (ValueError, OSError):
            incomplete = True
            continue
        for path in children:
            name = path.name.casefold()
            if (name.startswith((".", "~")) or name in {"node_modules", "__pycache__"} or
                    path.suffix.lower() in {".key", ".pem", ".p12", ".pfx", ".kdbx"}):
                continue
            try:
                rel = path.relative_to(base).as_posix()
                if stat.S_ISDIR(path.lstat().st_mode):
                    local(path, True)
                    folders.append(rel)
                    pending.append(path)
                else:
                    info = local(path).stat()
                    at = datetime.fromtimestamp(info.st_mtime, timezone.utc).isoformat()
                    meta = context_metadata(rel) if path.suffix.lower() == ".md" else {}
                    if meta:
                        meta["area"] = meta["businessArea"]
                    files.append(dict(path=rel, at=at, size=info.st_size, **meta))
            except (ValueError, OSError, OverflowError):
                incomplete = True
    if incomplete:
        warnings.append("Alguns caminhos de contexto estão indisponíveis ou não são arquivos locais diretos.")
    return dict(folders=folders, files=files)


PROJECT_DOCS=["zaip-aios/guide/README.md","zaip-aios/guide/R08-stack.md","rules/ceo-mandate.md",
          "plugins/project-plugins.md","goals/goals.json","rules/autonomy-policy.json",
          "context/technology/knowledge/architecture/software-architecture.md","context/product/knowledge/branding/brandbook.md",
          "context/growth/knowledge/marketing/strategy.md","context/growth/knowledge/sales/playbook.md"]


def project_documents(root):
    from context_index import reference_path
    docs = {}
    for name in PROJECT_DOCS:
        try:
            path = reference_path(root, ".agents/" + name)
            docs[path.relative_to(root / ".agents").as_posix()] = path.is_file()
        except (ValueError, OSError):
            docs[name] = False
    return docs

def work_view(root, info, cards):
    import journeys
    import storage
    from knowledge import records
    data = journeys.load(root)
    cfg = storage.settings(root)
    fields = "id area owner topics deadline urgent risk depende estado prazo due".split()
    rows = []
    for key, card in cards.items():
        link = data["links"].get(key, {})
        row = {k: card[k] for k in fields if k in card}
        rows.append(dict(row, title=card["escopo"][:120],
                         executor=(card["tentativas"] or [{}])[-1].get("executor"),
                         journey=link.get("journey"), subjourney=link.get("subjourney"),
                         link=link.get("status")))
    decisions = [doc for _, doc in records(root, ["decisions"])]
    pending = [{k:v for k,v in d.items() if k in ("id","title","area","owner","topics","deadline","suggested")}
               for d in decisions if d["status"] == "pending"]
    # Only fields used in the local reader. Keep task receipts separate.
    fields = "id title status validity impact area owner approved_by created_at approved_at updated_at".split()
    choices = [dict({k:doc[k] for k in fields if k in doc},
                    text=doc.get("summary") or doc.get("original") or "") for doc in decisions]
    nodes = [{k:g[k] for k in ("id","parent","name","state","created","updated")} for g in data["journeys"]]
    from metrics630 import metrics
    return dict(project630=data["project"],indicators=metrics(cards.values(), choices), rows=rows, pending=pending, choices=choices, nodes=nodes, version=info.version,
                mixed=info.mixed or ("work" in info.sources and not info.version),
                provider=cfg["provider"], folder=cfg["meeting_folder"], count=len(cfg["folders"]))


def analysis_memories(root, panel):
    """Recheck origins on every rebuild, even when a child file is cached."""
    from knowledge import DERIVED, verify
    from work_layout import document
    folder = local(root/".agents/memories/analyses", True)
    origins = {}
    for item in panel["memories"]:
        if item["kind"] == "analyses":
            match = re.fullmatch(r"\.agents/memories/analyses/(\d{4})/([1-9]\d?)/([1-9]\d?)/"
                                 r"\1_\2_\3_([\w-]+\.[\w-]+)\.md", item["file"])
            if match:
                origins[match[4]] = item
    warning = "Confira a identidade e a origem dos registros em .agents/memories/analyses."
    for kind in ("analyses", *DERIVED):
        base = folder if kind == "analyses" else local(folder/kind, True)
        for path in base.glob("*.json"):
            try:
                row = verify(document(local(path)), root=root)
                if row["kind"] != kind or row["id"] != path.stem:
                    raise ValueError("Identidade divergente")
                at = row.get("created_at") or datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat()
                datetime.fromisoformat(at.replace("Z","+00:00"))
                lines = [row["title"], row.get("text"), row.get("summary"), row.get("description")]
                text = "\n".join(dict.fromkeys(s.strip() for s in lines if isinstance(s,str) and s.strip()))
                item = dict(kind=kind, file=path.relative_to(root).as_posix(), at=at,
                            text=text[:4096], truncated=len(text)>4096, status="Registrado")
                if kind == "analyses":
                    origins[row["id"]] = item
                else:
                    key = row["analysis_id"]
                    source = origins[key]
                    source["analysisKey"] = key
                    item.update(analysisKey=key, analysis_id=key)
                panel["memories"].append(item)
            except (ValueError, KeyError, OSError, AttributeError, TypeError, RecursionError):
                if warning not in panel["warnings"]:
                    panel["warnings"].append(warning)


def project(root,cache=None):
    from kanban import board
    layout = paths(root, upgrading=True)
    result = {"columns": {}, "memories": [], "warnings": [], "repo":github(root),
              "settings":settings(root), "folder":root.name}
    result["context"] = context_index(root, result["warnings"])
    # Optional local fixture. Never feed it to the task queue, policy or ledger.
    lab = root / ".local/ensaio-504"
    marker = local(lab/"ativo.sha256")
    if marker.exists():
        try:
            model = local(lab/"1000000/model.b64").read_bytes()
            if sha256(model).hexdigest() != marker.read_text("ascii").strip():
                raise ValueError("Índice divergente")
            result["simulation"] = model.decode("ascii")
        except (OSError, ValueError):
            result["warnings"].append("Ensaio local indisponível. Confira o índice da simulação.")
    result["documents"] = project_documents(root)
    try:
        from work_layout import detect, task_paths
        info = detect(root)
        if info.sources or layout["tasks"].is_dir():
            actual = task_paths(info) if info.mixed or not info.version and "work" in info.sources else {}
            cards = read_cards(layout,dashboard_cache=cache)
            columns = board(root, layout, "todos", cards,dashboard_cache=cache)
            for rows in columns.values():
                for row in rows:
                    if row["tipo"] == "task":
                        task(row,cards[row["id"]],actual[row["id"]].parent if actual else layout["tasks"],root)
                    else:
                        document(root,row,cache)
            specs={doc["id"]:doc.get("prd") for group in columns.values() for doc in group if doc["tipo"]=="spec"}
            for group in columns.values():
                for r in group:
                    if r.get("spec") in specs:
                        r["_prd"]=specs[r["spec"]]
            result["columns"] = columns
            result["work610"] = work_view(root, info, cards)
        else:
            result["work610"] = work_view(root, info, {})
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        result["warnings"].append("Kanban indisponível. Confira os registros da fila.")
    for kind in ("decisions", "receipts", "deliveries", "analyses", "conversations"):
        folder = local(root/".agents/memories"/kind, True)
        if kind == "receipts":
            kind = "decisions"
        for pattern in ("*.md", "[0-9]*/*/*/*.md"):
            for path in folder.glob(pattern):
                if path.name.lower()=="readme.md":
                    continue
                try:
                    item=cache.get(path,lambda p:memory(root,p,kind)) if cache else memory(root,local(path),kind)
                    result["memories"].append(dict(item))
                except (ValueError, OSError, IndexError, AttributeError, TypeError):
                    warning="Confira os arquivos em .agents/memories/" + kind + "."
                    if warning not in result["warnings"]:
                        result["warnings"].append(warning)
    analysis_memories(root, result)
    result["memories"].sort(key=lambda r:str(r["at"]), reverse=True)
    return result


def unpack(raw):
    head, tag, rest = raw.decode("utf8").partition(TAG)
    body, end, tail = rest.partition("</script>")
    if not tag or not end:
        raise ValueError("Painel personalizado. Preserve o arquivo antes de atualizar.")
    head = re.sub(r'(<meta name="zaip-revision" content=")r[a-f0-9]{64}"', r'\g<1>__REVISION__"', head)
    if not isinstance(data := json.loads(body), dict) or not {"business","events","security","at"} <= data.keys():
        raise ValueError("Painel indisponível. Confira o arquivo local.")
    return head + tag + "__SNAPSHOT__" + end + tail, data


def publish(root, data=None, template=None, version=None, *, checkup=None, paired=None, activate=None):
    path = local(root / BASE / "index.html")
    if paired is not None and (not path.is_file() or not activate):
        raise ValueError("Dashboard indisponível. Repare a instalação antes de atualizar os painéis.")
    if data is None and not path.exists():
        return
    path.parent.mkdir(exist_ok=True, parents=True)
    runtime=local(root/".local/zaip-aios",True)
    runtime.mkdir(parents=True,exist_ok=True)
    lock=local(runtime/"dashboard.lock")
    ignored=local(runtime.parent/".gitignore")
    if not ignored.exists():
        try:
            atomic(ignored,b"*\n",create=True)
        except FileExistsError:
            local(ignored)
    if not lock.exists():
        try:
            atomic(lock,b"0",create=True)
        except FileExistsError:
            local(lock)
    with ExitStack() as stack:
        for attempt in range(31):
            try:
                stack.enter_context(exclusive(root, ".local/zaip-aios/dashboard.lock"))
                break
            except ValueError:
                if attempt == 30:
                    raise
                time.sleep(.03)
        import dashboard_pages as pages
        original = local(path).read_bytes() if path.exists() else None
        fresh = data is not None
        previous = {}
        if original:
            if b'id="data">' in original:
                shell, previous = unpack(original)
                if sha256(shell.encode()).hexdigest() not in (OLD_TEMPLATE, "b1583ee631526da05a5355d761bf62f2de70fbd3b315c43edd56f61fe508b2f8", "d896df7678f2c42f18244175bbf8016ebed194f31bb76bcb95baf3d6f37b6900", "4e65057d2f5b3967d3580edb2d6749c95ef282995f5209793d08fe80493dfb90", "90275538b1f214bf8c05dd57147df8fd7a14f5f3394ec6b57e76b9090cf1727d", "c98a1355b68ebd684cad66694810efde96a8d7db92adafc76a57ee390751754d", "272881d6f55c81eb79cf78d2644311a7907c58d6a03a36da625d82ecf2d1bb7c", "5fdb52efdeb37378253541d5d5a72e85efa4b073d259c9a4fdd5b0cf30a0b181", "37eb6ab94b2260140f139c2bb5e3e06cadcfb7560cbadb063531ffd7af3a3ea0", "e1e4c1e10315993b2845c3652de390dce16284bbdfebd97a51005943b7ac5712", "5aebadb4de9b29b5d674ef0f3831a509d0a3cf84b9575664e7df90b63cebdb43", "2cc7e0fd0808b114bbe430fa8a3d9fdb2da3322fbfd65305c07194f8affd7cf1", "8630d1e386b3f2771618cc664469ea54076f6018241314bbaf4a288d1f64a8d9", "a146ef40a094c3a4510ce40d49bd84d903ad3f7d6444bfc7377e93a85a6dec45", "a486b7f76f782725dc3d630dfc312df85cc5b7f9523aac89bb5dd6984b44889f", "6b099f5f313c3696c104d984fdd9772751dfebe77159593c033e911e822ebeb4", "769761fff12088d2f0e21049a9a507b50ad197f17edfecc7ed0cb84e8bb820d8", "b68511c0501a0d2a8579d024a7b37f8bdb81c8bba85a9049f6a104c827938e91", "55e50d6ae2b2df3593c7b0c4dfba45aca7de9e39a294857f594326a5551fa949", "e44332dbff686c020b3af900bed044cdb06787ccc70b72d551b218fe6d9d6ef4", "072a7b3d7cc9fc35dc1cc21922068422f5c83b8e039b6e023565b28324529c1f", "bb30cfff0c937ec45a1b405c5fdd2fbc58322dc8a47d0916058dd80a203e022f", "546a336441571c61c1eabe88af6ce57e3fe8e5e27b64572898ba8f7711fdaa98", "296898132487632c3f1e7d8d046b15522a80c6cca7994c2cd7681ab8665d3f9f", "65b504ba1c82434ed909647bb38b74b57304b109c65eaa9adfa8b51e32c86f0f", "82c50851998d806d58201a178a6e41673fe0ec92503ac4251a2c68968b2e80a6", "f624268bf7aa2881c87d598a4ad9200ee01a265303b4f7f18254da322766459e", "89d14ffc96d8181e93c1d3c8f38260f0a26742da0beffac53fffc5040c051bd8"):
                    raise ValueError("Painel personalizado. Preserve o arquivo antes de atualizar.")
                if template is None:
                    raise ValueError("Atualize o painel pelo instalador.")
            else:
                shell = original.decode("utf8")
                if template is None:
                    template = shell
                elif shell != template and not valid_shell(shell):
                    raise ValueError("Painel personalizado. Preserve o arquivo antes de atualizar.")
        cache = local(root / ".local/dashboard", True)
        cache.mkdir(exist_ok=True, parents=True)
        ignore = local(cache / ".gitignore")
        if not ignore.exists():
            atomic(ignore,b"*\n",create=True)
        if local(cache/"revision.css").exists():
            try:
                previous = pages.read_snapshot(cache)
            except (OSError,ValueError,IndexError,KeyError,EOFError):
                if not fresh:
                    raise ValueError("Reconstrua o painel pelo setup.")
        if not fresh:
            if not previous:
                raise ValueError("Reconstrua os dados pelo setup.")
            data = dict(previous)
            if checkup is not None:
                cfg = settings(root)
                if cfg["version"] != checkup["version"]:
                    raise ValueError("Versão do painel divergente. Atualize a instalação.")
                data["checkup"] = dict(checkup, fingerprint=cfg["fingerprint"])
                data["projectView"] = dict(previous["projectView"], settings=cfg)
                data["projectEnabled"] = json.loads(local(root / ".agents/zaip-aios/setup.json").read_bytes())["enabled"]
                pages.commit(cache, data, sha256(original).hexdigest())
                return
        sources=pages.Sources(root,force=fresh)
        panel = project(root,sources)
        indicators = panel.get("work610",{}).get("indicators",{})
        if paired:
            if paired["revision"] != indicators.get("revision") or panel["warnings"]:
                raise ValueError("Bases diferentes. Refaça a atualização conjunta.")
            panel["work610"]["indicators"] = paired
        elif indicators:
            last = (previous or {}).get("projectView",{}).get("work610",{}).get("indicators",{})
            if last.get("revision") == indicators["revision"] and last.get("paired"):
                indicators.update(last)
            else:
                indicators["paired"] = False
        if any(not msg.startswith("Ensaio local") for msg in panel["warnings"]) and previous and not previous.get("projectView",{}).get("warnings"):
            raise ValueError("Fontes incompletas. Confira os registros antes de atualizar.")
        sources.flush()
        pages.prepare(root,data,panel,fresh)
        if version:
            panel["settings"]["version"]=version
        # Keep only the latest verified result for this installation, outside the editable proposal.
        cfg = panel["settings"]
        if checkup is None and original:
            checkup = previous.get("checkup")
        elif checkup is not None:
            checkup = dict(checkup, fingerprint=cfg["fingerprint"])
        data.pop("checkup", None)
        if (isinstance(checkup, dict) and cfg.get("version") and checkup.get("version") == cfg["version"]
                and checkup.get("fingerprint") == cfg["fingerprint"]):
            data["checkup"] = checkup
        if original and previous.get("projectView") == panel:
            panel_time = previous.get("projectAt")
        else:
            panel_time = datetime.now(timezone.utc).isoformat(timespec="seconds")
        data.update(projectView=panel, projectAt=panel_time)
        data["projectEnabled"] = json.loads(local(root / ".agents/zaip-aios/setup.json").read_bytes()).get("enabled") is True
        if original and not data.get("policyEnabled") and not data["events"] and not data["security"] and (
                {k:v for k,v in data.items() if k!="at"} == {k:v for k,v in previous.items() if k!="at"}):
            data["at"] = previous["at"]
        html = template.encode()
        if paired is not None:
            if original != html or local(path).read_bytes() != original:
                raise ValueError("Atualize primeiro o HTML do Dashboard pelo instalador.")
            # A publicação conjunta termina dentro do bloqueio, sem outra escrita depois da troca.
            return pages.commit(cache,data,sha256(html).hexdigest(),activate=activate)
        pages.commit(cache,data,sha256(html).hexdigest())
        if html != original:
            if original is not None and local(path).read_bytes() != original:
                raise ValueError("Painel alterado durante a atualização.")
            atomic(path,html,create=original is None)


def valid_shell(shell):
    match = re.search(r'<meta name="zaip-template" content="([a-f0-9]{64})">',shell)
    return bool(match and sha256(shell.replace(match[1],"__TEMPLATE__",1).encode()).hexdigest()==match[1])


def refresh_project(root):
    try:
        publish(root)
    except Exception:
        print("Registro salvo. Atualize o painel sem repetir a ação.", file=sys.stderr)


if __name__ == "__main__":
    root=Path(__file__).resolve().parents[2]
    if "--rebuild" in sys.argv or not local(root/".local/dashboard/revision.css").exists():
        sys.path.insert(0,str(root/".agents/skills/ativar-operacao-autonoma/scripts"))
        import admin
        admin.render(root,admin.load(root,admin.BASE+"executor.json",None))
    else:
        publish(root)
