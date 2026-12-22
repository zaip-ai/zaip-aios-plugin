"""Diagnóstico em leitura da confiança registrada para a pasta do projeto."""
import os
from pathlib import Path, PureWindowsPath
import tomllib


_AVISOS = {
    "confiavel": "A configuração do usuário registra confiança nesta pasta. "
                 "Isso não comprova que a sessão carregou os perfis, especialmente se ignorar a configuração.",
    "nao_confiavel": "A pasta está marcada como não confiável. Verifique a origem e o conteúdo "
                     "antes de decidir se concede confiança no Codex.",
    "desconhecido": "Não foi possível confirmar a confiança desta pasta. Confira no Codex se a pasta "
                    "é segura e se a configuração do usuário está em uso.",
}


def _chave(path):
    # Não resolva os caminhos do TOML no disco. Podem apontar para compartilhamentos de rede.
    if os.name == "nt":
        path = str(PureWindowsPath(path))
        if path.lower().startswith("\\\\?\\unc\\"):
            path = "\\\\" + path[8:]
        elif path.startswith("\\\\?\\"):
            path = path[4:]
    return Path(path)


def _estado(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        return "desconhecido"
    home = os.environ.get("CODEX_HOME")
    base = Path(home) if home is not None else Path.home() / ".codex"
    if not base.is_absolute():
        return "desconhecido"
    config = base / "config.toml"
    if not config.is_file() or config.resolve() == (root / ".codex/config.toml").resolve():
        return "desconhecido"
    with config.open("rb") as stream:
        projects = tomllib.load(stream).get("projects")
    if not isinstance(projects, dict):
        return "desconhecido"
    target = _chave(root)
    matches = [entry for name, entry in projects.items() if _chave(name) == target]
    if len(matches) != 1 or not isinstance(matches[0], dict):
        return "desconhecido"
    level = matches[0].get("trust_level")
    if level == "trusted":
        return "confiavel"
    if level == "untrusted":
        return "nao_confiavel"
    return "desconhecido"


def diagnosticar(root, *, ignorar_config=False):
    """Passe ignorar_config=True se a chamada do Codex usar --ignore-user-config."""
    try:
        estado = "desconhecido" if ignorar_config else _estado(root)
    except (OSError, RuntimeError, ValueError, TypeError):
        estado = "desconhecido"
    return {
        "estado": estado,
        "orientacao": _AVISOS[estado] + " Após confirmar a confiança, abra uma nova conversa nesta "
                      "pasta e confira o apelido real retornado pelo Codex ao chamar um subagente.",
    }


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projeto", type=Path, default=Path.cwd())
    parser.add_argument("--ignorar-config", action="store_true")
    args = parser.parse_args()
    print(json.dumps(diagnosticar(args.projeto, ignorar_config=args.ignorar_config), ensure_ascii=False))
