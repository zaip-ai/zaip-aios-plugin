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
from task_queue import atomic, local, paths, AREAS, CONTEXT_ROOTS, ROUTES, query_area, resolve_reference
from evidence import file

SOURCE = {".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java", ".cs", ".rb", ".php", ".vue", ".astro"}
MANIFESTS = {"pyproject.toml", "package.json", "go.mod", "Cargo.toml", "requirements.txt", "pom.xml"}
IMPORT = re.compile(r"""(?m)^\s*(?:from|import|require|use)\s*[( ]*['"]?([\w./@-]+)""")
FACT = re.compile(r"^Fact: ([\w.-]+) \| ([^|]+) \| ([^|]+) \| ([^|]+)(?: \| ([^|]+))?$")
SCRIPT = {".ts", ".tsx", ".js", ".jsx"}
MODULE = re.compile(r"""\b(?:from\s+|import\s*(?:\(\s*)?|require\s*\(\s*)['"]([\w./@-]+)['"]""")
SYMBOL = re.compile(r"^\s*(?:(?:export|default|declare|async|abstract)\s+)*"
                    r"(?:function|class|interface|enum|type|const|let|var)\s+([\w$]+)")


def fingerprint(s):
    return sha256(" ".join(s.casefold().split()).encode()).hexdigest()


def markdown_sources(directory, boundaries):
    """Não percorra subáreas ou atalhos fora do recorte."""
    if not local(directory, True).exists():
        return
    for path in sorted(directory.iterdir()):
        if path in boundaries:
            continue
        if path.is_dir():
            yield from markdown_sources(local(path, True), boundaries)
        elif path.suffix.lower() == ".md":
            yield local(path)


def context_folders(layout):
    """Cada subárea tem dois recortes e, até a migração, uma localização anterior."""
    folders = {}
    for name in AREAS:
        if name in ("documents", "media"):
            continue
        folders[layout[name]] = name
        if name not in CONTEXT_ROOTS:
            base = layout[ROUTES[name].split("/")[0]]
            for prefix in ("knowledge", "rules", ""):
                folders[base / prefix / name] = name
    return folders


def context_metadata(relative):
    """O tipo da pasta não constitui aprovação."""
    parts = Path(relative).parts
    if len(parts) < 2 or parts[0] not in CONTEXT_ROOTS:
        return {}
    owner, *tail = parts
    if tail[0] in ("rules", "knowledge"):
        collection = tail.pop(0)
    else:
        mapped = resolve_reference(".agents/context/" + Path(relative).as_posix())
        collection = "rules" if mapped.startswith(f".agents/context/{owner}/rules/") else "knowledge"
    data = dict(businessArea=owner, collection=collection)
    if len(tail) > 1 and (ROUTES.get(tail[0]) == f"{owner}/knowledge/{tail[0]}" or
                          (owner, tail[0]) in (("operations", "documents"), ("product", "media"))):
        data["subarea"] = tail[0]
    return data


def reference_paths(root, name):
    """Um alias exige destino único. Nunca escolher entre duas fichas homônimas."""
    name = name.replace("\\", "/").split("#", 1)[0]
    if name.startswith("context/"):
        name = ".agents/" + name
    path = Path(name)
    if (path.parts[:1] != (".agents",) or path.suffix.lower() != ".md"
            or ".." in path.parts or ":" in name):
        return {}
    canonical = Path(resolve_reference(name))
    if (len(canonical.parts) < 4 or canonical.parts[:2] != (".agents", "context")
            or canonical.parts[2] not in CONTEXT_ROOTS):
        return {}
    owner, *tail = canonical.parts[2:]
    if tail[0] in ("knowledge", "rules"):
        tail.pop(0)
    if not tail:
        return {}
    base = Path(".agents/context") / owner
    old = {base.joinpath(*tail)}
    if len(tail)>1 and context_metadata(Path(owner, "knowledge", *tail)).get("subarea"):
        old.add(base.parent.joinpath(*tail))
        if tail[0] == "contracts":
            old.add(base.parent.joinpath("documents", *tail))
    if owner == "operations" and len(tail) == 1:
        prior = {"project-sources.md":"fontes-do-projeto.md", "team-setup.md":"configuracao-equipes.md"}
        if tail[0] in prior:
            old.update((base / prior[tail[0]], base / "knowledge" / prior[tail[0]]))
    new = {base.joinpath(group, *tail) for group in ("knowledge", "rules")}
    found = [p for p in old | new if local(root / p).is_file()]
    if len(found) != 1:
        return {}
    real = found[0]
    # Se somente o legado existe, a rota prevista pelo mapa é o único alias novo.
    if real in old:
        mapped = Path(resolve_reference(real.as_posix()))
        old.add(mapped if mapped in new else base.joinpath("knowledge", *tail))
    aliases = old | {real}
    if path not in aliases:
        return {}
    return {alias.as_posix():real.as_posix() for alias in aliases}


def reference_path(root, name):
    path = local(root / name)
    if path.exists():
        return path
    return root / reference_paths(root, name).get(name, name)


def linked_path(root, name, link):
    """Um Markdown migrado pode conservar um link relativo à pasta anterior."""
    from urllib.parse import unquote
    link = unquote(link).replace("\\", "/")
    source = root / name
    direct = link.startswith(".agents/")
    target = ((root if direct else source.parent) / link).resolve()
    relative = target.relative_to(root).as_posix()
    if target.exists() or target.suffix.lower() != ".md":
        return relative
    mapped = reference_path(root, relative)
    if not direct and not mapped.exists() and name.startswith(".agents/context/"):
        old = re.sub(r"^(\.agents/context/[^/]+)/(?:knowledge|rules)/", r"\1/", name)
        if old != name:
            prior = ((root / old).parent / link).resolve().relative_to(root).as_posix()
            candidate = reference_path(root, prior)
            if candidate.is_relative_to(root / ".agents/context") and candidate.is_file():
                mapped = candidate
    return mapped.relative_to(root).as_posix()


def files(root, area, *, include_code=False, include_subareas=False):
    layout = paths(root)
    folders = context_folders(layout)
    # Only general rules of the parent area cross a subarea boundary.
    if area and area not in CONTEXT_ROOTS and area not in ("media", "documents"):
        owner = ROUTES[area].split("/")[0]
        for p in markdown_sources(layout[owner] / "rules", folders):
            yield p, owner
    for folder, name in folders.items():
        if area and name != area and not (include_subareas and layout[area] in folder.parents):
            continue
        for p in markdown_sources(folder, folders):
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


def words(text, *, ordered=False):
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
    tokens = [aliases.get(t,t) for t in re.findall(r"[a-z0-9]+", text) if t not in ignore]
    return tokens if ordered else sorted(tokens)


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


def pointers(lines, item):
    """Somente hashes e números de linha. Preserve a ordem local dos termos."""
    locations = {}
    pairs = item["pairs"] = {}
    for n, line in lines:
        tokens = words(line, ordered=True)
        for token in tokens:
            if len(locations) >= 8192:
                item["truncated"] = True
                return locations
            locations.setdefault(fingerprint(token)[:16], n)
        for a, b in zip(tokens, tokens[1:]):
            if len(pairs) >= 8192:
                item["truncated"] = True
                break
            pairs.setdefault(fingerprint(a + " " + b)[:16], n)
    return locations


def prose_lines(content):
    fenced = False
    for n, line in enumerate(content.splitlines(), 1):
        if line.lstrip().startswith(("~~~", chr(96) * 3)):
            fenced = not fenced
            continue
        if fenced or line.lstrip().startswith(("#", "Fact:", ">")):
            continue
        yield n, line


def script_lines(content):
    """Importações e declarações, sem guardar nomes, literais ou corpos de função."""
    for n, line in enumerate(content.splitlines(), 1):
        if line.lstrip().startswith(("//", "/*", "*")):
            continue
        for module in MODULE.findall(line):
            yield n, module
        symbol = SYMBOL.match(line)
        if symbol:
            yield n, symbol[1]
            split = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", symbol[1])
            if split != symbol[1]:
                yield n, split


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
            item["prose"] = pointers(prose_lines(content), item)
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
        item["links"] = [v for v in re.findall(r"\]\(([^)#?\n]+)(?:[#?][^)\n]*)?\)", content) if ":" not in v][:80]
    elif area == "code" and path.suffix in SCRIPT:
        item["prose"] = pointers(script_lines(content), item)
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


def source_stamp(path):
    stat = path.stat()
    return [stat.st_mtime_ns, stat.st_size, stat.st_ctime_ns, stat.st_ino]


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
    # O recorte atual determina os caminhos permitidos. Nunca abra um caminho
    # vindo do cache nem reaproveite uma entrada alterada ou excluída.
    entries, pending, upgrades = {}, [], []
    rule_paths = set()
    for p, kind in files(root, area, include_code=include_code, include_subareas=include_subareas):
        name = p.relative_to(root).as_posix()
        if area and name.startswith(".agents/context/") and context_metadata(
                name.removeprefix(".agents/context/")).get("collection") == "rules":
            rule_paths.add(name)
        item = old.get(name)
        # O índice anterior ainda permite buscar termos em Markdown. Enriqueça
        # somente na atualização autorizada. Imports JS antigos podem ser aliases.
        valid = isinstance(item, dict) and item.get("area") == kind and item.get("stamp") == source_stamp(p)
        legacy = valid and "pairs" not in item and not item.get("skipped")
        if valid and not (legacy and p.suffix in SCRIPT):
            entries[name] = item
            if legacy and refresh and kind != "code":
                upgrades.append((name, p, kind))
        else:
            pending.append((name, p, kind))

    # O orçamento limita leituras de conteúdo, não a cobertura do índice.
    candidates = len(entries) + len(pending)
    # Renove primeiro fontes novas ou alteradas. Uma atualização limitada
    # mantém os ponteiros válidos que ainda não receberam os pares de termos.
    pending.extend(upgrades)
    read = hits = 0
    if query and pending:
        hits = len(search(entries, query, limit, complete_only=True))
        terms = set(words(query))
        pending.sort(key=lambda row: -len(terms.intersection(words(row[0]))))
    if rule_paths:
        pending.sort(key=lambda row: row[0] not in rule_paths)
    for name, p, kind in pending:
        if (max_files and read >= max_files) or (query and hits >= limit and name not in rule_paths):
            break
        item = parse(p, kind, source_stamp(local(p)))
        if not item.get("skipped"):
            read += 1
        entries[name] = item
        if query and search({name: item}, query, 1, complete_only=True):
            hits += 1
    omitted = candidates - len(entries)
    for name, item in entries.items():
        if name.startswith(".agents/context/"):
            item.update(context_metadata(name.removeprefix(".agents/context/")))
    if coverage is not None:
        skipped = sum(bool(item.get("skipped") or item.get("truncated")) for item in entries.values())
        skipped += sum("pairs" not in entries[name] for name, _, _ in upgrades)
        if rule_paths:
            # Paths for review, never inferred approval. Show even those beyond the match limit.
            coverage["rule_sources"] = sorted(rule_paths)
        coverage.update(area=area, code=include_code, subareas=include_subareas or not area,
                        candidates=candidates, omitted=omitted, incomplete=skipped,
                        partial=bool(skipped or omitted))
    if refresh:
        from project_config import consultar
        if not consultar(root)["ativo"]:
            raise ValueError("Projeto pausado.")
        if old != entries:
            cache.parent.mkdir(parents=True, exist_ok=True)
            try:
                atomic(local(cache.parent / ".gitignore"), b"*\n", create=True)
            except FileExistsError:
                pass
            atomic(cache, json.dumps({"version": 3, "entries": entries}, sort_keys=True).encode(),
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
            try:
                relative = linked_path(root, name, link)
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


def search(entries, query, limit, *, complete_only=False):
    tokens = words(query, ordered=True)
    terms = set(tokens)
    hashes = {fingerprint(t)[:16]: t for t in terms}
    pairs = {fingerprint(a + " " + b)[:16]: (a, b) for a, b in zip(tokens, tokens[1:])}
    phrase = " " + " ".join(tokens) + " "
    today = datetime.now(timezone.utc).date().isoformat()
    matches = []
    for name, row in entries.items():
        keys = [k for k, _, _, start, end in row.get("facts", []) if start <= today and (not end or end >= today)]
        labels = keys + row.get("titles", []) + row.get("dependencies", [])
        covered, tags = set(), []
        exact = False
        together = 0
        for label in [name, *labels]:
            parts = words(label, ordered=True)
            found = terms.intersection(parts)
            if not found:
                continue
            covered.update(found)
            together = max(together, len(found))
            exact |= phrase in (" " + " ".join(parts) + " ")
            if label != name:
                tags.append(label)
        lines = {}
        for _, _, _, line, claim in row.get("claims", []):
            for token in hashes.keys() & claim:
                lines.setdefault(line, set()).add(hashes[token])
        prose = row.get("prose", {})
        for token in hashes.keys() & prose.keys():
            lines.setdefault(prose[token], set()).add(hashes[token])
        adjacent = {}
        pointers = row.get("pairs", {})
        for pair in pairs.keys() & pointers.keys():
            line = pointers[pair]
            adjacent[line] = adjacent.get(line, 0) + 1
            lines.setdefault(line, set()).update(pairs[pair])
        for line, found in lines.items():
            covered.update(found)
            together = max(together, len(found))
        # Uma palavra repetida em várias linhas nunca supera dois termos
        # distintos. Desempate por expressão, proximidade e fontes do sinal.
        chain = max(adjacent.values(), default=0)
        if not covered or (complete_only and (covered != terms or (not exact and chain < len(pairs)))):
            continue
        exact |= len(tokens) == 2 and chain == 1
        tags.extend(f"#{n}" for n in sorted(lines, key=lambda n: (-adjacent.get(n, 0), -len(lines[n]), n)))
        rank = (-len(covered), -exact, -chain, -together, -min(len(tags), 3))
        matches.append((rank, name, tags[:3]))
    return [[name, tags] for _, name, tags in sorted(matches)[:limit]]


if __name__ == "__main__":
    # A consulta orientada é restrita a uma área e nunca grava cache nem inclui código.
    scoped = sys.argv[1:2] == ["--consulta"]
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=not scoped)
    cli.add_argument("--area", type=query_area, choices=AREAS, required=scoped)
    if scoped:
        cli.set_defaults(include_code=False, include_subareas=True, refresh=False)
    else:
        cli.add_argument("--include-code", action="store_true", help="Incluir fontes do projeto, mesmo fora do Git.")
        cli.add_argument("--include-subareas", action="store_true", help="Incluir as áreas subordinadas.")
        cli.add_argument("--refresh", action="store_true")
    cli.add_argument("--max-files", type=int, help="Limite de leituras de fontes novas ou alteradas. Busca rápida usa até 40.")
    cli.add_argument("--audit", action="store_true")
    cli.add_argument("--find", required=scoped)
    cli.add_argument("--activity")
    cli.add_argument("--topic")
    cli.add_argument("--entity")
    cli.add_argument("--relation")
    cli.add_argument("--environment")
    cli.add_argument("--agent")
    cli.add_argument("--task")
    cli.add_argument("--journey")
    cli.add_argument("--at", help="Simulação da vigência em ISO 8601 com fuso")
    cli.add_argument("--expand", help="Exibir o texto e os vínculos do registro indicado")
    cli.add_argument("--page", type=int, default=1)
    if not scoped:
        cli.add_argument("--domain", choices=("context", "memories", "work", "decisions"), default="context")
    cli.add_argument("--limit", type=int, default=4, choices=range(1, 51))
    opt = cli.parse_args(sys.argv[2:] if scoped else sys.argv[1:])
    if scoped and not words(opt.find):
        cli.error("Informe um termo de pesquisa.")
    root = Path.cwd()
    records = None
    domain = getattr(opt, "domain", "context")
    from task_queue import ROUTES
    if opt.page < 1:
        cli.error("Indique uma página a partir de 1.")
    if opt.area in ("documents", "media"):
        cli.error("Para originais, consulte o armazenamento configurado. Consulte as referências privadas pelo ID.")
    if opt.area and ROUTES[opt.area].split("/")[0] not in ("documents", "media"):
        from search_records import query_records
        try:
            records = query_records(root, domain, opt.area, opt.find or "", refresh=opt.refresh,
                                    activity=opt.activity, topic=opt.topic, entity=opt.entity,
                                    environment=opt.environment, relation=opt.relation,
                                    limit=opt.limit, at=opt.at, page=opt.page, expand=opt.expand,
                                    task=opt.task, journey=opt.journey, agent=opt.agent)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            cli.error(f"Consulta incompleta. Confira a fonte, o escopo e a vigência. {exc}")
    elif domain != "context":
        cli.error("Indique uma das seis áreas para consultar registros.")
    if domain != "context":
        print(json.dumps(records, ensure_ascii=False))
        sys.exit(0)
    if opt.max_files is not None and opt.max_files < 1:
        cli.error("Use --max-files positivo.")
    quick = opt.find and not (opt.audit or opt.refresh)
    coverage = {}
    try:
        data, count = scan(root, opt.area, opt.refresh, include_code=opt.include_code,
                           include_subareas=opt.include_subareas, max_files=opt.max_files or (40 if quick else None),
                           query=opt.find if quick else None, limit=opt.limit * opt.page, coverage=coverage)
    except OSError:
        if opt.refresh:
            cli.error("Acesso incompleto. Não foi possível atualizar o índice.")
        data, count, coverage = {}, 0, dict(partial=True, incomplete=1)
    summary = {"files": len(data), "read": count, "coverage": coverage}
    if records is not None:
        summary["records"] = records
        if records["coverage"].get("partial"):
            coverage["partial"] = True
    if opt.at:
        summary["simulation"] = "Somente registros estruturados. Não autoriza execução."
    if coverage["partial"]:
        summary["warning"] = "Busca parcial. Confira as fontes omitidas e os limites antes de concluir. Para ampliar, use --audit."
    if opt.find:
        summary["matches"] = search(data, opt.find, opt.limit * opt.page)[(opt.page-1)*opt.limit:]
        summary["documents"] = [{key:data[path][key] for key in ("businessArea","subarea","collection")
                                 if key in data[path]} for path, _ in summary["matches"]]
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
        summary.update(issues=issues, total=len(issues))
    print(json.dumps(summary, separators=(",", ":")))
