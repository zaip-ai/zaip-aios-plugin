"""Configura no projeto todos os perfis da distribuição."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import stat
import sys
import unicodedata

try:
    import tomllib
except ModuleNotFoundError:
    sys.exit("O utilitário opcional requer Python 3.11 ou mais recente. Use a cópia local dos modelos descrita na skill.")


ASSETS = Path(__file__).resolve().parents[1] / "assets"
SQUADS = ASSETS / "manual" / "tribos"
LEGACY = ASSETS / "manual" / "squads"
TRIBOS = ("gestao", "growth", "operacoes", "produto", "tecnologia")
SQUADS_RENOMEADOS = {
    "squad-growth-cro-tracking": "squad-produto-retencao",
    "squad-produto-cro-tracking": "squad-produto-retencao",
    "squad-tecnologia-qualidade": "squad-operacoes-qualidade",
}
MEMBRO = re.compile(r"^- \[([A-Za-z]+) · [^\]]+\]\(\.\./agentes/([a-z0-9-]+)\.md\)(?: \*\*Principal\*\*)?$")


def normalizar_squads(escolhas):
    return sorted({SQUADS_RENOMEADOS.get(squad, squad) for squad in escolhas})


def apelido_codex(nome_cargo):
    conectivos = {"ao", "da", "das", "de", "do", "dos", "e", "em"}
    palavras = [p if p in conectivos or p.isupper() else p.capitalize() for p in nome_cargo.split()]
    return " ".join([*palavras, "Zaip Agent"])


def carregar_modelos():
    catalogo = json.loads((ASSETS / "organograma.json").read_bytes())
    agentes = {a["id"]: a for a in catalogo["agents"]}
    squads = {s["id"] for s in catalogo["squads"]}
    if len(agentes) != 42 or len(squads) != 20 or squads != {p.stem for p in SQUADS.glob("squad-*.md")}:
        raise ValueError("Catálogo incompleto de agentes ou squads.")
    modelos = []
    lotacoes = set()
    for squad in sorted(squads):
        ficha = (SQUADS / (squad + ".md")).read_text(encoding="utf8")
        linhas = ficha.partition("\n## Composição do catálogo\n")[2].split("\n## ", 1)[0].strip().splitlines()
        for linha in linhas:
            membro = MEMBRO.fullmatch(linha)
            if not membro or membro[2] not in agentes or membro[2] in lotacoes:
                raise ValueError(f"Composição de squad inválida: {squad}")
            a = agentes[membro[2]]
            if a["squad"] != squad or a["name"] != membro[1]:
                raise ValueError(f"Lotação divergente: {a['id']}")
            lotacoes.add(a["id"])
            nome_cargo = unicodedata.normalize("NFKD", a["name"] + " " + a["title"]).encode("ascii", "ignore").decode()
            slug = re.sub(r"[^a-z0-9]+", "-", nome_cargo.lower()).strip("-")
            if (a["file"] != slug + ".toml" or a["nickname"] != apelido_codex(nome_cargo)
                    or a["task_name"] != slug.replace("-", "_") + "_zaip_agent"):
                raise ValueError(f"Nome e cargo divergentes no catálogo: {a['id']}")
            dados = (ASSETS / "subagentes" / a["file"]).read_bytes()
            modelo = tomllib.loads(dados.decode("utf8"))
            if modelo["name"] != a["role"] or modelo["nickname_candidates"] != [a["nickname"]]:
                raise ValueError(f"Identidade incorreta: {a['id']}")
            modelos.append((a["file"], dados, modelo))
    if lotacoes != agentes.keys() or {p.name for p in (ASSETS / "subagentes").glob("*.toml")} != {f for f, _, _ in modelos}:
        raise ValueError("Modelos e lotações divergentes.")
    return modelos


def tipo_local(caminho):
    try:
        info = caminho.lstat()
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Caminho indireto preservado: {caminho}")
    return info.st_mode


def perfil_local(pasta, ficha, dados_esperados, hashes, modelo_original):
    destinos = {ficha["file"], *ficha["previous_files"]}
    apelidos = {a.casefold() for a in ficha["aliases"] if a.endswith("_zaip_agent")}
    identidades = {ficha["role"].casefold(), ficha["nickname"].casefold(), *apelidos}
    encontrados = []
    for caminho in pasta.iterdir():
        if caminho.suffix.lower() != ".toml":
            continue
        mesmo_arquivo = caminho.name.casefold() in destinos
        modo = tipo_local(caminho)
        if modo is None:
            continue
        if not stat.S_ISREG(modo):
            if mesmo_arquivo:
                raise ValueError(f"O destino {caminho.name} não é um arquivo regular.")
            continue
        try:
            dados = caminho.read_bytes()
            texto = dados.decode("utf-8-sig").replace("\r\n", "\n")
            atual = tomllib.loads(texto)
        except (UnicodeDecodeError, tomllib.TOMLDecodeError):
            if mesmo_arquivo:
                raise ValueError(f"O arquivo existente {caminho.name} não pôde ser interpretado.")
            continue
        nome = atual.get("name")
        candidatos = atual.get("nickname_candidates", [])
        mesmo_nome = isinstance(nome, str) and nome.casefold() in identidades
        mesmo_apelido = isinstance(candidatos, list) and any(
            isinstance(valor, str) and valor.casefold() in identidades for valor in candidatos
        )
        if mesmo_arquivo or mesmo_nome or mesmo_apelido:
            # Formato de identidades anterior ao papel técnico estável.
            legado = isinstance(nome, str) and nome in apelidos and texto == (
                f'name = "{nome}"\nnickname_candidates = ["{nome.replace("_", " ").capitalize()}"]\n'
                + modelo_original)
            gerenciado = mesmo_arquivo and mesmo_nome and sha256(dados).hexdigest() in hashes
            if texto != dados_esperados.decode("utf8").replace("\r\n", "\n") and not (gerenciado or legado):
                raise ValueError(f"O perfil local em {caminho.name} usa esta identidade ou destino com outra configuração.")
            encontrados.append((caminho, dados))
    if len(encontrados) > 1:
        raise ValueError(f"A identidade aparece em mais de um perfil: {', '.join(c.name for c, _ in encontrados)}")
    return encontrados[0] if encontrados else (None, None)


def main():
    disponiveis = sorted(p.stem for p in SQUADS.glob("squad-*.md"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projeto", required=True, type=Path)
    parser.add_argument("squads", nargs="+", choices=[*disponiveis, *SQUADS_RENOMEADOS, *(p.stem for p in LEGACY.glob("squad-*.md")), "todos"])
    args = parser.parse_args()
    # Compatibilidade com o comando anterior e o formato de seu relatório.
    sys.dont_write_bytecode = True
    from preparar_projeto import setup
    try:
        result = setup(args.projeto, {})
    except (OSError, ValueError) as exc:
        print(json.dumps({"erro": str(exc)}, ensure_ascii=True))
        return 1
    report = result["perfis"]
    if result["pendencias"]:
        report["erro"] = "; ".join(result["pendencias"])
    print(json.dumps(report, ensure_ascii=True))
    return int(bool(result["perfis_pendentes"] or result["pendencias"]))


if __name__ == "__main__":
    sys.exit(main())
