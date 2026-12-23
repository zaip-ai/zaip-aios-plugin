"""Selecione Python 3.11+ para as ferramentas locais, sem instalar nem alterar o PATH."""
import sys

if __name__ == "__main__" and not getattr(sys.flags, "safe_path", False):
    del sys.path[:1]  # Não importe módulos da pasta do projeto durante a seleção.

import json
import os
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).absolute().parent
PACKAGE = HERE.parts[-3:] == ("skills", "entender-projeto", "scripts")
BASE = HERE.parents[2 if PACKAGE else 1]
ROOT = BASE.resolve()
TOOLS = ROOT / HERE.relative_to(BASE)
COMMANDS = {name: name + ".py" for name in
            ("buscar", "orchestration", "conversation", "task_queue", "project_config", "confianca", "otimizar", "brain", "trilha", "context_index")}
COMMANDS["jornadas"] = "journeys.py"
COMMANDS["calibrar"] = "calibrar_esforco.py"
if PACKAGE:
    COMMANDS["instalar"] = "preparar_projeto.py"
MINIMUM = (3, 11)


def external(path, blocked=()):
    """Descarte caminhos relativos, o projeto, links para ele e aliases da Store."""
    if not path.is_absolute() or str(path).startswith("\\\\") or ".." in path.parts:
        return False
    try:
        if any(path.is_relative_to(root) for root in (ROOT, *blocked)):
            return False
        target = path.resolve(strict=True)
        return (not any(target.is_relative_to(root) for root in (ROOT, *blocked))
                and target.is_file() and os.access(target, os.X_OK)
                and not (os.name == "nt" and "windowsapps" in str(target).lower().split("\\")))
    except (OSError, RuntimeError, ValueError):
        return False


def capture(exe, *args):
    try:
        result = subprocess.run([exe, *args], cwd=exe.parent, stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=5, text=True, errors="replace")
        return result.stdout if result.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def candidates(blocked=()):
    yield Path(sys.executable)
    runtime = Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/python"
    windows = os.name == "nt"
    yield runtime / ("python.exe" if windows else "bin/python3")
    names = ("python.exe", "python3.exe") if windows else (
        "python3", "python", "python3.15", "python3.14", "python3.13", "python3.12", "python3.11")
    for item in os.get_exec_path():
        folder = Path(item.strip('"'))
        if not folder.is_absolute():
            continue
        for name in names:
            yield folder / name
        if windows and external(folder / "py.exe", blocked):
            # Enumere as instalações sem acionar a seleção automática de ambiente do launcher.
            for line in capture(folder / "py.exe", "-0p").splitlines():
                match = re.search(r"([a-z]:\\.+\\python\.exe)\s*$", line, re.I)
                if match:
                    yield Path(match[1])


def select_python(blocked=()):
    seen = set()
    for exe in candidates(blocked):
        if exe in seen or not external(exe, blocked):
            continue
        seen.add(exe)
        # O executável atual já passou pelas restrições de caminho, inclusive
        # a pasta de destino de uma instalação. Não o invoque para ler a versão.
        if exe == Path(sys.executable):
            if sys.version_info[:2] >= MINIMUM:
                return exe, ".".join(map(str, sys.version_info[:3]))
            continue
        output = capture(exe, "-I", "-B", "-S", "-c", "import sys; print(*sys.version_info[:3])")
        if re.fullmatch(r"\d+ \d+ \d+\s*", output):
            version = tuple(map(int, output.split()))
            if version[:2] >= MINIMUM:
                return exe, ".".join(map(str, version))
    raise SystemExit("Python 3.11 ou superior não encontrado fora do projeto. "
                     "Execute zaip.py com um Python compatível ou confira o runtime do Codex.")


def main(args):
    if not args or args[0] not in (*COMMANDS, "python") or (args[0] == "python" and len(args) != 1):
        raise SystemExit("Uso: zaip.py {" + "|".join((*COMMANDS, "python")) + "} [argumentos]")
    blocked = []
    if PACKAGE:
        for i, value in enumerate(args):
            if value == "--projeto" and i + 1 < len(args):
                blocked.append(Path(args[i + 1]).resolve())
            elif value.startswith("--projeto="):
                blocked.append(Path(value.split("=", 1)[1]).resolve())
    exe, version = select_python(blocked)
    if args[0] == "python":
        print(json.dumps({"python": str(exe), "versao": version}))
        return 0
    script = TOOLS / COMMANDS[args[0]]
    if not script.is_file() or script.resolve() != script:
        raise SystemExit(f"Ferramenta ausente ou redirecionada: {COMMANDS[args[0]]}. Confira a instalação.")
    return subprocess.run([exe, "-B", "-E", "-S", "-X", "utf8", script, *args[1:]]).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
