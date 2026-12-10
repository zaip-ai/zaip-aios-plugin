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


def registrar(raiz, plugin, uso, evidencia):
    plugin, uso, evidencia = map(campo, (plugin, uso, evidencia))
    if not (raiz / "AGENTS.md").is_file():
        raise ValueError("Indique a raiz do projeto que contém AGENTS.md.")
    pasta = raiz / ".agents/plugins"
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / "plugins_usados.md"
    modelo = Path(__file__).resolve().parents[1] / "assets/plugins_usados.md"
    trava = pasta / ".plugins_usados.lock"
    trava.touch(exist_ok=False)
    temporario = None
    try:
        original = (destino if destino.exists() else modelo).read_bytes().decode("utf-8")
        linhas = original.splitlines(keepends=True)
        inicio = next((i for i, linha in enumerate(linhas) if linha.strip() == "## Uso confirmado"), None)
        if inicio is None:
            raise ValueError("Seção de uso confirmado ausente. Confira o formato antes de editar.")
        indice = inicio + 1
        while indice < len(linhas) and not linhas[indice].strip():
            indice += 1
        if (indice + 1 >= len(linhas) or linhas[indice].strip() != "| Plugin | Para que foi usado | Evidência |"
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
        temporario.replace(destino)
        return "Registro salvo."
    finally:
        if temporario:
            temporario.unlink(missing_ok=True)
        trava.unlink()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--projeto", type=Path, required=True)
    cli.add_argument("--plugin", required=True)
    cli.add_argument("--uso", required=True)
    cli.add_argument("--evidencia", required=True)
    args = cli.parse_args()
    try:
        print(registrar(args.projeto, args.plugin, args.uso, args.evidencia))
    except (OSError, ValueError) as erro:
        cli.exit(1, f"Registro: {erro}\n")
