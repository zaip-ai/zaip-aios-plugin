"""Prévia local e instalação limpa com arquivo reversível dos destinos conhecidos."""
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

from dashboard import ENTRY
from task_queue import BACKLOG, LOCK, exclusive, local

ITEMS = {"AGENTS.md": False, ".agents": True, ".codex": True, ENTRY: False,
         ".local/dashboard": True, ".local/zaip-aios": True}
ARCHIVES = ".local/zaip-aios-backups"
PRIVATE_RULES = b"/dashboard/\n/zaip-aios/\n/zaip-aios-backups/\n"


def project(path):
    if ".." in path.parts:
        raise ValueError("Indique a raiz sem atalhos.")
    root = local(path.absolute(), True).resolve(strict=True)
    home = Path.home().resolve()
    profiles = [(home / ".codex").resolve(), Path(os.getenv("CODEX_HOME") or home / ".codex").resolve()]
    if (root.parent == root or home.is_relative_to(root) or root.name == ".local"
            or any(root.is_relative_to(p) or p.is_relative_to(root) for p in profiles)
            or any(part.lower() in {".git", ".codex", ".agents"} for part in root.parts)):
        raise ValueError("Use a pasta do projeto fora do perfil global e das pastas de configuração.")
    if local(root / "AGENTS.override.md").exists():
        raise ValueError("AGENTS.override.md ativo. Preserve as instruções da equipe.")
    local(root / ".local", True)
    local(root / ".local/.gitignore")
    return root


def snapshot(root):
    """Registre metadados locais sem abrir o conteúdo de memórias ou configurações."""
    records = []
    def visit(path, directory):
        local(path, directory)
        info = path.stat()
        if (directory and path.is_mount()) or path.name.lower() == ".git":
            raise ValueError(f"Repositório ou volume independente em {path}.")
        records.append((path.relative_to(root).as_posix(), info.st_dev, info.st_ino,
                        info.st_mode, info.st_size, info.st_mtime_ns))
        if directory:
            for child in sorted(path.iterdir()):
                visit(child, stat.S_ISDIR(child.lstat().st_mode))
    names = []
    for name, directory in ITEMS.items():
        path = local(root / name, directory)
        if path.exists():
            names.append(name)
            visit(path, directory)
    return names, records


def revision(root, options):
    names, records = snapshot(root)
    digest = sha256(json.dumps([str(root), options, records], sort_keys=True).encode()).hexdigest()
    return names, digest


def preview(root, options):
    names, digest = revision(root, options)
    base = local(root / ARCHIVES, True)
    index = 1
    while local(base / f"{digest[:12]}-{index}", True).exists():
        index += 1
    dest = f"{ARCHIVES}/{digest[:12]}-{index}"
    return dict(projeto=str(root), somente_leitura=True, destinos=list(ITEMS),
                criar_se_ausente=".local/.gitignore",
                existentes=names, backup=dest if names else None,
                confirmacao=sha256((digest + dest).encode()).hexdigest() if names else None,
                aviso="A instalação limpa arquiva os itens existentes por inteiro, incluindo regras, "
                      "memórias e configurações locais. Eles deixam de ficar ativos. "
                      "Preserve o backup em sigilo. A atualização mantém os dados no projeto.")


def move(source, target):
    local(source, source.is_dir())
    if os.path.lexists(target):
        raise ValueError(f"Destino já ocupado: {target}")
    local(target.parent, True).mkdir(parents=True, exist_ok=True)
    source.rename(target)


def idle(root):
    # No Windows, arquivos abertos impedem renomear os diretórios. Só faça a
    # troca com a equipe sem escritores e interrompa se existir uma trava ativa.
    with ExitStack() as locks:
        for name in (LOCK, BACKLOG, ".local/zaip-aios/dashboard.lock", ".agents/tools/fila.lock",
                     ".agents/tools/queue.lock", ".agents/tools/backlog.lock", ".agents/dashboard/write.lock"):
            if local(root / name).exists():
                locks.enter_context(exclusive(root, name))
        for path in (root / ".agents/memories/tasks").glob("*.json"):
            if json.loads(local(path).read_bytes()).get("estado") == "Em execução":
                raise ValueError("Conclua ou pause o trabalho ativo da fila antes da instalação limpa.")
        for name in (".local/zaip-aios/dashboard/executor.json", ".agents/dashboard/executor.json"):
            if local(root / name).exists():
                raise ValueError("Revise o executor e preserve seus controles antes de reinstalar.")


def clean(root, options, plan, token, install):
    if not plan["existentes"] or token != plan["confirmacao"]:
        raise ValueError("Revise a prévia da instalação limpa e confirme os itens atuais.")
    idle(root)
    private = local(root / ".local", True)
    private.mkdir(mode=0o700, exist_ok=True)
    ignore = local(private / ".gitignore")
    if not ignore.exists():
        with ignore.open("xb") as out:
            out.write(PRIVATE_RULES)
    base = local(root / ARCHIVES, True)
    base.mkdir(mode=0o700, exist_ok=True)
    archive = local(root / plan["backup"], True)
    if preview(root, options) != plan:
        raise ValueError("Projeto alterado. Gere outra prévia.")
    archive.mkdir(mode=0o700)
    with (archive / ".gitignore").open("xb") as out:
        out.write(b"*\n")
    old, new = archive / "anterior", archive / "nova"
    old.mkdir()
    new.mkdir()
    with (archive / "plano.json").open("x", encoding="utf8") as out:
        json.dump({"projeto": str(root), "anteriores": plan["existentes"], "novos": list(ITEMS)}, out)
    # Validar e montar antes de tocar nos originais. Só publicar entradas próprias.
    result = install(new)
    if result["pendencias"] or result["perfis_pendentes"] or snapshot(new)[0] != list(ITEMS):
        raise ValueError(f"Instalação incompleta. Originais preservados. Ensaio em {archive}.")
    idle(root)
    names, digest = revision(root, options)
    if sha256((digest + plan["backup"]).encode()).hexdigest() != token:
        raise ValueError("O projeto mudou desde a prévia. Originais preservados.")
    done = []
    try:
        for source, target, entries in ((root, old, names), (new, root, ITEMS)):
            for name in entries:
                move(source / name, target / name)
                done.append((target / name, source / name))
        # A impressão digital e o painel dependem do caminho definitivo.
        import admin
        admin.render(root, version=result["versao_plugin"])
    except BaseException as exc:
        pending = []
        for source, target in reversed(done):
            try:
                move(source, target)
            except (OSError, ValueError):
                pending.append(str(source))
        status = f"Revisão manual necessária em {pending}" if pending else "Originais restaurados"
        raise ValueError(f"{status}. Plano em {archive}. Causa: {exc}") from exc
    result.update(backup=str(old), arquivados=names)
    return result


def verify(args, result):
    if result.get("somente_leitura"):
        result.update(checkup=args.checkup, conversas=6 if args.checkup == "completo" else 0,
                      delegacoes=2 if args.checkup == "completo" else 0)
        return
    if result["perfis_pendentes"] or result["pendencias"]:
        result["checkup"] = "Resolva as pendências da instalação antes do ensaio."
        return
    script = Path(__file__).resolve().parents[2] / "validar-instalacao-zaip-aios/scripts/checkup.py"
    cmd = [sys.executable, "-B", "-X", "utf8", str(script), "automatico",
           "--projeto", str(args.projeto.resolve()), "--painel"]
    if args.checkup == "completo":
        cmd.append("--cliente-codex")
    run = subprocess.run(cmd, stdout=subprocess.PIPE, encoding="utf8")
    result["checkup"] = run.stdout.strip()
    if run.returncode:
        result["pendencias"].append("Instalação aplicada. Confira o erro do check-up antes de retomá-lo.")


def prepare(args, proposal, setup):
    root = project(args.projeto)
    prefs = json.loads(args.preferencias)
    from registro_instalacao import package_version
    fast = None if args.fast is None else args.fast == "true"
    route = args.orchestration
    options = [args.perfil, prefs, package_version(), args.checkup, fast, route]
    if args.painel and not args.atualizar:
        raise ValueError("A proposta do painel exige atualização.")
    if args.atualizar:
        if not args.aplicar:
            from project_config import ARQUIVO, ROUTES, carregar, inicial
            from velocidade import plan_speed
            config = local(root / ARQUIVO)
            current = carregar(config.read_bytes(), migrate=True) if config.exists() else inicial()
            desired = current["fast"] if fast is None else fast
            route = route or current["orchestration"]
            if proposal is not None:
                desired = proposal.get("fast", desired)
                route = proposal.get("orchestration", route)
                if route not in ROUTES or type(desired) is not bool:
                    raise ValueError("Confira orchestration e fast na proposta.")
            plan_speed(root, desired)
            return dict(somente_leitura=True, projeto=str(root), destinos=list(ITEMS), fast=desired, orchestration=route,
                        criar_se_ausente=".local/.gitignore",
                        operacao="Atualizar componentes do ZAIP-AIOS sem arquivar pastas.")
        if not local(root / ".agents/zaip-aios/version.md").exists():
            raise ValueError("Falta o registro da instalação. Confira a prévia antes de instalar.")
        return setup(root, prefs, args.perfil, proposal, fast=fast, orchestration=route)
    plan = preview(root, options)
    if not args.aplicar:
        return dict(plan, fast=bool(fast), orchestration=route or "Executive")
    if args.limpa:
        return clean(root, options, plan, args.limpa, lambda path: setup(path, prefs, args.perfil, fast=fast, orchestration=route))
    if plan["existentes"]:
        raise ValueError("Itens existentes. Use --atualizar ou confirme a prévia com --limpa CÓDIGO.")
    return setup(root, prefs, args.perfil, fast=fast, orchestration=route)
