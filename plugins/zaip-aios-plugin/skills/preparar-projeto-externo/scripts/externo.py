"""Fluxo local conservador para recortes de texto. Não executa a entrega."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import runpy
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory


LIMIT = 2 * 1024 * 1024
PRIVATE = re.compile(
    r"(?i)-----BEGIN [^-]*PRIVATE KEY|(?:gh[pousr]_|sk-|AKIA)[\w-]{10,}|"
    r"(?:senha|password|passwd|secret|token|api[_-]?key|authorization)['\"]?\s*[:=]\s*\S|"
    r"bearer\s+\S+|@[\w.-]{1,253}\.\w+|://[^/\s]{1,128}:[^/\s]{1,256}@|"
    r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b|(?:\b[a-z]:[\\/]|/(?:home|Users)/)|"
    r"(?:\.local|\.agents|\.codex|\.ssh|\.git)[\\/]|(?:localhost|\.internal)\b"
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True).encode("ascii")


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "Chave duplicada no JSON.")
    return dict(pairs)


def git(repo, *args, data=None, index=None):
    # Somente repositório interno confiável ou repositório novo criado nesta chamada.
    env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "TEMP", "TMP") if k in os.environ}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_TERMINAL_PROMPT="0", GIT_NO_REPLACE_OBJECTS="1", GIT_OPTIONAL_LOCKS="0",
               GIT_AUTHOR_NAME="Projeto", GIT_COMMITTER_NAME="Projeto",
               GIT_AUTHOR_EMAIL="projeto@example.invalid", GIT_COMMITTER_EMAIL="projeto@example.invalid")
    if index:
        env["GIT_INDEX_FILE"] = str(index)
    result = subprocess.run(["git", "-c", "core.hooksPath=" + os.devnull, "-c", "gc.auto=0",
                             "-c", "core.fsmonitor=false", *args], cwd=repo, env=env,
                            input=data or b"", capture_output=True, timeout=45)
    require(result.returncode == 0, "Falha no Git local. Confira revisão, objetos e branch de destino.")
    return result.stdout


def oid(repo, *args, **kwargs):
    return git(repo, *args, **kwargs).strip().decode("ascii")


def safe_name(name):
    require(isinstance(name, str) and len(name) <= 200, "Caminho inválido.")
    for part in name.split("/"):
        require(re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", part) and not part.endswith(".")
                and not re.match(r"(?i)^(?:con|prn|aux|nul|com\d|lpt\d|node_modules|__pycache__|"
                                 r"memories|memory|secrets?|credentials|id_rsa|id_ed25519)(?:\.|$)", part),
                "Caminho privado ou ambíguo.")
    require(not re.search(r"(?i)\.(?:env|key|pem|crt|log|db|sqlite|bak|pfx|zip|tar|gz|sql)$", name),
            "Formato não permitido.")


def screen(data, name):
    require(len(data) <= LIMIT and b"\0" not in data, "Arquivo binário ou grande demais.")
    require(not PRIVATE.search(data.decode("utf8")), f"Possível dado privado em {name}. Revise internamente.")


def blobs(repo, rev, names):
    listing = git(repo, "ls-tree", "-lz", rev, "--", *names)
    entries = {}
    for line in listing.split(b"\0")[:-1]:
        info, path = line.split(b"\t", 1)
        mode, kind, key, size = info.split()
        require(mode == b"100644" and kind == b"blob" and int(size) <= LIMIT,
                "Esperado texto regular sem permissão de execução, até 2 MiB.")
        entries[path.decode()] = (key, int(size))
    require(set(names) == entries.keys() and sum(size for _, size in entries.values()) <= 30 * 1024 ** 2,
            "Arquivo ausente ou recorte acima de 30 MiB.")
    raw = git(repo, "cat-file", "--batch", data=b"".join(k + b"\n" for k, _ in entries.values()))
    pos = 0
    result = {}
    for name, (key, size) in entries.items():
        header = key + b" blob " + str(size).encode() + b"\n"
        require(raw.startswith(header, pos), "Objeto divergente.")
        pos += len(header)
        result[name] = raw[pos:pos + size]
        pos += size + 1
    require(pos == len(raw), "Leitura de objetos incompleta.")
    return result


def regular(path):
    info = path.lstat()
    require(not stat.S_ISLNK(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 1024,
            "Link ou ponto de junção bloqueado.")
    if stat.S_ISDIR(info.st_mode):
        return False
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= LIMIT,
            "Arquivo especial, compartilhado ou grande demais.")
    return True


def snapshot(root, *, skip_git=False, expected=None, optional=(), metadata=False):
    files = {}
    seen = set()
    size = 0
    allowed = set(expected).union(optional) if expected is not None else None

    def walk(folder):
        nonlocal size
        for path in folder.iterdir():
            name = path.relative_to(root).as_posix()
            file = regular(path)
            if skip_git and name == ".git" and not file:
                continue
            require(name.lower() not in seen and len(seen) < 4096 and name.count("/") < 32,
                    "Colisão ou excesso de entradas.")
            seen.add(name.lower())
            if allowed is not None:
                require(name in allowed if file else any(k.startswith(name + "/") for k in allowed),
                        "Histórico ou metadados alterados." if metadata else "Entrada fora do escopo.")
            if file:
                size += path.stat().st_size
                require(size <= (32 if metadata else 30) * 1024 ** 2, "Volume total excedido.")
                if not metadata and os.name != "nt":
                    require(not path.stat().st_mode & 0o111, "Permissão executável inesperada.")
                files[name] = path.read_bytes()
            else:
                if metadata:
                    files[name + "/"] = b""
                walk(path)
    require(not regular(root), "Esperada uma pasta.")
    walk(root)
    if expected is not None:
        require(expected.keys() <= files.keys(), "Entrega incompleta.")
        if not metadata:
            for name, data in files.items():
                screen(data, name)
    return files


def hashes(files):
    return {name: digest(value) for name, value in files.items()}


def commit(repo, files, parent=None):
    with TemporaryDirectory() as folder:
        index = Path(folder) / "index"
        git(repo, "read-tree", parent or "--empty", index=index)
        lines = []
        for name, data in files.items():
            key = oid(repo, "hash-object", "-w", "--stdin", data=data)
            lines.append(f"100644 {key}\t{name}\n")
        git(repo, "update-index", "--index-info", data="".join(lines).encode(), index=index)
        tree = oid(repo, "write-tree", index=index)
        parents = ["-p", parent] if parent else []
        return oid(repo, "commit-tree", tree, *parents, "-m", "Integracao revisada" if parent else "Base")


def verify_mapping(names):
    # Um caminho não pode ser arquivo e pasta, nem ter duas grafias no mesmo plano.
    normalized = {}
    for name in names:
        safe_name(name)
        parts = name.split("/")
        require(len(parts) <= 32, "Reduza a profundidade do recorte.")
        for i in range(1, len(parts) + 1):
            prefix = "/".join(parts[:i])
            key = prefix.casefold()
            directory = i < len(parts)
            if key in normalized:
                require(directory and normalized[key] == (prefix, True), "Mapa de caminhos ambíguo.")
            normalized[key] = prefix, directory


def require_vacant(repo, revision, names, base=None):
    """Detecta colisões inclusive em índices divergentes e caminhos ignorados."""
    if not names:
        return
    message = "Conflito no destino de arquivo novo. Confira revisão, índice e pasta local."
    prefixes = set()
    for name in names:
        parts = name.split("/")
        prefixes.update("/".join(parts[:i]) for i in range(1, len(parts) + 1))
    expected = {p.casefold(): p for p in prefixes}
    parents = set()
    # Listar folhas também detecta symlinks e submódulos em lugar de diretórios.
    revisions = [base, revision] if base and base != revision else [revision]
    listings = [("ls-tree", "-rz", "--name-only", rev) for rev in revisions]
    for args in [*listings, ("ls-files", "-z")]:
        present = set()
        for raw in git(repo, *args).split(b"\0"):
            parts = raw.decode("utf8", "surrogateescape").split("/")
            for i in range(1, len(parts) + 1):
                prefix = "/".join(parts[:i])
                wanted = expected.get(prefix.casefold())
                if wanted is None:
                    break
                require(prefix == wanted and prefix not in names and i < len(parts), message)
                present.add(prefix)
        require(parents <= present, message)
        parents = present
    for name in names:
        folder = repo
        for part in name.split("/"):
            matches = [p for p in folder.iterdir() if p.name.casefold() == part.casefold()]
            folder /= part
            if not matches:
                require(folder.relative_to(repo).as_posix() not in parents, message)
                break
            require(len(matches) == 1 and matches[0].name == part and not regular(folder)
                    and folder != repo / name and not (folder / ".git").exists(), message)


def profile():
    return runpy.run_path(str(Path(__file__).with_name("perfil.py")))


def check_profile(files, spec):
    if spec.get("modulo"):
        profile()["check"](files, spec)
    elif any(re.search(r"(?i)\.[cm]?[jt]sx?$", name) for name in (
            *files, *spec["editaveis"].values(), *spec["apoio"].values(), *spec.get("novos", {}).values())):
        profile()["check_legacy"](files, spec)


def prepare(repo, root, record, plan, modulo=None):
    require(not record.exists() and not root.exists() and not root.is_symlink(), "Caso ou destino ocupado.")
    revision = oid(repo, "rev-parse", "HEAD")
    spec = json.loads(plan.read_bytes(), object_pairs_hook=unique) if plan else None
    require(plan is None or isinstance(spec, dict), "Plano inválido.")
    if modulo is not None:
        require(re.fullmatch(r"modules/[a-z0-9]+(?:-[a-z0-9]+)*/module\.json", modulo), "Módulo inválido.")
        spec = profile()["authorize"](repo, revision, modulo, spec)
    require(isinstance(spec, dict) and set(spec) - {"novos"} == {"editaveis", "apoio"}
            and all(isinstance(v, dict) for v in spec.values())
            and (spec["editaveis"] or spec.get("novos")) and {"BRIEFING.md", "AGENTS.md"} <= spec["apoio"].keys(),
            "Confira editáveis, apoio, briefing e instruções.")
    require(sum(map(len, spec.values())) <= 128, "Excesso de arquivos.")
    verify_mapping(name for group in spec.values() for name in group)
    verify_mapping(name for group in spec.values() for name in group.values())
    require_vacant(repo, revision, set(spec.get("novos", {}).values()))
    mapping = {**spec["editaveis"], **spec["apoio"]}
    source = blobs(repo, revision, mapping.values())
    files = {}
    for name, src in mapping.items():
        data = source[src]
        screen(data, name)
        files[name] = data
    if modulo:
        spec["modulo"] = modulo
    check_profile(files, spec)
    # O destino fica em quarentena até a validação e o aceite contextual.
    root.mkdir()
    git(root, "init", "--template=", "--initial-branch=main", ".")
    base = commit(root, files)
    git(root, "update-ref", "refs/heads/main", base, "")
    git(root, "read-tree", base)
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as out:
            out.write(data)
    state = dict(spec, origem=revision, base=base, arquivos=hashes(files),
                 metadados=hashes(snapshot(root / ".git", metadata=True)))
    record.parent.mkdir(exist_ok=True)
    with record.open("xb") as out:
        out.write(encode(state))
    return {"estado": "quarentena", "base": base}


def validate(root, state, receipt):
    files = snapshot(root, skip_git=True, expected=state["arquivos"])
    require(hashes(files) == state["arquivos"], "Base modificada.")
    require(hashes(snapshot(root / ".git", metadata=True, expected=state["metadados"])) == state["metadados"],
            "Histórico ou metadados alterados.")
    check_profile(files, state)
    with receipt.open("xb") as out:
        out.write(digest(encode(state)).encode())
    return {"estado": "exige revisão contextual e teste independente", "base": state["base"]}


def review(root, state, base):
    require(base == state["base"], "Base não confirmada.")
    optional = state.get("novos", {})
    files = snapshot(root, expected=state["arquivos"], optional=optional)
    changed = {name: data for name, data in files.items() if digest(data) != state["arquivos"].get(name)}
    require(changed and changed.keys() <= (state["editaveis"].keys() | optional.keys()),
            "Sem mudança ou apoio alterado.")
    check_profile(files, state)
    fingerprint = digest(encode([state, hashes(files)]))
    return changed, {"estado": "exige parecer e teste isolado", "alterados": sorted(changed),
                     "revisao": fingerprint}


def check_mandate(repo, state, head):
    path = state.get("modulo")
    if path:
        require(not git(repo, "diff-tree", "--name-only", "-r", state["origem"], head, "--", path)
                and git(repo, "ls-files", "-v", "-z", "--", path) == b"H " + path.encode() + b"\0"
                and not git(repo, "status", "--porcelain", "--", path),
                "Manifesto alterado ou indisponível. Revalide o escopo.")


def integrate(repo, state, changed, report, approved, case):
    require(approved == report["revisao"], "Entrega diferente da revisão aprovada.")
    head = oid(repo, "rev-parse", "HEAD")
    git(repo, "merge-base", "--is-ancestor", state["origem"], head)
    check_mandate(repo, state, head)
    existing = state["editaveis"].keys() & changed.keys()
    internal = blobs(repo, head, [state["editaveis"][name] for name in existing]) if existing else {}
    updates = {src: changed[name] for name, src in state.get("novos", {}).items() if name in changed}
    new_paths = set(updates)
    require_vacant(repo, head, new_paths, state["origem"])
    for name in existing:
        data = changed[name]
        src = state["editaveis"][name]
        current = internal[src]
        if current == data:
            continue
        require(digest(current) == state["arquivos"][name], f"Conflito em {name}. Reconcilie manualmente.")
        require(not git(repo, "status", "--porcelain", "--", src), f"Alteração local em {name}.")
        updates[src] = data
    require(updates, "Mudanças já incorporadas.")
    branch = "refs/heads/externa/" + case
    candidate = commit(repo, updates, head)
    # A montagem pode demorar. Reconfira ocupações locais antes de registrar a branch.
    require_vacant(repo, head, new_paths, state["origem"])
    check_mandate(repo, state, head)
    # Publica apenas a referência local se a origem continuar no mesmo ponto.
    git(repo, "update-ref", "--stdin", data=f"verify HEAD {head}\ncreate {branch} {candidate}\n".encode())
    return {"estado": "aguarda testes integrados e homologação", "branch": branch,
            "anterior": head, "candidato": candidate}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acao", choices=("preparar", "validar", "revisar", "integrar"))
    parser.add_argument("caso")
    parser.add_argument("pasta", type=Path)
    parser.add_argument("--plano", type=Path)
    parser.add_argument("--modulo")
    parser.add_argument("--base-validada")
    parser.add_argument("--revisao-aprovada")
    args = parser.parse_args()
    require(re.fullmatch("[a-z0-9][a-z0-9-]{0,48}", args.caso), "Identificador inválido.")
    safe_name(args.caso)
    repo = Path.cwd()
    require(not regular(repo / ".git") and not git(repo, "rev-parse", "--show-prefix").strip(),
            "Execute na raiz do repositório interno principal.")
    controls = repo / ".git" / "externos"
    if controls.exists() or controls.is_symlink():
        require(not regular(controls), "Diretório de controle inválido.")
    record = controls / (args.caso + ".json")
    receipt = controls / (args.caso + ".validado")
    # Mesmo uma tentativa com destino inválido suspende o aceite técnico anterior.
    if args.acao == "validar" and (receipt.exists() or receipt.is_symlink()):
        require(regular(receipt), "Recibo inválido.")
        receipt.unlink()
    root = args.pasta.absolute()
    location = root.resolve()
    require(not location.is_relative_to(repo) and not repo.is_relative_to(location),
            "Use pastas independentes.")
    if args.acao == "preparar":
        require(args.plano or args.modulo, "Informe --plano ou --modulo.")
        return prepare(repo, root, record, args.plano, args.modulo)
    require(regular(record), "Registro interno inválido.")
    state = json.loads(record.read_bytes(), object_pairs_hook=unique)
    if state.get("modulo") and args.acao in ("validar", "revisar"):
        check_mandate(repo, state, oid(repo, "rev-parse", "HEAD"))
    if args.acao == "validar":
        return validate(root, state, receipt)
    require(receipt.exists() and regular(receipt) and receipt.read_bytes() == digest(encode(state)).encode(),
            "Valide a base antes de revisar.")
    changed, report = review(root, state, args.base_validada)
    if args.acao == "revisar":
        return report
    return integrate(repo, state, changed, report, args.revisao_aprovada, args.caso)


if __name__ == "__main__":
    try:
        print(json.dumps(main(), ensure_ascii=True))
    except (ValueError, OSError, subprocess.SubprocessError, TypeError, KeyError) as error:
        detail = str(error) if type(error) is ValueError else "Confira formato, caminhos e permissões locais."
        print("Bloqueado. " + detail, file=sys.stderr)
        sys.exit(1)
