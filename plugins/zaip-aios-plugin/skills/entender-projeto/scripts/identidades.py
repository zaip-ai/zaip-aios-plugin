"""Confira a identidade nativa no projeto sem executar os perfis."""
from hashlib import sha256
import tomllib
from task_queue import local


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_duplicates(root, agents):
    identities = {}
    for agent in agents:
        reserved = [agent["role"], agent["nickname"], agent["task_name"]]
        reserved.extend(value for value in agent["aliases"] if value.endswith("_zaip_agent"))
        for value in reserved:
            identities[value.casefold()] = agent["file"]
    config = local(root / ".codex/config.toml")
    if config.is_file():
        tables = tomllib.loads(config.read_text("utf-8-sig")).get("agents", {})
        require(isinstance(tables, dict), "Confira [agents] em .codex/config.toml.")
        for key in tables:
            target = identities.get(key.casefold())
            if target:
                raise ValueError(f"Possível sobreposição entre [agents.{key}] em .codex/config.toml "
                                 f"e .codex/agents/{target}. Confira o papel carregado pelo cliente.")
    folder = local(root / ".codex/agents", True)
    for path in folder.iterdir():
        if path.suffix.casefold() != ".toml":
            continue
        try:
            profile = tomllib.loads(local(path).read_text("utf-8-sig"))
        except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
            raise ValueError(f"Não foi possível conferir a identidade em {path.name}.") from exc
        values = profile.get("nickname_candidates", [])
        require(isinstance(values, list), f"Confira nickname_candidates em {path.name}.")
        for value in (profile.get("name"), *values):
            owner = identities.get(value.casefold()) if isinstance(value, str) else None
            if owner and path.name != owner:
                raise ValueError(f"Identidade duplicada ou deslocada em {path.name}. Confira {owner}.")


def check_selected(root, agents, roles, hashes):
    check_duplicates(root, agents)
    for agent in agents:
        if agent["role"] not in roles:
            continue
        key = ".codex/agents/" + agent["file"]
        raw = local(root / key).read_bytes()
        require(sha256(raw).hexdigest() == hashes.get(key), f"Perfil divergente em {key}. Confira o setup.")
        data = tomllib.loads(raw.decode("utf-8-sig"))
        require(data.get("name") == agent["role"] and data.get("nickname_candidates") == [agent["nickname"]],
                f"Identidade divergente em {key}. Confira o setup.")
