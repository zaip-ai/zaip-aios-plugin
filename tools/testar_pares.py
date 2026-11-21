"""Exercita a CLI real de sincronização com pares DOCX e Markdown fictícios.

Uso: python -B tools/testar_pares.py [dist/zaip-aios-free-1.0.4.zip]
Sem ZIP, usa as fontes da edição local. Somente a biblioteca padrão é necessária.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape


RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = "skills/sincronizar-documentos/scripts/estado_par.py"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
OPC = "http://schemas.openxmlformats.org/package/2006/relationships"
TIPOS = "http://schemas.openxmlformats.org/package/2006/content-types"
MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml."
ORIGEM = RAIZ / "plugins/zaip-aios-free" / SCRIPT
MODELO = Path("skills/criar-brandbook/assets/modelo-brandbook")


def paragrafo(texto, estilo=None, numerado=False):
    props = f'<w:pStyle w:val="{estilo}"/>' if estilo else ""
    if numerado:
        props += '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'
    return f"<w:p><w:pPr>{props}</w:pPr><w:r><w:t>{escape(texto)}</w:t></w:r></w:p>"


def tabela(linhas):
    grade = "<w:tblGrid>" + "<w:gridCol/>" * len(linhas[0]) + "</w:tblGrid>"
    partes = ["<w:tbl>", grade]
    for linha in linhas:
        celulas = "".join(f"<w:tc>{paragrafo(c)}</w:tc>" for c in linha)
        partes.append(f"<w:tr>{celulas}</w:tr>")
    return "".join(partes) + "</w:tbl>"


def gravar_word(destino, corpo, cabecalho=None, destino_link=None):
    """Grava um pacote OPC mínimo, com estilos e uma numeração Word nativa."""
    estilos = (
        f'<w:styles xmlns:w="{W}"><w:style w:type="paragraph" w:styleId="Heading1">'
        '<w:name w:val="heading 1"/><w:pPr><w:outlineLvl w:val="0"/>'
        '</w:pPr></w:style><w:style w:type="character" w:styleId="Cancelado">'
        '<w:name w:val="Texto cancelado"/><w:rPr><w:strike/></w:rPr></w:style>'
        '<w:style w:type="character" w:styleId="Anterior"><w:name w:val="Anterior"/>'
        '<w:basedOn w:val="Cancelado"/></w:style></w:styles>'
    )
    numeros = (
        f'<w:numbering xmlns:w="{W}"><w:abstractNum w:abstractNumId="1">'
        '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/>'
        '<w:lvlText w:val="%1."/></w:lvl></w:abstractNum>'
        '<w:num w:numId="1"><w:abstractNumId w:val="1"/></w:num></w:numbering>'
    )
    componentes = {
        "styles": ("styles.xml", "styles+xml", estilos),
        "numbering": ("numbering.xml", "numbering+xml", numeros),
    }
    secao = ""
    if cabecalho is not None:
        componentes["header"] = (
            "header1.xml", "header+xml", f'<w:hdr xmlns:w="{W}">{paragrafo(cabecalho)}</w:hdr>'
        )
        secao = '<w:headerReference w:type="default" r:id="header"/>'
    documento = f'<w:document xmlns:w="{W}" xmlns:r="{R}"><w:body>{corpo}<w:sectPr>{secao}</w:sectPr></w:body></w:document>'
    tipos = [
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        f'<Override PartName="/word/document.xml" ContentType="{MIME}document.main+xml"/>',
    ]
    rels = []
    if destino_link:
        rels.append(f'<Relationship Id="fonte" Type="{R}/hyperlink" Target="{destino_link}" TargetMode="External"/>')
    with zipfile.ZipFile(destino, "w", compression=zipfile.ZIP_DEFLATED) as pacote:
        for tipo, (nome, subtipo, xml) in componentes.items():
            tipos.append(f'<Override PartName="/word/{nome}" ContentType="{MIME}{subtipo}"/>')
            rels.append(f'<Relationship Id="{tipo}" Type="{R}/{tipo}" Target="{nome}"/>')
            pacote.writestr("word/" + nome, xml.encode())
        pacote.writestr("[Content_Types].xml", f'<Types xmlns="{TIPOS}">{"".join(tipos)}</Types>')
        pacote.writestr("_rels/.rels", f'<Relationships xmlns="{OPC}"><Relationship Id="doc" Type="{R}/officeDocument" Target="word/document.xml"/></Relationships>')
        pacote.writestr("word/_rels/document.xml.rels", f'<Relationships xmlns="{OPC}">{"".join(rels)}</Relationships>')
        pacote.writestr("word/document.xml", documento.encode())


class Ensaios(unittest.TestCase):
    verificador = ORIGEM
    modelo = RAIZ / "plugins/zaip-aios-free" / MODELO

    def setUp(self):
        pasta = tempfile.TemporaryDirectory(prefix="teste-pares-", dir=RAIZ)
        self.addCleanup(pasta.cleanup)
        self.projeto = Path(pasta.name)
        self.md = self.projeto / "vendas.md"
        self.word = self.md.with_suffix(".docx")
        nome = hashlib.sha256(self.md.name.encode()).hexdigest() + ".json"
        self.recibo = self.projeto / ".agents/zaip-free/pares" / nome

    def arquivos(self):
        return {p.relative_to(self.projeto): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in self.projeto.rglob("*") if p.is_file()}

    def executar(self, *args, sucesso=True):
        processo = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(self.verificador), *args],
            capture_output=True, cwd=self.projeto, encoding="utf-8", timeout=15,
        )
        self.assertEqual(processo.returncode == 0, sucesso, processo.stdout + processo.stderr)
        return json.loads(processo.stdout) if sucesso else None

    def conferir(self, word=False):
        return self.executar("conferir", self.word.name if word else self.md.name)

    def registrar(self, estado, *, editorial=False, sucesso=True):
        args = ["registrar", self.md.name, "--md", estado["sha256_md"],
                "--word", estado["sha256_word"], "--base", estado["base"]]
        if editorial:
            args.append("--revisao-editorial")
        return self.executar(*args, sucesso=sucesso)

    def montar(self, markdown, corpo, cabecalho=None):
        self.md.write_text(markdown, encoding="utf-8")
        gravar_word(self.word, corpo, cabecalho)

    def sem_registro(self, *, editorial=False):
        antes = self.arquivos()
        atual = self.conferir()
        self.registrar(atual, editorial=editorial, sucesso=False)
        self.assertEqual(self.arquivos(), antes, "Recusa ou leitura alterou o projeto")
        return atual["conteudo"]

    def test_prazo_unidade_responsavel_condicao_e_titulo(self):
        casos = [
            ("7 horas", "10 horas"),
            ("Até 7 dias úteis", "Até 7 horas úteis"),
            ("Responsável: Ana", "Responsável: Bia"),
            ("Publicar se autorizado", "Publicar se solicitado"),
        ]
        for md, word in casos:
            with self.subTest(md=md):
                self.montar(md, paragrafo(word))
                self.assertEqual(self.sem_registro(editorial=True), "divergente")
        self.montar("# Política interna\n\nSLA do time.", paragrafo("Política externa", "Heading1") + paragrafo("SLA do time."))
        self.assertEqual(self.sem_registro(), "divergente")

    def test_paragrafos_numerados_em_ordem(self):
        a = "Conferir a conta."
        b = "Enviar o pedido."
        self.montar("1. " + a + "\n2. " + b, paragrafo(a, numerado=True) + paragrafo(b, numerado=True))
        self.assertEqual(self.conferir()["conteudo"], "corresponde")
        self.montar("1. " + a + "\n2. " + b, paragrafo(b, numerado=True) + paragrafo(a, numerado=True))
        self.assertEqual(self.sem_registro(editorial=True), "divergente")

    def test_link_com_mesmo_rotulo_e_destino_distinto(self):
        fonte = "https://example.invalid/loja/colecao-a"
        self.md.write_text(f"[Coleção]({fonte})", encoding="utf-8")
        corpo = '<w:p><w:hyperlink r:id="fonte"><w:r><w:t>Coleção</w:t></w:r></w:hyperlink></w:p>'
        gravar_word(self.word, corpo, destino_link=fonte)
        self.assertEqual(self.conferir()["conteudo"], "corresponde")
        gravar_word(self.word, corpo, destino_link="https://example.invalid/loja/colecao-b")
        self.assertEqual(self.sem_registro(editorial=True), "divergente")

    def test_tabela_celulas_vazias_e_ordem(self):
        md = "| Região | Dono | Limite |\n|---|---|---|\n| Sul | Ana | |\n| Norte | Bia | 7 h |"
        cab = ["Região", "Dono", "Limite"]
        sul = ["Sul", "Ana", ""]
        norte = ["Norte", "Bia", "7 h"]
        self.montar(md, tabela([cab, sul, norte]))
        self.assertEqual(self.conferir()["conteudo"], "corresponde")
        for detalhe, linhas in [
            ("linhas invertidas", [cab, norte, sul]),
            ("células invertidas", [cab, sul, ["Bia", "Norte", "7 h"]]),
            ("célula vazia em outra coluna", [cab, ["Sul", "", "Ana"], norte]),
        ]:
            with self.subTest(detalhe=detalhe):
                self.montar(md, tabela(linhas))
                self.assertEqual(self.sem_registro(editorial=True), "divergente")

    def test_estrutura_igual_idempotencia_e_edicoes(self):
        cab = paragrafo("Prazos", "Heading1")
        self.montar("# Prazos\n\nRetorno em 7 horas.", cab + paragrafo("Retorno em 7 horas."))
        inicial = self.conferir()
        self.assertEqual(inicial["conteudo"], "corresponde")
        self.registrar(inicial)
        self.assertEqual(json.loads(self.recibo.read_bytes())["schema"], 2)
        antes = self.arquivos()
        self.assertEqual(set(antes), {Path(self.md.name), Path(self.word.name), self.recibo.relative_to(self.projeto)})
        atual = self.conferir(word=True)
        self.assertEqual(atual["estado"], "sem-alteracao-desde-revisao")
        self.registrar(atual)
        self.assertEqual(self.arquivos(), antes)
        self.registrar(inicial, sucesso=False)
        self.assertEqual(self.arquivos(), antes)

        gravar_word(self.word, cab + paragrafo("Retorno em 10 horas."))
        self.assertEqual(self.conferir()["estado"], "mudou-word")
        self.assertEqual(self.sem_registro(), "divergente")
        self.md.write_text("# Prazos\n\nRetorno em 10 horas.", encoding="utf-8")
        self.assertEqual(self.conferir()["conteudo"], "corresponde")
        novos = self.arquivos()
        self.registrar(atual, sucesso=False)
        self.assertEqual(self.arquivos(), novos)
        self.registrar(self.conferir())
        self.md.write_text("# Prazos\n\nRetorno em 12 horas.", encoding="utf-8")
        self.assertEqual(self.conferir()["estado"], "mudou-markdown")
        gravar_word(self.word, cab + paragrafo("Retorno em 14 horas."))
        self.assertEqual(self.conferir()["estado"], "ambos-mudaram")
        self.assertEqual(self.sem_registro(editorial=True), "divergente")

    def test_formatos_ausentes(self):
        self.assertEqual(self.conferir()["conteudo"], "incompleto")
        self.md.write_text("Vendas", encoding="utf-8")
        self.assertEqual(self.conferir()["estado"], "falta-word")
        self.md.unlink()
        gravar_word(self.word, paragrafo("Vendas"))
        self.assertEqual(self.conferir(word=True)["estado"], "falta-markdown")
        self.assertFalse(self.recibo.exists())
        self.md.write_text("Vendas", encoding="utf-8")
        self.word.write_bytes(b"copia incompleta")
        antes = self.arquivos()
        self.executar("conferir", self.word.name, sucesso=False)
        self.assertEqual(self.arquivos(), antes)

    def test_cabecalho_editorial_e_divergencia_no_corpo(self):
        self.montar("7 horas", paragrafo("7 horas"), "Material reservado à equipe")
        self.assertEqual(self.sem_registro(), "revisao-editorial")
        self.registrar(self.conferir(), editorial=True)
        self.assertEqual(json.loads(self.recibo.read_bytes())["conferencia"], "editorial")
        gravar_word(self.word, paragrafo("10 horas"), "Material reservado à equipe")
        self.assertEqual(self.sem_registro(editorial=True), "divergente")

    def test_estilo_riscado_utilizado_exige_leitura_editorial(self):
        texto = "Uso autorizado."
        run = '<w:r><w:rPr><w:rStyle w:val="Anterior"/></w:rPr><w:t>' + texto + "</w:t></w:r>"
        self.montar(texto, "<w:p>" + run + "</w:p>")
        self.assertEqual(self.sem_registro(), "revisao-editorial")

    def test_modelo_de_brandbook_distribuido(self):
        self.md.write_bytes(self.modelo.with_suffix(".md").read_bytes())
        self.word.write_bytes(self.modelo.with_suffix(".docx").read_bytes())
        resultado = self.conferir()
        self.assertIn(resultado["conteudo"], ("corresponde", "revisao-editorial"), resultado)
        if resultado["conteudo"] == "revisao-editorial":
            self.sem_registro()

    def test_recibo_legado_com_conteudo_divergente(self):
        self.montar("7 horas", paragrafo("10 horas"))
        self.recibo.parent.mkdir(parents=True)
        base = {"schema": 1, "md": self.md.name, "word": self.word.name,
                "sha256_md": hashlib.sha256(self.md.read_bytes()).hexdigest(),
                "sha256_word": hashlib.sha256(self.word.read_bytes()).hexdigest()}
        self.recibo.write_text(json.dumps(base), encoding="utf-8")
        self.assertEqual(self.conferir()["estado"], "base-legada-sem-alteracao")
        self.assertEqual(self.sem_registro(editorial=True), "divergente")
        self.md.write_text("10 horas", encoding="utf-8")
        self.registrar(self.conferir())
        self.assertEqual(json.loads(self.recibo.read_bytes())["schema"], 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pacote", type=Path, nargs="?")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=RAIZ, prefix="teste-cli-pares-") as tmp:
        if args.pacote:
            pasta = Path(tmp)
            with zipfile.ZipFile(args.pacote) as arquivo:
                for ext in (".md", ".docx"):
                    (pasta / MODELO.name).with_suffix(ext).write_bytes(
                        arquivo.read(MODELO.with_suffix(ext).as_posix())
                    )
                # Somente scripts-irmãos do utilitário e com nomes simples.
                prefixo = SCRIPT.rsplit("/", 1)[0] + "/"
                for nome in arquivo.namelist():
                    if nome.startswith(prefixo):
                        filho = nome[len(prefixo):]
                        if filho.endswith(".py") and filho[:-3].isidentifier():
                            (pasta / filho).write_bytes(arquivo.read(nome))
            Ensaios.verificador = pasta / Path(SCRIPT).name
            Ensaios.modelo = pasta / MODELO.name
        if not Ensaios.verificador.is_file():
            parser.error(f"Conferidor ausente em {args.pacote or ORIGEM}")
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(Ensaios)
        return unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
