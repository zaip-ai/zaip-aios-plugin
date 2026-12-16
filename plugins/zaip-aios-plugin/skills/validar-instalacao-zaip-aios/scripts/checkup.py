"""Verificação local da instalação ZAIP-AIOS. Python 3.11+."""
import argparse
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

VERSION = "5.4.0"
TOOLS = ("authority", "brain", "context_index", "conversation", "dashboard", "dashboard_pages",
         "environment", "evidence", "kanban", "orchestration", "project_config",
         "recovery", "task_queue", "velocidade", "workspace")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inspect(root, *, panel=False):
    root = root.resolve(strict=True)
    failures = {}
    hashes = {}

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
        check_speed(root, settings["fast"])

    def instructions():
        guide = read("AGENTS.md").decode("utf-8-sig").replace("\r\n", "\n")
        block = re.search(r"<!-- zaip-aios:projeto:inicio -->.*?<!-- zaip-aios:projeto:fim -->", guide, re.S)
        require(block and guide.count("<!-- zaip-aios:projeto:") == 2 and
                sha256(block[0].encode()).hexdigest() == hashes.get("AGENTS.md#zaip-aios"),
                "Confira o bloco ZAIP-AIOS em AGENTS.md.")
        for name in (".agents/rules/zaip-workflow.md", ".agents/requirements/zaip-queue.md"):
            require(name in block[0] and verified(name).strip(), f"Instruções ausentes em {name}.")
        for tool in TOOLS:
            verified(f".agents/tools/{tool}.py")

    def memory():
        layout = paths(root)
        for key in ("business", "documents", "finance", "growth", "operations", "product",
                    "technology", "media", "tasks", "specs", "prds", "conversations",
                    "decisions", "deliveries", "analyses", "policies"):
            require(layout[key].is_dir(), f"Falta a pasta {layout[key].relative_to(root)}.")
        require(local(layout["policies"] / "ceo-mandate.md").is_file(), "Falta ceo-mandate.md.")

    def profiles():
        roster = json.loads((SETUP / "assets/organograma.json").read_bytes())
        agents = roster["agents"]
        require(len(agents) == len({a["role"] for a in agents}) == 42 and
                {a["squad"] for a in agents} == {s["id"] for s in roster["squads"]},
                "Confira os papéis do organograma.")
        for agent in agents:
            name = ".codex/agents/" + agent["file"]
            profile = tomllib.loads(verified(name).decode("utf8"))
            require(profile.get("name") == agent["role"] and
                    profile.get("nickname_candidates") == [agent["nickname"]], f"Confira a identidade em {name}.")

    def dashboard_files():
        require(dashboard.valid_shell(read(dashboard.BASE + "index.html").decode("utf8")),
                "Restaure o painel local pelo instalador.")
        cache = local(root / ".local/dashboard", True)
        require(local(cache / "revision.css").is_file() and "projectView" in dashboard_pages.read_snapshot(cache),
                "Reconstrua os dados do painel pelo instalador.")

    checks = {"Configuração": config, "Instruções e ferramentas": instructions, "Contexto e memória": memory,
              "Perfis": profiles, "Painel": dashboard_files}
    for label, check in checks.items():
        try:
            check()
        except (OSError, ValueError, KeyError, TypeError, IndexError, EOFError) as exc:
            failures[label] = str(exc)

    score = 100 * (len(checks) - len(failures)) // len(checks)
    errors = [f"{label} — {detail}" for label, detail in failures.items()]
    if panel and "Painel" not in failures:
        try:
            dashboard.publish(root, checkup=dict(score=score, version=VERSION, run="local-" + uuid4().hex,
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
    print(message(score, errors))
    sys.exit(int(bool(errors)))
