"""Registra um uso confirmado no inventário Markdown do projeto indicado."""
import argparse
from pathlib import Path
import re
from tempfile import NamedTemporaryFile


def campo(valor):
    valor = valor.strip()
    if not valor or any(caractere in valor for caractere in "\r\n|"):
        raise ValueError("Informe um campo não vazio, em uma linha e sem barra vertical.")
    return valor


def registrar(raiz, plugin, uso, evidencia, recomendar=False):
    plugin, uso, evidencia = map(campo, (plugin, uso, evidencia))
    if not (raiz / "AGENTS.md").is_file():
        raise ValueError("Indique a raiz do projeto que contém AGENTS.md.")
    pasta = raiz / ".agents/plugins"
    if plugin.casefold() == "conector do github":
        plugin = "GitHub"
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / "project-plugins.md"
    modelo = Path(__file__).resolve().parents[1] / "assets/project-plugins.md"
    trava = pasta / ".plugins_usados.lock"
    trava.touch(exist_ok=False)
    temporario = None
    try:
        original = (destino if destino.exists() else modelo).read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in original else "\n"
        titulo = "## Recomendações do projeto" if recomendar else "## Uso confirmado"
        cabecalho = "| Plugin | Finalidade | Prioridade |" if recomendar else "| Plugin | Para que foi usado | Evidência |"
        linhas = original.splitlines(keepends=True)
        if recomendar and not any(line.strip() == titulo for line in linhas):
            linhas.extend([nl, titulo + nl, nl, cabecalho + nl, "| --- | --- | --- |" + nl])
        inicio = next((i for i, linha in enumerate(linhas) if linha.strip() == titulo), None)
        if inicio is None:
            raise ValueError("Seção de uso confirmado ausente. Confira o formato antes de editar.")
        indice = inicio + 1
        while indice < len(linhas) and not linhas[indice].strip():
            indice += 1
        if (indice + 1 >= len(linhas) or linhas[indice].strip() != cabecalho
                or not re.fullmatch(r"\|(?:\s*:?-{3,}:?\s*\|){3}", linhas[indice+1].strip())):
            raise ValueError("Cabeçalho de tabela personalizado. Preserve-o e atualize a linha manualmente.")
        indice += 2
        nl = "\r\n" if "\r\n" in original else "\n"
        while indice < len(linhas) and linhas[indice].lstrip().startswith("|"):
            dados = [c.strip() for c in linhas[indice].strip().strip("|").split("|")]
            if len(dados) != 3:
                raise ValueError("Linha com formato personalizado. Atualize-a manualmente.")
            if dados[0].casefold() == plugin.casefold():
                novos = [dados[0]]
                for atual, novo in zip(dados[1:], (uso, evidencia)):
                    novos.append(atual if novo in atual.split("<br>") else atual + "<br>" + novo)
                if recomendar:
                    novos = [dados[0], uso, evidencia]
                if novos == dados:
                    return "Registro já existente."
                linhas[indice] = "| " + " | ".join(novos) + " |" + nl
                break
            indice += 1
        else:
            if not linhas[indice-1].endswith("\n"):
                linhas[indice-1] += nl
            linhas.insert(indice, f"| {plugin} | {uso} | {evidencia} |{nl}")
        with NamedTemporaryFile(dir=pasta, delete=False) as arquivo:
            temporario = Path(arquivo.name)
            arquivo.write("".join(linhas).encode("utf-8"))
        if (destino if destino.exists() else modelo).read_bytes() != original.encode():
            raise ValueError("Registro alterado durante a operação. Releia a lista.")
        temporario.replace(destino)
        if destino.read_bytes() != "".join(linhas).encode():
            raise ValueError("Gravação não confirmada.")
        return "Registro salvo."
    finally:
        if temporario:
            temporario.unlink(missing_ok=True)
        trava.unlink()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--projeto", type=Path, required=True)
    cli.add_argument("--plugin", required=True)
    modo = cli.add_mutually_exclusive_group(required=True)
    modo.add_argument("--uso")
    modo.add_argument("--recomendar")
    cli.add_argument("--prioridade", choices=("Essencial", "Recomendado", "Opcional"))
    cli.add_argument("--evidencia")
    args = cli.parse_args()
    try:
        if args.recomendar is not None:
            if args.evidencia is not None:
                cli.error("--evidencia pertence a --uso.")
            print(registrar(args.projeto, args.plugin, args.recomendar, args.prioridade or "Recomendado", True))
        else:
            if not args.evidencia or args.prioridade:
                cli.error("--uso exige --evidencia e não recebe --prioridade.")
            print(registrar(args.projeto, args.plugin, args.uso, args.evidencia))
    except (OSError, ValueError) as erro:
        cli.exit(1, f"Registro: {erro}\n")
