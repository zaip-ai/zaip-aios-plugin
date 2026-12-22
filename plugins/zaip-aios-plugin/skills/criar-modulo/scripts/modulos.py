"""Cria um exemplo reversível e confere perfis locais. Não instala nem publica."""
import argparse
import json
import os
from pathlib import Path
import re
import runpy
import stat
import subprocess
import sys

SKILL = Path(__file__).resolve().parents[1]
MODEL = SKILL / "assets/modelo"
PROFILE = runpy.run_path(str(SKILL.parent / "preparar-projeto-externo/scripts/perfil.py"))
require = PROFILE["require"]
GIT = PROFILE["GIT"]


def encode(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf8")


def template(name, slug):
    return (MODEL / name).read_bytes().replace(b"__FEATURE__", slug.encode())


def kit(slug):
    prefix = f"modules/{slug}/"
    fixture = prefix + "testing/"
    support = fixture + "kit/"
    files = {}
    common = {}
    for name in ("package.json", "package-lock.json", "tsconfig.json", "index.html", "guia.md", "briefing.md"):
        dest = {"guia.md": "AGENTS.md", "briefing.md": "BRIEFING.md"}.get(name, name)
        common[dest] = support + name
        files[support + name] = template(name, slug)
    for name in ("contracts/public.ts", "index.ts", "testing/fake.ts", "testing/main.tsx", "testing/scenario.test.ts"):
        files[prefix + name] = template(name, slug)
        common[prefix + name] = prefix + name
    for name in ("frontend/View.tsx", "backend/api.ts", "domain/visible.ts", "testing/stub.ts"):
        files[prefix + name] = template(name, slug)

    def profile(key):
        view, api, rule = (prefix + name for name in ("frontend/View.tsx", "backend/api.ts", "domain/visible.ts"))
        scope = support + key + ".json"
        plan = {"editaveis": {view: view}, "apoio": {**common, "ESCOPO.json": scope},
                "novos": {prefix + "frontend/Label.tsx": prefix + "frontend/Label.tsx"}}
        if key == "frontend":
            plan["apoio"][api] = fixture + "stub.ts"
        else:
            plan["editaveis"].update({api: api, rule: rule})
        files[scope] = encode({k: sorted(group) for k, group in plan.items()})
        return plan

    files[prefix + "frontend/index.ts"] = b"export { View } from './View.js'\n"
    files[prefix + "backend/index.ts"] = b"export { createApi } from './api.js'\n"
    manifest = {
        "schema": 1, "name": slug, "version": "1.0.0", "exportable": True,
        "entrypoints": {"public": "index.ts", "frontend": "frontend/index.ts", "backend": "backend/index.ts"},
        "dependencies": ["hono", "react"], "checks": ["typecheck", "test", "build"],
        "external": {key: profile(key) for key in ("frontend", "completo")},
    }
    files[prefix + "module.json"] = encode(manifest)
    files[prefix + "README.md"] = (
        f"# {slug}\n\nExemplo local. Injete uma fonte autorizada na API e use o contrato público na interface. "
        "Confira os testes e substitua o briefing e os simuladores antes de contratar. "
        "O manifesto é interno. Mantenha os simuladores fora da composição real.\n").encode()
    return files


def checked_directory(folder):
    require(folder.is_dir() and not folder.is_symlink() and not getattr(
        folder.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
        "Use uma pasta real sem links ou junções.")


def create(root, slug, initial):
    files = kit(slug)
    if initial:
        require(not root.exists() and not root.is_symlink(), "Escolha uma pasta nova para iniciar.")
        checked_directory(root.parent)
        target = root
        for name in ("package.json", "package-lock.json", "tsconfig.json", "index.html"):
            files[name] = template(name, slug)
        files[".gitignore"] = b"node_modules/\ndist/\nweb/\n.local/\n.env*\n"
        files["apps/frontend/index.ts"] = f"export {{ View }} from '../../modules/{slug}/frontend/index.js'\n".encode()
        files["apps/backend/index.ts"] = f"export {{ createApi }} from '../../modules/{slug}/backend/index.js'\n".encode()
        files["README.md"] = (
            f"# Produto de demonstração\n\nO módulo {slug} usa React e Hono. O Vite abre um cenário local "
            "com dados fictícios. Use Node 22.13+, npm ci --ignore-scripts, npm test, npm run build e npm run dev. "
            "A API é exercitada em memória. Configure o adaptador e as permissões efetivas antes do uso real.\n").encode()
    else:
        checked_directory(root)
        modules = root / "modules"
        modules.mkdir(exist_ok=True)
        checked_directory(modules)
        target = modules / slug
        require(all(p.name.casefold() != slug for p in modules.iterdir()), "Módulo já existente.")
        files = {p.removeprefix(f"modules/{slug}/"): b for p, b in files.items()}
    # Nenhum arquivo existente é substituído. Uma corrida no destino interrompe a criação.
    target.mkdir()
    for name, data in files.items():
        out = target / name
        out.parent.mkdir(exist_ok=True, parents=True)
        with out.open("xb") as stream:
            stream.write(data)
    return {"criado": str(target), "arquivos": len(files), "instalado": False}


def read_source(root, name):
    GIT["safe_name"](name)
    path = root / name
    for parent in path.parents:
        checked_directory(parent)
        if parent == root:
            break
    require(GIT["regular"](path), "Arquivo ausente ou especial.")
    return path.read_bytes()


def verify(root, slug):
    checked_directory(root)
    name = f"modules/{slug}/module.json"
    manifest = PROFILE["decode"](read_source(root, name))
    require(isinstance(manifest, dict) and isinstance(manifest.get("external"), dict)
            and "frontend" in manifest["external"], "Confira o perfil padrão.")
    results = {}
    for key in manifest["external"]:
        plan = PROFILE["contract"](manifest, slug, {"perfil": key})
        require(sum(map(len, plan.values())) <= 128, "Excesso de arquivos.")
        for destination in plan["novos"].values():
            require(not os.path.lexists(root / destination), "Atualize o manifesto. Caminho novo já ocupado.")
        files = {}
        for out, src in {**plan["editaveis"], **plan["apoio"]}.items():
            files[out] = read_source(root, src)
            GIT["screen"](files[out], out)
        report = PROFILE["check"](files, plan)
        results[key] = {"arquivos": len(files), "fontes": report["arquivos"], "avisos": report["achados"]}
    return {"modulo": slug, "perfis": results, "execucao": "pendente em ambiente isolado"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acao", choices=("iniciar", "criar", "conferir"))
    parser.add_argument("raiz", type=Path)
    parser.add_argument("nome")
    args = parser.parse_args()
    require(re.fullmatch("[a-z][a-z0-9]*(?:-[a-z0-9]+)*", args.nome) and len(args.nome) <= 48,
            "Use nome curto em minúsculas, com números e hífens opcionais.")
    GIT["safe_name"](args.nome)
    root = args.raiz.absolute()
    result = verify(root, args.nome) if args.acao == "conferir" else create(root, args.nome, args.acao == "iniciar")
    print(json.dumps(result, ensure_ascii=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, TypeError, KeyError, AttributeError, subprocess.SubprocessError) as e:
        print("Bloqueado.", str(e) if type(e) is ValueError else "Confira entradas e permissões.", file=sys.stderr)
        sys.exit(1)
