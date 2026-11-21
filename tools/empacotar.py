"""Gera o ZIP do mantenedor e confere uma extração limpa. Usa a biblioteca padrão."""

import hashlib
import json
import re
import stat
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import manual


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "plugins" / "zaip-aios-free"
SKILLS = sorted({"entender-projeto", "coordenar-trabalho", *manual.ROTAS})
BRAND_KEYS = ("composerIcon", "composerIconDark", "logo", "logoDark")


def arquivos_de_marca():
    manifest = json.loads((SOURCE / "plugin.json").read_text(encoding="utf-8"))
    interface = manifest["extensions"]["com.openai"]["interface"]
    refs = {interface[key] for key in BRAND_KEYS}
    if any(not re.fullmatch(r"\./assets/[A-Za-z0-9_-]+\.png", ref) for ref in refs):
        raise ValueError("Esperado um PNG local sob ./assets/ para cada arte desta edição")
    return {ref[2:] for ref in refs}


FILES = sorted([
    "plugin.json", *arquivos_de_marca(),
    *(f"skills/{name}/SKILL.md" for name in SKILLS),
    "skills/entender-projeto/assets/agents-free.md",
    "skills/entender-projeto/assets/projeto.md",
    "skills/entender-projeto/assets/regras.md",
    "skills/entender-projeto/assets/empresa.md",
    "skills/entender-projeto/assets/canais.md",
    *(f"{manual.ONBOARDING}/assets/memoria/{area}/memoria.md" for area in manual.MEMORIAS),
    manual.MODELO_WORD,
    f"{manual.ONBOARDING}/scripts/configurar_squads.py",
    "skills/sincronizar-documentos/scripts/estado_par.py",
    *(f"{manual.AUTORIA}/{nome}" for nome in (*manual.KIT_BASE, *manual.EXEMPLOS)),
    *(arquivo for arquivo, _ in manual.perfis_de_atuacao(SOURCE)),
    *(f"{manual.MANUAL}/{doc}" for doc in manual.documentos()),
    *(destino for _, destino in manual.copias()),
    "skills/criar-plano-anual-growth/assets/ano-trimestres-meses.md",
    "skills/criar-plano-de-marketing/assets/plano-de-canais.md",
    "skills/criar-plano-de-vendas/assets/meta-e-carteira.md",
    "skills/planejar-mudanca/assets/spec-curta.md",
    "skills/criar-api-http/assets/exemplo-openapi.json",
    "skills/criar-mcp-local/assets/dialogo-stdio.md",
])


def verificar_fontes():
    arquivos = set()
    for path in SOURCE.rglob("*"):
        if path.is_symlink() or getattr(path.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f"Referência externa ou indireta nas fontes: {path}")
        if path.is_file():
            arquivos.add(path.relative_to(SOURCE).as_posix())
    # Preserve variantes de marca do mantenedor sem distribuí-las por acidente.
    artes_opcionais = {p.relative_to(SOURCE).as_posix() for p in (SOURCE / "assets").glob("*.png")}
    arquivos -= artes_opcionais - set(FILES)
    if arquivos != set(FILES):
        raise ValueError(f"Inventário divergente: {sorted(arquivos ^ set(FILES))}")


def verificar_modelo_brandbook(destino):
    """Detecta edições isoladas em um dos dois formatos do modelo distribuído."""
    pasta = destino / manual.MODELO_WORD
    linhas = pasta.with_suffix(".md").read_text(encoding="utf-8").splitlines()
    esperado = [re.sub(r"^#{1,6} ", "", linha) for linha in linhas if linha.strip()]
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with zipfile.ZipFile(pasta) as word:
        raiz = ET.fromstring(word.read("word/document.xml"))
    paragrafos = raiz.findall("./w:body//w:p", ns)
    encontrado = ["".join(t.text or "" for t in p.findall(".//w:t", ns)) for p in paragrafos]
    if encontrado != esperado:
        raise ValueError("Sincronize o conteúdo do modelo Brandbook em Word e Markdown")


def verificar_extracao(pacote, destino):
    with zipfile.ZipFile(pacote) as archive:
        if archive.namelist() != FILES or archive.testzip() is not None:
            raise ValueError("Inventário ou integridade do ZIP inválidos")
        archive.extractall(destino)
    for name in FILES:
        if (SOURCE / name).read_bytes() != (destino / name).read_bytes():
            raise ValueError(f"Arquivo extraído difere da fonte: {name}")
    manifest = json.loads((destino / "plugin.json").read_text(encoding="utf-8"))
    ext = manifest["extensions"]["com.openai"]
    for ref in [ext["onboardingSkill"], *(ext["interface"][key] for key in ("composerIcon", "composerIconDark", "logo", "logoDark"))]:
        if not ref.startswith("./") or ref[2:] not in FILES:
            raise ValueError(f"Referência inválida no manifesto: {ref}")
    for origem, copia in manual.copias():
        if (destino / origem).read_bytes() != (destino / copia).read_bytes():
            raise ValueError(f"Referência desatualizada: {copia}. Rode python tools/manual.py")
    for arquivo, esperado in manual.perfis_de_atuacao(destino):
        if (destino / arquivo).read_bytes() != esperado:
            raise ValueError(f"Recurso do especialista diverge da ficha canônica: {arquivo}")
    for name in FILES:
        if not name.endswith(".md"):
            continue
        path = destino / name
        raiz_skill = destino / "skills" / Path(name).parts[1]
        for ref in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            alvo = (path.parent / ref).resolve()
            if not ref.startswith(("./", "../")) or not alvo.is_relative_to(raiz_skill.resolve()) or not alvo.is_file():
                raise ValueError(f"Referência inválida em {name}: {ref}")
    verificar_modelo_brandbook(destino)
    for criar, atualizar in manual.PARES.items():
        for origem, alvo in ((criar, atualizar), (atualizar, criar)):
            corpo = (destino / "skills" / origem / "SKILL.md").read_text(encoding="utf-8")
            if f"`{alvo}`" not in corpo:
                raise ValueError(f"Passagem ausente de {origem} para {alvo}")


def main():
    verificar_fontes()
    manifest = json.loads((SOURCE / "plugin.json").read_text(encoding="utf-8"))
    destino = ROOT / "dist" / f"{manifest['name']}-{manifest['version']}.zip"
    destino.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        temporario = Path(temp) / "pacote.zip"
        with zipfile.ZipFile(temporario, "w") as archive:
            for name in FILES:
                entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = (stat.S_IFREG | 0o644) << 16
                archive.writestr(entry, (SOURCE / name).read_bytes(), zipfile.ZIP_DEFLATED, 9)
        verificar_extracao(temporario, Path(temp) / "extraido")
        temporario.replace(destino)
    print(f"{destino}\n{len(FILES)} arquivos, {destino.stat().st_size} bytes")
    print(f"SHA-256 {hashlib.sha256(destino.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
