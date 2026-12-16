"""Compõe edições independentes a partir de um roteiro curado. Sem rede."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from zipfile import ZipFile

from PIL import Image, ImageOps
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

CHAPTERS = ["Introdução e DNA da Marca", "Arquitetura da Marca", "Brand Design",
            "Aplicações da Marca", "Regras de Gestão da Marca"]
W, H = landscape(A4)
INK, PAPER = "#171B24", "#FFFFFF"
ARCHETYPES = ["Inocente", "Sábio", "Explorador", "Fora da Lei", "Mago", "Herói",
              "Amante", "Bobo da Corte", "Cara Comum", "Prestativo", "Governante", "Criador"]


def check(valid, message):
    if not valid:
        raise ValueError(message)


def fg(hexcolor):
    rgb = [int(hexcolor[i:i+2], 16) / 255 for i in (1, 3, 5)]
    linear = [n/12.92 if n <= .04045 else ((n+.055)/1.055)**2.4 for n in rgb]
    return "#000000" if sum(n*w for n, w in zip(linear, (.2126, .7152, .0722))) > .179 else PAPER


def asset(base, item, audience):
    check(isinstance(item["edicoes"], list) and audience in item["edicoes"], "Ativo sem liberação para " + audience)
    name = item["arquivo"]
    check(re.fullmatch(r"[\w.-]+\.(?:png|jpe?g)", name, re.I), "Use a imagem na pasta do roteiro.")
    path = (base / name).resolve(strict=True)
    check(path.parent == base, "Imagem fora do diretório.")
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == item["sha256"], "Ativo alterado. Confira a revisão.")
    with Image.open(BytesIO(raw)) as src:
        check(src.format in ("PNG", "JPEG") and src.width*src.height <= 50000000, "Imagem incompatível.")
        img = ImageOps.exif_transpose(src).convert("RGBA")
        img.info.clear()
        return img


def render(config, base, audience, path):
    pages = []
    for item in config["paginas"]:
        if audience not in item:
            continue
        body = item[audience]
        index = item["capitulo"]
        check(type(index) is int and 1 <= index <= 5, "Capítulo inválido")
        pages.append((index, body))
    check(list(dict.fromkeys(i for i, _ in pages)) == list(range(1, 6)) and
          pages == sorted(pages, key=lambda x: x[0]), "Confira os cinco capítulos de " + audience)
    c = Canvas(str(path), pagesize=(W, H), invariant=1, pageCompression=1)
    brand, version, color = config["marca"], config["versao"], config["cor"]
    check(re.fullmatch(r"#[0-9a-fA-F]{6}", color), "Cor inválida")
    logo = asset(base, config["logo"], audience)
    c.setTitle(f"{brand} | Brandbook {audience} {version}")
    c.setAuthor(brand)

    def block(x, y, width, height, shade):
        c.setFillColor(HexColor(shade))
        c.rect(x, y, width, height, fill=1, stroke=0)

    def text(x, y, value, size=12, shade=INK, bold=False, width=None, lines=1):
        face = "Helvetica-Bold" if bold else "Helvetica"
        width = width or W-42-x
        check(isinstance(value, str) and value.strip() and all(t.isprintable() or t=="\n" for t in value),
              "Texto vazio ou inválido")
        value.encode("cp1252")
        rows = []
        for paragraph in value.splitlines():
            row = ""
            for word in paragraph.split():
                check(stringWidth(word, face, size) <= width, "Palavra excede o espaço da página")
                trial = (row + " " + word).strip()
                if stringWidth(trial, face, size) > width:
                    rows.append(row)
                    row = word
                else:
                    row = trial
            rows.append(row)
        check(len(rows) <= lines, "Divida o texto em outra página: " + value[:45])
        c.setFillColor(HexColor(shade))
        c.setFont(face, size)
        for row in rows:
            c.drawString(x, y, row)
            y -= size*1.35
        return y

    def image(img, x, y, w, h):
        c.drawImage(ImageReader(img), x, y, w, h, preserveAspectRatio=True, mask="auto")

    def footer():
        block(42, 48, W-84, 1, "#D8DCE0")
        text(42, 26, "SUMÁRIO", 9, bold=True)
        c.linkRect("Voltar ao sumário", "indice0", (37, 18, 120, 40), thickness=0)
        text(150, 26, f"{brand}    /    {audience.upper()}    /    {version}", 9, width=W-250)
        text(W-75, 26, f"{c.getPageNumber():02}", 10, bold=True)
        c.showPage()

    block(0, 0, W, H, color)
    block(42, H-122, 186, 80, PAPER)
    image(logo, 54, H-110, 162, 56)
    text(42, 260, "Brandbook", 65, fg(color), True)
    cover = config.get("capas", {}).get(audience)
    if cover:
        photo = asset(base, cover, audience)
        image(ImageOps.fit(photo, (1040, 1600)), W-387, 0, 387, H)
    text(45, 195, brand, 27, fg(color), True, width=381 if cover else W-90, lines=2)
    text(45, 49, f"EDIÇÃO {audience.upper()}    /    {version}", 13, fg(color), True, width=381 if cover else W-90)
    c.showPage()
    step = 12
    sheets = math.ceil(len(pages)/step)
    for j in range(sheets):
        c.bookmarkPage(f"indice{j}")
        text(42, 520, "Sumário", 36, bold=True)
        text(W-135, 520, f"{j+1} / {sheets}", 12)
        for k, (idx, body) in enumerate(pages[j*step:(j+1)*step]):
            y = 464 - k*34
            number = k+j*step
            block(42, y-4, 6, 18, color)
            text(62, y, f"{idx:02}   {CHAPTERS[idx-1]}", 10, width=225)
            text(295, y, body["titulo"], 12, bold=True, width=W-410)
            text(W-81, y, str(2+sheets+number+idx))
            c.linkRect("Abrir", f"p{number}", (40, y-7, W-40, y+17), thickness=0)
        if j+1 < sheets:
            text(W-188, 68, "Próxima parte  >", 11, bold=True)
            c.linkRect("Continuar", f"indice{j+1}", (W-198, 58, W-42, 85), thickness=0)
        footer()

    previous = 0
    # O sumário soma uma abertura por capítulo antes da primeira página de conteúdo.
    for number, (idx, body) in enumerate(pages):
        key = f"p{number}"
        if idx != previous:
            chapter = f"cap{idx}"
            c.bookmarkPage(chapter)
            c.addOutlineEntry(CHAPTERS[idx-1], chapter, 0)
            block(0, 65, W, H-65, color)
            text(42, 483, f"{idx:02}   /   05", 15, fg(color), True)
            text(42, 302, CHAPTERS[idx-1], 52, fg(color), True, lines=2)
            footer()
            previous = idx
        c.bookmarkPage(key)
        c.addOutlineEntry(body["titulo"], key, 1)
        block(42, 518, 12, 36, color)
        text(70, 530, f"{idx:02}    /    {CHAPTERS[idx-1].upper()}", 11, bold=True)
        image(logo, W-165, 512, 120, 48)
        mode = body.get("layout", "texto")
        check(mode in ("texto", "retrato", "galeria", "paleta", "roda", "acesso"), "Layout desconhecido")
        narrow = mode in ("roda", "retrato", "acesso")
        xwidth = 335 if narrow else W-84
        y = text(42, 447, body["titulo"], 29, bold=True, width=xwidth, lines=2)
        if mode != "galeria":
            y = text(42, y-14, body["texto"], 15, width=xwidth, lines=15)
            check(y >= (205 if mode=="paleta" else 58), "Texto excede o bloco")
        if mode in ("galeria", "retrato"):
            photo = asset(base, body["imagem"], audience)
            if mode == "galeria":
                image(photo, 42, 64, W-84, y-66)
            else:
                image(photo, 408, 64, W-450, 414)
        elif mode == "paleta":
            colors = body["cores"]
            check(1 <= len(colors) <= 6, "Use de uma a seis cores por página")
            w = (W-84)/len(colors)
            for j, shade in enumerate(colors):
                check(re.fullmatch(r"#[0-9a-fA-F]{6}", shade), "Cor inválida")
                block(42+j*w, 79, w, 112, shade)
                text(54+j*w, 94, shade.upper(), 12, fg(shade), True)
        elif mode == "roda":
            weights = body["arquetipos"]
            check(weights and set(weights) <= set(ARCHETYPES), "Confira os arquétipos")
            check(all(n is None for n in weights.values()) or
                  (all(type(n) in (int,float) and 0 < n <= 100 for n in weights.values())
                   and math.isclose(sum(weights.values()), 100)), "Pesos devem somar 100 ou ser todos nulos")
            for j, label in enumerate(ARCHETYPES):
                angle = 90-j*30
                shade = color if label in weights else "#EDF0F3"
                c.setFillColor(HexColor(shade))
                c.setStrokeColor(HexColor(PAPER))
                c.wedge(405, 78, 799, 472, angle-15, 30, fill=1)
                rad = math.radians(angle)
                c.saveState()
                c.translate(602+141*math.cos(rad), 275+141*math.sin(rad))
                c.rotate(angle if -90 <= angle <= 90 else angle+180)
                c.setFillColor(HexColor(fg(shade)))
                c.setFont("Helvetica-Bold", 10)
                c.drawCentredString(0, 0, label)
                if weights.get(label):
                    c.drawCentredString(0, -14, str(weights[label])+"%")
                c.restoreState()
            c.setFillColor(HexColor(PAPER))
            c.circle(602, 275, 80, fill=1, stroke=0)
            image(logo, 545, 246, 114, 58)
        elif mode == "acesso":
            import qrcode
            url = body["url"]
            parts = urlsplit(url)
            check(parts.scheme == "https" and parts.hostname and not parts.username and not parts.password
                  and not any(ch.isspace() for ch in url) and body.get("verificado") is True,
                  "Use um endereço HTTPS verificado para esta edição")
            image(qrcode.make(url).convert("RGB"), 452, 174, 282, 282)
            text(465, 142, body["rotulo"], 13, bold=True, width=288)
            c.linkURL(url, (447, 124, 740, 460), relative=0, thickness=0)
        footer()
    c.save()
    pdf = PdfReader(path, strict=True)
    check(len(pdf.pages) == 1+sheets+len(pages)+len(CHAPTERS), "Paginação divergente")
    for i, page in enumerate(pdf.pages):
        if i:
            check(page.get("/Annots"), "Página sem navegação")
        for ref in page.get("/Annots", []):
            link = ref.get_object()
            if "/Dest" in link:
                check(link["/Dest"][0].get_object().get("/Type")=="/Page", "Destino inválido")
    return len(pdf.pages)


def build(plan, output):
    plan = Path(plan).resolve(strict=True)
    config = json.loads(plan.read_bytes())
    proof = config["aprovacao"]
    check(proof["registro"].strip() and proof["responsavel"].strip(), "Confirme a aprovação do Word")
    word = (plan.parent / proof["word"]).resolve(strict=True)
    check(word.parent == plan.parent and word.suffix.lower()==".docx", "Use o Word local")
    raw = word.read_bytes()
    check(sha256(raw).hexdigest() == proof["sha256"], "O Word mudou após a aprovação")
    with ZipFile(BytesIO(raw)) as doc:
        check("word/document.xml" in doc.namelist() and doc.testzip() is None, "Word inválido")
    output = Path(output)
    check(not output.exists() and output.parent.is_dir(), "Escolha uma pasta nova")
    result = {}
    with TemporaryDirectory(dir=output.parent) as folder:
        for audience in ("interna", "externa"):
            path = Path(folder) / f"Brandbook-{audience}.pdf"
            result[audience] = render(config, plan.parent, audience, path)
        output.mkdir()
        for path in Path(folder).glob("*.pdf"):
            with (output / path.name).open("xb") as target:
                target.write(path.read_bytes())
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roteiro", type=Path)
    parser.add_argument("destino", type=Path)
    args = parser.parse_args()
    print(json.dumps(build(args.roteiro, args.destino)))
