"""Busca local de fontes vigentes e dependências. Cache descartável, sem cópia dos textos."""
import argparse
from datetime import date, datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

sys.dont_write_bytecode = True
from task_queue import atomic, local, paths, AREAS
from evidence import file

SOURCE = {".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java", ".cs", ".rb", ".php", ".vue", ".astro"}
MANIFESTS = {"pyproject.toml", "package.json", "go.mod", "Cargo.toml", "requirements.txt", "pom.xml"}
IMPORT = re.compile(r"""(?m)^\s*(?:from|import|require|use)\s*[( ]*['"]?([\w./@-]+)""")
FACT = re.compile(r"^Fact: ([\w.-]+) \| ([^|]+) \| ([^|]+) \| ([^|]+)(?: \| ([^|]+))?$")


def fingerprint(s):
    return sha256(" ".join(s.casefold().split()).encode()).hexdigest()


def markdown_sources(directory, boundaries):
    """Não percorra subáreas ou atalhos fora do recorte."""
    if not directory.exists():
        return
    for path in sorted(directory.iterdir()):
        if path in boundaries:
            continue
        if path.is_dir():
            yield from markdown_sources(local(path, True), boundaries)
        elif path.suffix.lower() == ".md":
            yield local(path)


def files(root, area, *, include_code=False, include_subareas=False):
    layout = paths(root)
    boundaries = {layout[k] for k in AREAS}
    for name in AREAS:
        if area and name != area and not (include_subareas and layout[area] in layout[name].parents):
            continue
        for p in markdown_sources(layout[name], boundaries):
            yield p, name
    if not include_code:
        return
    if not (root / ".git").exists():
        return
    entries = subprocess.check_output(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                                      cwd=root).decode().split("\0")
    for name in sorted(set(entries)):
        p = Path(name)
        if not name or any(x.startswith(".") or x in {"dist", "node_modules", "vendor", "build"} for x in p.parts):
            continue
        if p.suffix in SOURCE or p.name in MANIFESTS or p.suffix == ".md" and (p.name == "README.md" or p.parts[0] == "docs"):
            f = file(root, name)
            if f.is_file():
                yield f, "code"


def words(text):
    import unicodedata
    text = unicodedata.normalize("NFKD", text.casefold()).encode("ascii", "ignore").decode()
    aliases = {"aceita":"aceitar", "aceitamos":"aceitar", "aceito":"aceitar", "permitido":"permitir",
               "permite":"permitir", "permitimos":"permitir", "proibido":"permitir",
               "aceitos":"aceitar", "aceitam":"aceitar", "pagamentos":"pagamento",
               "devolucoes":"devolucao", "custa":"preco", "valor":"preco",
               "entregas":"entrega", "envio":"entrega", "frete":"entrega",
               "maxima":"maximo", "minima":"minimo", "gratuita":"gratis", "gratuito":"gratis",
               "deve":"obrigatorio", "obrigatoria":"obrigatorio", "opcional":"obrigatorio"}
    ignore = set("o a as os no na nos nas do da dos das em por para de com pela pelo e sao um uma ao aos".split())
    return sorted(aliases.get(t,t) for t in re.findall(r"[a-z0-9]+", text) if t not in ignore)


def claims(content):
    """Sinais de revisão em prosa. Somente hashes, tipo e linha vão para o índice."""
    import unicodedata
    from decimal import Decimal
    fence = False
    units = {"hora":60, "minuto":1, "dia":1440, "semana":10080}
    for n, line in enumerate(content.splitlines(), 1):
        if line.lstrip().startswith(("```","~~~")):
            fence = not fence
            continue
        if (fence or line.lstrip().startswith(("#","Fact:",">")) or len(line) > 480
                or "://" in line or "?" in line or "|" in line):
            continue
        for part in re.split(r"(?<=[.!;])\s+",line):
            plain = unicodedata.normalize("NFKD",part.lower()).encode("ascii","ignore").decode()
            if re.search(r"\b(antes|era|historico|expirado|antigamente|se|exceto|talvez|ate \d{4})\b",plain):
                continue
            neg = re.findall(r"\b(nao|nunca|proibido|opcional)\b",plain)
            if len(neg) > 1:
                continue
            body = re.sub(r"\b(nao|nunca)\b","",plain)
            hits = list(re.finditer(r"(?<![\d.,])(?:r\$\s*)?(\d+(?:\.\d{3})*(?:,\d+)?)\s*(%|horas?|minutos?|dias?|semanas?|reais)?(?![\d.,]\d)",body))
            if len(hits) == 1 and not neg:
                hit = hits[0]
                unit = (hit[2] or "").removesuffix("s")
                if len(hit[1]) > 22:
                    continue
                number = Decimal(hit[1].replace(".","").replace(",","."))
                if unit in units:
                    kind, value = "duration", number * units[unit]
                elif unit == "reai" or "r$" in hit[0]:
                    kind, value = "brl", number
                elif unit == "%":
                    kind, value = "percent", number
                else:
                    continue
                body = body[:hit.start()]+" "+body[hit.end():]
                value = str(value.normalize())
            elif not hits and re.search(r"\b(aceit\w*|permit\w*|proibido|obrigatori[oa]|opcional|deve|gratuit[oa]|gratis|oferecemos|exigimos)\b",body):
                kind, value = "policy", str(bool(neg))
            else:
                continue
            tokens = words(body)
            if not tokens or len(tokens)>16:
                continue
            yield [kind, fingerprint(" ".join(tokens)), fingerprint(value), n, [fingerprint(t)[:16] for t in tokens]]


def prose(content, item):
    """Um ponteiro por termo. Conteúdo livre não vai ao índice nem à resposta."""
    locations = {}
    fenced = False
    for n, line in enumerate(content.splitlines(), 1):
        if line.lstrip().startswith(("~~~", chr(96) * 3)):
            fenced = not fenced
            continue
        if fenced or line.lstrip().startswith(("#", "Fact:", ">")):
            continue
        for token in words(line):
            if len(locations) >= 8192:
                item["truncated"] = True
                return locations
            locations.setdefault(fingerprint(token)[:16], n)
    return locations


def parse(path, area, stamp):
    item = {"stamp": stamp, "area": area}
    if stamp[1] > 1024 * 1024:
        return dict(item, skipped=True)
    content = path.read_text("utf-8-sig", errors="replace")
    if path.suffix.lower() == ".md":
        item["titles"] = re.findall(r"(?m)^#{1,3} (.{1,90})", content)[:12]
        if area != "code":
            item["digest"] = fingerprint(content)
            item["claims"] = list(claims(content))
            item["prose"] = prose(content, item)
            item["facts"] = []
            for line, value in enumerate(content.splitlines(), 1):
                if not value.startswith("Fact:"):
                    continue
                match = FACT.fullmatch(value)
                if not match:
                    item.setdefault("invalid", []).append(line)
                    continue
                key, text, source, start, end = match.groups()
                try:
                    if not text.strip() or not source.strip() or date.fromisoformat(start) > date.fromisoformat(end or "9999-12-31"):
                        raise ValueError
                except ValueError:
                    item.setdefault("invalid", []).append(line)
                    continue
                item["facts"].append([key, fingerprint(text), line, start, end])
        item["links"] = [v for v in re.findall(r"\]\(([^)#?]+)\)", content) if ":" not in v][:80]
    elif path.name == "package.json":
        try:
            manifest = json.loads(content)
            item["dependencies"] = sorted(set(manifest.get("dependencies", {})) | set(manifest.get("devDependencies", {})))
        except (ValueError, TypeError, AttributeError):
            item["invalid"] = [1]
    elif path.name in MANIFESTS:
        item["dependencies"] = sorted(set(re.findall(r"(?m)^([\w.-]+)(?=[=<>~])", content)))
    else:
        item["dependencies"] = sorted(set(IMPORT.findall(content)))[:80]
    return item


def scan(root, area=None, refresh=False, *, include_code=False, include_subareas=False,
         max_files=None, query=None, limit=4, coverage=None):
    if area and area not in AREAS:
        raise ValueError("Área desconhecida.")
    scope = ("-" + area if area else "") + ("-sub" if include_subareas else "") + ("-code" if include_code else "")
    cache = local(root / ".local/zaip-aios/index" / f"context{scope}.json")
    old = {}
    if cache.exists():
        try:
            saved = json.loads(cache.read_bytes())
            if isinstance(saved, dict) and saved.get("version") == 3 and isinstance(saved.get("entries"), dict):
                old = saved["entries"]
        except ValueError:
            pass
    entries = {}
    read = hits = 0
    candidates = list(files(root, area, include_code=include_code, include_subareas=include_subareas))
    if query:
        terms = set(query.casefold().split())
        candidates.sort(key=lambda pair: -sum(t in pair[0].relative_to(root).as_posix().casefold() for t in terms))
    for p, kind in candidates:
        if (max_files and len(entries) >= max_files) or (query and hits >= limit):
            break
        stat = p.stat()
        stamp = [stat.st_mtime_ns, stat.st_size, stat.st_ctime_ns, stat.st_ino]
        name = p.relative_to(root).as_posix()
        item = old.get(name, {})
        if item.get("stamp") != stamp or item.get("area") != kind:
            item = parse(p, kind, stamp)
            if not item.get("skipped"):
                read += 1
        entries[name] = item
        if query and search({name: item}, query, 1):
            hits += 1
    omitted = len(candidates) - len(entries)
    if coverage is not None:
        skipped = sum(bool(item.get("skipped") or item.get("truncated")) for item in entries.values())
        coverage.update(area=area, code=include_code, subareas=include_subareas or not area,
                        candidates=len(candidates), omitted=omitted, incomplete=skipped,
                        partial=bool(skipped or omitted))
    if refresh:
        from project_config import consultar
        if not consultar(root)["ativo"]:
            raise ValueError("Projeto pausado.")
        merged = {**old, **entries} if omitted else entries
        if old != merged:
            cache.parent.mkdir(parents=True, exist_ok=True)
            try:
                atomic(local(cache.parent / ".gitignore"), b"*\n", create=True)
            except FileExistsError:
                pass
            atomic(cache, json.dumps({"version": 3, "entries": merged}, sort_keys=True).encode(),
                   create=not cache.exists())
    return entries, read


def audit(root, entries):
    current = datetime.now(timezone.utc).date().isoformat()
    groups, copies, issues, hints = {}, {}, [], {}
    for name, item in entries.items():
        for kind, key, value, line, _ in item.get("claims", []):
            hints.setdefault((item["area"], kind, key), {}).setdefault(value, []).append(f"{name}#{line}")
        for line in item.get("invalid", []):
            issues.append(["invalid", name, line])
        if item.get("skipped"):
            issues.append(["large", name])
        if item.get("truncated"):
            issues.append(["truncated", name])
        if "digest" in item:
            copies.setdefault(item["digest"], []).append(name)
        for key, value, line, start, end in item.get("facts", []):
            label = f"{name}#{line}"
            if start > current:
                issues.append(["future", key, label])
            elif end and end < current:
                issues.append(["expired", key, label])
            else:
                groups.setdefault(key, {}).setdefault(value, []).append(label)
        for link in item.get("links", []):
            target = (root / name).parent / link
            try:
                relative = target.resolve().relative_to(root).as_posix()
                if not (root / relative).exists():
                    issues.append(["missing", name, link])
                elif relative in entries and entries[relative]["stamp"][0] > item["stamp"][0]:
                    issues.append(["review", name, link])
            except (OSError, ValueError, RuntimeError):
                issues.append(["outside", name])
    for (_, kind, _), values in hints.items():
        if len(values) > 1:
            issues.append(["possible_conflict", kind, *[v[0] for v in values.values()][:8]])
    for key, values in groups.items():
        if len(values) > 1:
            issues.append(["conflict", key, *sum(values.values(), [])])
        for locations in values.values():
            if len(locations) > 1:
                issues.append(["duplicate", key, *locations])
    issues += [["same_document", *v] for v in copies.values() if len(v) > 1]
    return issues


def search(entries, query, limit):
    hashes = {fingerprint(t)[:16] for t in words(query)}
    terms = set(query.casefold().split())
    today = datetime.now(timezone.utc).date().isoformat()
    matches = []
    for name, row in entries.items():
        keys = [k for k, _, _, start, end in row.get("facts", []) if start <= today and (not end or end >= today)]
        labels = keys + row.get("titles", []) + row.get("dependencies", [])
        tags = [v for v in labels if any(w in v.casefold() for w in terms)]
        score = sum(3 for w in terms if w in name.casefold()) + len(tags)
        for _, _, _, line, tokens in row.get("claims", []):
            if hashes.intersection(tokens):
                score += 1
                tags.append("#" + str(line))
        for line in sorted({row["prose"][h] for h in hashes if h in row.get("prose", {})}):
            ref = "#" + str(line)
            if ref not in tags:
                score += 1
                tags.append(ref)
        if score:
            matches.append((-score, name, tags[:3]))
    return [[name, tags] for _, name, tags in sorted(matches)[:limit]]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--area", choices=AREAS)
    cli.add_argument("--include-code", action="store_true", help="Incluir fontes do projeto, mesmo fora do Git.")
    cli.add_argument("--include-subareas", action="store_true", help="Incluir as áreas subordinadas.")
    cli.add_argument("--max-files", type=int, help="Limite de arquivos examinados. Busca rápida usa até 40.")
    cli.add_argument("--refresh", action="store_true")
    cli.add_argument("--audit", action="store_true")
    cli.add_argument("--find")
    cli.add_argument("--limit", type=int, default=4, choices=range(1, 51))
    opt = cli.parse_args()
    root = Path.cwd()
    if opt.max_files is not None and opt.max_files < 1:
        cli.error("Use --max-files positivo.")
    quick = opt.find and not (opt.audit or opt.refresh)
    coverage = {}
    data, count = scan(root, opt.area, opt.refresh, include_code=opt.include_code,
                       include_subareas=opt.include_subareas, max_files=opt.max_files or (40 if quick else None),
                       query=opt.find if quick else None, limit=opt.limit, coverage=coverage)
    summary = {"files": len(data), "read": count, "coverage": coverage}
    if coverage["partial"]:
        summary["warning"] = "Busca parcial. Confira as fontes omitidas e os limites antes de concluir. Para ampliar, use --audit."
    if opt.find:
        summary["matches"] = search(data, opt.find, opt.limit)
    if opt.audit or opt.find:
        issues = audit(root, data)
        if opt.find and not opt.audit:
            found = {name for name, _ in summary["matches"]}
            queried = {fingerprint(t)[:16] for t in words(opt.find)}
            lines = {f"{name}#{n}" for name in found for _, _, _, n, terms in data[name].get("claims", [])
                     if queried.intersection(terms)}
            issues = [i for i in issues if i[0] in ("expired", "future", "invalid", "large", "truncated")
                      or (i[0] == "conflict" and i[1].casefold() in opt.find.casefold())
                      or (i[0] == "possible_conflict" and lines.intersection(i[2:]))]
        summary.update(issues=issues[:opt.limit], total=len(issues))
    print(json.dumps(summary, separators=(",", ":")))
