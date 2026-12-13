"""Instala o núcleo público somente na raiz indicada, após solicitação do usuário."""
import argparse
from contextlib import ExitStack
from hashlib import sha256
import json
import os
import posixpath
from pathlib import Path
import re
import shlex
import sys

sys.dont_write_bytecode = True
from configurar_squads import ASSETS, LEGACY, SQUADS, SQUADS_RENOMEADOS, TRIBOS, carregar_modelos, normalizar_squads, perfil_local
from task_queue import AREAS, BACKLOG, LOCK, OPTIONAL_AREAS, atomic, exclusive, local, now, paths, read_cards
from project_config import ARQUIVO, MODOS, carregar, codificar, inicial
from calibrar_esforco import FIXOS, cabecalho_preferencias, preferencias_ativas
from registro_instalacao import MARKER, package_version, read_record, render_record


# Bytes distribuídos no ZIP 1.7.0 e nos candidatos anteriores da 1.8.0.
PREVIOUS = {
    ".codex/agents/alex.toml": {"73cfcce90f1f2e9d1e2e6fb065d6e1b034c4f94f17fc1cca357decc4f20a7c6c"},
    ".codex/agents/elisa.toml": {"748d23d6d19560167877ce1ae149d0d70d8c95cc3e8484ace7fccbf0c5e2d6d3", "b5e2ca8ccc555061de825fe5a2662e23660cde69874f359a2558d2ad71ae1d23"},
    ".codex/agents/clara.toml": {"59316e67181d08bf477d46a703d5869edffa7516f7b276d54d46521de97b26d2", "f9a13013afe825eee58514004c4a232fe6a13dc33e0f5143f4ad3cd3381b4a2a", "f7170ad371f1ac080b2d3248bce6011459d231c8f33e2b5c8a8e5e0b0f2bf462"},
    ".codex/agents/dave.toml": {"497e0de0dd3668a8e4057274cebf29abd4465a7806c79eeb35f44c0d9f998bcc", "e4de52490b78106e0e339e6ff6f4891dba94f86605828a5b09a15ed7c07863d5", "00e8a87d6f801b3c969c725c778393e27e0ac0080694a4ca8bc8447a31e7ef11"},
    ".codex/agents/rafa.toml": {"f4d62b136e594914141639307f2d26c88812e1d827d9199ce96f1d0ba6d2c59b", "af483bb0feecb6035c5d5170bf4b71e91881c9acc113e58b3bdbe9361914228c", "599860a3d737f8fdc543032817216e4534248e5c1bf4c4b38770224292f16323"},
    ".codex/agents/robert.toml": {"af1645fc850d93e9c515a523182e05e1867b6daac89123139df057e5fcb9ba52", "474a441919c05731acaae76ba3d697ae74bef2dfee57f5dcc8b413401ecf1b60", "dfea235a7c211e817fb2828891c3400b8b56411eed97e98b27a3ad13e51ebfc6"},
    ".agents/tools/task_queue.py": {
        "3eb9840a910b629ca2c49bdfd9ac8ec83c63d0305347a37b2f4e1d735abe8ca2",
        "c1bdad6dd4b608c31df798d3782464e05b6551345350aae6ef9b9fdab1d33c33",
        "6aec10285453a65897799ba2caeefc9daa9ead84b64c9225d216775c394d23b1",
        "cb82da20ef7f515b4be3247f8376db070ad03be8e685bee64764ee04e771b56a",
        "4e1bba6f5daee0bde94b9749026b9e7edfcafe336b1f02662413833d9dd183bd",
        "b968e64982755bb03e6fcabba8fbd02c726c4c43d02e8a91bddfe86d8e5f9991",
    },
    ".agents/rules/zaip-workflow.md": {
        "fb887b08e186e80fc6cfc4276649624bcfb591b47a74097bb9083e8dafd22c36",
        "b99e7c3a05479c2b776758eaf134148205a1d1b545d76ffeb094d58f3a9007a3",
        "6e8fa44f9c8ac0e772dd0df85e5154dbafe8718a5c3114dd9149ffc7009771b5",
        "e151414097b30462d783d00848b390f18924313821784bbec2f47c464ef259dc",
    },
    ".agents/requirements/zaip-queue.md": {
        "9f71e29c52ce3aa3267c77c1e04105335c804722de89ce0c41c22157f13a5a3f",
        "6a93999c550cc4bb2ad2c2d2be5898c6831a3bcd7ae33069e1de7422c6d55076",
        "c6c8409722ea3c6274a2f302eef4b8c0fbafaa3d50426d3bc8094e8eb53330ed",
    },
}
FLUXO = ASSETS / "fluxo"
BLOCK = """<!-- zaip-aios:projeto:inicio -->
## ZAIP-AIOS
Leia `.agents/zaip-aios/setup.json`. Ausente, dê a dica de `entender-projeto` uma vez por chat. Com `enabled: false`, use chat normal. Se ativo, leia `.agents/rules/zaip-workflow.md`. Abra diretamente a skill da entrega. Para coordenar ou calibrar uma delegação, use `coordenar-trabalho`.
No primeiro turno com registro permitido, rode uma vez `python -B .agents/tools/conversation.py --iniciar`. Antes de editar, confira AGENTS.md e `python .agents/tools/task_queue.py mapa` do repositório responsável. Para tasks, leia `.agents/requirements/zaip-queue.md`, confirme ID e escopo, registre o executor real, teste cada critério e confira `python .agents/tools/task_queue.py recibo ID`. Guias em `.agents/zaip-aios/guide/README.md`.
<!-- zaip-aios:projeto:fim -->"""


def project_readme():
    source = ASSETS / "README-plugin.md"
    if not source.exists() and ASSETS.parents[2].name == "catalog":
        source = ASSETS.parents[3] / "README.md"
    # O README público aponta para o checkout do plugin. No consumidor,
    # priorize os guias instalados e mantenha navegáveis as referências ao código.
    local_links = {
        ".agents/zaip-aios/guide/README.md": "guide/README.md",
        "catalog/skills/entender-projeto/assets/guide/decisions.md": "guide/decisions.md",
        "catalog/skills/entender-projeto/assets/guide/workflow.md": "guide/workflow.md",
        "catalog/skills/entender-projeto/assets/guide/stack.md": "guide/stack.md",
        "catalog/skills/entender-projeto/assets/guide/agent-effort.md": "guide/agent-effort.md",
        "catalog/skills/entender-projeto/references/conversations.md": "guide/conversations.md",
        "catalog/skills/coordenar-trabalho/references/queue.md": "guide/queue.md",
        "catalog/skills/criar-automacao/references/routines.md": "guide/routines.md",
    }
    upstream = "https://github.com/zaip-ai/zaip-aios-plugin-mcp/"
    def relocate(match):
        path = match[1]
        link = local_links.get(path) or upstream + ("tree/main/" if path.endswith("/") else "blob/main/") + path
        return "](" + link + ")"

    text = source.read_text(encoding="utf8")
    index = ASSETS.parents[2] / "assets/skills.json"
    if source.name == "README-plugin.md" and index.is_file():
        entries = json.loads(index.read_bytes())["skills"]
        def original(match):
            href = match[1]
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", href) or href.startswith("#"):
                return match[0]
            if href == "./guide/README.md":
                return "](.agents/zaip-aios/guide/README.md)"
            if href == "../../../assets/inventory.json":
                return "](catalog/inventory.json)"
            target = posixpath.normpath(posixpath.join("skills/entender-projeto/assets", href))
            parts = target.split("/")
            if parts[0] == "skills" and len(parts) >= 2 and parts[1] in entries:
                prefix = entries[parts[1]]["fonte"].split("/", 1)[0]
                return f"]({prefix}/{target}{'/' if href.endswith('/') else ''})"
            return match[0]
        text = re.sub(r"\]\(([^)\s]+)\)", original, text)
    return re.sub(r"\]\(((?:\.agents|catalog|plugin|docs|dist)/[^)\s]*)\)", relocate, text).encode()


def previous_chat_hook(script):
    cmd_windows = f'python -B "{script}" --session-start'
    if any(c in script for c in '"%`!$\r\n'):
        # Proteja caracteres expandidos por cmd ou PowerShell antes de chegarem ao Python.
        chars = ",".join(str(ord(c)) for c in script)
        cmd_windows = ('python -I -B -c "import sys,subprocess; '
                       f'sys.exit(subprocess.call([sys.executable,\'-B\',\'\'.join(map(chr,[{chars}])),\'--session-start\']))"')
    label = "ZAIP-AIOS · registrar abertura do chat"
    handler = {"type": "command", "command": f"python3 -B {shlex.quote(script)} --session-start",
               "commandWindows": cmd_windows, "timeout": 20, "statusMessage": label}
    return {"matcher": "^(startup|resume|clear|fork|compact)$", "hooks": [handler]}


def retire_chat_hook(root, baseline):
    name = ".codex/hooks.json"
    if name not in baseline:
        return False
    path = local(root / name)
    if not path.exists():
        return False
    original = path.read_bytes()
    config = json.loads(original.decode("utf-8-sig"))
    hooks = config.get("hooks", {})
    groups = hooks.get("SessionStart", [])
    keep = []
    for group in groups:
        handlers = group.get("hooks", []) if isinstance(group, dict) else []
        command = handlers[0].get("command", "") if len(handlers) == 1 and isinstance(handlers[0], dict) else ""
        if command.startswith("python3 -B ") and command.endswith(" --session-start"):
            parts = shlex.split(command)
            if (len(parts) == 4 and parts[2].endswith("/.agents/tools/conversation.py")
                    and group == previous_chat_hook(parts[2])):
                continue
        keep.append(group)
    if len(keep) == len(groups):
        return False
    if keep:
        hooks["SessionStart"] = keep
    else:
        del hooks["SessionStart"]
    if path.read_bytes() != original:
        raise ValueError("Os hooks do projeto mudaram durante o setup.")
    if config == {"hooks": {}}:
        path.unlink()
    else:
        atomic(path, (json.dumps(config, ensure_ascii=False, indent=2) + "\n").encode())
    return True


def migrate_paths(root, layout, baseline, created):
    """Conversão única sob as travas da instalação. Nunca mescla dois destinos."""
    agents = root / ".agents"
    memory = layout["tasks"].parent
    pairs = [(memory / old, memory / new, True) for old, new in
             (("entregas", "deliveries"), ("decisoes", "decisions"), ("analises", "analyses"))]
    pairs.extend([(agents / "zaip-aios/pares", agents / "zaip-aios/pairs", True),
                  (layout["design"] / "diagnosticos", layout["design"] / "diagnostics", True)])
    for directory, names in [
        (agents / "tools", {"fila.py": "task_queue.py", "conversa.py": "conversation.py",
                            "alcadas.py": "authority.py", "config_projeto.py": "project_config.py"}),
        (agents / "rules", {"fluxo-zaip.md": "zaip-workflow.md"}),
        (agents / "requirements", {"fila-zaip.md": "zaip-queue.md"}),
        (agents / "routines", {"consumir-fila.md": "process-queue.md", "checkup-instalacao.md": "installation-check.md"}),
        (agents / "zaip-aios/guide", {"decisoes.md": "decisions.md", "conversas.md": "conversations.md",
                                      "fila.md": "queue.md", "rotinas.md": "routines.md",
                                      "esforco-dos-agentes.md": "agent-effort.md"}),
        (agents / "plugins", {"plugins_usados.md": "project-plugins.md"}),
        (layout["governance"], {"mandato-ceo.md": "ceo-mandate.md"}),
        (layout["operations"], {"fontes-do-projeto.md": "project-sources.md", "configuracao-equipes.md": "team-setup.md"}),
        (memory, {"instalacao.md": "installation.md"}),
    ]:
        for old, new in names.items():
            pairs.append((directory / old, directory / new, False))
    if (agents / "zaip-aios/guide/DECISOES.md").exists() and os.name != "nt":
        pairs.append((agents / "zaip-aios/guide/DECISOES.md", agents / "zaip-aios/guide/decisions.md", False))
    moves = {}
    migrated = {}
    for source, target, folder in pairs:
        src = source.relative_to(root).as_posix()
        dst = target.relative_to(root).as_posix()
        if local(source, folder).exists():
            if local(target, folder).exists() or target in moves:
                raise ValueError(f"Conflito na conversão. Preserve e confira {source} e {target}.")
            moves[target] = source
        for name in tuple(baseline):
            if name == src or (folder and name.startswith(src + "/")):
                migrated[dst + name[len(src):]] = baseline.pop(name)
    for target, source in moves.items():
        if target.exists():
            raise ValueError(f"Destino criado durante a migração: {target}")
        source.rename(target)
        created.append(target.relative_to(root).as_posix())
    baseline.update(migrated)
    note = local(memory / "installation.md")
    if note.exists():
        old = note.read_bytes()
        new = old.replace(b"/operations/fontes-do-projeto.md", b"/operations/project-sources.md")
        if old.startswith("# Instalação do ZAIP-AIOS".encode()) and old != new:
            atomic(note, new)


def setup(root, overrides, modo=None):
    root = local(root.absolute(), True).resolve(strict=True)
    if not root.is_dir() or root == Path.home() or any(root.is_relative_to(p.resolve()) for p in
            [Path.home() / ".codex", Path(os.getenv("CODEX_HOME") or Path.home() / ".codex")]):
        raise ValueError(f"Escolha uma pasta de projeto existente: {root}")
    layout = paths(root)
    memory_root = layout["tasks"].parent
    initial_memory = local(memory_root / "installation.md")
    agents = root / ".agents"
    marker = local(root / MARKER)
    raw_marker = marker.read_bytes() if marker.exists() else None
    target_version = package_version()
    previous, baseline, prior_squads, prior_prefs, modo_anterior = read_record(raw_marker, target_version)
    configuracao = local(root / ARQUIVO)
    config_original = configuracao.read_bytes() if configuracao.exists() else None
    config = (carregar(config_original, migrate=True) if config_original is not None
              else inicial(modo_anterior or "Balanced", prior_prefs))
    modo = modo or config["perfil"]
    if modo not in MODOS:
        raise ValueError("Perfil de esforço desconhecido.")
    guide = local(root / "AGENTS.md")
    existing = guide.read_bytes() if guide.exists() else None
    if local(agents / "config/agents/catalog.yaml").exists():
        raise ValueError(f"Catálogo gerenciado em {agents / 'config/agents/catalog.yaml'}. Mapa em leitura: {layout}")
    if local(root / "AGENTS.override.md").exists():
        raise ValueError(f"{guide} encoberto por {root / 'AGENTS.override.md'}. Preserve as instruções ativas.")
    if layout["tasks"].is_dir():
        read_cards(layout)
    updated = BLOCK.encode() + b"\n"
    targets = {
        agents / "rules/zaip-workflow.md": (FLUXO / "regra.md").read_bytes(),
        agents / "requirements/zaip-queue.md": (FLUXO / "garantias.md").read_bytes(),
        agents / "tools/project_config.py": Path(__file__).with_name("project_config.py").read_bytes(),
        agents / "tools/conversation.py": Path(__file__).with_name("conversation.py").read_bytes(),
        agents / "tools/authority.py": Path(__file__).with_name("authority.py").read_bytes(),
        agents / "tools/task_queue.py": Path(__file__).with_name("task_queue.py").read_bytes(),
        agents / "tools/kanban.py": Path(__file__).with_name("kanban.py").read_bytes(),
    }
    for module in ("evidence", "recovery", "context_index", "workspace", "environment"):
        name = module + ".py"
        targets[agents / "tools" / name] = Path(__file__).with_name(name).read_bytes()
    core = set(targets)
    # As referências de outras skills ficam lado a lado no projeto instalado.
    index = (ASSETS / "guide/README.md").read_bytes()
    targets[agents / "zaip-aios/guide/README.md"] = re.sub(
        rb"\]\((?:\.\./)+(?:[\w-]+/)*(conversations|queue|routines)\.md\)", rb"](\1.md)", index)
    targets[agents / "zaip-aios/README.md"] = project_readme()
    decision_guide = agents / "zaip-aios/guide/decisions.md"
    targets[decision_guide] = (ASSETS / "guide/decisions.md").read_bytes()
    targets[decision_guide.parent / "workflow.md"] = (ASSETS / "guide/workflow.md").read_bytes()
    targets[decision_guide.parent / "stack.md"] = (ASSETS / "guide/stack.md").read_bytes()
    targets[decision_guide.parent / "agent-effort.md"] = (ASSETS / "guide/agent-effort.md").read_bytes()
    conversation_guide = (ASSETS.parent / "references/conversations.md").read_bytes()
    targets[agents / "zaip-aios/guide/conversations.md"] = conversation_guide.replace(
        b"](../scripts/conversation.py)", b"](../../tools/conversation.py)")
    skills = ASSETS.parents[1]
    registry = local(agents / "plugins/project-plugins.md")
    registry_template = (skills / "atualizar-plugins-usados/assets/project-plugins.md").read_bytes()
    targets[agents / "zaip-aios/guide/queue.md"] = (skills / "coordenar-trabalho/references/queue.md").read_bytes()
    routines_guide = (skills / "criar-automacao/references/routines.md").read_bytes()
    targets[agents / "zaip-aios/guide/routines.md"] = routines_guide.replace(
        b"[planejador de cadastros](../scripts/planejar_rotinas.py)",
        b"planejador de cadastros da skill `criar-automacao` (`scripts/planejar_rotinas.py`)")
    for kind in ("conversations", "decisions", "deliveries", "analyses"):
        folder = layout[kind]
        if not folder.exists() or not any(folder.iterdir()):
            targets[folder / ".gitkeep"] = b""
    mandate = local(layout["governance"] / "ceo-mandate.md")
    if not mandate.exists() and not (mandate.parent / "mandato-ceo.md").exists():
        targets[mandate] = (FLUXO / "ceo-mandate.md").read_bytes()
    routine = local(agents / "routines/process-queue.md")
    targets[routine] = (FLUXO / "process-queue.md").read_bytes()
    sources = layout["operations"] / "project-sources.md"
    targets[sources] = (
        "# Fontes de trabalho do projeto\n\n"
        "Caminhos relativos à raiz deste projeto, identificados pelo mapa local do ZAIP-AIOS.\n\n"
        f"- Empresa e modelo de negócios: `{layout['business'].relative_to(root).as_posix()}/`.\n"
        f"- Mandato e decisões de governança: `{layout['governance'].relative_to(root).as_posix()}/`.\n"
        f"- Memória de trabalho: `{memory_root.relative_to(root).as_posix()}/`.\n"
        "- Definições de rotina: `.agents/routines/`.\n\n"
        "Para localizar as demais áreas, execute `python .agents/tools/task_queue.py mapa` na raiz.\n"
    ).encode()
    for area in AREAS:
        folder = layout[area]
        managed = (folder / "README.md").relative_to(root).as_posix() in baseline
        if managed or not folder.exists() or not any(folder.iterdir()):
            purpose = "Guarde aqui fontes vigentes e decisões aprovadas da área."
            if area == "media":
                purpose = "Referencie imagens, vídeos, áudios e arquivos compartilhados, com origem e direitos de uso. Use nomes em inglês e evite copiar mídias sensíveis."
            if area == "business":
                purpose = ("Registre a empresa, a oferta, os públicos e o modelo de negócios confirmados. "
                           "Para decisões de negócio, identifique a escolha aprovada, sua fonte e vigência. "
                           "Se a equipe já mantém o documento em outro caminho, referencie a fonte vigente.")
            targets[folder / "README.md"] = f"# {area}\n\nContexto ainda não configurado. {purpose}\n".encode()
    for kind, example in (("prds", "problema e resultado esperado"), ("specs", "escopo, requisitos, dependências e critérios de aceite"), ("tasks", "records JSON gerados pela fila")):
        folder = layout[kind]
        if ((folder / "README.md").relative_to(root).as_posix() in baseline
                or not folder.exists() or not any(folder.iterdir())):
            targets[folder / "README.md"] = f"# {kind}\n\nA configurar. Conteúdo previsto: {example}.\n".encode()

    available = sorted(p.stem for p in SQUADS.glob("squad-*.md"))
    squads = normalizar_squads(prior_squads)
    if set(squads) - {"todos", *available, *(p.stem for p in LEGACY.glob("squad-*.md"))}:
        raise ValueError(f"Squad desconhecido no registro: {squads}")
    squads = ["todos"]
    profiles = carregar_modelos()
    if not isinstance(overrides, dict) or (overrides.keys() | config["preferencias"].keys()) - {m["name"] for _, _, m in profiles}:
        raise ValueError("Preferências exigem um papel da seleção.")
    destination = local(root / ".codex/agents", True)
    legacy_profiles = {}
    renames = {}
    obsolete_keys = set()
    pending = []
    profile_report = {"criados": [], "atualizados": [], "reutilizados": [], "pendentes": []}
    preserved = []
    preferences = {**config["preferencias"], **overrides}
    desejada = {**config, "perfil": modo, "preferencias": preferences}
    if set().union(*FIXOS.values()) - {m["name"] for _, _, m in profiles}:
        raise ValueError("A política de esforço identifica papéis ausentes do catálogo.")
    catalogo = json.loads((ASSETS / "organograma.json").read_bytes())
    por_papel = {a["role"]: a for a in catalogo["agents"]}
    for filename, data, model in profiles:
        ficha = por_papel[model["name"]]
        nickname = model["nickname_candidates"][0]
        original = data.decode("utf8").replace("\r\n", "\n").split("\n", 2)[2]
        prefs = preferences.get(model["name"], {})
        if not isinstance(prefs, dict) or prefs.keys() - {"model", "model_reasoning_effort"}:
            raise ValueError(f"Preferências inválidas para {filename}")
        if any(not isinstance(v, str) or not v.strip() or not v.isprintable() for v in prefs.values()):
            raise ValueError(f"Valor inválido nas preferências de {filename}")
        data = cabecalho_preferencias(preferencias_ativas(modo, model["name"], prefs)) + data
        path = local(destination / filename)
        relative = path.relative_to(root).as_posix()
        old_keys = [(destination / name).relative_to(root).as_posix() for name in ficha["previous_files"]]
        known = set(ficha["previous_profile_sha256"])
        for key in [relative, *old_keys]:
            known.update(PREVIOUS.get(key, ()))
            if key in baseline:
                known.add(baseline[key])
        try:
            found, current = perfil_local(destination, ficha, data, known, original) if destination.exists() else (None, None)
        except ValueError as exc:
            pending.append(str(exc))
            profile_report["pendentes"].append({"nome": nickname, "motivo": str(exc)})
            continue
        if found is None:
            state = "criados"
        else:
            local(found)
            if found != path:
                renames[found] = (path, current)
            legacy_profiles[path] = sha256(current).hexdigest()
            state = "reutilizados" if found == path and current == data else "atualizados"
        targets[path] = data
        obsolete_keys.update(old_keys)
        profile_report[state].append(nickname)

    with ExitStack() as locks:
        created = []
        old_lock = ".agents/tools/fila.lock"
        if local(root / old_lock).exists():
            locks.enter_context(exclusive(root, old_lock))
        for name in (LOCK, BACKLOG):
            lock = local(root / name)
            if not lock.exists():
                lock.parent.mkdir(parents=True, exist_ok=True)
                try:
                    atomic(lock, b"0", create=True)
                    created.append(name)
                except FileExistsError:
                    pass
            locks.enter_context(exclusive(root, name))
        if (marker.read_bytes() if marker.exists() else None) != raw_marker:
            raise ValueError("O registro mudou durante o setup. Reaplique no mesmo projeto.")
        if (local(configuracao).read_bytes() if configuracao.exists() else None) != config_original:
            raise ValueError(f"Configuração alterada durante o setup. Confira {ARQUIVO}.")
        migrate_paths(root, layout, baseline, created)
        # A listagem conserva a grafia real inclusive em volumes Windows e macOS.
        guide_dir = local(decision_guide.parent, True)
        if guide_dir.exists():
            matches = [p for p in guide_dir.iterdir() if p.name.casefold() == decision_guide.name]
            if len(matches) > 1:
                raise ValueError("Guias de decisões conflitantes: " + ", ".join(map(str, matches)))
            if matches and matches[0].name != decision_guide.name:
                local(matches[0]).rename(decision_guide)
                created.append(decision_guide.relative_to(root).as_posix())
        old_key = ".agents/zaip-aios/guide/DECISOES.md"
        if old_key in baseline:
            baseline.setdefault(decision_guide.relative_to(root).as_posix(), baseline.pop(old_key))
        for source, (target, original) in renames.items():
            if local(target).exists() or local(source).read_bytes() != original:
                raise ValueError(f"Perfil alterado durante a migração: {source}")
            source.rename(target)
            created.append(target.relative_to(root).as_posix())
        for old_key in obsolete_keys:
            if not local(root / old_key).exists():
                baseline.pop(old_key, None)
        if retire_chat_hook(root, baseline):
            created.append(".codex/hooks.json")
        baseline.pop(".codex/hooks.json", None)
        changed = {}
        expected = {}
        hashes = dict(baseline)
        conflicts = []
        for path, data in targets.items():
            original = path.read_bytes() if local(path).exists() else None
            relative = path.relative_to(root).as_posix()
            digest = sha256(data).hexdigest()
            old_hash = sha256(original).hexdigest() if original is not None else None
            known_legacy = relative not in baseline and (old_hash in PREVIOUS.get(relative, ())
                                                         or (path in legacy_profiles and old_hash == legacy_profiles[path]))
            if (original is not None and original != data and old_hash != baseline.get(relative)
                    and not known_legacy):
                preserved.append(relative)
                if path in core:
                    conflicts.append(relative)
                continue
            hashes[relative] = digest
            expected[path] = data
            if original == data:
                continue
            changed[path] = original
        for path, original in changed.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            if original is not None and path.read_bytes() != original:
                raise ValueError(f"Arquivo alterado durante o setup: {path}")
            atomic(path, targets[path], create=original is None)
            created.append(str(path.relative_to(root)))
        if updated != existing:
            if (guide.read_bytes() if guide.exists() else None) != existing:
                raise ValueError(f"Instruções alteradas durante o setup: {guide}")
            atomic(guide, updated, create=existing is None)
            created.append(guide.name)
        for path, data in (*expected.items(), (guide, updated)):
            if local(path).read_bytes() != data:
                raise ValueError(f"Verificação final falhou: {path}")
        # O registro pertence à equipe desde a criação. Nunca o inclua nos hashes gerenciados.
        registry_key = registry.relative_to(root).as_posix()
        if not local(registry).exists():
            registry.parent.mkdir(parents=True, exist_ok=True)
            try:
                atomic(registry, registry_template, create=True)
                created.append(registry_key)
            except FileExistsError:
                local(registry)
                preserved.append(registry_key)
        else:
            preserved.append(registry_key)
        if not (pending or conflicts) and not local(initial_memory).exists():
            note = (
                "# Instalação do ZAIP-AIOS\n\n"
                f"Verificação local registrada em {now()} (UTC).\n\n"
                f"O setup do pacote {target_version} verificou os arquivos do projeto. "
                "Os perfis locais ficam em `.codex/agents/`.\n\n"
                f"Consulte `{sources.relative_to(root).as_posix()}` para localizar as fontes "
                f"e `{MARKER}` para conferir a versão vigente.\n"
            ).encode()
            atomic(initial_memory, note, create=True)
            created.append(initial_memory.relative_to(root).as_posix())
        if (local(configuracao).read_bytes() if configuracao.exists() else None) != config_original:
            raise ValueError(f"Configuração alterada durante o setup. Confira {ARQUIVO}.")
        if config_original is None or desejada != config or "profile" not in json.loads(config_original):
            configuracao.parent.mkdir(parents=True, exist_ok=True)
            atomic(configuracao, codificar(desejada), create=config_original is None)
            created.append(ARQUIVO)
        hashes.pop("AGENTS.md#zaip-aios", None)
        hashes["AGENTS.md"] = sha256(updated).hexdigest()
        version = previous if pending or conflicts else target_version
        record = render_record(version, target_version, hashes, squads, preferences, bool(pending or conflicts), modo)
        if raw_marker != record:
            marker.parent.mkdir(parents=True, exist_ok=True)
            if (marker.read_bytes() if marker.exists() else None) != raw_marker:
                raise ValueError(f"Registro alterado durante a verificação: {marker}")
            atomic(marker, record, create=raw_marker is None)
            created.append(MARKER)
    if local(root / old_lock).exists() and (root / old_lock).read_bytes() == b"0":
        (root / old_lock).unlink()
    return {"configuracao": ARQUIVO, "ativo": config["ativo"], "delegar": config["delegar"], "perfil_esforco": modo, "arquivos": created, "squads": squads, "perfis": profile_report, "perfis_pendentes": pending, "pendencias": conflicts,
            "preservados": preserved, "versao_anterior": previous, "versao_projeto": version, "versao_plugin": target_version}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projeto", type=Path, required=True)
    parser.add_argument("--atualizar", action="store_true", help="Atualiza o projeto e completa todas as equipes.")
    parser.add_argument("--squad", action="append", default=[], help=argparse.SUPPRESS, choices=["todos", *SQUADS_RENOMEADOS, *(p.stem for d in (SQUADS, LEGACY) for p in d.glob("squad-*.md"))])
    parser.add_argument("--tribo", action="append", default=[], choices=TRIBOS, help=argparse.SUPPRESS)
    parser.add_argument("--area", action="append", default=[], choices=OPTIONAL_AREAS,
                        help=argparse.SUPPRESS)
    modos = parser.add_mutually_exclusive_group()
    modos.add_argument("--perfil", choices=MODOS, help="Esforço das delegações. Padrão inicial: Balanced.")
    parser.add_argument("--preferencias", default="{}", help="JSON de modelo e esforço por papel selecionado.")
    args = parser.parse_args()
    try:
        result = setup(args.projeto, json.loads(args.preferencias), args.perfil)
        print(json.dumps(result, ensure_ascii=True))
        return int(bool(result["perfis_pendentes"] or result["pendencias"]))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Setup: {exc}\n")


if __name__ == "__main__":
    sys.exit(main())

