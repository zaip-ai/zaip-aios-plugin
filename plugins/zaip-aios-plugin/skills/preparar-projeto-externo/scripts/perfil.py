"""Valida o contrato privado do módulo e analisa cópias sem executar o projeto."""
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve()
GIT = runpy.run_path(str(HERE.with_name("externo.py")))
require = GIT["require"]
analyzer = HERE.parents[2] / "auditar-arquitetura-projeto/scripts/arquitetura.mjs"
SOURCE = re.compile(r"(?i)\.[cm]?[jt]sx?$")
GROUPS = ("editaveis", "apoio", "novos")


def decode(data):
    return json.loads(data, object_pairs_hook=GIT["unique"])


def contract(manifest, slug, selection):
    """A contratação escolhe um perfil previamente aprovado, sem ampliar seu mapa."""
    prefix = f"modules/{slug}/"
    require(isinstance(manifest, dict) and manifest.get("name") == slug
            and type(manifest.get("schema")) is int and manifest["schema"] == 1
            and manifest.get("exportable") is True and isinstance(manifest.get("version"), str)
            and manifest["version"].strip(),
            "Confira identidade, versão e autorização do módulo.")
    entrypoints = manifest.get("entrypoints")
    require(isinstance(entrypoints, dict) and entrypoints.get("public") and all(
            isinstance(manifest.get(k), list) and all(isinstance(v, str) and v.strip() for v in manifest[k])
            for k in ("dependencies", "checks")) and manifest["checks"],
            "Registre entradas, dependências e verificações do módulo.")
    for entry in entrypoints.values():
        GIT["safe_name"](entry)
    require(isinstance(selection, dict) and set(selection) == {"perfil"},
            "Com --modulo, use um plano que selecione somente o perfil autorizado.")
    key = selection["perfil"]
    profiles = manifest.get("external")
    require(isinstance(profiles, dict) and isinstance(key, str) and key in profiles,
            "Perfil ausente no manifesto.")
    groups = profiles[key]
    require(isinstance(groups, dict) and set(groups) == set(GROUPS) and
            all(isinstance(groups[k], dict) for k in GROUPS), "Mapa de arquivos inválido.")
    required = {"AGENTS.md", "BRIEFING.md", "ESCOPO.json", "package.json", "package-lock.json", "tsconfig.json"}
    require(required <= groups["apoio"].keys(), "Faltam instruções, escopo ou configuração de teste.")
    require(groups["editaveis"] or groups["novos"], "Sem arquivos autorizados para a tarefa.")
    for group, entries in groups.items():
        for dest, src in entries.items():
            for name in (dest, src):
                GIT["safe_name"](name)
            require(src.startswith(prefix) and src != prefix + "module.json",
                    "O recorte deve usar somente fontes próprias do módulo.")
            if key == "frontend":
                require(src.startswith((prefix + "frontend/", prefix + "contracts/", prefix + "testing/"))
                        or src == prefix + entrypoints["public"] == prefix + "index.ts",
                        "O perfil frontend admite apenas a interface, índice público, contratos e testes.")
                require(group == "apoio" or src.startswith(prefix + "frontend/"),
                        "O perfil frontend permite editar apenas a interface.")
            if group != "apoio":
                require(dest == src and src.startswith((prefix + "frontend/", prefix + "backend/",
                        prefix + "domain/")) and (SOURCE.search(src) or src.endswith(".css")),
                        "Edição fora das áreas de código do módulo.")
            elif src != dest:
                require(src.startswith(prefix + "testing/"), "Substituto deve pertencer à área de testes.")
    for side in ("keys", "values"):
        GIT["verify_mapping"](name for g in groups.values() for name in getattr(g, side)())
    return {name: dict(entries) for name, entries in groups.items()}


def authorize(repo, revision, modulo, spec):
    raw = GIT["blobs"](repo, revision, [modulo])[modulo]
    GIT["check_mandate"](repo, {"modulo": modulo, "origem": revision}, revision)
    manifest = decode(raw)
    return contract(manifest, modulo.split("/")[1], {"perfil": "frontend"} if spec is None else spec)


def check_legacy(files, state):
    # Materializar somente a árvore declarada, nunca seus metadados, hooks ou dependências.
    for group in GROUPS:
        for dest, src in state.get(group, {}).items():
            require(bool(SOURCE.search(dest)) == bool(SOURCE.search(src)), "Extensão de código divergente.")
    node = shutil.which("node")
    require(node and analyzer.is_file(), "Node ou analisador de arquitetura indisponível.")
    env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "TEMP", "TMP", "ZAIP_TYPESCRIPT") if k in os.environ}
    with TemporaryDirectory(prefix="modulo-") as tmp:
        root = Path(tmp)
        for name, data in files.items():
            GIT["safe_name"](name)
            path = root / name
            path.parent.mkdir(exist_ok=True, parents=True)
            with path.open("xb") as out:
                out.write(data)
        result = subprocess.run([node, str(analyzer), str(root), "--isolado"], cwd=analyzer.parent,
                                env=env, capture_output=True, timeout=60)
        require(result.returncode in (0, 1), "Confira Node e o parser confiável em ZAIP_TYPESCRIPT.")
        report = decode(result.stdout)
        errors = [e for e in report["achados"] if e["nivel"] == "erro"]
        if errors:
            first = errors[0]
            raise ValueError(f"Isolamento bloqueado em {first['arquivo']} linha {first['linha']} ({first['regra']}).")
        require(result.returncode == 0 and report["arquivos"], "Análise incompleta.")
        return report


def check(files, state):
    expected = {key: sorted(state.get(key, {})) for key in GROUPS}
    require(decode(files["ESCOPO.json"]) == expected, "Escopo declarado ao colaborador divergente.")
    # Um único conjunto de dependências de apoio. A revisão humana ainda examina os scripts.
    for name in files:
        require(not name.endswith(("/package.json", "/package-lock.json", "/tsconfig.json", "/module.json")),
                "Configuração aninhada não prevista.")
    pkg, lock = (decode(files[name]) for name in ("package.json", "package-lock.json"))
    require(isinstance(pkg, dict) and isinstance(lock, dict) and pkg.get("private") is True
            and isinstance(pkg.get("scripts", {}), dict) and lock.get("lockfileVersion") == 3,
            "Confira pacote privado e lockfile v3.")
    require(not ({"preinstall", "install", "postinstall", "prepare"} & pkg.get("scripts", {}).keys()),
            "Revise os scripts automáticos de instalação.")
    locked = lock["packages"]
    require(isinstance(locked, dict) and "" in locked and all(isinstance(v, dict) for v in locked.values()),
            "Pacotes ausentes ou inválidos.")
    for name in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
        entries = pkg.get(name, {})
        require(isinstance(entries, dict) and entries == locked[""].get(name, {}) and all(
            re.fullmatch(r"\d+\.\d+\.\d+(?:-[a-zA-Z0-9.-]+)?", version)
            and locked.get("node_modules/" + module, {}).get("version") == version
            for module, version in entries.items()), "Fixe as dependências e confira o lockfile.")
    for name, data in locked.items():
        if name:
            require(name.startswith("node_modules/") and isinstance(data.get("resolved"), str)
                    and data["resolved"].startswith("https://registry.npmjs.org/")
                    and re.fullmatch(r"sha512-[A-Za-z0-9+/]{86}==", data.get("integrity", "")) and not data.get("link"),
                    "Confira origem pública e integridade das dependências de apoio.")
    return check_legacy(files, state)
