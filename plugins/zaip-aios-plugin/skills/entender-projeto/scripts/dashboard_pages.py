"""Disposable file-only read model. Call inside the dashboard writer lock."""
from base64 import b64encode, b64decode
from collections import defaultdict, Counter
from datetime import datetime, timezone, timedelta
from hashlib import sha256
import gzip
import zlib
import time
import json
from pathlib import Path

from task_queue import atomic, local

LIMIT = 256 * 1024
INLINE = 300
# Each iframe has opaque origin, no network and no access to the parent document.
START = b"""<!doctype html><meta charset=utf-8><meta http-equiv="Content-Security-Policy" content="default-src 'none';script-src 'unsafe-inline'"><script>parent.postMessage('"""
END = b"""','*')</script>"""


def encode(obj):
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def zip64(raw):
    return b64encode(gzip.compress(raw, compresslevel=2, mtime=0))


def unpack64(value):
    return json.loads(gzip.decompress(b64decode(value, validate=True)))


def save(base, raw):
    payload = zip64(raw)
    if len(payload) + len(START) + len(END) > LIMIT:
        return None
    key = sha256(payload).hexdigest()
    file = local(base / (key + ".html"))
    blob = START + payload + END
    if not file.exists() or file.read_bytes() != blob:
        atomic(file, blob, create=not file.exists())
    return key


def chunks(base, rows, count=1024):
    for i in range(0, len(rows), count):
        batch = rows[i:i+count]
        key = save(base, encode(batch))
        if key:
            yield key, batch
        elif len(batch) > 1:
            yield from chunks(base, batch, len(batch)//2)
        else:
            raise ValueError("Registro maior que a página do painel. Confira o arquivo original.")


def date_key(x, zone):
    at = x.get("at") or x.get("updated") or x.get("created")
    if not at:
        return ""
    if len(at) == 10:
        return datetime.fromisoformat(at).date().isoformat()
    instant = datetime.fromisoformat(at.replace("Z", "+00:00"))
    return instant.astimezone(zone).date().isoformat()


def clock(data):
    z = data.get("timezone") or ""
    if z.startswith("UTC") and len(z) == 9:
        if not data.get("policyEnabled"):
            return None
        return timezone(timedelta(hours=int(z[4:6]),minutes=int(z[7:])) * (-1 if z[3]=="-" else 1))
    if z:
        from zoneinfo import ZoneInfo
        return ZoneInfo(z)
    return None


def shard(key):
    result = 0
    for byte in key.encode():
        result = (result * 31 + byte) & 255
    return result


def links(x):
    if x.get("event") and x.get("kind"):
        yield "event:"+x["event"]
        if x.get("receipt") or x.get("business_key"):
            yield "receipt:"+str(x.get("receipt") or x.get("business_key"))
    if x.get("tipo"):
        yield x["tipo"] + ":" + x["id"]
        if x.get("spec"):
            yield "children:" + x["spec"]
        if x.get("prd"):
            yield "children:" + x["prd"]
    if x.get("task"):
        yield "mem:" + x["task"]
    if x.get("chat"):
        yield "chat:" + x["chat"]


def identity(kind, x):
    if kind == "event":
        return x["seq"]
    if kind == "receipt":
        return x.get("ref") or (x["routine"], x["event"])
    return x.get("id") or x.get("file") or x["path"]


def search_terms(rows):
    import re, unicodedata
    fields = ("id","title","owner","area","spec","prd","_prd","kind","text","task","chat","file","event","action",
              "reason","source","routine","path","proof","ref","decision","business_key","subject","result","signal","task_id","day","campaign","account")
    parts = (" ".join(str(x[k]) for k in fields if x.get(k)) for x in rows)
    data = unicodedata.normalize("NFD"," ".join(parts).lower())
    words = sorted(set(re.findall("[a-z]{3,}",re.sub("[\u0300-\u036f]","",data))))
    value = " ".join(words)
    return value if len(value)<=4096 else None


def agent_stats(rows, kind):
    counters = defaultdict(Counter)
    for x in rows:
        owner = x.get("owner") or "—"
        c = counters[x["_day"],owner]
        c["total"] += 1
        if kind == "task":
            c["done"] += int(x["coluna"]=="Concluído")
            c["blocked"] += int(x["coluna"]=="Bloqueado")
            attempts = x.get("attempts",[])
            c["attempts"] += len(attempts)
            c["rework"] += int(len(attempts)>1)
            c["proof"] += int(any(a.get("proof") for a in attempts))
            for attempt in attempts:
                try:
                    elapsed = datetime.fromisoformat(attempt["fim"])-datetime.fromisoformat(attempt["inicio"])
                except (KeyError,ValueError,TypeError):
                    continue
                if elapsed.total_seconds()>=0:
                    c["seconds"] += round(elapsed.total_seconds())
                    c["timed"] += 1
    return [[day,owner,*[c[k] for k in ("total","done","blocked","attempts","rework","proof","seconds","timed")]]
            for (day,owner),c in counters.items()]


def link_bounds(rows):
    """Optional accelerator. A mixed or opaque ID page always gets a full read."""
    import re
    numbers = []
    for token,*_ in rows:
        suffix = re.search(r"([0-9]+)\Z",token)
        if not suffix or len(suffix[1])>15:
            return None
        numbers.append(int(suffix[1]))
    return [min(numbers),max(numbers)] if numbers else None


def compile_pages(base, groups, *, group_offset=0):
    """groups yields (month, type, rows); consume a month at a time."""
    local(base, True).mkdir(exist_ok=True, parents=True)
    catalog, refs, index = [], defaultdict(list), defaultdict(list)
    seen = set()
    ranges = defaultdict(list)
    def flush(part):
        for key,batch in chunks(base,refs.pop(part),12000):
            index[part].append(key)
            ranges[part].append(link_bounds(batch))
    aux = []
    totals = defaultdict(Counter)
    for month, kind, rows in groups:
        if not rows:
            continue
        rows.sort(key=lambda x:(x["_day"], x.get("at") or x.get("updated") or ""), reverse=True)
        days, pages = Counter(), []
        group = len(catalog)+group_offset
        periods = ("*", month, month[:4]) if month else ("*", "?")
        for x in rows:
            uid = (kind, identity(kind,x))
            if uid in seen:
                raise ValueError("Identidade duplicada no painel: " + kind)
            seen.add(uid)
            day = x["_day"]
            if day[:7] != month:
                raise ValueError("Partição mensal divergente.")
            if kind == "event":
                label = (x["kind"], x.get("owner"), x.get("routine"))
            elif kind == "context":
                label = (x["path"].partition("/")[0],)
            elif kind == "receipt":
                label = (x.get("state"),)
            else:
                label = (x.get("coluna"), bool(x.get("spec")))
            days[(day,*label)] += 1
            for period in periods:
                totals[period][kind] += 1
        terms = []
        stats = agent_stats(rows,kind)
        stats_keys = [key for key,_ in chunks(base,stats,10000)]
        for key, batch in chunks(base,rows):
            terms.append(search_terms(batch))
            for i,x in enumerate(batch):
                for token in links(x):
                    part=shard(token)
                    refs[part].append([token,group,len(pages),i])
                    if len(refs[part])>=12000:
                        flush(part)
            pages.append([key,batch[0]["_day"],batch[-1]["_day"],len(batch)])
        catalog.append([kind,month,[[*k,n] for k,n in days.items()],pages])
        aux.append([terms,stats_keys])
    for part in list(refs):
        flush(part)
    return {"groups":catalog,"links":index,"ranges":ranges,"totals":dict(totals),"aux":aux,"format":2}


def pack(root, data, sources):
    count = sum(len(rows) for _,rows in sources)
    if count <= INLINE and sum(len(encode(rows)) for _,rows in sources) < 300000:
        return None
    parents = {x["id"]:x.get("prd") for _,rows in sources for x in rows if x.get("tipo")=="spec"}
    zone = clock(data)
    partitions = defaultdict(list)
    for default, rows in sources:
        for row in rows:
            if row.get("tipo")=="task" and row.get("spec") in parents:
                row["_prd"] = parents[row["spec"]]
            day = date_key(row, zone)
            row["_day"] = day
            kind = default or row.get("tipo") or row["kind"]
            partitions[(day[:7],kind)].append(row)
        rows.clear()
    catalog = compile_pages(root/".local/dashboard/pages", (
        (month,kind,partitions.pop((month,kind))) for month,kind in sorted(partitions,reverse=True)))
    return zip64(encode(catalog)).decode()


def prepare(root, data, panel, fresh):
    sources = [(None,rows) for rows in panel["columns"].values()]
    sources.extend([(None,panel["memories"]),("context",panel["context"]["files"])])
    panel["archive"] = pack(root,data,sources)
    if fresh:
        receipts = {(x["routine"],x["event"]):x for x in data["receipts"]}
        for event in data["events"]:
            match = receipts.get((event.get("routine"),event.get("business_key")))
            if match:
                event["_receipt"] = match
        data["operationsArchive"] = pack(root,data,[("event",data["events"]),("receipt",data["receipts"])])

def read_blob(base,key):
    import re
    if not re.fullmatch("[a-f0-9]{64}",key):
        raise ValueError("Revisão inválida")
    raw = local(base/(key+".html")).read_bytes()
    payload = raw[len(START):-len(END)]
    if not raw.startswith(START) or not raw.endswith(END) or sha256(payload).hexdigest()!=key:
        raise ValueError("Página corrompida")
    return gzip.decompress(b64decode(payload,validate=True))


def read_snapshot(cache, key=None):
    if not key:
        key=local(cache/"revision.css").read_text("ascii").split(":r")[-1].split("}")[0]
    manifest=json.loads(read_blob(cache/"pages",key))
    return json.loads(b"".join(read_blob(cache/"pages",k) for k in manifest["parts"]))


def commit(cache,data,template_hash):
    base=local(cache/"pages",True)
    base.mkdir(exist_ok=True)
    raw=encode(data)
    parts=[save(base,raw[i:i+175000]) for i in range(0,len(raw),175000)]
    if None in parts:
        raise ValueError("Bloco grande demais")
    key=save(base,encode(dict(schema=1,parts=parts,template=template_hash)))
    if not key:
        raise ValueError("Manifesto grande demais")
    revision=local(cache/"revision.css")
    css=(":root{--zaip-revision:r"+key+"}\n").encode()
    if not revision.exists() or revision.read_bytes()!=css:
        if revision.exists():
            backup=local(cache/"previous.css")
            atomic(backup,revision.read_bytes(),create=not backup.exists())
        atomic(revision,css,create=not revision.exists())
    return key

def live_pages(cache, label):
    """Reachable blocks, excluding simulation pages stored in a different directory."""
    name = local(cache/label).read_text("ascii").strip()
    if not name.startswith(":root{--zaip-revision:r") or not name.endswith("}"):
        raise ValueError("Revisão inválida")
    key = name.split(":r")[-1][:-1]
    manifest = json.loads(read_blob(cache/"pages", key))
    if manifest["schema"] != 1:
        raise ValueError("Esquema de painel desconhecido")
    keep = {key, *manifest["parts"]}
    data = read_snapshot(cache, key)
    for source in (data["projectView"].get("archive"),data.get("operationsArchive")):
        if not source:
            continue
        model = unpack64(source)
        if model.get("format",1) not in (1,2):
            raise ValueError("Índice desconhecido")
        for kind,month,days,parts in model["groups"]:
            if sum(x[-1] for x in days)!=sum(x[3] for x in parts):
                raise ValueError("Totais divergentes")
            keep.update(x[0] for x in parts)
        for parts in model["links"].values():
            keep.update(parts)
        for terms,stats in model.get("aux",[]):
            keep.update(stats)
    return keep


def prune(cache, *, age=86400):
    """Under writer lock, retain two generations and recent/foreign files."""
    import re
    base = local(cache/"pages",True)
    cutoff = time.time()-age
    keep = live_pages(cache,"revision.css")
    if local(cache/"previous.css").exists():
        keep.update(live_pages(cache,"previous.css"))
    if any(not local(base/(key+".html")).is_file() for key in keep):
        raise ValueError("Cache incompleto")
    removed = 0
    for file in base.glob("*.html"):
        if file.stem in keep or not re.fullmatch("[a-f0-9]{64}",file.stem):
            continue
        if file.is_symlink() or not file.is_file() or local(file).stat().st_mtime>=cutoff:
            continue
        try:
            read_blob(base,file.stem)
        except (ValueError,OSError,EOFError,zlib.error):
            continue
        file.unlink()
        removed += 1
    return removed


class Sources:
    """Only for the read model. Never used to execute or approve a task."""
    def __init__(self,root,force=False):
        self.root=root
        self.base=local(root/".local/dashboard/sources",True)
        self.base.mkdir(exist_ok=True,parents=True)
        self.old={}
        self.next=defaultdict(dict)
        self.reads=0
        self.force=force

    def get(self,path,reader):
        path=local(path)
        stat=path.stat()
        key=path.relative_to(self.root).as_posix()
        bucket=shard(key)%32
        file=local(self.base/f"{bucket}.gz")
        if bucket not in self.old:
            previous={}
            if file.exists() and not self.force and time.time()-file.stat().st_mtime<86400:
                try:
                    raw=gzip.decompress(file.read_bytes())
                    if raw[:32]==sha256(raw[32:]).digest():
                        previous=json.loads(raw[32:])
                except (OSError,ValueError,EOFError,zlib.error):
                    pass
            self.old[bucket]=previous
        stamp=[stat.st_size,stat.st_mtime_ns,stat.st_ctime_ns,stat.st_ino]
        cached=self.old[bucket].get(key)
        if not cached or cached[0]!=stamp:
            value=reader(path)
            end=path.stat()
            if stamp!=[end.st_size,end.st_mtime_ns,end.st_ctime_ns,end.st_ino]:
                raise ValueError("Fonte alterada durante a leitura.")
            cached=[stamp,sha256(encode(value)).hexdigest(),value]
            self.reads+=1
        self.next[bucket][key]=cached
        return cached[2]

    def flush(self):
        for bucket in range(32):
            group=self.next.get(bucket,{})
            file=local(self.base/f"{bucket}.gz")
            if not group and not file.exists():
                continue
            if group and group==self.old.get(bucket):
                continue
            raw=encode(group)
            atomic(file,gzip.compress(sha256(raw).digest()+raw,compresslevel=2,mtime=0),create=not file.exists())
