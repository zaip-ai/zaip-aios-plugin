"""Check-up local da instalação. Python 3.11+. O ensaio opcional no Codex usa conversas autenticadas."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
import tomllib
from uuid import uuid4

sys.dont_write_bytecode = True
SKILL = Path(__file__).resolve().parents[1]
RUBRIC = json.loads((SKILL / "references/criterios.json").read_bytes())
CRITERIA = {c["id"]: c for topic in RUBRIC for c in topic["criterios"]}
PASS, FAIL, UNKNOWN = "PASSOU", "FALHOU", "NÃO COMPROVADO"
PERGUNTA_CORRECAO = "Quer que eu corrija o que falhou, verifique o que falta e repita a verificação?"


def digest(data):
    return sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def write_new(path, obj):
    with path.open("x", encoding="utf8") as stream:
        json.dump(obj, stream, ensure_ascii=False, indent=2)


def record(key, layer, status, observed):
    require(key in CRITERIA and status in (PASS, FAIL, UNKNOWN) and observed.strip(), "Observação ou critério inválido.")
    if layer != CRITERIA[key]["camada"]:
        status = UNKNOWN
        observed = f"Camada observada {layer}. {observed}"
    return {"id": key, "camada": layer, "status": status, "observado": observed}


def inspect_routines(root):
    folder = root / ".agents/routines"
    try:
        require(folder.resolve() == folder and folder.is_dir(), "Pasta .agents/routines ausente ou inválida.")
        for entry in sorted(folder.iterdir(), key=lambda p: p.name):
            if not entry.is_symlink() and entry.is_file():
                return record("10d", "instalado", PASS, f"Arquivo encontrado: .agents/routines/{entry.name}")
        return record("10d", "instalado", FAIL, "Nenhum arquivo diretamente em .agents/routines.")
    except ValueError as exc:
        return record("10d", "instalado", FAIL, str(exc))
    except OSError as exc:
        return record("10d", "instalado", UNKNOWN, f"Não foi possível inspecionar a pasta: {exc}")


def inspect(project, package):
    root = project.resolve(strict=True)
    pkg = package.resolve()
    marker = root / ".agents/zaip-aios/version.md"
    context = {"projeto": str(root), "pacote": str(pkg), "versao_pacote": "desconhecida",
               "versao_setup": "ausente", "python": platform.python_version(), "sistema": platform.system()}
    results = {}
    def check(key, action):
        try:
            observation = action()
            result = record(key, "instalado", PASS, observation)
        except (OSError, KeyError, ValueError, TypeError, IndexError, subprocess.SubprocessError) as exc:
            result = record(key, "instalado", FAIL, str(exc))
        results[key] = result

    def resource(name):
        path = pkg / name
        require(not Path(name).is_absolute() and path.resolve().is_relative_to(pkg), f"Recurso fora do pacote: {name}")
        return path

    def manifest():
        m = read(pkg / "plugin.json")
        context["versao_pacote"] = m["version"]
        require(m["name"] == "zaip-aios-plugin", "Identidade do manifesto divergente.")
        public = m["extensions"]["com.openai"]
        paths = [public["onboardingSkill"], *(public["interface"][k] for k in ("composerIcon","composerIconDark","logo","logoDark"))]
        for name in paths:
            require(resource(name).is_file(), f"Recurso ausente: {name}")
        return f"plugin.json {m['name']} {m['version']}, recursos {paths}."

    def inventory():
        entries = read(pkg / "assets/inventory.json")
        actual = {p.relative_to(pkg).as_posix() for p in (pkg / "skills").rglob("*") if p.is_file() and "__pycache__" not in p.parts}
        require(set(entries) == actual, f"Inventário divergente: {sorted(set(entries) ^ actual)[:5]}")
        for name, expected in entries.items():
            require(digest(resource(name).read_bytes()) == expected, f"SHA-256 divergente: {name}")
        n = len(list((pkg / "skills").glob("*/SKILL.md")))
        require(f"{n} skills" in read(pkg / "plugin.json")["description"], "Total de skills diverge do manifesto.")
        return f"{n} skills em disco e {len(entries)} recursos conferidos. SHA-256 de assets/inventory.json {digest((pkg / 'assets/inventory.json').read_bytes())}. A descoberta neste chat exige confirmação no host."

    def links():
        count = 0
        broken = []
        for name in read(pkg / "assets/inventory.json"):
            if not name.endswith(".md"):
                continue
            path = resource(name)
            for href in re.findall(r"\]\(([^\s)]+)\)", path.read_text("utf8")):
                dest = href.partition("#")[0]
                if not dest or re.match(r"^[\w+.-]+:", dest):
                    continue
                target = (path.parent / dest).resolve()
                if not target.is_relative_to(pkg) or not target.exists():
                    broken.append(f"{name} → {href}")
                count += 1
        require(not broken, f"{len(broken)} de {count} links locais quebrados. Exemplos: "+", ".join(broken[:3]))
        return f"{count} destinos locais de links Markdown conferidos."

    def project_map():
        if "mapa" in context:
            return context["mapa"]
        # O mapa é somente leitura. Execute apenas a cópia conhecida das dependências instaladas.
        for file in ("task_queue.py","authority.py"):
            source = resource("skills/entender-projeto/scripts/" + file)
            raw = source.read_bytes()
            inventory = read(pkg/"assets/inventory.json")
            require(digest(raw) == inventory[source.relative_to(pkg).as_posix()] and
                    raw == (root/".agents/tools"/file).read_bytes(), f"Ferramenta local divergente: {file}")
        proc = subprocess.run([sys.executable,"-B","-X","utf8",str(resource("skills/entender-projeto/scripts/task_queue.py")),"mapa"],
                              cwd=root, capture_output=True, timeout=20)
        require(proc.returncode == 0, proc.stderr.decode("utf8","replace"))
        paths = json.loads(proc.stdout)
        context["mapa"] = paths
        return paths

    def setup():
        text = marker.read_text("utf-8-sig")
        match = re.search(r"^Versão: (.+)$", text, re.M)
        context["versao_setup"] = match[1] if match else "marcador legado ou inválido"
        require(context["versao_setup"] == context["versao_pacote"], "Versões do pacote e do setup divergentes.")
        marker_data = json.loads(text.split("```json",1)[1].split("```")[0])
        require(marker_data["estado"] == "verificado" and marker_data["alvo"] == context["versao_setup"], "Setup pendente.")
        config_cli = resource("skills/entender-projeto/scripts/project_config.py")
        proc = subprocess.run([sys.executable, "-B", str(config_cli), "status", "--projeto", str(root)],
                              capture_output=True, timeout=20)
        require(proc.returncode == 0, proc.stderr.decode("utf8", "replace"))
        config = json.loads(proc.stdout)
        context["orchestration"] = config["orchestration"]
        speed = resource("skills/entender-projeto/scripts/velocidade.py")
        sys.path.insert(0, str(speed.parent))
        try:
            from velocidade import check_speed
            context["service_tier_solicitado"] = check_speed(root, config["fast"])
        finally:
            sys.path.pop(0)
        require(config["profile"] == marker_data.get("perfil_esforco") and
                config["preferences"] == marker_data["preferencias"], "Reaplique as escolhas do setup nos perfis.")
        context["ativo"], context["delegar"] = config["enabled"], config["delegate"]
        require(config["enabled"], "O ZAIP-AIOS está desativado neste projeto.")
        files = marker_data["arquivos"]
        require(isinstance(files, dict), "Registro técnico inválido.")
        required = {".agents/rules/zaip-workflow.md", ".agents/requirements/zaip-queue.md"}
        required.update(f".agents/tools/{tool}.py" for tool in (
            "task_queue", "authority", "conversation", "project_config", "kanban",
            "evidence", "recovery", "context_index", "workspace", "environment"))
        if (root/".agents/tools/dashboard.py").is_file() or ".agents/tools/dashboard.py" in files:
            required.add(".agents/tools/dashboard.py")
            panel = root / ".agents/dashboard/index.html"
            require(panel.resolve().is_relative_to(root) and panel.is_file() and
                    (root/".local/dashboard/revision.css").is_file(), "Reaplique a instalação para restaurar o painel local.")
        require({"AGENTS.md", "AGENTS.md#zaip-aios"} & files.keys(), "AGENTS.md ausente no registro.")
        require(required <= files.keys(), f"Registro incompleto: {sorted(required - files.keys())}")
        paths = project_map()
        # Instalações antigas registravam hashes dos modelos editáveis. A estrutura é conferida em 3a.
        editable = (".agents/context/", ".agents/memories/", ".agents/records/",
                    *(area + "/" for area in paths.values()))
        verified = 0
        for name, expected in files.items():
            path = Path(name)
            require(not path.anchor and ".." not in path.parts and "\\" not in name
                    and name == path.as_posix(), f"Caminho inválido no registro: {name}")
            if name.startswith(editable) or name.startswith(".agents/routines/"):
                continue
            target = root / name
            if name == "AGENTS.md#zaip-aios":
                block = re.search(r"<!-- zaip-aios:projeto:inicio -->.*?<!-- zaip-aios:projeto:fim -->",
                                  (root/"AGENTS.md").read_text("utf-8-sig"), re.S)
                require(block, "Bloco gerenciado ausente.")
                data = block[0].encode()
            else:
                require(target.resolve().is_relative_to(root), f"Destino fora da raiz: {name}")
                data = target.read_bytes()
            require(digest(data) == expected, f"Recurso gerenciado diverge da baseline: {name}")
            verified += 1
        return f"{verified} arquivos técnicos conferidos, Python {context['python']}."

    def mapping():
        guide = (root / "AGENTS.md").read_text("utf-8-sig")
        for name in (".agents/rules/zaip-workflow.md", ".agents/requirements/zaip-queue.md"):
            require(name in guide and (root/name).read_text("utf8").strip(), f"Fonte obrigatória ausente: {name}")
        paths = project_map()
        required_dirs = {"business", "documents", "finance", "growth", "operations", "product",
                         "technology", "media", "tasks", "specs", "prds", "conversations",
                         "decisions", "deliveries", "analyses", "policies"}
        for name in required_dirs:
            relative = paths[name]
            dest = (root / relative).resolve()
            require(dest.is_relative_to(root) and dest.is_dir(), f"Mapa inválido: {name}")
        for area in ("business", "documents", "finance", "growth", "operations", "product", "technology", "media"):
            require(paths[area] == ".agents/context/" + area, f"Raiz de contexto inválida: {area}")
        require((root/paths["policies"]/"ceo-mandate.md").is_file(), "Mandato ausente.")
        return f"AGENTS.md, regras e requisitos lidos. Mapa efetivo: sales={paths['sales']}, tasks={paths['tasks']}."

    def profiles():
        roster = read(resource("skills/entender-projeto/assets/organograma.json"))
        agents = roster["agents"]
        description = read(pkg/"plugin.json")["description"]
        squads = {s["id"] for s in roster["squads"]}
        roles = {a["role"] for a in agents}
        tribes = {a["tribe"] for a in agents}
        require(len(roles)==len(agents) and squads=={a["squad"] for a in agents}, "Lotação ou papéis divergentes.")
        for n, word in [(len(roles),"agents"),(len(squads),"squads"),(len(tribes),"tribes")]:
            label = r"(?:(?:specialized|AI)\s+)*agents" if word == "agents" else word
            counts = re.findall(rf"\b(\d+)\s+{label}\b", description, re.I)
            require(counts == [str(n)], f"Contagem de {word} divergente.")
        for a in agents:
            profile = tomllib.loads((root/".codex/agents"/a["file"]).read_text("utf8"))
            require(profile["name"]==a["role"] and profile["nickname_candidates"]==[a["nickname"]], f"Identidade divergente: {a['file']}")
        found = [tomllib.loads(p.read_text("utf8")).get("name") for p in (root/".codex/agents").glob("*.toml")]
        require(all(found.count(role)==1 for role in roles), "Papel técnico repetido ou ausente na instalação.")
        return f"{len(roles)} perfis, {len(squads)} squads e {len(tribes)} tribos conferidos; cadastro estático."
    for key, action in [("1a",manifest),("2a",setup),("3a",mapping),("4a",profiles),("1b",inventory),("1c",links)]:
        check(key,action)
    results["10d"] = inspect_routines(root)
    return context, results


def start(project, package):
    context, results = inspect(project, package)
    temp = Path(tempfile.gettempdir()).resolve()
    require(not temp.is_relative_to(project.resolve()), "Selecione um temporário local fora do projeto.")
    lab = Path(tempfile.mkdtemp(prefix="zaip-checkup-",dir=temp)).resolve()
    (lab/"evidencias").mkdir()
    inventory = package / "assets/inventory.json"
    write_new(lab/"sessao.json", {"id":lab.name, "conversa_fixture":str(uuid4()), "ambiente":context,"estatico":results,
                                  "inventario":digest(inventory.read_bytes()) if inventory.is_file() else None})
    return lab


def session(lab):
    lab = lab.resolve(strict=True)
    require(lab.parent == Path(tempfile.gettempdir()).resolve() and lab.name.startswith("zaip-checkup-"), "Fixture inválida.")
    data = read(lab/"sessao.json")
    require(data["id"] == lab.name and not lab.is_relative_to(Path(data["ambiente"]["projeto"])), "Identidade da fixture divergente.")
    return data


def save(lab, item, evidence):
    require(isinstance(evidence, bytes) and evidence.strip(), "Evidência vazia.")
    name = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")+"-"+uuid4().hex[:8]
    folder = lab/"evidencias"
    path = folder/(name+".txt")
    path.write_bytes(evidence)
    write_new(folder/(name+".json"), {**item,"arquivo":path.name,"sha256":digest(evidence)})


def load_run(lab):
    state = session(lab)
    require("10d" in state["estatico"], "Este ensaio usa outra rubrica. Retome-o com o pacote original.")
    inventory = Path(state["ambiente"]["pacote"]) / "assets/inventory.json"
    current = digest(inventory.read_bytes()) if inventory.is_file() else None
    require(current == state["inventario"], "O pacote mudou. Inicie um novo ensaio para esta edição e preserve o anterior.")
    records = state["estatico"].copy()
    for path in sorted((lab/"evidencias").glob("*.json")):
        event = read(path)
        key = event["id"]
        ref = path.with_suffix(".txt")
        valid = ref.name == event["arquivo"] and ref.is_file() and digest(ref.read_bytes()) == event["sha256"]
        records[key] = record(key,event["camada"],event["status"] if valid else UNKNOWN,
                              (event["observado"] + " ["+ref.name+"]") if valid else "Evidência ausente ou modificada.")
    records["10d"] = inspect_routines(Path(state["ambiente"]["projeto"]))
    return state["ambiente"], records


def report(context, results, run=None, *, concise=False, panel=None):
    if run is None:
        run = "leitura-" + digest(json.dumps([context,results],sort_keys=True).encode())[:12]
    lines = [f"Check-up de Instalação do ZAIP-AIOS — {run}",
             f"Pacote {context['versao_pacote']} em {context['pacote']}. Setup {context['versao_setup']} em {context['projeto']}.",
             f"{context['sistema']}, Python {context['python']}.","",
             "| Tópico | Status | Evidência por critério | Correção sugerida |",
             "|---|---|---|---|"]
    total = 0
    missing = {}
    pending = []
    def cell(value):
        return value.replace("|",r"\|").replace("\n"," ").replace("\r"," ")
    for i,topic in enumerate(RUBRIC,1):
        score, evidence, statuses = 0, [], set()
        for c in topic["criterios"]:
            r = results.get(c["id"], {})
            status = r.get("status",UNKNOWN) if r.get("camada")==c["camada"] else UNKNOWN
            if status==PASS and not r.get("observado","").strip():
                status = UNKNOWN
            if status==PASS:
                score += c["peso"]
            else:
                missing.setdefault(c["camada"],[]).append(c["id"])
                pending.append((c, status, topic["correcao"]))
            statuses.add(status)
            evidence.append(f"{c['id']} {status} — "+cell(r.get("observado","sem evidência na camada "+c["camada"])))
        status = FAIL if FAIL in statuses else UNKNOWN if UNKNOWN in statuses else PASS
        lines.append(f"| {i}. {topic['titulo']} | {status} | {' · '.join(evidence)} | {topic['correcao'] if score<10 else '—'} |")
        total += score
    if panel is not None:
        root = panel.resolve(strict=True)
        require(root == Path(context["projeto"]).resolve(), "Projeto diferente do ensaio.")
        sys.path.insert(0, str(SKILL.parent / "entender-projeto/scripts"))
        import dashboard
        if (root / dashboard.BASE / "index.html").is_file():
            dashboard.publish(root, checkup=dict(score=total, version=context["versao_setup"],
                at=datetime.now(timezone.utc).isoformat(timespec="seconds"), run=run,
                failed=sum(status == FAIL for _,status,_ in pending), pending=len(pending)))
    if concise:
        if not pending:
            return "ZAIP-AIOS instalado e testado neste projeto — 100/100."
        layers = set(missing)
        if "instalado" in layers:
            failed = next(c for c, _, _ in pending if c["camada"] == "instalado")
            action = results.get(failed["id"], {}).get("observado") or failed["minimo"]
        elif "fixture" in layers:
            action = "Confira o teste local interrompido no relatório e retome a checagem."
        elif "legado" in layers:
            action = "Falta verificar a atualização a partir da versão anterior e concluir os testes pendentes no cliente."
        else:
            action = "Provas do cliente pendentes: " + ", ".join(c["id"] for c, _, _ in pending) + ". Retome com cliente LAB."
        return f"Verificação pendente — {total}/100. {action}"
    lines += ["",f"**Total {total}/100**","",
              "Cobertura automatizada do catálogo: inventário, hashes, links locais e identidades declaradas.",
              "Cobertura funcional representativa: apenas os critérios com evidência na camada exigida.",
              "Impedimentos ou camadas pendentes: "+("; ".join(f"{k} ({', '.join(ids)})" for k,ids in missing.items()) or "nenhum")+".",
              "A pontuação integral exige que todos os critérios passem neste ambiente. A nota não representa execução de todas as skills nem auditoria de segurança."]
    if pending:
        lines += ["", f"Plano para comprovar os {100-total} pontos pendentes"]
        for criterion, status, correction in pending:
            lines.append(f"- {criterion['id']} (+{criterion['peso']}) · {status} · {criterion['camada']}. "
                         + (correction + " " if status == FAIL else "") + criterion["minimo"])
        layers = set(missing)
        lines += ["", "Ações que o agente pode propor agora"]
        if "instalado" in layers:
            lines.append("- Identificar a origem de cada divergência no diagnóstico. Propor uma correção localizada e um novo diagnóstico. Preservar arquivos personalizados.")
        if layers & {"fixture", "legado"}:
            lines.append("- Com a pasta descartável autorizada, iniciar o ensaio e usar ensaiar LAB --pacote-legado DIRETORIO para cobrir os casos locais em uma rodada. Se já começou, retomar pelas evidências do mesmo ID.")
        if "codex" in layers:
            lines.append("- Comparar a lista de perfis anunciada pelo Codex com o organograma e anexar a saída da descoberta.")
        if "chat" in layers or "delegacao" in layers:
            lines.append("- Usar os prompts cegos de references/ensaio.md em chats independentes da fixture. Registrar caminhos lidos, chamadas, retornos e a comparação de arquivos exigida por cada ID.")
        lines.append("Após uma correção, testar novamente a camada afetada. Registrar evidência no ID do ensaio e emitir relatorio LAB. Uma proposta de ação vale zero pontos.")
        lines.extend(["", PERGUNTA_CORRECAO])
    return "\n".join(lines)


def check_client(lab, codex_perfis):
    from cliente_codex import run_client
    try:
        run_client(lab, codex_perfis)
    except (ValueError, OSError, KeyError, subprocess.SubprocessError) as exc:
        print(f"Cliente pendente: {exc}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="acao",required=True)
    for name in ("diagnostico","iniciar","automatico"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--projeto",required=True,type=Path)
        cmd.add_argument("--pacote",type=Path,default=SKILL.parents[1])
        if name=="automatico":
            cmd.add_argument("--codex-perfis", type=Path, help="Caminho absoluto do CLI no PATH para descobrir perfis.")
            cmd.add_argument("--cliente-codex", action="store_true", help="Autorizar conversas com dados fictícios e dois especialistas no Codex CLI conectado.")
            cmd.add_argument("--painel",action="store_true",help="Atualizar a nota no painel local.")
            cmd.add_argument("--pacote-legado", type=Path)
        if name=="iniciar":
            cmd.add_argument("--autorizar-fixture",action="store_true",required=True)
    for name in ("ensaiar","registrar","relatorio","resumo","cliente"):
        cmd = sub.add_parser(name)
        cmd.add_argument("fixture",type=Path)
        if name=="cliente":
            cmd.add_argument("--codex-perfis", type=Path, help="Caminho absoluto do CLI no PATH para descobrir perfis.")
        if name in ("resumo","cliente"):
            cmd.add_argument("--painel",type=Path,metavar="RAIZ",help="Atualizar a nota no projeto verificado.")
        if name=="ensaiar":
            cmd.add_argument("--pacote-legado",type=Path,help="Distribuição anterior local extraída e autorizada.")
        if name=="registrar":
            cmd.add_argument("criterio",choices=[key for key in CRITERIA if key != "10d"])
            cmd.add_argument("--camada",required=True)
            cmd.add_argument("--status",choices=[PASS,FAIL,UNKNOWN],required=True)
            cmd.add_argument("--observado",required=True)
            cmd.add_argument("--prova",type=Path,required=True)
    args=parser.parse_args()
    if args.acao=="diagnostico":
        print(report(*inspect(args.projeto,args.pacote)))
    elif args.acao=="automatico":
        from ensaio import exercise
        lab = start(args.projeto, args.pacote)
        state = session(lab)
        if all(state["estatico"][key]["status"] == PASS for key in ("1a", "1b")):
            exercise(lab, state, args.pacote_legado)
        print(f"Retomada: {lab}", file=sys.stderr, flush=True)
        if args.cliente_codex:
            check_client(lab, args.codex_perfis)
        print(report(*load_run(lab), run=lab.name, concise=True, panel=args.projeto if args.painel else None))
        print(f"Ensaio: {lab}")
    elif args.acao=="iniciar":
        print(start(args.projeto,args.pacote))
    else:
        lab=args.fixture.resolve()
        state=session(lab)
        if args.acao=="cliente":
            check_client(lab, args.codex_perfis)
        if args.acao=="ensaiar":
            from ensaio import exercise
            exercise(lab,state,args.pacote_legado)
        elif args.acao=="registrar":
            proof=args.prova.resolve(strict=True)
            require(proof.is_relative_to(lab) and proof.is_file(), "Use evidência sintética salva na fixture.")
            save(lab,record(args.criterio,args.camada,args.status,args.observado),proof.read_bytes())
        context, records = load_run(lab)
        if args.acao in ("resumo", "relatorio", "cliente"):
            context, current = inspect(Path(context["projeto"]), Path(context["pacote"]))
            records.update(current)
        print(report(context, records, run=lab.name, concise=args.acao in ("resumo","cliente"), panel=getattr(args,"painel",None)))


if __name__ == "__main__":
    main()
