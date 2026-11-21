"""Ensaio da edição Free. Uso com Python 3.11+: python -B tools/testar_retomada.py dist/pacote.zip.

As escritas abaixo representam respostas fictícias e ações da pessoa operadora.
A leitura de retomada ocorre em outro processo, usando só a pasta da empresa.
O configurador de squads e o conferidor de documentos são executados diretamente do ZIP.
As perguntas e respostas do onboarding são dirigidas. O ensaio não inicia um chat ou conector.
"""
import argparse
import hashlib
import io
import json
import re
import struct
import subprocess
import sys
import tempfile
import tomllib
import xml.etree.ElementTree as xml
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ONBOARDING = "skills/entender-projeto/"
ASSETS = ONBOARDING + "assets/"
SQUADS = (
    "squad-brand-marketing", "squad-sales-governance", "squad-growth-revops",
    "squad-design-website", "squad-product-analysis", "squad-critical-delivery",
)
MATERIAL_COLUMNS = ("Material e escopo", "Original ou par", "Estado e vigência", "Uso permitido e fonte")
PROFILES = ("Squad", "Finalidade inicial", "Fonte ou material vigente")
COMPANY = Path("docs/zaip/empresa.md")
INDEX = Path("docs/zaip/memoria.md")
MARKETING = Path(".agents/marketing/memoria.md")
WORD_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def cells(line):
    return [value.strip() for value in line.strip().strip("|").split("|")]


def table_rows(md, columns):
    lines = md.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("|") and cells(line) == list(columns))
    result = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        row = cells(line)
        if len(row) != len(columns):
            raise ValueError(f"Tabela com colunas inesperadas em {line!r}")
        result.append(row)
    return result


def fill_table(md, columns, rows):
    lines = md.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("|") and cells(line) == list(columns))
    end = start + 2
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    return "\n".join(lines[:start + 2] + ["| " + " | ".join(row) + " |" for row in rows] + lines[end:]) + "\n"


def tag(parent, name, **attrs):
    return xml.SubElement(parent, f"{{{WORD_NS}}}{name}", {f"{{{WORD_NS}}}{k}": v for k, v in attrs.items()})


def paragraph(parent, text, level=0):
    p = tag(parent, "p")
    if level:
        tag(tag(p, "pPr"), "pStyle", val=f"Heading{level}")
    tag(tag(p, "r"), "t").text = re.sub(r"\[([^]]+)]\([^)]+\)", r"\1", text).replace("**", "").replace("\x60", "")


def docx_fixture(markdown):
    """Gera apenas as construções usadas aqui, sem conversor/Office no projeto de teste."""
    document = xml.Element(f"{{{WORD_NS}}}document")
    body = tag(document, "body")
    table = None
    for line in markdown.splitlines():
        if line.startswith("|"):
            if re.fullmatch(r"[\s:|-]+", line):
                continue
            if table is None:
                table = tag(body, "tbl")
            row = tag(table, "tr")
            for value in cells(line):
                paragraph(tag(row, "tc"), value)
            continue
        table = None
        if line.strip():
            match = re.match(r"^(#{1,6}) (.*)$", line)
            paragraph(body, match[2] if match else line, len(match[1]) if match else 0)
    content = io.BytesIO()
    types = '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'
    rels = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'
    with zipfile.ZipFile(content, "w") as doc:
        for name, value in [("[Content_Types].xml", types), ("_rels/.rels", rels), ("word/document.xml", xml.tostring(document, encoding="utf-8"))]:
            doc.writestr(zipfile.ZipInfo(name), value)
    return content.getvalue()


def write_if_changed(path, data):
    if not path.exists() or path.read_bytes() != data:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def pair(project, path, text):
    write_if_changed(project / path, text.encode())
    write_if_changed(project / path.with_suffix(".docx"), docx_fixture(text))


def read(project, path):
    return (project / path).read_text(encoding="utf-8")


def saved_squads(text, label):
    line = next(line for line in text.splitlines() if label in line and not line.startswith("#"))
    return re.findall(r"squad-[a-z-]+", line)


def resume(project):
    """Lê o índice antes da ficha. Nenhuma lista de permissões ou arquivos vem do preparo."""
    company = read(project, COMPANY)
    index = read(project, INDEX)
    selected = saved_squads(company, "Squads escolhidos")
    first = saved_squads(company, "Primeiro squad")
    deferred = saved_squads(company, "Squads adiados")
    finished = [row[0] for row in table_rows(company, PROFILES)]
    remaining = [squad for squad in selected if squad not in finished + deferred]
    area = next(cells(line) for line in index.splitlines() if line.startswith("|") and cells(line)[0] == "Marketing")
    route = area[1].strip(chr(96))
    materials = []
    if (project / route).exists():
        for name, sources, status, usage in table_rows(read(project, route), MATERIAL_COLUMNS):
            paths = sources.replace("\x60", "").split(" + ")
            available = all((project / path).is_file() for path in paths)
            entry = dict(name=name, paths=paths, status=status, usage=usage, available=available)
            if available:
                original = project / paths[0]
                if original.suffix == ".md":
                    entry["texto"] = original.read_text(encoding="utf-8")
                else:
                    entry["sha256"] = hashlib.sha256(original.read_bytes()).hexdigest()
            materials.append(entry)
    return dict(selected=selected, first=first, finished=finished, deferred=deferred,
                remaining=remaining, materials=materials)


def child_reader(project):
    process = subprocess.run(
        [sys.executable, "-I", "-B", "-X", "utf8", str(Path(__file__).resolve()), "--ler", str(project)],
        cwd=project, check=True, capture_output=True, encoding="utf-8",
    )
    return json.loads(process.stdout)


def snapshot(project):
    return {p.relative_to(project).as_posix(): (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns)
            for p in project.rglob("*") if p.is_file()}


def image_fixture(rgb):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\0" + bytes(rgb))) + chunk(b"IEND", b""))


def document_action(script, project, action, path, *details):
    process = subprocess.run(
        [sys.executable, "-I", "-B", "-X", "utf8", str(script), action, str(path), *details],
        cwd=project, capture_output=True, check=True, encoding="utf-8",
    )
    return json.loads(process.stdout)


def register_document(script, project, path):
    checked = document_action(script, project, "conferir", path)
    assert checked["conteudo"] == "corresponde", (path, checked)
    document_action(script, project, "registrar", path,
                    "--md", checked["sha256_md"], "--word", checked["sha256_word"], "--base", checked["base"])


def receipts(project):
    return {p.relative_to(project).as_posix() for p in (project / ".agents/zaip-free/pares").glob("*.json")}


def selecionar(configurador, projeto, *escolhas, codigo=0):
    retorno = subprocess.run(
        [sys.executable, "-I", "-B", "-X", "utf8", str(configurador), "--projeto", str(projeto), *escolhas],
        cwd=projeto.parent, capture_output=True, encoding="utf-8",
    )
    assert retorno.returncode == codigo, (escolhas, retorno.stdout, retorno.stderr)
    return json.loads(retorno.stdout)


def conferir_squads(skill, temporario):
    """Usa empresas novas e a ferramenta empacotada, independente das respostas da fixture de negócio."""
    script = skill / "scripts/configurar_squads.py"
    modelos = skill / "assets/subagentes"
    todos = {p.stem for p in modelos.glob("*.toml")}
    assert len(todos) == 23
    membros = {
        SQUADS[0]: {"dave", "sarah", "lucia", "nanda"},
        SQUADS[1]: {"dave", "aaron", "renata", "nanda"},
        SQUADS[2]: {"dave", "robert", "gabi", "nanda"},
        SQUADS[3]: {"dave", "doug", "jonny", "manu", "nanda"},
        SQUADS[4]: {"dave", "bia", "rafa", "nanda"},
        SQUADS[5]: todos,
        "todos": todos,
    }
    ids = {}
    for ficha in (skill / "assets/manual/agentes").glob("*.md"):
        texto = ficha.read_text(encoding="utf-8")
        nome = texto.splitlines()[0].split(" · ")[0].removeprefix("# ")
        funcao = re.search(r"\*\*Função de origem\*\* `([a-z_]+)`", texto)[1]
        rotulo = f"{nome} {funcao.replace('_', ' ')} zaip agent"
        ident = rotulo.lower().replace(" ", "_")
        config = tomllib.loads((modelos / (nome.lower() + ".toml")).read_text(encoding="utf-8"))
        assert config["name"] == ident and config["nickname_candidates"] == [rotulo]
        ids[nome.lower()] = ident
    assert set(ids) == todos and len(set(ids.values())) == 23

    for squad, esperado in membros.items():
        empresa = temporario / squad
        empresa.mkdir()
        resultado = selecionar(script, empresa, squad)
        assert len(resultado["criados"]) == len(esperado) and set(resultado["criados"]) == {ids[n] for n in esperado}
        assert resultado["reutilizados"] == resultado["pendentes"] == []
        pasta = empresa / ".codex/agents"
        assert {p.stem for p in pasta.iterdir()} == esperado
        for nome in esperado:
            assert (pasta / (nome + ".toml")).read_bytes() == (modelos / (nome + ".toml")).read_bytes()
        original = snapshot(empresa)
        reaplicado = selecionar(script, empresa, squad)
        assert set(reaplicado["reutilizados"]) == set(resultado["criados"])
        assert reaplicado["criados"] == reaplicado["pendentes"] == [] and original == snapshot(empresa)

    empresa = temporario / SQUADS[0]
    antes = snapshot(empresa)
    combinados = selecionar(script, empresa, SQUADS[0], SQUADS[1], SQUADS[0])
    assert set(combinados["criados"]) == {ids["aaron"], ids["renata"]}
    assert set(combinados["reutilizados"]) == {ids[n] for n in membros[SQUADS[0]]}
    depois = snapshot(empresa)
    assert len(depois) == 6 and antes.items() <= depois.items()
    selecionar(script, empresa, SQUADS[1])
    assert snapshot(empresa) == depois  # Uma seleção menor não exclui perfis já configurados.

    empresa = temporario / "selecao-paralela"
    empresa.mkdir()
    with ThreadPoolExecutor(max_workers=2) as pool:
        resultados = list(pool.map(lambda squad: selecionar(script, empresa, squad), SQUADS[:2]))
    criados = [ident for resultado in resultados for ident in resultado["criados"]]
    uniao = membros[SQUADS[0]] | membros[SQUADS[1]]
    assert len(criados) == len(uniao) and set(criados) == {ids[n] for n in uniao}
    pasta = empresa / ".codex/agents"
    assert {p.name for p in pasta.iterdir()} == {n + ".toml" for n in uniao}
    assert all((pasta / p.name).read_bytes() == p.read_bytes() for p in modelos.glob("*.toml") if p.stem in uniao)

    empresa = temporario / "personalizada"
    pasta = empresa / ".codex/agents"
    pasta.mkdir(parents=True)
    dave = (modelos / "dave.toml").read_bytes()
    (pasta / "coordenador.toml").write_bytes(dave)
    (pasta / "revisao.toml").write_text(
        f'name = "{ids["nanda"]}"\ndescription = "Revisão da empresa"\ndeveloper_instructions = "Preserve o estilo."\n',
        encoding="utf-8",
    )
    antes = snapshot(empresa)
    resposta = selecionar(script, empresa, SQUADS[0], codigo=1)
    assert set(resposta["criados"]) == {ids["sarah"], ids["lucia"]}
    assert resposta["reutilizados"] == [ids["dave"]]
    assert [p["nome"] for p in resposta["pendentes"]] == [ids["nanda"]]
    assert resposta["pendentes"][0]["motivo"].strip()
    assert antes.items() <= snapshot(empresa).items()
    assert not (pasta / "dave.toml").exists() and not (pasta / "nanda.toml").exists()
    # A pessoa decide guardar a personalização fora das definições ativas antes de retomar.
    (pasta / "revisao.toml").rename(empresa / "revisao-original.toml")
    antes = snapshot(empresa)
    retomada = selecionar(script, empresa, SQUADS[0])
    assert retomada["criados"] == [ids["nanda"]] and retomada["pendentes"] == []
    assert set(retomada["reutilizados"]) == {ids[n] for n in ("sarah", "dave", "lucia")}
    assert antes.items() <= snapshot(empresa).items()

    gerenciada = temporario / "gerenciada"
    gerenciada.mkdir()
    (gerenciada / "AGENTS.md").write_text("GERADO PELO INSTALADOR ZAIP-AIOS COMPLETO; arquivo gerenciado.\n", encoding="utf-8")
    antes = snapshot(gerenciada)
    bloqueio = selecionar(script, gerenciada, SQUADS[0], codigo=1)
    assert not bloqueio["criados"] and snapshot(gerenciada) == antes
    assert {p["nome"] for p in bloqueio["pendentes"]} == {ids[n] for n in membros[SQUADS[0]]}
    assert not (gerenciada / ".codex").exists()
    return ids


def company_record(template, selected, first, deferred, configured):
    rows = fill_table(template, PROFILES, configured)
    for label, values in [("Squads escolhidos", selected), ("Primeiro squad", [first] if first else []), ("Squads adiados", deferred)]:
        matches = [line for line in rows.splitlines() if label in line and not line.startswith("#")]
        assert len(matches) == 1, f"Campo ambíguo no modelo de empresa: {label}"
        rows = rows.replace(matches[0], f"{label}: {', '.join(values) or 'nenhum'}")
    return rows


def main(archive):
    with zipfile.ZipFile(archive) as package, tempfile.TemporaryDirectory(prefix="ensaio-retomada-", dir=ROOT) as tmp:
        def asset(name):
            return package.read(ASSETS + name).decode()

        project = Path(tmp) / "empresa-ficticia"
        project.mkdir()
        names = package.namelist()
        templates = [name for name in names if name.startswith(ASSETS + "memoria/") and name.endswith("/memoria.md")]
        assert len(templates) == 9
        for name in templates:
            raw = package.read(name).decode()
            assert "## Materiais vigentes" in raw
            table_rows(raw, MATERIAL_COLUMNS)
        menu = asset("manual/COMECE-AQUI.md")
        alternatives = re.findall(r"^\d\. \*\*\[[^]]+]\(\./squads/(squad-[\w-]+)\.md\)", menu, re.M)
        assert alternatives == list(SQUADS)
        assert "até 3 perguntas" in menu and "até 4 para chegar à primeira" in menu and "até 9 para preparar as seis" in menu
        assert "Faltam até 7 perguntas" in menu and "faltam até 6 perguntas" in menu
        assert len(table_rows(menu, ("Equipe", "Pergunta de foco", "O que entregar no próprio chat"))) == 6
        for squad in SQUADS:
            assert ASSETS + f"manual/squads/{squad}.md" in names
        # O teste executa exclusivamente o configurador e os modelos da distribuição.
        extraido = Path(tmp) / "extraido"
        for name in names:
            if name.startswith(ONBOARDING):
                package.extract(name, extraido)
        skill = extraido / ONBOARDING
        orientacao = (skill / "SKILL.md").read_text(encoding="utf-8")
        assert "./scripts/configurar_squads.py" in orientacao
        # Vincula as etapas simuladas abaixo ao roteiro realmente entregue à pessoa.
        escolha = re.search(r"^2\. \*\*Conduza a conversa.*$", orientacao, re.M)[0]
        assert re.search(r"mesma resposta.*seleção.*subagentes.*antes de esperar.*primeiro squad ou seu foco", escolha)
        assert "opcional e independente da escolha de squads" not in orientacao
        ids = conferir_squads(skill, Path(tmp))
        configurador = skill / "scripts/configurar_squads.py"
        mkt_template = asset("memoria/marketing/memoria.md")
        company_template = asset("empresa.md")
        company_template += "\nA empresa fictícia Ateliê Lume vende luminárias. Público ainda desconhecido.\n"
        orientations = asset("agents-free.md").strip().replace("\r\n", "\n").replace("\n", "\r\n").encode()
        custom = b"\xef\xbb\xbf# Atelie Lume\r\n\r\nPreservar as unidades originais dos precos.\r\n"
        (project / "AGENTS.md").write_bytes(custom)
        script = Path(tmp) / "estado_par.py"
        script.write_bytes(package.read("skills/sincronizar-documentos/scripts/estado_par.py"))

        def setup(selected, first, configured, deferred=()):
            previous = (project / "AGENTS.md").read_bytes()
            if orientations not in previous:
                write_if_changed(project / "AGENTS.md", previous + b"\r\n" + orientations + b"\r\n")
            write_if_changed(project / ".agents/zaip-free/regras.md", asset("regras.md").encode())
            pair(project, INDEX, asset("manual/MEMORIA.md"))
            pair(project, COMPANY, company_record(company_template, selected, first, deferred, configured))
            selecionar(configurador, project, *selected)
            for path in (INDEX, COMPANY):
                register_document(script, project, path)

        first = SQUADS[0]
        configured = [[first, "Preparar a campanha de inverno", "Resposta da equipe fictícia"]]
        setup([first], first, [])
        assert not child_reader(project)["finished"]
        assert {p.stem for p in (project / ".codex/agents").glob("*.toml")} == {"sarah", "dave", "lucia", "nanda"}
        setup([first], first, configured)
        initial = snapshot(project)
        initial_docs = {p.as_posix() for p in (INDEX, INDEX.with_suffix(".docx"), COMPANY, COMPANY.with_suffix(".docx"))}
        assert len(receipts(project)) == 2
        primeiros_perfis = {f".codex/agents/{nome}.toml" for nome in ("sarah", "dave", "lucia", "nanda")}
        assert set(initial) == {"AGENTS.md", ".agents/zaip-free/regras.md"} | initial_docs | receipts(project) | primeiros_perfis
        setup([first], first, configured)
        assert snapshot(project) == initial and (project / "AGENTS.md").read_bytes().startswith(custom)
        solo = child_reader(project)
        assert solo["finished"] == [first] and solo["remaining"] == [] and solo["materials"] == []
        # Uma segunda empresa testa o percurso "todos" a partir do zero.
        project = Path(tmp) / "empresa-todos"
        project.mkdir()
        (project / "AGENTS.md").write_bytes(custom)
        setup(SQUADS, None, [])
        perfis_completos = {f".codex/agents/{nome}.toml" for nome in ids}
        assert perfis_completos <= set(snapshot(project))
        estado_perfis = snapshot(project / ".codex/agents")
        paused = child_reader(project)
        assert not paused["first"] and not paused["finished"] and paused["remaining"] == list(SQUADS)
        primary = SQUADS[3]
        ordered = [primary, *(s for s in SQUADS if s != primary)]
        designed = [[primary, "Planejar fotos para a página de produto", "Resposta da equipe fictícia"]]
        setup(ordered, primary, designed)
        resumed = child_reader(project)
        assert resumed["first"] == [primary] and resumed["remaining"] == ordered[1:]
        assert snapshot(project / ".codex/agents") == estado_perfis
        setup(ordered, primary, designed, [ordered[1]])
        after_skip = child_reader(project)
        assert after_skip["finished"] == [primary] and after_skip["remaining"][0] == ordered[2]
        assert "Público ainda desconhecido" in read(project, COMPANY)

        public = "acervo/Lume-A-inverno.png"
        private = "acervo/Lume-A-estudio.png"
        write_if_changed(project / public, image_fixture((240, 145, 15)))
        write_if_changed(project / private, image_fixture((75, 95, 110)))
        plan = Path("campanhas/inverno/plano.md")
        report = Path("campanhas/inverno/relatorio-maio.md")
        pair(project, plan, "# Plano de inverno\n\nCanal aprovado: Instagram.\n")
        pair(project, report, "# Relatório de maio\n\nForam observadas 30 visitas e 3 pedidos.\n")
        rows = [
            ["Foto da luminária A · campanha de inverno", public, "Aprovado · inverno", "Instagram · termo fictício A"],
            ["Foto da luminária A · estudo de luz", private, "Aprovado · inverno", "Interno · termo fictício B"],
            ["Plano de inverno", f"{plan.as_posix()} + {plan.with_suffix('.docx').as_posix()}", "Vigente", "Interno · briefing"],
            ["Relatório de maio", f"{report.as_posix()} + {report.with_suffix('.docx').as_posix()}", "Concluído · maio", "Interno · briefing"],
        ]
        pair(project, MARKETING, fill_table(mkt_template, MATERIAL_COLUMNS, rows))
        for path in (MARKETING, plan, report):
            register_document(script, project, path)
        before_read = snapshot(project)
        found = child_reader(project)["materials"]
        assert snapshot(project) == before_read
        photos = [entry for entry in found if entry["name"].startswith("Foto da luminária A")]
        assert len(photos) == 2  # O nome do produto sozinho é ambíguo.
        authorized = [entry for entry in photos if entry["usage"].startswith("Instagram ·") and entry["available"]]
        assert len(authorized) == 1 and authorized[0]["paths"] == [public]
        assert authorized[0]["sha256"] == hashlib.sha256(image_fixture((240, 145, 15))).hexdigest()
        assert not any(entry["usage"].startswith("LinkedIn ·") for entry in photos)
        documents = {entry["name"]: entry for entry in found if entry.get("texto")}
        assert documents["Plano de inverno"]["paths"][0] == plan.as_posix()
        assert "Canal aprovado: Instagram" in documents["Plano de inverno"]["texto"]
        assert documents["Relatório de maio"]["paths"][0] == report.as_posix()
        assert "30 visitas e 3 pedidos" in documents["Relatório de maio"]["texto"]

        changed = read(project, report).replace("3 pedidos", "4 pedidos")
        (project / report).write_text(changed, encoding="utf-8")
        assert document_action(script, project, "conferir", report)["conteudo"] == "divergente"
        pair(project, report, changed)
        register_document(script, project, report)

        revised = read(project, MARKETING).replace("Concluído · maio", "Revisado · maio")
        pair(project, MARKETING, revised)
        register_document(script, project, MARKETING)
        before_repeat = snapshot(project)
        pair(project, MARKETING, revised)
        register_document(script, project, MARKETING)
        assert before_repeat == snapshot(project)
        revised_rows = child_reader(project)["materials"]
        assert len(revised_rows) == len(rows) and revised_rows[-1]["status"] == "Revisado · maio"
        assert "30 visitas e 4 pedidos" in revised_rows[-1]["texto"]
        (project / public).rename(project / "acervo/foto-movida.png")
        final = child_reader(project)
        assert not any(entry["available"] and entry["usage"].startswith("Instagram ·") for entry in final["materials"])
        assert len(final["materials"]) == 4
        expected = set(initial) | {MARKETING.as_posix(), MARKETING.with_suffix(".docx").as_posix(), private, "acervo/foto-movida.png",
                                   plan.as_posix(), plan.with_suffix(".docx").as_posix(), report.as_posix(), report.with_suffix(".docx").as_posix()}
        assert len(receipts(project)) == 5
        assert set(snapshot(project)) == expected | receipts(project) | perfis_completos
        print("Ensaio dirigido em arquivos reais: preparo leve, repetição, seleção de um ou seis squads, adiamento e retomada em processo independente.")
        print("Configurador do ZIP executado para cada squad, todos, equipes combinadas, retomada, projeto personalizado e gerenciado.")
        print("Duas fotos selecionáveis por uso, plano e relatório recuperáveis, permissão desconhecida, arquivo movido e atualização sem duplicatas.")
        print("Conferidor do ZIP executado para um plano e um relatório. Uma diferença numérica foi detectada e a correspondência foi reconferida após correção.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path, nargs="?")
    parser.add_argument("--ler", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.ler:
        print(json.dumps(resume(args.ler)))
    elif args.zip:
        main(args.zip)
    else:
        parser.error("Informe o ZIP candidato.")
