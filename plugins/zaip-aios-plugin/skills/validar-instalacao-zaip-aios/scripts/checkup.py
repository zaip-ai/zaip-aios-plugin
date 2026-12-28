"""Verificação local da instalação ZAIP-AIOS. Python 3.11+."""
import argparse
from base64 import b64encode
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import tomllib
from uuid import uuid4

sys.dont_write_bytecode = True
SETUP = Path(__file__).resolve().parents[2] / "entender-projeto"
sys.path.insert(0, str(SETUP / "scripts"))
import dashboard
import dashboard_pages
from project_config import ARQUIVO, carregar
from registro_instalacao import MARKER, read_record
from task_queue import local, paths
from velocidade import check_speed
from identidades import check_duplicates
from instalacao import BRAIN_SHELLS, brain_parts, brain_shell, mirror_plan

VERSION = "6.3.1"
TOOLS = ("zaip", "confianca", "buscar", "busca_motor", "limites", "calibrar_esforco", "otimizar",
         "authority", "brain", "context_index", "conversation", "dashboard", "dashboard_pages",
         "environment", "evidence", "kanban", "orchestration", "project_config",
         "identidades", "registro_instalacao", "recovery", "task_queue", "velocidade", "workspace")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_routes(source, agents):
    # O instalador copia o roteador da edição. Nunca importe código do projeto.
    bundled = (SETUP / "scripts/orchestration.py").read_bytes()
    require(source == bundled, "O roteador .agents/tools/orchestration.py diverge desta edição.")
    text = bundled.decode("utf8")
    header = re.search(r"^CATALOG = ", text, re.M)
    require(header, "Falta CATALOG em orchestration.py.")
    catalog, _ = json.JSONDecoder().raw_decode(text, header.end())
    keys = ("name", "skill", "tribe", "squad", "task_name", "nickname", "file", "aliases")
    require(set(catalog) == {a["role"] for a in agents}, "Confira os papéis de CATALOG em orchestration.py.")
    for agent in agents:
        row = catalog[agent["role"]]
        require(isinstance(row, dict) and all(row.get(key) == agent[key] for key in keys)
                and row.get("operational_tribe") == agent.get("operational_tribe"),
                f"Rota de {agent['role']} divergente do organograma em orchestration.py.")


def brain_components(page, assets, read):
    """Confira os bytes executados no HTML. Nunca avalie scripts ou indexe o snapshot."""
    head, _, tail = brain_parts(page)
    expected_head, _, expected_tail = brain_parts((assets / "index.html").read_bytes())
    js = tail.partition(b"<script>")[2].partition(b"</script>")[0]
    css = head.partition(b"<style>")[2].partition(b"</style>")[0]
    label = re.search(rb'"brain-version"\},"v(\d+\.\d+\.\d+)"', js)
    policy = b"script-src 'sha256-" + b64encode(sha256(js).digest()) + b"'"
    info = dict(version=label[1].decode() if label else None, matches=policy in head,
                custom=brain_shell(head, tail) not in BRAIN_SHELLS | {brain_shell(expected_head, expected_tail)})
    for kind, name, embedded in (("js", "app.js", js), ("css", "style.css", css)):
        source = (assets / "dist" / name).read_bytes()
        expected = source.replace(b"\r\n", b"\n")
        if kind == "js":
            expected = re.sub(rb"</script", rb"<\\/script", expected, flags=re.I)
        installed = read(".agents/brain/dist/" + name)
        info["matches"] &= source == installed and expected == embedded
        info[kind] = dict(actual=sha256(embedded).hexdigest()[:12] if embedded else None,
                          expected=sha256(expected).hexdigest()[:12],
                          installed=sha256(installed).hexdigest()[:12])
    return info


def inspect(root, *, panel=False):
    root = root.resolve(strict=True)
    failures = {}
    hashes = {}
    components = {}
    writable_panel = False

    def read(name):
        return local(root / name).read_bytes()

    def verified(name):
        raw = read(name)
        require(sha256(raw).hexdigest() == hashes.get(name), f"Arquivo alterado ou sem registro em {name}.")
        return raw

    def config():
        marker = read(MARKER)
        version, recorded, _, preferences, profile = read_record(marker, VERSION, exigir_perfil=True)
        hashes.update(recorded)
        require(version == VERSION and json.loads(marker.split(b"```json", 1)[1].split(b"```")[0])["alvo"] == VERSION,
                f"Atualize o projeto de {version} para {VERSION}.")
        try:
            settings = carregar(read(ARQUIVO))
        except ValueError as exc:
            raise ValueError(f"{ARQUIVO} — {exc}") from exc
        require((settings["perfil"], settings["preferencias"]) == (profile, preferences),
                "Reaplique o perfil e as preferências do projeto.")
        check_speed(root, settings["allow_fast"])

    def instructions():
        from preparar_projeto import GUIDE_NAMES
        for old, current in GUIDE_NAMES.items():
            prefix = ".agents/zaip-aios/guide/"
            if prefix + old in hashes and not local(root / prefix / old).exists():
                raise ValueError(f"Registro antigo de {old}. Reaplique a atualização para usar {current}.")
            verified(prefix + current)
        mirror, changes = mirror_plan(root)
        components["mirror"] = mirror
        for inventory in (".agents/zaip-aios/assets/inventory.json", ".agents/assets/inventory.json"):
            if inventory in hashes:
                verified(inventory)
        if changes:
            raise ValueError(f"Espelho do pacote desatualizado em {changes[0][0].relative_to(root)}. "
                             f"Confira {len(changes)} alterações com --atualizar.")
        guide = read("AGENTS.md").decode("utf-8-sig").replace("\r\n", "\n")
        block = re.search(r"<!-- zaip-aios:projeto:inicio -->.*?<!-- zaip-aios:projeto:fim -->", guide, re.S)
        require(block and guide.count("<!-- zaip-aios:projeto:") == 2 and
                sha256(block[0].encode()).hexdigest() == hashes.get("AGENTS.md#zaip-aios"),
                "Confira o bloco ZAIP-AIOS em AGENTS.md.")
        workflow = ".agents/rules/zaip-workflow.md"
        queue = ".agents/requirements/zaip-queue.md"
        require(workflow in block[0], f"Instruções ausentes em {workflow}.")
        instructions_text = verified(workflow).decode("utf-8-sig")
        require(queue in instructions_text and verified(queue).strip(), f"Instruções ausentes em {queue}.")
        for name in ("busca.json", "organograma.json", "guias.jsonl"):
            data = verified(f".agents/tools/{name}")
            if name == "busca.json":
                components["catalog"] = json.loads(data)["versao"]
                require(components["catalog"] == VERSION, "Catálogo de métodos de outra versão.")
            require(data == (SETUP / "scripts" / name).read_bytes(),
                    f"Reinstale o componente de busca {name}.")
        for tool in (*TOOLS, "trilha", "journeys", "semantica"):
            data = verified(f".agents/tools/{tool}.py")
            if tool == "orchestration":
                check_routes(data, json.loads((SETUP / "assets/organograma.json").read_bytes())["agents"])
                components["orchestration"] = VERSION

    def memory():
        from work_layout import detect, snapshot
        layout = paths(root)
        info = detect(root)
        if info.version or "work" in info.sources:
            snapshot(info)
            require(bool(info.version), "Work parcial. Revise a migração assistida.")
        for key in ("business", "finance", "growth", "operations", "product",
                    "technology", "tasks", *(() if info.version else ("specs", "prds")), "conversations",
                    *(("decisions",) if info.version else ()), "deliveries", "analyses", "rules"):
            require(layout[key].is_dir(), f"Falta a pasta {layout[key].relative_to(root)}.")
        if info.version and layout["documents"].exists():
            require(layout["documents"].is_dir(), "Caminho inválido para referências documentais.")
        require(local(layout["rules"] / "ceo-mandate.md").is_file(), "Falta ceo-mandate.md.")
        if info.version:
            from context_layout import migrate as context_preview
            require(not context_preview(root)["moves"],
                    "Há subáreas de contexto em caminhos antigos. Confira a prévia do setup e atualize o projeto.")
            from knowledge import DERIVED, records
            for kind in DERIVED:
                require(layout[kind].is_dir(), f"Falta memories/analyses/{kind}.")
            for _ in records(root, DERIVED):
                pass  # a leitura valida identidade, tipo e análise de origem
            from migration_analyses import migrate
            legacy = migrate(root)
            require(not (legacy["moves"] or legacy["pending"]),
                    "Resultados de análises em pastas antigas. Confira a prévia de atualização e concilie as pendências.")

    def profiles():
        roster = json.loads((SETUP / "assets/organograma.json").read_bytes())
        agents = roster["agents"]
        require(len(agents) == 42 and all(len({a[key].casefold() for a in agents}) == 42
                for key in ("name", "role", "nickname", "task_name", "file")) and
                {a["squad"] for a in agents} == {s["id"] for s in roster["squads"]},
                "Confira os papéis do organograma.")
        for agent in agents:
            name = ".codex/agents/" + agent["file"]
            profile = tomllib.loads(verified(name).decode("utf8"))
            require(profile.get("name") == agent["role"] and
                    profile.get("nickname_candidates") == [agent["nickname"]], f"Confira a identidade em {name}.")
            expected = tomllib.loads((SETUP / "assets/subagentes" / agent["file"]).read_text("utf8"))
            require(profile.get("developer_instructions") == expected.get("developer_instructions"),
                    f"Reaplique as instruções do perfil em {name}.")
        check_duplicates(root, agents)

    def dashboard_files():
        for page in ("ZAIP-AIOS Brain.html", ".agents/brain/index.html", ".agents/mundi/index.html"):
            require(local(root / page).is_file(), f"Falta o visualizador {page}.")
        nonlocal writable_panel
        shell = read(dashboard.BASE + "index.html").decode("utf8")
        require(dashboard.valid_shell(shell),
                "Restaure o painel local pelo instalador.")
        team = shell.partition("const publicTeam=")[2]
        require(team and json.JSONDecoder().raw_decode(team)[0].get("version") == VERSION,
                "Atualize a versão do painel pelo instalador.")
        cache = local(root / ".local/dashboard", True)
        view = dashboard_pages.read_snapshot(cache).get("projectView")
        require(local(cache / "revision.css").is_file() and isinstance(view, dict),
                "Reconstrua os dados do painel pelo instalador.")
        writable_panel = True
        components["brain"] = brain_components(read(".agents/brain/index.html"),
                                                SETUP / "assets/frontends/brain", read)
        require(components["brain"]["matches"] and components["brain"]["version"] == VERSION,
                "Interface do Brain divergente. Confira .agents/brain/index.html e dist antes de atualizar.")

        head, payload, _ = brain_parts(read(".agents/brain/index.html"))
        if b'data-mode="local"' in head:
            from work_layout import detect, task_paths
            snapshot = json.loads(payload)
            expected = view.get("work610", {}).get("indicators", {})
            actual = snapshot.get("indicators", {})
            require(snapshot.get("demo") is False and expected.get("revision") and
                    all(actual.get(k) == expected.get(k) for k in
                        ("revision", "tasks", "total", "scope", "done", "decisions")),
                    "Brain e Dashboard em revisões diferentes. Execute zaip.py paineis.")
            ids = set(task_paths(detect(root)))
            files = {Path(name).stem for name in snapshot["contents"]
                     if name.startswith(("work/tasks/", "memories/tasks/")) and name.endswith(".json")}
            require(files == ids == {row["id"] for row in actual["tasks"]},
                    "Tarefas fora de sincronia. Execute zaip.py paineis.")

    checks = {"Configuração": config, "Instruções e ferramentas": instructions, "Contexto e memória": memory,
              "Perfis": profiles, "Painel": dashboard_files}
    for label, check in checks.items():
        try:
            check()
        except (OSError, ValueError, KeyError, TypeError, IndexError, EOFError) as exc:
            failures[label] = str(exc)

    score = 100 * (len(checks) - len(failures)) // len(checks)
    errors = [f"{label} — {detail}" for label, detail in failures.items()]
    if panel and writable_panel:
        try:
            dashboard.publish(root, checkup=dict(score=score, version=VERSION, components=components,
                run="local-" + uuid4().hex,
                at=datetime.now(timezone.utc).isoformat(timespec="seconds"), failed=len(errors), pending=0))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            if not errors:
                raise ValueError(f"Falha ao salvar a nota no painel — {exc}") from exc
            errors.append(f"Nota não gravada no painel — {exc}")
    return score, errors


def message(score, errors):
    status = "com falhas" if errors else "verificada"
    return f"Instalação local {status} — {score}/100." + (" " + " ".join(errors) if errors else "")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acao", nargs="?", choices=("automatico",), default="automatico")
    parser.add_argument("--projeto", type=Path, required=True)
    parser.add_argument("--painel", action="store_true", help="Registrar a nota no painel local.")
    args = parser.parse_args()
    try:
        score, errors = inspect(args.projeto, panel=args.painel)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Check-up local interrompido — {exc}\n")
    from confianca import diagnosticar
    print(message(score, errors))
    print(diagnosticar(args.projeto)["orientacao"])
    sys.exit(int(bool(errors)))
