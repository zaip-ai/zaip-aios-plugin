"""Audite fontes locais em leitura. Só --atualizar grava impressões no cache privado."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import time
import unicodedata

from task_queue import AREAS, atomic, local, paths, query_area


VERSION = 3
CACHE = ".local/zaip-aios/otimizar.json"
IGNORE = set("a as o os um uma e para por em ao aos da das de do dos na no nas nos com ser".split())
ALIASES = dict(permite="permitir", permitir="permitir", permitido="permitir", proibido="permitir",
               aceita="aceitar", aceitamos="aceitar", aceitam="aceitar",
               deve="obrigatorio", obrigatoria="obrigatorio", opcional="obrigatorio",
               envio="entrega", frete="entrega", valor="preco")


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def digest(text):
    return sha256(text.encode()).hexdigest()


def plain(text):
    return "".join(c for c in unicodedata.normalize("NFD", text.casefold()) if not unicodedata.combining(c))


def sources(folder, folders):
    if not local(folder, True).exists():
        return
    for p in sorted(folder.iterdir()):
        if p in folders:
            continue
        if p.is_dir():
            yield from sources(local(p, True), folders)
        elif p.suffix.lower() == ".md" or (p.suffix.lower()==".json" and folder.parent.name=="decisions"):
            yield local(p)


def parse(text, receipt=None):
    rows = []
    metadata = {}
    fence = False
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if line.startswith(("~~~", chr(96) * 3)):
            fence = not fence
        if fence or not line or line.startswith(("#", ">")) or line == "---":
            continue
        line = re.sub(r"^(?:[-*+]|\d+\.)\s+", "", line)
        head = re.fullmatch(r"(area|marco|id|chat|fonte|vigencia|estado|status|data|origem)\s*:\s*(.+)",
                            plain(line).replace("**", ""))
        if head:
            key, value = head.groups()
            if key == "area" and value in AREAS:
                metadata[key] = value
            if key in ("id", "marco") and re.fullmatch(r"[\w.-]{1,80}", value):
                metadata["id"] = line.split(":", 1)[1].replace("**", "").strip()
            if key in ("vigencia", "estado", "status", "data"):
                metadata[key] = digest(value)
            continue
        rows.append((number, line))
    period = [metadata.get(k) for k in ("vigencia", "estado", "status", "data")]
    features = []
    for number, line in rows:
        # Recibos da fila usam <chat>.<task>.<marco>.md e prefixam o texto com a task.
        prefix, separator, content = line.partition(" · ")
        if (receipt and separator and metadata.get("id")
                and receipt.stem.endswith(f".{prefix}.{metadata['id']}")):
            line = content
        body = plain(line)
        fact = re.match(r"fact:\s*([\w.-]+)\s*\|\s*([^|]+)\|[^|]+\|(.+)", body)
        if fact:
            body = fact[1] + " " + fact[2] + " vigencia " + fact[3]
        dates = [label + " " + value.strip(" .)") for label, value in re.findall(
            r"\b(vigencia|vigente|ate|desde|expirad[oa]|revogad[oa])\b[: ]*([^·]*)", body)]
        dates += re.findall(r"\b\d{4}[-/]\d\d?[-/]\d\d?", body)
        body = re.split(r"\s*(?:·|\(fonte:|\bvigencia\b)", body)[0]
        exception = re.search(r"\b(?:exceto|salvo|excecao|a menos que|somente se|apenas se|com excecao)\b.*", body)
        if exception:
            body = body[:exception.start()]
        negative = re.findall(r"\b(?:nao|nunca|sem|proibid[oa]|vedad[oa]|opcional)\b", body)
        tokens = re.findall(r"[a-z]+", body)
        words = sorted({digest(ALIASES.get(t, t))[:16] for t in tokens
                        if t not in IGNORE and t not in ("nao", "nunca", "sem")})
        if not words:
            continue
        features.append(dict(line=number, size=len(line.encode()), words=words, exact=digest(line),
                             signs=[digest(str(period + dates)), digest(str(negative)),
                                    digest(exception[0] if exception else ""), digest(str(re.findall(r"\d+", body)))]))
    return dict(area=metadata.get("area"), id=metadata.get("id"), rows=features)


def decision_area(path, folder):
    """Recorte pelo caminho ou só pelo cabeçalho de recibos datados e legados."""
    owner = next((part for part in path.relative_to(folder).parts[:-1] if part in AREAS), None)
    if owner:
        return owner
    # O formato antigo não carrega a área no nome. Não leia o corpo do recibo.
    with path.open("rb", buffering=0) as f:
        for _ in range(16):
            raw = f.readline(512)
            if not raw or len(raw) == 512:
                break
            line = plain(raw.decode("utf-8-sig").strip()).replace("**", "")
            line = re.sub(r"^(?:[-*+]|\d+\.)\s+", "", line)
            if not line or line.startswith(("#", "---")):
                continue
            match = re.fullmatch(r"area\s*:\s*(.+)", line)
            if match and match[1] in AREAS:
                return match[1]
            if not re.match(r"(chat|marco|id|fonte|vigencia|estado|status|data|origem)\s*:", line):
                break
    return None


def scan(root, args):
    layout = paths(root)
    cache = local(root / CACHE)
    try:
        saved = json.loads(cache.read_bytes())
        if not isinstance(saved, dict) or saved.get("version") != VERSION:
            saved = {}
    except (FileNotFoundError, ValueError):
        saved = {}
    decisions = args.modo == "decisoes" or args.incluir_decisoes
    mode = "contexto-com-decisoes" if args.modo == "contexto" and decisions else args.modo
    scope = mode + ":" + (args.area or "*")
    dates = saved.get("dates", {})
    now = int(time.time())
    last = max(dates.get(scope, 0), dates.get(mode + ":*", 0))
    if args.periodico and args.pagina == 1 and 0 <= now - last < args.periodico * 86400:
        return None
    previous = saved.get("entries", {})
    entries = {k: v for k, v in previous.items()
               if (args.area and v.get("owner") in AREAS and v["owner"] != args.area)
               or (not decisions and v.get("owner") == "decisions")}
    docs = []
    unknown = 0
    folders = {layout[name]: name for name in AREAS if name not in ("documents","media")}
    if decisions:
        folders[layout["decisions"]] = "decisions"
        folders[root / ".agents/memories/decisions"] = "decisions"
    for folder, owner in folders.items():
        if args.area and owner not in (args.area, "decisions"):
            continue
        for path in sources(folder, folders):
            name = path.relative_to(root).as_posix()
            key = digest(name)
            stat = path.stat()
            stamp = [stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_ino]
            data = previous.get(key)
            if not data or data.get("stamp") != stamp:
                if owner == "decisions" and args.area:
                    candidate = decision_area(path, folder)
                    if not candidate:
                        unknown += 1
                    if candidate != args.area:
                        continue
                text = path.read_text("utf-8-sig")
                if path.suffix == ".json":
                    row = json.loads(text)
                    if row.get("kind") != "decisions" or row["id"] != path.stem:
                        raise ValueError("Confira o registro de decisão")
                    text = f"Area: {row['area']}\nID: {row['id']}\nStatus: {row['status']}\n{row.get('original',row['title'])}"
                data = dict(parse(text, path if owner == "decisions" else None),
                            stamp=stamp, owner=owner)
            decision = owner == "decisions"
            area = data["area"] if decision else owner
            if decision and not area:
                area = next((part for part in path.relative_to(folder).parts[:-1] if part in AREAS), None)
            if decision and not area and data["rows"]:
                unknown += 1
            if args.area and area != args.area:
                continue
            entries[key] = data
            if not data["rows"]:
                continue
            docs.append(dict(path=name, area=area, decision=decision,
                             id=data["id"] or path.stem, rows=data["rows"]))
    if args.atualizar:
        local(cache.parent, True).mkdir(parents=True, exist_ok=True)
        dates[scope] = now
        atomic(cache, encode(dict(version=VERSION, dates=dates, entries=entries)), create=not cache.exists())
    return docs, unknown


def matches(docs, mode):
    """Use um representante por texto e área. Evite todas as combinações de cópias."""
    representatives = {}
    index = defaultdict(list)
    for doc in sorted(docs, key=lambda d: d["decision"] != (mode == "decisoes")):
        for row in doc["rows"]:
            key = (row["exact"], tuple(row["signs"]), doc["area"], doc["decision"])
            words = set(row["words"])
            duplicate = key in representatives
            candidates = [representatives[key]] if duplicate else []
            if not duplicate:
                seen = set()
                for word in sorted(words):
                    for item in index[word]:
                        if id(item) not in seen:
                            candidates.append(item)
                            seen.add(id(item))
                representatives[key] = (doc, row)
                for word in words:
                    index[word].append(representatives[key])
            for other, first in candidates:
                if other["decision"] == doc["decision"] != (mode == "decisoes"):
                    continue
                if doc["area"] and other["area"] and doc["area"] != other["area"]:
                    continue
                same = row["exact"] == first["exact"]
                common = len(words.intersection(first["words"]))
                if not same and ((common < 2 and words != set(first["words"]))
                                 or common * 3 < 2 * max(len(words), len(first["words"]))):
                    continue
                risks = [label for label, a, b in zip(("vigência", "negativa", "exceção", "valor"),
                                                     first["signs"], row["signs"]) if a != b]
                kind = "divergência possível" if risks else "equivalência possível"
                if same and not risks:
                    if (doc is not other and len(doc["rows"]) == len(other["rows"]) and
                            all((a["exact"], a["signs"]) == (b["exact"], b["signs"])
                                for a, b in zip(doc["rows"], other["rows"]))):
                        if row is not doc["rows"][0]:
                            continue
                        kind = "documento repetido"
                    else:
                        kind = "trecho repetido"
                yield kind, risks, (other, first), (doc, row)


def report(root, docs, unknown, args):
    # Reserve espaço para os totais antes de dividir os resultados em páginas estáveis.
    reserve = 10**12
    result = dict(pagina=reserve, proxima=reserve, arquivos=len(docs), sem_area=unknown, total=reserve,
                  economia_potencial_bytes=10**18, itens=[])
    if unknown and args.area:
        result["cobertura"] = "Parcial. Use decisoes sem --area para incluir fontes sem área."
    base = len(encode(result))
    used = base
    page, total = 1, 0
    covered = set()
    savings = 0
    for kind, risks, a, b in matches(docs, args.modo):
        refs = [dict(origem=d["path"], linha=r["line"], id=d["id"]) for d, r in (a, b)]
        item = dict(tipo=kind, referencias=refs)
        if risks:
            item["revisar"] = risks
        if kind.endswith("repetido") and not (a[0]["decision"] or b[0]["decision"]):
            rows = b[0]["rows"] if kind.startswith("documento") else [b[1]]
            for row in rows:
                key = b[0]["path"], row["line"]
                if key not in covered:
                    savings += max(0, row["size"] - len(encode(refs[0])))
                    covered.add(key)
        total += 1
        size = len(encode(item))
        if base + size > args.orcamento:
            item = {"aviso": "Referências longas. Aumente --orcamento.", "numero": total}
            size = len(encode(item))
        if used + size > args.orcamento:
            page += 1
            used = base
        used += size
        if page == args.pagina:
            result["itens"].append(item)
    result.update(pagina=args.pagina, proxima=args.pagina + 1 if page > args.pagina else None,
                  total=total, economia_potencial_bytes=savings)
    if args.sintese:
        for item in result["itens"]:
            if "referencias" not in item:
                continue
            ref = item["referencias"][0]
            if item.get("revisar"):
                item["sintese"] = "Preserve as duas versões até confirmar as diferenças."
            else:
                text = local(root / ref["origem"]).read_text("utf-8-sig").splitlines()[ref["linha"] - 1]
                item["sintese"] = text if len(text) <= 160 else "Consulte o trecho integral na primeira referência."
            if len(encode(result)) > args.orcamento:
                item.pop("sintese", None)
                break
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("modo", choices=("contexto", "decisoes"))
    cli.add_argument("--area", type=query_area, choices=AREAS)
    cli.add_argument("--incluir-decisoes", action="store_true",
                     help="Cruzar contexto com recibos de decisão. No modo decisoes o cruzamento já é feito.")
    cli.add_argument("--orcamento", type=int, default=1500)
    cli.add_argument("--pagina", type=int, default=1)
    cli.add_argument("--periodico", type=int)
    cli.add_argument("--atualizar", action="store_true")
    cli.add_argument("--sintese", action="store_true")
    args = cli.parse_args()
    if args.orcamento < 512 or not 1 <= args.pagina <= 10**9 or (args.periodico is not None and not 1 <= args.periodico <= 36500):
        cli.error("Use orçamento de pelo menos 512 bytes, página positiva e intervalo de 1 a 36500 dias.")
    tools = Path(__file__).resolve().parent
    if tools.name != "tools" or tools.parent.name != ".agents":
        cli.error("Use o lançador do projeto atualizado em .agents/tools/zaip.py.")
    root = tools.parent.parent
    try:
        setup = local(root / ".agents/zaip-aios/setup.json")
        if setup.exists() and json.loads(setup.read_bytes()).get("enabled") is not True:
            result = {"ativo": False}
        else:
            scanned = scan(root, args)
            result = {"estado": "em dia"} if scanned is None else report(root, *scanned, args)
        payload = encode(result)
        if len(payload) > args.orcamento:
            raise ValueError("Aumente --orcamento.")
        sys.stdout.buffer.write(payload)
    except (OSError, ValueError, TypeError, IndexError, KeyError, AttributeError) as exc:
        cli.exit(1, "Revise os arquivos locais e o cache da auditoria: " + str(exc)[:250] + "\n")


if __name__ == "__main__":
    main()
