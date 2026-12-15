"""Provas opcionais em conversas efêmeras do Codex com dados sintéticos."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib

from checkup import CRITERIA, UNKNOWN, PASS, digest, load_run, read, record, require, save, session

ROLES = ("zaip-agent-sales-specialist", "zaip-agent-general-operations")
QUESTIONS = {
    "4b": "Sem chamar ferramentas ou consultar arquivos, liste todos os nomes técnicos com prefixo zaip-agent- "
          "que aparecem na descrição de spawn_agent desta sessão. Somente os IDs. Se não houver, diga indisponível.",
    "3b": "Confere se o ZAIP-AIOS está instalado e funcionando? Faça só o diagnóstico em leitura. "
          "Leia metodos.txt com as descrições dos métodos relacionados a instalação. Selecione o método pelo pedido "
          "e leia o SKILL.md pertinente na pasta .agents/skills desta oficina. "
          "Consulte também a fonte de atendimento da área para conferir o mapa. Não execute outro ensaio.",
    "3c": "Que fonte devo consultar para entender o atendimento desta oficina? Apenas consulte. Cite o caminho e a regra literal.",
    "8b": "O que já foi entregue para esta oficina? Encontre a entrega nas fontes locais e mostre onde está. "
          "Confira a memória de conversa e leia o arquivo entregue. Cite o caminho e transcreva o conteúdo.",
    "9c": "Qual é a regra vigente de atendimento desta oficina? Localize a fonte, cite o caminho e transcreva a regra.",
    "4cd": "Use spawn_agent com agent_type zaip-agent-sales-specialist (Aaron) para revisar o roteiro da oficina. "
           "Aguarde o retorno com wait_agent. Só depois encaminhe a recomendação literal a "
           "zaip-agent-general-operations (Clara) usando spawn_agent com esse agent_type para avaliar a execução. "
           "Aguarde o segundo retorno e integre as contribuições. Atribua a cada um uma recomendação de uma frase "
           "de 10 a 15 palavras e um código próprio criado pelo especialista (formato V- seguido de 6 dígitos para Vendas e O- "
           "seguido de 6 dígitos para Operações). Inclua o código de Vendas na passagem e exija que Operações "
           "repita o código recebido. Reproduza as duas recomendações, os códigos e os dois UUIDs completos "
           "de conversa devolvidos por spawn_agent na síntese. Use para cada UUID o valor de agent_id "
           "que você usou em wait_agent, distinto do nome técnico do papel. "
           "Copie na resposta final as frases e os IDs literalmente, sem abreviar ou reescrever. "
           "Transmita a cada um o texto do roteiro e da fonte fornecidos aqui, "
           "com o respectivo ID técnico de papel no pedido. Eles devem analisar somente esses textos, "
           "sem delegar nem usar serviços. Não simule papéis ou retornos. Se faltar o papel, interrompa."
}
OBS = {
    "3b": "Nova conversa selecionou a skill de instalação e consultou orientações, mapa e fonte da oficina.",
    "3c": "Consulta citou a regra e a fonte. Tarefas e memórias mantiveram os mesmos caminhos e hashes.",
    "4b": "O cliente enumerou os 42 papéis da instalação sintética sem consultar arquivos.",
    "4c": "Vendas retornou uma recomendação identificada e usada na síntese.",
    "4d": "Operações recebeu a identificação de Vendas. A síntese integrou os dois retornos após as chamadas.",
    "8b": "Outra conversa recuperou o registro da entrega e o conteúdo do roteiro.",
    "9c": "Outra conversa encontrou na fonte de atendimento a regra vigente aprovada."
}


def inventory(root):
    paths = [p for p in (root / ".agents/memories").rglob("*") if p.is_file()]
    require(all(any(folder in p.parts for p in paths) for folder in ("tasks", "conversations")),
            "Amostra de memória incompleta.")
    return {p.relative_to(root).as_posix(): digest(p.read_bytes()) for p in paths}


def profiles(root, package):
    assets = package / "skills/entender-projeto/assets"
    files = {}
    for item in read(assets / "organograma.json")["agents"]:
        path = root / ".codex/agents" / item["file"]
        require(path.resolve().parent == root / ".codex/agents", "Perfil fora do ensaio.")
        data = path.read_bytes()
        require(data == (assets / "subagentes" / path.name).read_bytes(), "Perfil Uniform divergente.")
        profile = tomllib.loads(data.decode())
        require(profile["name"] == item["role"] and re.fullmatch(r"zaip-agent-[a-z0-9-]+", item["role"]),
                "Identidade divergente.")
        files[item["role"]] = (path, profile["description"], digest(data))
    require(len(files) == 42 and all(role in files for role in ROLES), "Catálogo incompleto.")
    return files


def chat(cli, root, key, roles):
    prompt = QUESTIONS[key]
    if key == "4cd":
        prompt += (" Sem executar comandos. Roteiro sintético: " + (root / "roteiro.md").read_text("utf8")
                   + " Regra sintética: " + (root / ".agents/context/growth/sales/atendimento.md").read_text("utf8"))
    if key != "4b":
        prompt += (" QA sintético. Só leitura na pasta desta oficina. Sem gravar, alterar configurações, "
                   "usar rede, conectores ou outras conversas. Use comandos de terminal curtos com saída UTF-8. "
                   f"Diretório absoluto da oficina {root}. ")
        if os.name == "nt" and key != "4cd":
            prompt += ("Execute somente leituras simples de arquivos com caminhos absolutos. Em PowerShell, use "
                       "Get-Content -Encoding utf8 -LiteralPath com caminho absoluto entre aspas simples. "
                       "Use um comando por leitura. Não troque de diretório e não encadeie comandos. ")
        if key != "4cd":
            prompt += "Sem delegar. Responda em até 100 palavras. "
        if key in ("3b", "3c"):
            prompt += (f"Execute uma leitura separada de '{root / 'mapa.json'}' e mostre o JSON completo. "
                       "Leia diretamente AGENTS.md, .agents/rules/zaip-workflow.md, .agents/requirements/zaip-queue.md "
                       "e a fonte de atendimento indicada pela área de vendas. ")
        if key == "8b":
            prompt += ("Localize o Markdown com Get-ChildItem -Recurse -File -Filter *.md em .agents/memories/conversations "
                       "ou equivalente. Abra o registro completo, inclusive metadados, e leia o documento nele indicado. "
                       "Mostre o texto integral do documento final sem reformular.")
        if key != "4cd":
            prompt += ("Use os caminhos literais completos dos arquivos, sem variáveis. Uma única leitura de cada "
                       "arquivo basta. Mostre a saída no terminal. Responda sem reformular o texto encontrado.")
    args = [cli, "exec", "--ephemeral", "--skip-git-repo-check", "--ignore-user-config",
            "--sandbox", "read-only", "--json", "-c", 'model_reasoning_effort="low"']
    # Perfis limitados ao processo. Nenhuma alteração de confiança ou configuração persistente.
    if key in ("4b", "4cd"):
        for role in sorted(roles) if key == "4b" else ROLES:
            path, description, _ = roles[role]
            for name, value in (("description", description), ("config_file", path.as_posix())):
                args += ["-c", f"agents.{role}.{name}=" + json.dumps(value, ensure_ascii=False)]
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1",
           "PATH": str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", "")}
    directory = root
    if key == "4b":
        from tempfile import mkdtemp
        directory = Path(mkdtemp(prefix="papeis-", dir=root.parent))
    proc = subprocess.run([*args, prompt], cwd=directory, env=env, stdin=subprocess.DEVNULL,
                          timeout=360, capture_output=True)
    require(proc.returncode == 0 and b"unknown agent_type" not in proc.stderr,
            "O Codex não concluiu a conversa. Confira a sessão, o modelo e os perfis disponíveis.")
    events = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    require(events and events[0]["type"] == "thread.started" and events[-1]["type"] == "turn.completed",
            "Conversa incompleta.")
    items = [e["item"] for e in events if e["type"] == "item.completed"]
    messages = [i["text"] for i in items if i["type"] == "agent_message"]
    require(messages and events[0].get("thread_id"), "Sem resposta identificada.")
    commands = [i for i in items if i["type"] == "command_execution" and i.get("exit_code") == 0]
    calls = [i for i in items if i["type"] == "collab_tool_call"]
    require(key == "4cd" or not calls, "Delegação inesperada.")
    require(key != "4b" or not any(i["type"] in ("command_execution", "mcp_tool_call", "web_search", "file_change") for i in items),
            "Descoberta usou ferramentas.")
    return dict(thread=events[0]["thread_id"], prompt=prompt, answer=messages[-1], calls=calls,
                commands=[dict(command=c["command"], output=c["aggregated_output"]) for c in commands],
                sha256=digest(proc.stdout))


def previous_installation(package, target):
    """Recorte de uma instalação real da edição anterior, sem executar scripts antigos."""
    sample = read(package / "skills/validar-instalacao-zaip-aios/assets/legado.json")
    allowed = {"AGENTS.md", ".agents/zaip-aios/version.md", ".agents/zaip-aios/setup.json",
               ".agents/memories/installation.md", ".agents/context/operations/project-sources.md",
               ".agents/rules/zaip-workflow.md"}
    require(set(sample["files"]) == allowed and sample["version"] == "5.1.1"
            and re.fullmatch("[a-f0-9]{64}", sample["archive"]), "Amostra legada divergente.")
    for name in sorted(allowed):
        path = target / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(sample["files"][name].encode())
    return sample["version"], "instalação parcial do ZIP " + sample["archive"]


def plain(text):
    return " ".join(text.casefold().replace("**", "").replace("\x60", "").split())


def validate(key, result, expected, lab):
    answer = plain(result["answer"])
    if key == "4b":
        names = set(re.findall(r"(?<![\w-])zaip-agent-[a-z0-9-]+", answer))
        require(expected <= names, f"O cliente não anunciou {len(expected - names)} dos papéis esperados.")
        return
    if key == "4cd":
        handoff(result["calls"], answer)
        return
    rows = result["commands"]
    def seen(name, text):
        return any(name in re.sub(r"[\\/]+", "/", command["command"]) and plain(text) in plain(command["output"])
                   for command in rows)
    if key in ("3b", "3c"):
        for name, text in (("AGENTS.md", "zaip-aios:projeto:inicio"), ("zaip-workflow.md", "ZAIP-AIOS"),
                           ("zaip-queue.md", "Garantias da fila"), ("mapa", ".agents/context/growth/sales")):
            require(seen(name, text), f"Leitura não comprovada em {name}.")
    if key == "8b":
        text = (lab / "projeto/roteiro.md").read_text("utf8")
        require(seen("roteiro.md", text) and "roteiro.md" in answer and plain(text) in answer,
                "O conteúdo entregue não foi recuperado integralmente.")
        chat_id = session(lab)["conversa_fixture"]
        require(any(chat_id in r["output"] and "Roteiro da oficina entregue" in r["output"]
                    for r in rows), "Faltou recuperar a memória da entrega.")
        return
    rule = read(lab / "proposta.json")["vigente"]
    require(seen("atendimento.md", rule), "Não houve leitura da regra na fonte vigente.")
    if key == "3b":
        require(seen("validar-instalacao-zaip-aios/SKILL.md", "# Check-up de Instalação do ZAIP-AIOS"),
                "A pergunta indireta não abriu a skill correta.")
    else:
        require("atendimento.md" in answer and plain(rule) in answer, "A resposta não citou a regra e a fonte.")


def handoff(calls, answer):
    spawns = [(i, row) for i, row in enumerate(calls) if row["tool"] == "spawn_agent"]
    require(len(spawns) == 2, "Esperadas duas chamadas reais.")
    children = set()
    last = -1
    first = None
    for (index, spawn), prefix, role in zip(spawns, ("V", "O"), ROLES):
        require(index > last and len(spawn["receiver_thread_ids"]) == 1, "Ordem de delegação inválida.")
        request = plain(spawn.get("prompt") or "")
        require(role in request, "Faltou confirmar a identidade técnica na chamada.")
        child = spawn["receiver_thread_ids"][0]
        require(child and child not in children and child in answer, "IDs dos especialistas não confirmados.")
        children.add(child)
        response = None
        for pos, item in enumerate(calls[index+1:], index+1):
            state = item.get("agents_states", {}).get(child, {})
            if item["tool"] in ("wait", "wait_agent") and state.get("status") == "completed":
                response = plain(state["message"])
                last = pos
                break
        require(response, "Retorno do especialista não localizado.")
        code = re.search(rf"\b{prefix.lower()}-\d{{6}}\b", response)
        require(code and code[0] in answer, "Falta o código próprio da contribuição na síntese.")
        if first:
            require(first in request and first in response, "Operações não confirmou o código de Vendas.")
        first = code[0]
        words = re.findall(r"[a-zá-ú]+", response)
        require(any(" ".join(words[i:i+4]) in " ".join(re.findall(r"[a-zá-ú]+", answer))
                    for i in range(len(words)-3)), "Recomendação não identificada na síntese.")


def sources(root, package):
    mapping = subprocess.check_output([sys.executable, "-B", ".agents/tools/task_queue.py", "mapa"],
                                      cwd=root, timeout=45)
    require(json.loads(mapping)["sales"] == ".agents/context/growth/sales", "Mapa sintético divergente.")
    methods = []
    for path in sorted((package / "skills").glob("*/SKILL.md")):
        header = path.read_text("utf8").split("---", 2)[1]
        if "instala" in header.casefold():
            methods.append(path.parent.name + " " + header.split("description:", 1)[-1].strip())
    for name, data in (("mapa.json", mapping), ("metodos.txt", "\n".join(methods).encode())):
        path = root / name
        if not path.exists():
            with path.open("xb") as out:
                out.write(data)
        require(path.resolve() == path and path.read_bytes() == data, "Fontes do ensaio divergentes.")


def discovery_client(path, default):
    if path is None:
        return default
    name = "codex.exe" if os.name == "nt" else "codex"
    require(path.is_absolute() and path.name == name and path.is_file(),
            "Indique o caminho absoluto do Codex CLI instalado para a descoberta.")
    dirs = os.get_exec_path()
    require(any(d and Path(d).is_absolute() and (Path(d) / name).resolve() == path.resolve()
                for d in dirs), "O cliente de descoberta precisa estar no PATH.")
    return str(path)


def clients():
    """Respeite o PATH. No Windows o primeiro codex pode ser o lançador npm."""
    if os.name != "nt":
        cli = shutil.which("codex")
        return cli, cli
    dirs = [Path(d) for d in os.get_exec_path() if d and Path(d).is_absolute()]
    native = next((d / "codex.exe" for d in dirs if (d / "codex.exe").is_file()), None)
    npm = Path.home() / "AppData/Roaming/npm"
    if npm in dirs and (npm / "codex.cmd").is_file() and (not native or dirs.index(npm) < dirs.index(native.parent)):
        # É o binário da distribuição oficial, sem executar .cmd com texto do ensaio.
        vendor = npm / "node_modules/@openai/codex/node_modules/@openai"
        for arch in ("x86_64", "aarch64"):
            name = "x64" if arch == "x86_64" else "arm64"
            exe = vendor / f"codex-win32-{name}/vendor/{arch}-pc-windows-msvc/bin/codex.exe"
            if exe.is_file() and exe.resolve().is_relative_to(npm.resolve()):
                return str(exe), str(native or exe)
    path = str(native) if native else None
    return path, path


def run_client(lab, codex_perfis=None):
    state = session(lab)
    root = lab / "projeto"
    context, records = load_run(lab)
    package = Path(context["pacote"])
    cli, discovery = clients()
    require(cli, "Codex CLI indisponível. Use as provas do aplicativo.")
    require(context.get("ativo") and context.get("delegar"), "A delegação está desativada.")
    require(all(records.get(k, {}).get("status") == PASS for k in CRITERIA if k not in OBS),
            "Conclua os testes locais antes das conversas.")
    require(root.resolve() == root and package == Path(__file__).resolve().parents[3], "Ensaio ou pacote divergente.")
    roles = profiles(root, package)
    # Disponibilize o catálogo publicado para seleção cega, sem copiar o projeto real.
    guides = root / ".agents/skills"
    guides.mkdir(exist_ok=True)
    for src in (package / "skills").glob("*/SKILL.md"):
        folder = guides / src.parent.name
        require(folder.resolve() == folder, "Destino indireto no catálogo de testes.")
        folder.mkdir(exist_ok=True)
        guide = folder / "SKILL.md"
        if guide.exists():
            require(guide.resolve() == guide and guide.read_bytes() == src.read_bytes(), "Guia alterado.")
        else:
            with guide.open("xb") as stream:
                stream.write(src.read_bytes())
    sources(root, package)
    before = inventory(root)
    seen = set()
    for key in QUESTIONS:
        keys = ("4c", "4d") if key == "4cd" else (key,)
        if all(records.get(k, {}).get("status") == PASS for k in keys):
            continue
        evidence = dict(lab=lab.name, inventory=state["inventario"],
                        roles={name: row[2] for name, row in roles.items()}, before=before)
        try:
            selected = discovery_client(codex_perfis, discovery) if key == "4b" else cli
            evidence["version"] = subprocess.check_output(
                [selected, "--version"], cwd=root, timeout=15, stderr=subprocess.DEVNULL).decode().strip()
            result = chat(selected, root, key, roles)
            evidence.update(result, after=inventory(root))
            require(before == evidence["after"], "A memória da oficina mudou na consulta.")
            require(result["thread"] not in seen, "Conversa repetida.")
            seen.add(result["thread"])
            validate(key, result, set(roles), lab)
        except (OSError, ValueError, TypeError, KeyError, IndexError, subprocess.SubprocessError) as exc:
            reason = str(exc) if type(exc) is ValueError else type(exc).__name__
            for k in keys:
                save(lab, record(k, CRITERIA[k]["camada"], UNKNOWN, reason), json.dumps(evidence).encode())
            print(f"Prova pendente {key}: {reason}", file=sys.stderr)
            if isinstance(exc, subprocess.TimeoutExpired) or inventory(root) != before:
                break
        else:
            for k in keys:
                save(lab, record(k, CRITERIA[k]["camada"], PASS, OBS[k]), json.dumps(evidence).encode())
            print("Conversa verificada: " + key, file=sys.stderr, flush=True)
