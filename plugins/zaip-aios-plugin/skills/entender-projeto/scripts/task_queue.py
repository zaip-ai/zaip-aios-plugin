"""Fila local ZAIP. Execute com Python 3.10+ na raiz preparada."""
import argparse
from contextlib import contextmanager, nullcontext
from datetime import date, datetime, timezone
from graphlib import CycleError, TopologicalSorter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata
from tempfile import NamedTemporaryFile
from uuid import uuid4

sys.dont_write_bytecode = True
# No checkout do Creator, os complementos ainda não foram compostos no pacote.
if Path(__file__).resolve().parts[-5:-1] == ("catalog", "skills", "entender-projeto", "scripts"):
    sys.path.insert(1, str(Path(__file__).resolve().parents[4] / "plugin/v5"))
from authority import DIRETORIA, nome_decisor, DOMINIOS, SITUACOES, assinatura, conferir, destino


CONTEXT_ROOTS = ("business", "finance", "growth", "operations", "product", "technology")
ROUTES = {part.split("/")[-1]: part for part in (
    "business documents finance growth operations product technology media "
    "finance/knowledge/legal finance/knowledge/compliance finance/knowledge/governance finance/knowledge/accounting "
    "growth/knowledge/marketing growth/knowledge/sales growth/knowledge/channels growth/knowledge/data "
    "growth/knowledge/crm growth/knowledge/tracking "
    "operations/knowledge/administration operations/knowledge/people operations/knowledge/customer-success "
    "operations/knowledge/support operations/knowledge/implementation "
    "product/knowledge/branding product/knowledge/design product/knowledge/experience product/knowledge/retention "
    "technology/knowledge/development technology/knowledge/architecture technology/knowledge/data-engineering "
    "technology/knowledge/security technology/knowledge/infrastructure technology/knowledge/integrations "
    "finance/knowledge/contracts").split()}
AREAS = list(ROUTES)
# Somente consultas. Gravações, vínculos e alçadas continuam usando IDs canônicos.
AREA_ALIASES = {
    "negocio": "business", "negocios": "business", "estrategia": "business",
    "documentos": "documents", "contratos": "contracts", "midia": "media",
    "financas": "finance", "financeiro": "finance", "juridico": "legal",
    "contabilidade": "accounting", "governanca": "governance", "conformidade": "compliance",
    "crescimento": "growth", "vendas": "sales", "comercial": "sales", "sdr": "sales",
    "negociacao": "sales", "campanhas": "marketing", "aquisicao": "marketing",
    "canais": "channels", "dados": "data", "mensuracao": "tracking",
    "ops": "operations", "operacoes": "operations", "administracao": "administration",
    "pessoas": "people", "rh": "people", "cs": "customer-success",
    "sucesso do cliente": "customer-success", "sucesso do consumidor": "customer-success",
    "atendimento": "support", "suporte": "support", "chamados": "support",
    "implantacao": "implementation", "produto": "product", "marca": "branding",
    "brading": "branding", "identidade verbal": "branding", "tom de voz": "branding",
    "identidade visual": "design", "design system": "design", "experiencia": "experience",
    "ux": "experience", "retencao": "retention", "ativacao": "retention",
    "tech": "technology", "tecnologia": "technology", "desenvolvimento": "development",
    "arquitetura": "architecture", "engenharia de dados": "data-engineering",
    "seguranca": "security", "infra": "infrastructure", "infraestrutura": "infrastructure",
    "integracoes": "integrations",
}


def query_area(value):
    raw = value.strip().casefold()
    words = "".join(c for c in unicodedata.normalize("NFD", raw) if not unicodedata.combining(c))
    key = " ".join(words.replace("-", " ").replace("_", " ").split())
    canonical = key.replace(" ", "-")
    return canonical if canonical in ROUTES else AREA_ALIASES.get(key, raw)


OPTIONAL_AREAS = ("finance", "legal", "people", "compliance", "customer-success", "administration")
LEGACY_AREAS = "business branding design marketing sales growth product architecture operations development data governance channels".split() + list(OPTIONAL_AREAS)
LOCK = ".local/zaip-aios/queue.lock"
BACKLOG = ".local/zaip-aios/backlog.lock"
REFINED = "Backlog"
DRAFT, READY, ACTIVE, DONE, BLOCKED = "Rascunho", "Pronto", "Em execução", "Concluído", "Bloqueado"


def local(path, directory=False):
    """Recuse links, junções, arquivos especiais e hard links antes de acessar."""
    for part in (*reversed(path.parents), path):
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f"Caminho indireto: {part}")
        if directory or part != path:
            valid = stat.S_ISDIR(info.st_mode)
        else:
            valid = stat.S_ISREG(info.st_mode) and info.st_nlink == 1
        if not valid:
            raise ValueError(f"Destino incompatível: {part}")
    return path


def legacy_routes():
    aliases = {"records": "memories", "context/goals": "goals"}
    for area in LEGACY_AREAS:
        target = "context/" + ROUTES[area]
        for source in (area, "context/" + area):
            if source != target:
                aliases[source] = target
    for base in ("development", "context/development", "context/technology/development"):
        aliases[base + "/architecture"] = "context/" + ROUTES["architecture"]
    return aliases


def _context_reference(path):
    """Endereços de leitura. A migração das subáreas confere cada arquivo separadamente."""
    parts = path.parts
    if len(parts) < 3 or parts[0] != "context":
        return path
    owner, name = parts[1:3]
    if name == "README.md" and len(parts) == 3 and owner in ("documents", "media"):
        area = "operations" if owner == "documents" else "product"
        return Path("context", area, "knowledge", owner, name)
    if owner == "operations" and parts[2:-1] in ((), ("knowledge",)):
        aliases = {"fontes-do-projeto.md": "project-sources.md", "configuracao-equipes.md": "team-setup.md"}
        filename = aliases.get(path.name, path.name)
        if filename in aliases.values():
            return Path("context", owner, "knowledge", filename)
    if owner in CONTEXT_ROOTS and len(parts) == 3 and path.suffix.lower() == ".md":
        return path.parent / "knowledge" / name
    if ROUTES.get(name) == f"{owner}/knowledge/{name}":
        path = Path("context", ROUTES[name], *parts[3:])
    if path.as_posix() in ("context/technology/knowledge/development/plugin-policy.md",
                           "context/finance/knowledge/governance/policies.md"):
        return Path("context", owner, "rules", *path.parts[3:])
    return path


def resolve_reference(name, *, root=None, legacy_only=False):
    path = Path(name.replace("\\", "/"))
    if path.anchor or ".." in path.parts or path.parts[:1] != (".agents",):
        raise ValueError("Use uma referência relativa a .agents.")
    original = path = Path(*path.parts[1:])
    for src, dst in sorted(legacy_routes().items(), key=lambda item: -len(item[0])):
        if path.is_relative_to(src):
            path = Path(dst) / path.relative_to(src)
            break
    if path.as_posix() in ("policies", "context/policies"):
        path = Path("rules")
    elif path.parent.as_posix() in CONTROL_DIRS and path.name in CONTROL_NAMES:
        path = Path("rules") / CONTROL_NAMES[path.name]
    elif not legacy_only and path.parts[:1] == ("context",):
        path = _context_reference(path)
        if root is not None and original != path and path.suffix.lower() in (".md", ".json"):
            # O acervo pode continuar na origem ou ter classificação explícita
            # diferente do destino padrão. Não escolha entre fontes concorrentes.
            candidates = {original, path}
            if len(path.parts) >= 4 and path.parts[2] in ("knowledge", "rules"):
                candidates.update(Path(*path.parts[:2], kind, *path.parts[3:]) for kind in ("knowledge", "rules"))
            found = [p for p in candidates if local(Path(root) / ".agents" / p).exists()]
            if len(found) > 1:
                raise ValueError("Referência de contexto ambígua. Confira os arquivos da área.")
            if found:
                path = found[0]
    elif root is not None and len(path.parts) == 3 and path.parts[0] == "memories":
        from knowledge import DERIVED, resolved_result
        if path.parts[1] in DERIVED and path.suffix == ".json":
            return resolved_result(root, path.parts[1], path.name)
    return (Path(".agents") / path).as_posix()


# Tipos de registro "policies" continuam válidos. Só os controles de projeto
# mudam de endereço. Nunca incorpore uma pasta inteira às regras do agente.
CONTROL_NAMES = {"ceo-mandate.md": "ceo-mandate.md", "mandato-ceo.md": "ceo-mandate.md",
                 "autonomy-policy.json": "autonomy-policy.json",
                 "operations-checkpoint.json": "operations-checkpoint.json"}
CONTROL_DIRS = ("rules", "policies", "context/policies", "governance", "context/governance",
                "finance/governance", "context/finance/governance", "context/finance/knowledge/governance")


def control_moves(agents):
    """Mesmo plano para a prévia e a aplicação. Duplicatas exigem reconciliação humana."""
    sources = {}
    for directory in CONTROL_DIRS:
        folder = local(agents / directory, True)
        if not folder.exists():
            continue
        for name, canonical in CONTROL_NAMES.items():
            source = local(folder / name)
            if not source.exists():
                continue
            target = local(agents / "rules" / canonical)
            if target in sources:
                raise ValueError(f"Mandatos ou controles conflitantes: {sources[target]} e {source}.")
            sources[target] = source
    return {src: dst for dst, src in sources.items() if src != dst}


def paths(root, *, upgrading=False):
    agents = root / ".agents"
    if not upgrading:
        if control_moves(agents):
            raise ValueError("Controles legados. Atualize o projeto antes de usar o mandato em rules.")
        if local(agents / "zaip-aios/context-migration.json").exists():
            raise ValueError("Conversão de contexto interrompida. Retome a atualização.")
        for old, current in legacy_routes().items():
            if local(agents / old, True).exists():
                raise ValueError(f"Confira a fonte anterior {old} e atualize para {current}.")
    areas = {area: local(agents / "context" / route, True) for area, route in ROUTES.items()}
    memory = agents / "memories"
    areas["media"] = areas["documents"] = local(memory / "documents", True)
    folders = {kind: local(memory / kind, True) for kind in
               ("tasks", "specs", "prds", "conversations", "decisions", "deliveries", "analyses")}
    folders["decisions"] = local(agents / "decisions", True)
    for kind in ("insights", "learnings", "questions"):
        folders[kind] = local(folders["analyses"] / kind, True)
    if local(agents / "work", True).exists():
        from work_layout import detect, directory
        folders["tasks"] = directory(detect(root), "tasks")
    return {**areas, **folders, "goals": local(agents / "goals", True), "rules": local(agents / "rules", True)}


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", value) or Path(value).is_reserved():
        raise ValueError(f"ID inválido: {value}")
    return value


def dated_path(folder, timestamp, key):
    day = date.fromisoformat(timestamp[:10])
    parts = [str(day.year), str(day.month), str(day.day)]
    return local(folder.joinpath(*parts, "_".join(parts) + "_" + key + ".md"))


def markdown_path(folder, key, timestamp):
    if identifier(key).casefold() == "readme":
        raise ValueError("ID reservado para o guia.")
    flat = local(folder / (key + ".md"))
    today = dated_path(folder, timestamp, key)
    matches = [flat] if flat.exists() else []
    for candidate in folder.glob(f"[0-9]*/*/*/*_{key}.md"):
        parts = candidate.relative_to(folder).parts[:3]
        if all(part.isdecimal() for part in parts) and candidate.name == "_".join(parts) + "_" + key + ".md":
            matches.append(local(candidate))
    if len(matches) > 1:
        raise ValueError(f"Mais de um registro para o ID {key}.")
    return matches[0] if matches else today


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def emit(value):
    print(json.dumps(value, ensure_ascii=True), flush=True)


def atomic(path, data, create=False):
    local(path)
    with NamedTemporaryFile(dir=path.parent, prefix=".zaip-write-", suffix=".tmp", delete=False) as tmp:
        stage = Path(tmp.name)
    try:
        stage.write_bytes(data)
        if create:
            if os.name == "nt":
                os.rename(stage, path)
            else:
                os.link(stage, path)
        else:
            stage.chmod(stat.S_IMODE(path.stat().st_mode))
            os.replace(stage, path)
    finally:
        stage.unlink(missing_ok=True)


@contextmanager
def exclusive(root, filename=LOCK):
    # Um inode estável por checkout. O SO solta a trava ao encerrar o processo.
    # A clone contains the tools and sources, never the disposable lock files.
    if filename in (LOCK, BACKLOG) and not local(root/filename).exists():
        runtime=local(root/".local/zaip-aios",True)
        runtime.mkdir(parents=True,exist_ok=True)
        for path, data in ((runtime.parent/".gitignore", b"*\n"), (root/filename, b"0")):
            if not local(path).exists():
                try:
                    atomic(path,data,create=True)
                except FileExistsError:
                    local(path)
    with local(root / filename).open("r+b", buffering=0) as file:
        if os.name == "nt":
            import msvcrt
            try:
                mode = msvcrt.LK_LOCK if filename == BACKLOG else msvcrt.LK_NBLCK
                msvcrt.locking(file.fileno(), mode, 1)
            except OSError as exc:
                raise ValueError("Fila ocupada ou trava indisponível.") from exc
        else:
            import fcntl
            try:
                mode = fcntl.LOCK_EX if filename == BACKLOG else fcntl.LOCK_EX | fcntl.LOCK_NB
                fcntl.flock(file, mode)
            except BlockingIOError as exc:
                raise ValueError("Fila ocupada.") from exc
        yield


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


ANALYSIS_FIELDS = frozenset((
    "insight", "insights", "learning", "learnings", "lesson", "lessons", "aprendizado",
    "aprendizados", "aprendizagem", "aprendizagens", "licao", "licoes", "question",
    "questions", "pergunta", "perguntas", "questao", "questoes", "duvida", "duvidas",
))


def analysis_field(name):
    if not isinstance(name, str):
        return False
    plain = unicodedata.normalize("NFKD", name.strip().casefold())
    return "".join(c for c in plain if not unicodedata.combining(c)) in ANALYSIS_FIELDS


def no_analysis_fields(payload, previous=None):
    """Bloqueie novos derivados avulsos. Texto livre e histórico intacto permanecem válidos."""
    def embedded(value, path=()):
        if isinstance(value, list):
            for i, child in enumerate(value):
                yield from embedded(child, (*path, i))
        elif isinstance(value, dict):
            for key, child in value.items():
                # Chaves de evidências são os critérios literais, definidos pela pessoa.
                if path and path[-1] == "evidencias" and isinstance(child, str):
                    continue
                if analysis_field(key) and child != []:
                    yield (*path, key), child
                else:
                    yield from embedded(child, (*path, key))
    if dict(embedded(payload)) != dict(embedded(previous)):
        raise ValueError("Insights, aprendizados e perguntas exigem análise de origem. "
                         "Preserve o histórico e registre o derivado em memories/analyses com analysis_id.")


def strings(values):
    return isinstance(values, list) and all(nonempty(v) for v in values)


def check_files(root, references):
    for ref in references:
        if re.fullmatch(r"https?://[^\s/]+(?:/\S*)?|id:\S+", ref):
            continue
        if re.fullmatch(r"[\w-]+", ref):
            continue  # IDs legados. Arquivos sem extensão usam arquivo:nome.
        name = ref.removeprefix("arquivo:")
        path = Path(name)
        if not name or path.anchor or ".." in path.parts or ":" in name or not local(root / path).is_file():
            raise ValueError(f"Referência de arquivo local inválida ou ausente: {ref}")


def delivery_stamp(card):
    from evidence import proof_summary
    attempt = card["tentativas"][-1]
    fingerprint = sha256(json.dumps(attempt, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    info = proof_summary(card)
    return f"{info['nivel']} · {info['alcance']} · {info['verificacoes']} verificações · SHA-256 {fingerprint}"


def receipt_for(layout, card, kind):
    from conversation import load_state, milestone_file

    receipt = card.get("registro_memoria", {})
    if "pendencia_memoria" in card or (kind == "Entrega" and card["estado"] != DONE):
        raise ValueError(f"Card sem {kind} confirmada: {card['id']}")
    key = identifier(receipt.get("conversa"))
    path = markdown_path(layout["conversations"], key, now())
    if receipt.get("arquivo") != path.relative_to(Path.cwd()).as_posix():
        raise ValueError("Arquivo do recibo divergente da conversa.")
    data = path.read_bytes()
    state, _ = load_state(path, data)
    event = state["fila"].get(receipt.get("evento"), {})
    if (event.get("task") != card["id"] or event.get("tipo") != kind
            or (kind == "Entrega" and event.get("entregavel") != "fila/" + card["id"])):
        raise ValueError("O evento do recibo diverge do card ou do tipo registrado na conversa.")
    category = "entregas" if kind == "Entrega" else "decisoes"
    entry = state.get("marcos", {}).get(category, {}).get(receipt["evento"])
    if entry is not None:
        file, expected = milestone_file(path, category, receipt["evento"], entry)
        if file.read_bytes().replace(b"\r\n", b"\n") != expected:
            raise ValueError("O recibo datado do marco diverge da conversa.")
    if kind == "Entrega" and "validacao" in card:
        from evidence import proof_summary
        if not entry or not entry["texto"].startswith(card["id"] + " · " + delivery_stamp(card)):
            raise ValueError("Comprovante de validação divergente do recibo da entrega.")
        return {**receipt, "task": card["id"], "tipo": kind, **proof_summary(card)}
    return {**receipt, "task": card["id"], "tipo": kind}


def read_cards(layout, *, dashboard_cache=None, only=None):
    folder = layout["tasks"]
    cards = {}
    paths_to_read = [folder / (identifier(only) + ".json")] if only is not None else (sorted(folder.iterdir()) if folder.is_dir() else [])
    if "specs" in layout and (folder.parents[1] / "work").exists():
        from work_layout import detect, task_paths
        info = detect(folder.parents[2])
        if info.mixed or not info.version:
            paths_to_read = task_paths(info, only).values()
    for path in paths_to_read:
        if path.name.lower() in ("readme.md", ".gitkeep") or path.match(".zaip-write-*.tmp"):
            continue
        if path.suffix != ".json":
            raise ValueError(f"Record sem leitor compatível: {path}")
        card = (dashboard_cache.get(path, lambda p: json.loads(p.read_bytes())) if dashboard_cache else json.loads(local(path).read_bytes()))
        if not isinstance(card, dict) or card.get("format") != "zaip-task-1":
            raise ValueError(f"Record sem leitor compatível: {path}")
        key = identifier(card.get("id"))
        if (path.name != key + ".json" or card.get("format") != "zaip-task-1"
                or card["estado"] not in (DRAFT, REFINED, READY, ACTIVE, DONE, BLOCKED, "Cancelado", "Falhado")
                or card["area"] not in AREAS or not nonempty(card["escopo"])
                or not strings(card["criterios"]) or not card["criterios"]
                or not strings(card["depende"]) or not isinstance(card["tentativas"], list)):
            raise ValueError(f"Record incompatível: {path}")
        if "validacao" in card:
            from evidence import plan
            policy = card["validacao"]
            if not isinstance(policy, dict) or policy != plan(policy["nivel"], policy["sinais"],
                                                              policy["ambiente"], policy["autorizacao"]):
                raise ValueError(f"Plano de validação incompatível: {path}")
        if card["estado"] == DONE:
            last = card["tentativas"][-1] if card["tentativas"] else {}
            proof = last.get("evidencias", {})
            if (last.get("estado") != DONE or not nonempty(last.get("resultado"))
                    or set(proof) != set(card["criterios"]) or not all(map(nonempty, proof.values()))):
                raise ValueError(f"Aceite sem evidência: {path}")
            if "escopo_sha256" in last and scope_hash(card) != last["escopo_sha256"]:
                raise ValueError(f"Escopo alterado após o aceite: {path}")
            if "validacao" in card and (not last.get("validacoes") or "escopo_sha256" not in last):
                raise ValueError(f"Aceite sem validação: {path}")
        cards[key] = card
    return cards


def graph(cards):
    dependencies = {key: card["depende"] for key, card in cards.items()}
    for deps in dependencies.values():
        for dep in deps:
            if dep not in cards:
                raise ValueError(f"Dependência ausente: {dep}")
    try:
        TopologicalSorter(dependencies).prepare()
    except CycleError as exc:
        raise ValueError("Ciclo: " + " -> ".join(exc.args[1])) from exc


def spec_revision(layout, card):
    if not card["spec"]:
        return None
    path = markdown_path(layout["specs"], card["spec"], now())
    body = path.read_bytes()
    states = [line.strip() for line in body.decode("utf-8-sig").splitlines() if line.strip().startswith("Estado:")]
    if states != ["Estado: Aprovada"]:
        raise ValueError(f"Spec aguarda aprovação: {path}")
    return sha256(body).hexdigest()


def scope_hash(card):
    fields = ("id", "area", "escopo", "criterios", "spec", "depende")
    scope = {key: card[key] for key in fields}
    if "partitions" in card:
        scope["partitions"] = card["partitions"]
    if "checks" in card:
        scope["checks"] = card["checks"]
    if "validacao" in card:
        scope["validacao"] = card["validacao"]
    if "mudanca_regra" in card:
        scope["mudanca_regra"] = card["mudanca_regra"]
    return sha256(json.dumps(scope, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def approval(layout, card, reapprove=False):
    if layout["tasks"].parent.name == "work":
        from work_guard import inherited
        current = inherited(layout, card)
        if reapprove:
            card["criterios_herdados"] = current
        elif current != card.get("criterios_herdados"):
            raise ValueError("Critérios herdados alterados. Reaprove o escopo.")
    revision = spec_revision(layout, card)
    fingerprint = scope_hash(card)
    decision = card.get("decisao")
    if decision and decision["por"] != "humano":
        check = conferir(local(layout["rules"] / "ceo-mandate.md"), decision, card, revision)
        if decision.get("regra_sha256") != check:
            raise ValueError("Regra de alçada alterada. Reconfirme a decisão.")
    if not reapprove and (revision != card.get("spec_aprovada") or fingerprint != card.get("escopo_aprovado")):
        raise ValueError("Escopo ou spec sem aprovação vigente. Reconfirme a autorização deste card.")
    return revision, fingerprint


def guard_work(layout):
    if (layout["tasks"].parents[1] / "work").exists() or layout["tasks"].parent.name == "work":
        from work_guard import guard
        guard(layout)


def save(layout, card, create=False, previous=None):
    guard_work(layout)
    path = local(layout["tasks"] / (identifier(card["id"]) + ".json"))
    old = path.read_bytes() if path.exists() else None
    if previous is not None and old != previous:
        raise ValueError(f"Record editado fora da sessão: {path}. Interrompa e reconcilie pelo ID.")
    prior = json.loads(old) if old else None
    # O diário duplica o card até o recibo. Compare cada cópia com a versão
    # correspondente para preservar o histórico na gravação e na retomada.
    baseline = prior
    if prior and "pendencia_memoria" in card and "pendencia_memoria" not in prior:
        baseline = {**prior, "pendencia_memoria": {"card": prior}}
    elif prior and "pendencia_memoria" not in card and "pendencia_memoria" in prior:
        baseline = prior["pendencia_memoria"]["card"]
    no_analysis_fields(card, baseline)
    def stage(value):
        if value and value["estado"] == ACTIVE and value["tentativas"][-1].get("fase") == "Verificação":
            return "Verificação"
        return value["estado"] if value else None
    if stage(prior) != stage(card):
        instant = now()
        card.setdefault("movimentos", []).append({"estado":stage(card), "em":instant})
        if create:
            card["criada_em"] = instant
    data = (json.dumps(card, ensure_ascii=False, indent=2) + "\n").encode()
    atomic(path, data, create)
    if not card.get("pendencia_memoria"):
        from dashboard import refresh_project
        refresh_project(layout["tasks"].parents[2])
    return data


def context_target(layout, area, filename):
    """Localize o Markdown já existente sem escolher entre homônimos ou ampliar a área."""
    if area not in AREAS:
        raise ValueError("A mudança exige uma área do mapa.")
    relative = Path(filename.replace("\\", "/"))
    if (relative.anchor or ".." in relative.parts or ":" in str(relative) or relative.suffix.lower() != ".md"
            or any(p.is_reserved() for p in relative.parents) or relative.is_reserved()):
        raise ValueError("Informe um Markdown relativo à área da task.")
    base = layout[area]
    if area in CONTEXT_ROOTS:
        parts = tuple(p.rstrip(" .").casefold() for p in relative.parts)
        child = parts[1] if len(parts) > 1 and parts[0] in ("knowledge", "rules") else parts[0]
        if ROUTES.get(child) == f"{area}/knowledge/{child}":
            raise ValueError("O documento pertence a outra área do mapa.")
        folders = (base,) if parts[0] in ("knowledge", "rules") else (base / "knowledge", base / "rules", base)
    elif "/knowledge/" in ROUTES[area]:
        folders = (base, base.parents[1] / "rules" / area)
    else:
        folders = (base,)
    matches = [path for folder in folders if (path := local(folder / relative)).exists()]
    if len(matches) != 1:
        raise ValueError("Markdown de contexto ausente ou ambíguo na área da task.")
    path = matches[0]
    if not any(folder in path.parents and path.resolve(strict=True).is_relative_to(folder.resolve(strict=True))
               for folder in folders):
        raise ValueError("O documento de contexto deve pertencer à área da task.")
    if path == layout["rules"] / "ceo-mandate.md":
        raise ValueError("Atualize o mandato pelo procedimento de governança.")
    return path


def context_change(layout, card, change, applied_hash=None, reviewed_revision=None):
    if not isinstance(change, dict) or set(change) != {"arquivo", "revisao", "anterior", "vigente"}:
        raise ValueError("A mudança exige arquivo, revisao SHA-256, anterior e vigente.")
    if not all(nonempty(v) for v in change.values()) or change["anterior"] == change["vigente"]:
        raise ValueError("Informe o trecho anterior distinto do texto vigente.")
    path = context_target(layout, card["area"], change["arquivo"])
    original = path.read_bytes()
    digest = sha256(original).hexdigest()
    if applied_hash and digest == applied_hash:
        return path, original
    if digest != (reviewed_revision or change["revisao"]):
        raise ValueError("O contexto mudou. Releia a fonte e reconcilie a revisão e o trecho aprovado.")
    original.decode("utf-8-sig")
    newline = "\r\n" if b"\r\n" in original else "\n"
    before, after = (change[k].replace("\r\n", "\n").replace("\n", newline).encode() for k in ("anterior", "vigente"))
    if reviewed_revision and original.count(after) == 1 and before not in original.replace(after, b"", 1):
        return path, original
    if original.count(before) != 1:
        raise ValueError("O trecho anterior deve existir uma única vez na fonte da área.")
    return path, original.replace(before, after, 1)


def rule_signature(card):
    proposal = [card["area"], card["mudanca_regra"]]
    return sha256(json.dumps(proposal, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def finish_registration(layout, pending_card, previous, memory_plan=None):
    from conversation import prepare_queue_event, write_queue_event

    pending = pending_card["pendencia_memoria"]
    final = pending["card"]
    if final["id"] != pending_card["id"]:
        raise ValueError("Identidade divergente no registro pendente.")
    if final["estado"] == DONE:
        check_files(Path.cwd(), final["tentativas"][-1].get("referencias", []))
        if "validacao" in final:
            from evidence import changes
            if changes(Path.cwd(), final["tentativas"][-1]["hashes"]):
                raise ValueError("Revisão alterada antes da gravação do recibo.")
    if final["estado"] in (READY, ACTIVE, DONE):
        approval(layout, final)
    if memory_plan is None:
        memory_plan = prepare_queue_event(layout["conversations"], pending["conversa"], pending["id"],
                                          pending["evento"], pending.get("primeiro_pedido"))
    change = pending.get("contexto_sha256")
    if change:
        reviewed = pending.get("revisao_reconciliada")
        path, data = context_change(layout, final, final["mudanca_regra"], change, reviewed)
        if sha256(data).hexdigest() != change:
            raise ValueError("Mudança de contexto divergente da aprovação.")
        current = local(path).read_bytes()
        if current != data:
            if sha256(current).hexdigest() != (reviewed or final["mudanca_regra"]["revisao"]):
                raise ValueError("A fonte foi editada durante o registro. Reconcilie a revisão.")
            atomic(path, data)
        if local(path).read_bytes() != data:
            raise ValueError("A fonte da área diverge da alteração aprovada.")
        final["regra_aplicada"] = {"proposta": rule_signature(final), "revisao": change}
    write_queue_event(*memory_plan)
    path = memory_plan[0]
    final["registro_memoria"] = {"conversa": pending["conversa"], "evento": pending["id"],
                                "arquivo": path.relative_to(Path.cwd()).as_posix()}
    final["registro_memoria"] = receipt_for(layout, final, "Entrega" if final["estado"] == DONE else "Decisão")
    return final, save(layout, final, previous=previous)


def register(layout, card, args, event, previous=None, change=False):
    """Persista a intenção antes das projeções. O estado público só muda na última gravação."""
    from conversation import prepare_queue_event

    path = local(layout["tasks"] / (identifier(card["id"]) + ".json"))
    old = path.read_bytes()
    if previous is not None and old != previous:
        raise ValueError(f"Record editado fora da sessão: {path}")
    prior = json.loads(old)
    if not args.conversa:
        raise ValueError("Informe o ID real do chat em --conversa ou CODEX_THREAD_ID para registrar o marco.")
    conversation = identifier(args.conversa)
    pending = {"card": card, "id": str(uuid4()), "evento": {**event, "task": card["id"],
               "area": card["area"], "assunto": card["escopo"], "data": now()}, "conversa": conversation,
               "primeiro_pedido": args.primeiro_pedido}
    memory_plan = prepare_queue_event(layout["conversations"], conversation, pending["id"],
                                      pending["evento"], args.primeiro_pedido)
    if change:
        applied = card.get("regra_aplicada", {})
        prior_hash = applied.get("revisao") if applied.get("proposta") == rule_signature(card) else None
        _, data = context_change(layout, card, card["mudanca_regra"], prior_hash)
        pending["contexto_sha256"] = sha256(data).hexdigest()
    prior["pendencia_memoria"] = pending
    checkpoint = save(layout, prior, previous=old)
    try:
        return finish_registration(layout, prior, checkpoint, memory_plan)
    except (ValueError, OSError) as exc:
        raise ValueError(f"Registro pendente. Corrija a causa e use reconciliar {card['id']}. {exc}") from exc


def decision_event(card, decision):
    result = decision.get("resultado", "aprovar")
    owner = decision.get("nome", decision["por"])
    if "nome" in decision and decision["por"] in DIRETORIA:
        owner = f"Agente de IA: {owner} ({decision['por']})"
    text = f"{card['escopo']}\n\nDecisão: {result}. Responsável: {owner}. Fonte: {decision['fundamento']}"
    if result == "aprovar" and card.get("mudanca_regra"):
        change = card["mudanca_regra"]
        text += f"\n\nRegra aprovada em {change['arquivo']}: {change['vigente']}"
    return {"tipo": "Decisão", "texto": text}


def claim(layout, card, args):
    if card["estado"] in (DRAFT, REFINED):
        raise ValueError("Planejamento sem autorização de execução.")
    if not nonempty(args.executor):
        raise ValueError("Identifique o executor.")
    attempt = {"executor": args.executor, "inicio": now()}
    candidate = card
    if args.acao == "retomar":
        if card["estado"] not in (ACTIVE, BLOCKED) or not nonempty(args.inspecao):
            raise ValueError("Retomada exige tentativa anterior e inspeção do trabalho.")
        attempt["inspecao"] = args.inspecao
        if args.autorizacao_humana:
            if not (args.escopo_reaprovado or args.spec_reaprovada) or not nonempty(args.autorizacao_humana):
                raise ValueError("Informe a referência humana e a reaprovação do escopo.")
            # Uma tentativa recusada deve manter a autorização que já estava no card.
            candidate = {**card, "decisoes_anteriores": list(card.get("decisoes_anteriores", []))}
            updated = {"por": "humano", "fundamento": args.autorizacao_humana}
            if getattr(args, "nome_decisor", None) is not None:
                updated["nome"] = nome_decisor(args.nome_decisor)
            registrar_decisao(candidate, updated)
    try:
        reapprove = args.acao == "retomar" and (args.escopo_reaprovado or
                     (args.spec_reaprovada and scope_hash(card) == card.get("escopo_aprovado")))
        if reapprove and candidate.get("decisao", {}).get("por", "humano") == "humano" and not args.autorizacao_humana:
            raise ValueError("Informe em --autorizacao-humana a origem da reaprovação.")
        if reapprove and layout["tasks"].parent.name == "work":
            from work_guard import inherited
            if not args.escopo_reaprovado and inherited(layout, card) != card.get("criterios_herdados"):
                raise ValueError("Reaprove também os critérios herdados.")
        revision, fingerprint = approval(layout, candidate, reapprove)
        card = candidate
        card.update(spec_aprovada=revision, escopo_aprovado=fingerprint)
    except (OSError, ValueError) as exc:
        if args.acao != "retomar":
            raise
        # Uma spec removida durante a interrupção não pode congelar a fila inteira.
        attempt.update(estado=BLOCKED, resultado=str(exc), proximo="Reconciliar o escopo e a aprovação.", fim=now())
        card["estado"] = BLOCKED
        card["tentativas"].append(attempt)
        save(layout, card)
        return card
    attempt["escopo_sha256"] = fingerprint
    if card.get("decisao"):
        attempt["decisao"] = card["decisao"].copy()
    if revision:
        attempt["spec_sha256"] = revision
    card["tentativas"].append(attempt)
    card["estado"] = ACTIVE
    if reapprove:
        decision = card["decisao"]
        event = decision_event(card, decision)
        event["texto"] = "Reaprovação na retomada. " + event["texto"]
        card, saved = register(layout, card, args, event, change=bool(card.get("mudanca_regra")))
    else:
        saved = save(layout, card)
    return card, saved, revision


def execute(root, layout, args, card, previous, revision):
    attempt = card["tentativas"][-1]
    import recovery
    import evidence as proofs
    emit(card)
    # O processo continua dono da trava até o fechamento desta entrada.
    for line in sys.stdin:
        try:
            report = json.loads(line)
            no_analysis_fields(report)
            state = report["estado"]
            if state == "Marco":
                from project_config import consultar
                if not consultar(root)["ativo"]:
                    raise ValueError("Projeto pausado.")
                approval(layout, card)
                mark = recovery.checkpoint(root, card, report)
                with exclusive(root, BACKLOG):
                    previous = save(layout, card, previous=previous)
                emit({"registrado": mark["passo"], "acao": mark["acao"]})
                continue
            if state in ("Verificação", ACTIVE):
                if not nonempty(report.get("resultado")):
                    raise ValueError("Identifique a atividade desta fase.")
                attempt.update(fase=state, atividade=report["resultado"])
                with exclusive(root, BACKLOG):
                    previous = save(layout, card, previous=previous)
                emit({"registrado": card["id"], "fase": state})
                continue
            if state == "Parcial":
                if not nonempty(report.get("resultado")) or not strings(report.get("referencias", [])):
                    raise ValueError("Descreva a mudança observada e suas referências.")
                attempt.setdefault("mudancas", []).append({"resultado": report["resultado"], "referencias": report.get("referencias", [])})
                with exclusive(root, BACKLOG):
                    previous = save(layout, card, previous=previous)
                emit({"registrado": card["id"]})
                continue
            if not all(nonempty(report.get(k)) for k in ("resultado", "proximo")):
                raise ValueError("Informe resultado observado e próximo passo.")
            notes = {name: proofs.short_notes(report[name], name)
                     for name in ("pendencias", "bloqueios") if name in report}
            if state == DONE and notes.get("bloqueios"):
                raise ValueError("Com bloqueios abertos use Bloqueado. Registre limites residuais em lacunas.")
            if state == DONE:
                evidence = report.get("evidencias")
                if not isinstance(evidence, dict) or set(evidence) != set(card["criterios"]) or not all(map(nonempty, evidence.values())):
                    raise ValueError("Informe a evidência observada de cada critério.")
                if any(value.strip().casefold().strip(".!") in {"ok", "feito", "concluído", "aprovado", "passou"}
                       for value in evidence.values()):
                    raise ValueError("Descreva a observação que comprova o critério.")
                if spec_revision(layout, card) != revision:
                    raise ValueError("A spec mudou durante a tentativa. Bloqueie e reconcilie.")
                approval(layout, card)
            elif state not in (BLOCKED, "Cancelado", "Falhado"):
                raise ValueError("Estado final inválido.")
            references = report.get("referencias", [])
            if not strings(references):
                raise ValueError("Referências devem ser uma lista de caminhos ou IDs.")
            if state == DONE:
                if card.get("partitions"):
                    from workspace import integrated
                    merged = integrated(root, card)
                if recovery.resume(root, card)["pendentes"]:
                    raise ValueError("Confirme o estado dos efeitos externos antes de encerrar.")
                check_files(root, references)
                test = recovery.record(root, card)
                if test and not test["ok"]:
                    raise ValueError("Teste pendente ou reprovado. Corrija e teste novamente.")
                hashes = proofs.verify(root, card, references, test)
                if card.get("partitions"):
                    hashes.update(merged)
                if test:
                    if proofs.changes(root, test["files"]):
                        raise ValueError("Teste desatualizado.")
                    hashes.update(test["files"])
                if "validacao" in card:
                    proofs.check_proofs(root, card, report, hashes)
                signatures = report.get("revisoes", {})
                receipts = proofs.reviews(root, card, hashes, test, signatures, report)
                if "validacao" in card:
                    attempt["validacoes"] = report["validacoes"]
                if test:
                    attempt["teste"] = test
                if receipts:
                    attempt["revisoes"] = dict(signatures)
                    hashes.update(receipts)
                if hashes:
                    attempt["hashes"] = hashes
        except (ValueError, KeyError, TypeError, OSError) as exc:
            emit({"erro": str(exc)})
            continue
        attempt.update(notes)
        attempt.update({k: report[k] for k in ("resultado", "proximo", "referencias", "evidencias") if k in report})
        attempt.update(fim=now(), estado=state)
        card["estado"] = state
        with exclusive(root, BACKLOG):
            if state == DONE:
                text = report["resultado"]
                if "validacao" in card:
                    text = delivery_stamp(card) + "\n\n" + text
                if references:
                    text += "\n\nReferências:\n" + "\n".join("- " + ref for ref in references)
                event = {"tipo": "Entrega", "texto": text, "entregavel": "fila/" + card["id"]}
                card, _ = register(layout, card, args, event, previous)
            else:
                save(layout, card, previous=previous)
        if args.resumo and state == DONE:
            sys.stdout.buffer.write((json.dumps(proofs.compact(card), ensure_ascii=False, separators=(",", ":")) + "\n").encode())
            sys.stdout.buffer.flush()
        else:
            emit(card)
        return
    # EOF/quebra: a tentativa continua aberta no record. Retomada explícita.


GARANTIAS = (
    "Para aprovar por `decidir`, declare `--somente-task` ou identifique a mudança de regra no card ou em `--mudanca-regra`.",
    "A fila grava as decisões e as entregas aceitas no Markdown da conversa e verifica a gravação antes de confirmar a transição. Uma decisão de alcance local ao card preserva o contexto. Uma mudança de regra da área exige fonte, revisão esperada, trecho anterior, texto vigente e aprovação. Adiamentos e recusas permanecem no histórico.",
    "Em caso de gravação parcial, o card conserva o estado anterior e o Kanban indica a pendência. Corrija a causa e execute `task_queue reconciliar ID` para retomar o mesmo registro. Só anuncie conclusão após o recibo da fila. Use `--resumo`. Para testes, partições e retomada, veja `.agents/zaip-aios/guide/R04-queue.md`.",
    "Cada task tem um ID estável, um record e critérios observáveis. Uma task avulsa dispensa spec. Um PRD pode referenciar várias specs, e várias tasks podem referenciar a mesma spec.",
    "Um PRD descreve problema e resultado esperado. Uma spec registra escopo, requisitos, dependências, critérios de aceite e o PRD, quando houver. Só a aprovação explícita permite escrever a linha `Estado: Aprovada`. A inclusão de cada task na fila exige escopo autorizado.",
    "O Kanban deriva dos records. Uma rodada assume no máximo uma task pronta, com dependências concluídas. Ciclos e IDs desconhecidos impedem a execução. Uma tentativa aberta requer inspeção e retomada explícita pelo mesmo ID.",
    "Pronto vincula ID, área, escopo, critérios, dependências, ID e revisão da spec. A tomada por ID e a rodada automática conferem a mesma autorização. O backlog pode ser preparado durante a execução.",
    "A abertura cria um Markdown por ID de chat. Decisão aprovada, entrega ou pendência de retomada atualizam o mesmo arquivo. O resumo tem até 4 KiB UTF-8. Atualize pela revisão lida. O índice do chat preserva os IDs e recibos de todas as tasks e entregas.",
    "Enquanto o executor detém a trava do checkout, outro executor não assume a fila. Conclua com resultado, referências e evidência observada para cada critério. Bloqueie com o motivo e o próximo passo quando a verificação falhar.",
    "Registre fonte, aprovação, regra e vigência. Localize contexto por `context_index.py --find TERMO`.",
    "Uma auditoria registrada identifica o objeto examinado, a evidência de cada achado, os limites da verificação e as recomendações. Um relatório já entregue em arquivo próprio aparece por referência na conversa.",
    "Ao criar, escolha `--nivel Lite` para ajuste delimitado, Default para trabalho usual ou Critical para alto risco. Declare cada `--sinal`. Antes de concluir, consulte o exemplo de `validacoes` em `.agents/zaip-aios/guide/R04-queue.md`. Registre critérios, SHA-256, ambiente, resultado e lacunas. O padrão é local, sem homologação. Nunca publique para gerar prova. Cards antigos preservam os critérios anteriores.",
    "O comando `task_queue recibo ID` cruza estado Concluído, ID do card, evento Entrega e entregável no Markdown da conversa. Use `--tipo Decisão` para conferir a última decisão enquanto for o recibo vigente.",
)


def regras(layout, args):
    """Consulte apenas a política pedida. Não exponha escopo, parecer ou autorização."""
    import evidence
    result = {}
    key = args.id or args.tarefa
    if key is not None:
        key = identifier(key)
        # Apenas o record do ID solicitado. read_cards valida o plano persistido.
        policy = read_cards(layout, only=key)[key].get("validacao")
        result["id"] = key
        if policy is None:
            result.update(legado=True, orientacao="Preserve os critérios e as provas originais desta tarefa.")
    elif args.nivel:
        policy = evidence.plan(args.nivel, (), "local")
    elif args.completo:
        policy = None
        result["niveis"] = [evidence.proof_rules(evidence.plan(level, (), "local")) for level in evidence.LEVELS]
    else:
        raise ValueError("Informe o ID da tarefa, --nivel Lite|Default|Critical ou --completo.")
    if policy:
        result.update(evidence.proof_rules(policy))
    if args.completo:
        result.update(garantias=GARANTIAS, tipos=sorted(evidence.MODES),
                      alto_risco=sorted(evidence.HIGH_RISK), escopo_ampliado=sorted(evidence.CROSS_SCOPE))
    return result


def run(args):
    root = Path.cwd()
    tool = Path(__file__).resolve()
    if tool.parent.parts[-2:] == (".agents", "tools") and tool.parents[2] != root:
        raise ValueError(f"Execute a fila na raiz do projeto responsável: {tool.parents[2]}")
    layout = paths(root)
    if args.acao == "regras":
        return regras(layout, args)
    if args.acao in ("detalhes", "recuperar", "validar"):
        import evidence
        import recovery
        with exclusive(root, BACKLOG):
            card = read_cards(layout, only=args.id)[identifier(args.id)]
            if args.acao == "detalhes":
                return card
            if args.acao == "recuperar":
                info = recovery.resume(root, card)
                run = recovery.record(root, card)
                if run:
                    info["teste_valido"] = bool(run["ok"] and not evidence.changes(root, run["files"]))
                    info["tentativas_teste"] = len(run["steps"])
                if card["tentativas"]:
                    last = card["tentativas"][-1]
                    info["fase"] = last.get("fase", card["estado"])
                    info["atividade"] = last.get("atividade", last.get("resultado"))
                    if last.get("mudancas"):
                        info["parcial"] = last["mudancas"][-1]
                return info
            receipt_for(layout, card, "Entrega")
            last = card["tentativas"][-1]
            changed = evidence.changes(root, last.get("hashes", {}))
            if changed or last.get("spec_sha256") != spec_revision(layout, card):
                raise ValueError(f"Revisão divergente. Confira a spec e os arquivos {changed}.")
            if "validacao" in card:
                evidence.check_proofs(root, card, last, last["hashes"])
            if last.get("revisoes") or any("review" in r for r in card.get("checks", {}).values()):
                approval(layout, card)
                signatures = last.get("revisoes", {})
                hashes = {k:v for k,v in last["hashes"].items() if k not in signatures.values()}
                evidence.reviews(root, card, hashes, last.get("teste"), signatures, last)
            return {"id": card["id"], "arquivos": len(last.get("hashes", {})), "checks": len(card.get("checks", {})),
                    "cobertura_manual": sorted(set(card["criterios"]) - set(card.get("checks", {}))),
                    **evidence.proof_summary(card)}
    if args.acao == "recibo":
        with exclusive(root, BACKLOG):
            return receipt_for(layout, read_cards(layout, only=args.id)[identifier(args.id)], args.tipo)
    if args.acao == "caminho":
        file = markdown_path(layout[args.tipo], args.id, now())
        return {"arquivo": file.relative_to(root).as_posix()}
    if args.acao == "mapa":
        if args.referencia:
            return {"arquivo": resolve_reference(args.referencia, root=root)}
        if args.area is not None:
            if args.area not in layout:
                raise ValueError("Área desconhecida. Consulte mapa para listar os destinos.")
            return {args.area: layout[args.area].relative_to(root).as_posix()}
        return {k: p.relative_to(root).as_posix() for k, p in layout.items()}
    if args.acao == "resumo":
        from kanban import summary
        with exclusive(root, BACKLOG):
            return summary(read_cards(layout), args)
    if args.acao == "kanban":
        if args.colunas or args.tipo or args.markdown:
            from kanban import board, markdown
            with exclusive(root, BACKLOG):
                columns = board(root, layout, args.tipo or "todos")
            if args.markdown:
                print(markdown(columns))
                return None
            return columns
        rows = []
        for card in read_cards(layout).values():
            row = {k: card[k] for k in ("id", "area", "estado", "depende", "spec")}
            if "pendencia_memoria" in card:
                row["pendencia_memoria"] = True
            referral = card.get("encaminhamento", {})
            if referral.get("pendente"):
                row["aguarda_decisao_de"] = referral["destino"]
            elif card.get("decisao"):
                row["ultima_decisao"] = card["decisao"].get("resultado", "aprovar")
            rows.append(row)
        return rows
    planning = args.acao in ("refinar", "criar", "alcada", "encaminhar", "decidir", "pronto")
    with nullcontext() if planning else exclusive(root):
        with exclusive(root, BACKLOG):
            if args.acao in ("rodada", "assumir", "retomar"):
                from project_config import consultar
                if not consultar(root)["ativo"]:
                    if args.acao == "rodada":
                        return {"ativo": False, "aviso": "ZAIP-AIOS desativado neste projeto."}
                    raise ValueError("ZAIP-AIOS desativado neste projeto.")
            result = prepare(layout, args)
        if isinstance(result, tuple):
            return execute(root, layout, args, *result)
        return result


def registrar_decisao(card, decisao):
    anterior = card.get("decisao")
    if anterior and anterior != decisao:
        card.setdefault("decisoes_anteriores", []).append(anterior)
    card["decisao"] = decisao


def confirm_journey(layout, card, previous):
    """O rascunho retém a intenção até a gravação idempotente do vínculo no índice."""
    from journeys import bind_task
    bind_task(layout["tasks"].parents[2], card["id"], card["jornada_pendente"])
    del card["jornada_pendente"]
    save(layout, card, previous=previous)
    return card


def prepare(layout, args):
    guard_work(layout)
    cards = read_cards(layout)
    if args.acao == "criar":
        key = identifier(args.id)
        if any(k.casefold() == key.casefold() for k in cards):
            raise ValueError(f"ID existente: {key}")
        if not nonempty(args.escopo) or not strings(args.criterio) or len(set(args.criterio)) != len(args.criterio):
            raise ValueError("Informe escopo e critérios distintos.")
        if args.spec:
            markdown_path(layout["specs"], args.spec, now()).read_bytes()
        card = dict(format="zaip-task-1", id=key, area=args.area, escopo=args.escopo,
                    criterios=args.criterio, spec=args.spec, depende=args.depende, estado=DRAFT, tentativas=[])
        from evidence import inferred_signals, plan
        signals = inferred_signals(args.escopo, args.criterio).union(args.sinal)
        card["validacao"] = plan(args.nivel, signals, args.ambiente, args.autorizacao_ambiente)
        if args.partitions:
            from workspace import validate as validate_plan
            card["partitions"] = json.loads(local(args.partitions).read_bytes())
            validate_plan(Path.cwd(), card["partitions"])
        if args.checks:
            from evidence import validate
            card["checks"] = json.loads(local(args.checks).read_bytes())
            validate(Path.cwd(), card, card["checks"])
        if args.mudanca_regra:
            card["mudanca_regra"] = json.loads(local(args.mudanca_regra).read_bytes())
            context_change(layout, card, card["mudanca_regra"])
        cards[key] = card
        graph(cards)
        from journeys import prepare_task
        link = prepare_task(layout["tasks"].parents[2], args)
        if link:
            card["jornada_pendente"] = link
        previous = save(layout, card, create=True)
        if link:
            try:
                confirm_journey(layout, card, previous)
            except (ValueError, OSError) as exc:
                raise ValueError(f"Rascunho salvo. Confira a jornada e use reconciliar {key}. {exc}") from exc
            return {**card, "vinculo": link}
        return card
    graph(cards)
    if args.acao == "rodada":
        if any(c["estado"] == ACTIVE for c in cards.values()):
            return {"aviso": "Tentativa aberta. Inspecione e retome pelo mesmo ID."}
        pending = {}
        for card in cards.values():
            if "pendencia_memoria" in card:
                pending[card["id"]] = "Registro pendente. Use reconciliar pelo ID."
                continue
            if card["estado"] == READY and all(cards[d]["estado"] == DONE for d in card["depende"]):
                try:
                    approval(layout, card)
                except (OSError, ValueError) as exc:
                    pending[card["id"]] = str(exc)
                    continue
                return claim(layout, card, args)
        return {"aviso": "Nenhum card elegível.", "pendencias": pending}
    card = cards[identifier(args.id)]
    if "jornada_pendente" in card:
        if args.acao != "reconciliar" or card["estado"] != DRAFT:
            raise ValueError(f"Vínculo pendente. Use reconciliar {card['id']}.")
        previous = local(layout["tasks"] / (card["id"] + ".json")).read_bytes()
        return confirm_journey(layout, card, previous)
    if args.acao == "reconciliar":
        if "pendencia_memoria" not in card:
            return card
        previous = local(layout["tasks"] / (card["id"] + ".json")).read_bytes()
        if args.revisao_contexto:
            pending = card["pendencia_memoria"]
            if not pending.get("contexto_sha256"):
                raise ValueError("O registro pendente não altera contexto.")
            final = pending["card"]
            _, data = context_change(layout, final, final["mudanca_regra"], reviewed_revision=args.revisao_contexto)
            pending.update(revisao_reconciliada=args.revisao_contexto, contexto_sha256=sha256(data).hexdigest())
            previous = save(layout, card, previous=previous)
        return finish_registration(layout, card, previous)[0]
    if "pendencia_memoria" in card:
        raise ValueError(f"Registro pendente. Use reconciliar {card['id']}.")
    if args.acao == "refinar":
        if card["estado"] not in (DRAFT, REFINED) or not nonempty(args.fundamento):
            raise ValueError("Refine um rascunho ou backlog com fundamento humano.")
        if layout["tasks"].parent.name == "work":
            from curators import require_owner
            import journeys
            root = layout["tasks"].parents[2]
            link = journeys.load(root)["links"].get(card["id"], {})
            from retrieval import area_id
            require_owner(root, dict(ref="tasks/"+card["id"], area=area_id(card["area"]),
                                     journey=link.get("journey")), args.nome_decisor)
        card.setdefault("refinamentos", []).append(dict(por=nome_decisor(args.nome_decisor),
            em=now(), motivo=args.fundamento, escopo=scope_hash(card)))
        card["estado"] = REFINED
        save(layout, card)
        return card
    if args.acao == "cancelar":
        if card["estado"] == "Cancelado":
            return card
        if card["estado"] not in (DRAFT, REFINED, READY, BLOCKED) or not nonempty(args.motivo):
            raise ValueError("Cancelamento exige motivo e card em rascunho, pronto ou bloqueado.")
        card.update(estado="Cancelado", cancelamento={"motivo":args.motivo,"data":now()})
        save(layout, card)
        return card
    if args.acao == "alcada":
        route = {"id": card["id"], "situacao": args.situacao, "por": destino(card["area"], args.situacao)}
        try:
            route["modelo_sha256"] = assinatura(card, spec_revision(layout, card))
        except (ValueError, OSError) as exc:
            route["pendencia"] = str(exc)
        return route
    if args.acao == "encaminhar":
        if card["estado"] not in (DRAFT, REFINED, READY) or not nonempty(args.parecer):
            raise ValueError("Encaminhe um rascunho ou card pronto com o parecer.")
        target = destino(card["area"], args.situacao)
        last = card.get("encaminhamento", {})
        if last.get("destino") == "humano" and target != "humano":
            raise ValueError("A matéria reservada aguarda decisão humana.")
        if last.get("destino") == "CEO" and target not in ("CEO", "humano"):
            raise ValueError("O encaminhamento aguarda decisão executiva.")
        card["encaminhamento"] = {"pendente": True, "situacao": args.situacao, "destino": target, "parecer": args.parecer}
        card["estado"] = DRAFT
        save(layout, card)
        return card
    if args.acao in ("pronto", "decidir"):
        prior = card.copy()
        if args.mudanca_regra:
            card["mudanca_regra"] = json.loads(local(args.mudanca_regra).read_bytes())
            if not isinstance(card["mudanca_regra"], dict) or not card["mudanca_regra"]:
                raise ValueError("A mudança de regra deve identificar a fonte e os textos da alteração.")
        if card.get("mudanca_regra") and not args.por:
            raise ValueError("Identifique o responsável e o fundamento da decisão sobre a regra.")
        if args.acao == "decidir" and args.resultado == "aprovar":
            if bool(card.get("mudanca_regra")) == args.somente_task:
                raise ValueError("Declare o alcance da decisão: --somente-task ou uma --mudanca-regra.")
        if card["estado"] not in (DRAFT, REFINED, READY):
            raise ValueError("A entrada na fila requer um rascunho ou a reconfirmação de um card pronto.")
        if layout["tasks"].parent.name == "work" and args.resultado == "aprovar":
            if card["estado"] != READY and (card["estado"] != REFINED or
                    not card.get("refinamentos") or card["refinamentos"][-1]["escopo"] != scope_hash(card)):
                raise ValueError("Refine o rascunho com uma pessoa antes da liberação.")
            if args.por in (None, "humano"):
                nome_decisor(args.nome_decisor)
        last = card.get("encaminhamento", {})
        if last and args.por != "humano" and (
                args.por != last["destino"] or args.situacao != last["situacao"]):
            raise ValueError(f"Decisão pendente de {last['destino']}.")
        if args.acao == "pronto" and not (args.por or args.regra or args.situacao):
            args.por = "humano"
        if args.por:
            if not nonempty(args.fundamento):
                raise ValueError("Identifique a evidência e o fundamento da decisão.")
            decision = {"por": args.por, "fundamento": args.fundamento, "resultado": args.resultado}
            name = getattr(args, "nome_decisor", None)
            if args.por != "humano":
                decision["nome"] = DIRETORIA[args.por]
                if name is not None and nome_decisor(name).casefold() != decision["nome"].casefold():
                    raise ValueError("Nome incompatível com a diretoria autorizada.")
            elif name is not None:
                decision["nome"] = nome_decisor(name)
            if last:
                decision["parecer"] = last["parecer"]
            if args.por != "humano":
                if not args.situacao or not nonempty(args.regra):
                    raise ValueError("Informe situação e regra aprovada pela empresa.")
                decision.update(regra=args.regra, situacao=args.situacao)
                decision["regra_sha256"] = conferir(local(layout["rules"] / "ceo-mandate.md"),
                                                    decision, card, spec_revision(layout, card))
            elif args.regra or args.situacao:
                raise ValueError("Na autorização humana informe apenas a referência em --fundamento.")
            registrar_decisao(card, decision)
        elif card.get("decisao") or args.regra or args.situacao or args.fundamento:
            raise ValueError("Identifique quem reconfirma a decisão em --por.")
        if args.resultado == "aprovar":
            card["spec_aprovada"], card["escopo_aprovado"] = approval(layout, card, reapprove=True)
            card["estado"] = READY
        else:
            card.pop("spec_aprovada", None)
            card.pop("escopo_aprovado", None)
            card["estado"] = DRAFT
        if last.get("pendente"):
            last["pendente"] = False
        if card == prior and card.get("registro_memoria"):
            receipt_for(layout, card, "Decisão")
            if card.get("mudanca_regra") and args.resultado == "aprovar":
                expected = card["regra_aplicada"]["revisao"]
                source, _ = context_change(layout, card, card["mudanca_regra"], expected)
                if sha256(source.read_bytes()).hexdigest() != expected:
                    raise ValueError("A fonte já não corresponde à revisão confirmada pela decisão.")
            return card
        decision = card["decisao"]
        return register(layout, card, args, decision_event(card, decision),
                        change=bool(card.get("mudanca_regra") and args.resultado == "aprovar"))[0]
    if any(c["estado"] == ACTIVE and c["id"] != args.id for c in cards.values()):
        raise ValueError("Outra tentativa aguarda retomada.")
    if not all(cards[d]["estado"] == DONE for d in card["depende"]):
        raise ValueError("Dependência ainda sem aceite.")
    if args.acao == "assumir" and card["estado"] != READY:
        raise ValueError("Somente um card Pronto pode ser assumido pelo ID.")
    return claim(layout, card, args)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="acao", required=True)
    lookup = sub.add_parser("caminho", help="Resolver o destino novo ou existente de um PRD ou spec por ID.")
    lookup.add_argument("tipo", choices=("prds", "specs"))
    lookup.add_argument("id")
    from evidence import LEVELS, ENVIRONMENTS, HIGH_RISK, CROSS_SCOPE
    target = sub.add_parser("mapa").add_mutually_exclusive_group()
    target.add_argument("--referencia")
    target.add_argument("--area", type=query_area, help="Área do mapa por ID ou nome, como vendas ou CS.")
    rules = sub.add_parser("regras", help="Consultar as provas por nível ou ID sem alterar a fila.")
    selection = rules.add_mutually_exclusive_group()
    selection.add_argument("id", nargs="?")
    selection.add_argument("--id", dest="tarefa")
    selection.add_argument("--nivel", type=str.title, choices=LEVELS)
    rules.add_argument("--completo", action="store_true", help="Incluir garantias e todos os sinais de risco.")
    sub.add_parser("kanban")
    receipt = sub.add_parser("recibo")
    receipt.add_argument("id")
    receipt.add_argument("--tipo", choices=("Entrega", "Decisão"), default="Entrega")
    add = sub.add_parser("criar")
    add.add_argument("id")
    add.add_argument("--area", choices=AREAS, required=True)
    add.add_argument("--escopo", required=True)
    add.add_argument("--criterio", action="append", required=True)
    add.add_argument("--depende", action="append", default=[])
    add.add_argument("--spec")
    add.add_argument("--jornada", help="ID da jornada aprovada para este objetivo")
    add.add_argument("--subjornada", help="ID de uma filha direta da jornada")
    add.add_argument("--secundaria", action="append", default=[], help="ID relacionado, sem duplicar a tarefa")
    add.add_argument("--motivo-jornada", help="Por que a tarefa pertence à jornada")
    add.add_argument("--sugerir", action="store_true", help="Registrar apenas uma hipótese de vínculo")
    add.add_argument("--partitions", type=Path, help="Plano de escrita por responsável")
    add.add_argument("--checks", type=Path, help="JSON de verificações locais por critério")
    add.add_argument("--nivel", type=str.title, choices=LEVELS, help="Padrão Default, elevado conforme risco")
    add.add_argument("--sinal", choices=sorted(HIGH_RISK | CROSS_SCOPE), action="append", default=[])
    add.add_argument("--ambiente", choices=ENVIRONMENTS, default="local")
    add.add_argument("--autorizacao-ambiente", help="Fonte da permissão existente para observar outro ambiente")
    for action in ("detalhes", "recuperar", "validar"):
        sub.add_parser(action).add_argument("id")
    add.add_argument("--mudanca-regra", type=Path, help="JSON com arquivo relativo à área, revisao, anterior e vigente.")
    refine = sub.add_parser("refinar")
    refine.add_argument("id")
    refine.add_argument("--nome-decisor", required=True)
    refine.add_argument("--fundamento", required=True)
    cancel = sub.add_parser("cancelar")
    cancel.add_argument("id")
    cancel.add_argument("--motivo", required=True)
    reconcile = sub.add_parser("reconciliar")
    reconcile.add_argument("id")
    reconcile.add_argument("--revisao-contexto", help="SHA-256 da fonte relida para preservar uma edição concorrente.")
    route = sub.add_parser("alcada")
    route.add_argument("id")
    route.add_argument("--situacao", required=True, choices=SITUACOES)
    forward = sub.add_parser("encaminhar")
    forward.add_argument("id")
    forward.add_argument("--situacao", required=True, choices=SITUACOES)
    forward.add_argument("--parecer", required=True, help="Alternativas, evidência, recomendação e decisão necessária.")
    for action in ("pronto", "decidir"):
        decision = sub.add_parser(action)
        decision.add_argument("id")
        decision.add_argument("--por", required=action == "decidir", choices=[*DOMINIOS, "CEO", "humano"])
        decision.add_argument("--situacao", choices=SITUACOES)
        decision.add_argument("--regra")
        decision.add_argument("--fundamento")
        decision.add_argument("--nome-decisor", help="Nome do usuário que decidiu. Para IA, use o cargo em --por.")
        decision.add_argument("--mudanca-regra", type=Path, help="JSON da alteração na fonte da área.")
        if action == "decidir":
            decision.add_argument("--somente-task", action="store_true", help="Decisão restrita ao card.")
            decision.add_argument("--resultado", required=True, choices=("aprovar", "adiar", "recusar"))
        else:
            decision.set_defaults(resultado="aprovar")
    for action in ("rodada", "assumir", "retomar"):
        cmd = sub.add_parser(action)
        cmd.add_argument("--resumo", action="store_true")
        cmd.add_argument("--executor", required=True)
        if action != "rodada":
            cmd.add_argument("id")
        if action == "retomar":
            cmd.add_argument("--nome-decisor", help="Nome do usuário que autorizou a revisão.")
            cmd.add_argument("--autorizacao-humana", help="Referência à autorização humana específica após uma revisão.")
            cmd.add_argument("--inspecao", required=True)
            cmd.add_argument("--escopo-reaprovado", action="store_true", help="Reaprovar todo o escopo e a revisão da spec.")
            cmd.add_argument("--spec-reaprovada", action="store_true", help="Reaprovar somente a revisão da mesma spec.")
    summary = sub.add_parser("resumo", help="Contar tarefas por estado atual e por data do evento.")
    summary.add_argument("--status", action="append", choices=(DRAFT,REFINED,READY,ACTIVE,"Verificação",BLOCKED,DONE,"Cancelado","Falhado"))
    summary.add_argument("--evento", choices=("criacao","inicio","conclusao","atividade"))
    summary.add_argument("--inicio", type=date.fromisoformat)
    summary.add_argument("--fim", type=date.fromisoformat)
    summary.add_argument("--periodo", choices=("hoje","ontem","semana","mes","ultimos-7-dias","ultimos-30-dias"))
    summary.add_argument("--utc", action="store_true")
    kanban = sub.choices["kanban"]
    kanban.add_argument("--colunas", action="store_true", help="Agrupar PRDs, specs e tasks por etapa.")
    kanban.add_argument("--tipo", choices=("todos","prd","spec","task","avulsa"))
    kanban.add_argument("--markdown", action="store_true", help="Mostrar o quadro em Markdown.")
    for action in ("decidir", "pronto", "retomar", "rodada", "assumir"):
        command = sub.choices[action]
        command.add_argument("--conversa", default=os.environ.get("CODEX_THREAD_ID"), help="ID do chat desta operação.")
        command.add_argument("--primeiro-pedido", help="Primeiro pedido substantivo, quando disponível.")
    try:
        result = run(cli.parse_args())
        if result is not None:
            emit(result)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        cli.exit(1, f"Fila: {exc}\n")


if __name__ == "__main__":
    main()

