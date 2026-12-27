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
COMMANDS["paineis"] = "metrics630.py"
COMMANDS["jornadas"] = "journeys.py"
COMMANDS["regras"] = "rule_review.py"
COMMANDS["curadoria"] = "curation.py"
COMMANDS["contexto"] = "context_index.py"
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


SECTIONS = {
    "escopo": ("R06-curation", "Contexto antes de aplicar a skill"),
    "recorte": ("R06-curation", "Leitura mínima por escopo"),
    "custos": ("R06-curation", "Rotinas com leitura seletiva"),
    "contexto": ("R01-workflow", "Onde procurar"),
    "prd": ("R01-workflow", "Execução"), "spec": ("R01-workflow", "Execução"),
    "fila": ("R04-queue", "Antes de criar uma tarefa"),
    "nivel": ("R04-queue", "Escolher a validação antes de aprovar"),
    "aceite": ("R04-queue", "Executar e comprovar"),
    "retomada": ("R04-queue", "Verificação e retomada"),
    "decisao": ("R05-decisions", "Registrar uma decisão aprovada"),
    "fontes": ("R06-curation", "Fontes e autoridade"),
    "consulta": ("R06-curation", "Busca por recorte"),
    "policies": ("R06-curation", "Aprovar e atualizar decisões"),
    "planejamento": ("R06-curation", "Escolher o tamanho do trabalho"),
    "migracao-work": ("R06-curation", "Migrar projetos e recuperar falhas"),
    "mapa-offline": ("R06-curation", "Usar o Mundi sem rede"),
    "brain-work": ("R06-curation", "Explorar o Brain local"),
    "painel-work": ("R06-curation", "Ler o Dashboard offline"),
    "historico": ("R06-curation", "Otimizar o histórico manualmente"),
    "analises": ("R06-curation", "Resultados de uma análise"),
    "curadoria": ("R06-curation", "Curadoria de pendências"),
    "reunioes": ("R06-curation", "Reuniões e transcrições"),
    "drive": ("R06-curation", "Documentos privados por referência"),
    "alcada": ("R05-decisions", "Encaminhar pelo resultado"),
    "jornadas": ("R01-workflow", "Jornadas de trabalho"),
    "brain": ("R01-workflow", "Prompts do Brain"),
    "rotas": ("R01-workflow", "Escolher a rota antes da skill"),
    "selecao": ("R01-workflow", "Seleção por entrega"),
    "leitura": ("R01-workflow", "Leitura do método"),
    "continuidade": ("R01-workflow", "Continuidade do mesmo objetivo"),
    "delegacao": ("R01-workflow", "Planejar a delegação"),
    "equipe": ("R01-workflow", "Atribuições por área"),
    "cobertura": ("R01-workflow", "Cobertura e evidências"),
    "identidade": ("R01-workflow", "Identidade na chamada nativa"),
    "fast": ("R01-workflow", "Velocidade do chat"),
    "exemplo": ("R01-workflow", "Exemplo de cobertura"),
    "papeis": ("R01-workflow", "Papéis e especialidades"),
    "destinos": ("R01-workflow", "Exemplos de entregas"),
    "registro": ("R01-workflow", "Registro e privacidade"),
    "whatsapp": ("R01-workflow", "WhatsApp não oficial"),
}


# Extratos optativos. Preserve o preâmbulo e falhe se a estrutura do guia mudar.
SLICES = {
    "origem-reuniao": ("reunioes", ("Descobrir e conferir a origem", "Escolher o modo")),
    "ata": ("reunioes", ("Registrar sem liberar execução",)),
    "preparar-analise": ("analises", ("Preparar e conferir", "Salvar, ler e retomar")),
    "retomar-analise": ("analises", ("Salvar, ler e retomar",)),
    "itens-analise": ("analises", ("Destacar resultados opcionais",)),
    "revisar-resultado": ("analises", ("Consultar, comparar e revisar",)),
}


def section(folder, key):
    if key in SLICES:
        parent, topics = SLICES[key]
        text = section(folder, parent)
        parts = re.split(r"(?m)(?=^### )", text)
        output = [parts[0].strip()]
        for topic in topics:
            found = [x for x in parts[1:] if x.splitlines()[0] == "### " + topic]
            if len(found) != 1:
                raise SystemExit("Trecho ausente ou ambíguo. Confira o guia " + parent)
            output.append(found[0].strip())
        return "\n\n".join(output)

    filename, title = SECTIONS[key]
    path = folder / (filename + ".md")
    if path.resolve() != path.absolute() or not path.is_file():
        raise SystemExit("Guia ausente ou redirecionado. Confira o setup.")
    lines = path.read_text("utf-8-sig").splitlines()
    start = "## " + title
    if lines.count(start) != 1:
        raise SystemExit("Seção ausente ou ambígua. Confira " + filename + ".md")
    pos = lines.index(start)
    end = next((i for i in range(pos+1, len(lines)) if re.match(r"^#{1,2} ",lines[i])),len(lines))
    return "\n".join(lines[pos:end]).strip()


def main(args):
    if not PACKAGE and args[:1] == ["guia"]:
        if len(args) == 1:
            print(" ".join((*SECTIONS, *SLICES)))
        elif len(args) == 2 and (args[1] in SECTIONS or args[1] in SLICES):
            print(section(ROOT / ".agents/zaip-aios/guide", args[1]))
        else:
            raise SystemExit("Use guia com um dos assuntos disponíveis.")
        return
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
    options = ["--consulta", *args[1:]] if args[0] == "contexto" else args[1:]
    return subprocess.run([exe, "-B", "-E", "-S", "-X", "utf8", script, *options]).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
