"""Render the Cloudflare configuration for an existing VPS. No provider requests."""
import argparse
import hashlib
import ipaddress
import json
from pathlib import Path
import re
import uuid

ROOT = Path(__file__).resolve().parents[1]
LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
ROLES = {
    "site": ("", "pages", "public"), "app": ("app", "pages", "session"),
    "beta": ("beta", "pages", "operator"), "admin": ("admin", "reserved", "operator"),
    "api": ("api", "vps", "api-token"), "webhook": ("webhook", "vps", "provider-signature"),
    "mcp": ("mcp", "vps", "mcp-auth"), "plugin": ("plugin", "vps", "public-tools"),
    "grafana": ("infra", "vps", "operator"), "kuma": ("status", "vps", "operator"),
    "infisical": ("secrets", "vps", "operator"),
    "bull_board": ("filas", "vps", "operator"),
}


def dns_name(value):
    if not isinstance(value, str) or len(value) > 253 or "." not in value or not all(LABEL.fullmatch(part) for part in value.split(".")):
        raise ValueError("Domínio inválido")
    return value


def render(config):
    domain = dns_name(config["domain"])
    edge = config.get("edge", {})
    if config.get("profile", "single") != "single":
        raise ValueError("O perfil deste template é single")
    suffix = hashlib.sha256(domain.encode()).hexdigest()[:8]
    prefix = edge.get("pages_prefix", domain.split(".")[0][:25] + "-" + suffix)
    if not LABEL.fullmatch(prefix) or len(prefix) > 40:
        raise ValueError("Prefixo Pages inválido")
    tunnel = edge.get("tunnel_id")
    if tunnel is not None and (not isinstance(tunnel,str) or str(uuid.UUID(tunnel)) != tunnel):
        raise ValueError("Use o UUID canônico de um túnel dedicado")
    overrides = edge.get("hosts", {})
    if set(overrides) - ROLES.keys():
        raise ValueError("Papel de domínio desconhecido")
    occupied = edge.get("occupied_hosts", {})
    imports = edge.get("accepted_imports", {})
    if not isinstance(occupied, dict) or not isinstance(imports, dict) or set(imports) - occupied.keys():
        raise ValueError("Informe nomes ocupados e IDs dos registros a importar")
    selected = edge.get("enabled_roles", list(ROLES))
    if not isinstance(selected,list) or set(selected) - ROLES.keys():
        raise ValueError("Papéis de borda desconhecidos")
    features = config.get("features", {})
    if not isinstance(features, dict) or any(type(features.get(k, True)) is not bool for k in ("queues", "bull_board")):
        raise ValueError("As opções queues e bull_board precisam ser booleanas")
    if not features.get("queues", True) or not features.get("bull_board", True):
        selected = [role for role in selected if role != "bull_board"]
    docs_only = edge.get("docs_only",False)
    if not isinstance(docs_only,bool) or docs_only and imports:
        raise ValueError("Documentação isolada não importa DNS")
    docs_record = edge.get("docs_record_id")
    if docs_only and not re.fullmatch("[0-9a-f]{32}",str(docs_record)):
        raise ValueError("Informe o ID do registro DNS existente da API")
    hosts, files, import_ids = {}, {}, {}
    for role, (sub, origin, access) in ROLES.items():
        host = dns_name(overrides.get(role, sub + "." + domain if sub else domain))
        if host != domain and not host.endswith("." + domain) or any(r["host"] == host for r in hosts.values()):
            raise ValueError("Hostname repetido ou fora da zona")
        importing = host in imports
        if importing:
            if role not in selected:
                raise ValueError("Importação fora dos papéis habilitados")
            if role == "admin" or role == "webhook" or not re.fullmatch("[0-9a-f]{32}", str(imports[host])):
                raise ValueError("Importação inválida ou callback reservado")
            import_ids[role] = imports[host]
        active = not docs_only and role in selected and origin != "reserved" and (host not in occupied or importing)
        hosts[role] = {"host":host, "origin":origin, "access":access, "manage":active,
                       "project":prefix+"-"+role if origin=="pages" else None,
                       "decision":"import" if importing else "keep" if host in occupied else "manage" if active else "reserved"}
        if active and origin == "pages":
            # Copy beside the corresponding frontend build on every production and preview deployment.
            files["pages/" + role + "/_worker.js"] = (
                "export default { async fetch(request, env) {\n"
                + "  if (new URL(request.url).hostname !== " + json.dumps(host) + ") return new Response(null, {status: 404});\n"
                + "  return env.ASSETS.fetch(request);\n} };\n")
    mapped = {r["host"] for r in hosts.values()}
    retained = set(occupied) - mapped
    if retained - {"filas." + domain} or set(imports) - mapped:
        raise ValueError("Inventário contém um host fora do mapa")
    roles = {k: hosts[k]["host"] for k in ("api","app","beta")}
    docs = {"openapi":"3.0.3","info":{"title":"API de exemplo","version":"1.0.0"},
            "servers":[{"url":"https://" + roles["api"]}],
            "components":{"securitySchemes":{"bearer":{"type":"http","scheme":"bearer"}}},
            "paths":{"/v1/example":{"get":{"operationId":"getExample","security":[{"bearer":[]}],
                "responses":{"200":{"description":"Identidade do Core deste ambiente","content":{"application/json":{"schema":{
                    "type":"object","required":["service","environment","caller"],"properties":{
                    "service":{"type":"string","enum":["core"]},"environment":{"type":"string","enum":["beta","prod"]},
                    "caller":{"type":"string","enum":["example"]}}}}}},
                "401":{"description":"Token ausente ou inválido"},"503":{"description":"Core indisponível"}}}}}}
    if hosts["site"]["manage"]:
        files["pages/site/index.html"] = ('<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Aplicação</title>'
                                          '<main><h1>Aplicação</h1><a href="https://'+roles["app"]+'/">Entrar</a></main></html>\n')
    maps = {"hosts":hosts,"prefix":prefix,"docs_project":prefix+"-docs", "docs_only":docs_only, "docs_record_id":docs_record, "tunnel_id":tunnel,
            "private_services":["ai-core","workers","scheduler","redis","database"],"imports":import_ids, "retained_hosts":sorted(retained)}
    formatted = lambda obj: json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    files.update({"map.json":formatted(maps),"docs-site/openapi.json":formatted(docs)})
    for n in ("main.tf","docs.mjs","OPERACAO.md","build-docs.mjs","package.json","package-lock.json"):
        target = ("docs-site/" if n in ("build-docs.mjs","package.json","package-lock.json") else "") + n
        files[target] = (ROOT/"assets"/n).read_text(encoding="utf-8")
    for n in ("iniciar.js","index.html"):
        files["docs-site/docs/"+n] = (ROOT.parent/"documentar-api-swagger"/"assets"/n).read_text(encoding="utf-8")
    vars_example = {"operator_emails":["operador@example.invalid"]}
    for k in ("account_id","zone_id"):
        if k in edge and not re.fullmatch("[a-f0-9]{32}",edge[k]):
            raise ValueError("Identificador Cloudflare inválido")
        vars_example[k] = edge.get(k, "0"*32)
    ip = config.get("vps",{}).get("ip")
    if ip:
        vars_example["origin_ip"] = str(ipaddress.ip_address(ip))
    files["docs-site/.github/workflows/pages.yml"] = (ROOT/"assets/publish-docs.yml").read_text(encoding="utf-8").replace("__PROJECT__", maps["docs_project"])
    files["tests/offline.tftest.hcl"] = (ROOT/"assets/offline.tftest.hcl").read_text(encoding="utf-8").replace("__API_HOST__",roles["api"])
    if hosts["bull_board"]["manage"]:
        files["tests/offline.tftest.hcl"] += (ROOT/"assets/no-operators.tftest.hcl").read_text(encoding="utf-8")
    files["terraform.tfvars.json.example"] = formatted(vars_example)
    files[".gitignore"] = ".terraform/\n*.tfstate*\n*.tfplan\nterraform.tfvars.json\n"
    if import_ids:
        for role, record_id in import_ids.items():
            resource = "pages" if hosts[role]["origin"] == "pages" else "vps"
            files["tests/offline.tftest.hcl"] += (
                f'\noverride_resource {{\n  target = cloudflare_dns_record.{resource}["{role}"]\n'
                f'  values = {{ id = "{record_id}" }}\n}}\n'
            )
        files["imports.tf"] = "".join('import {\n  to = cloudflare_dns_record.' +
            ('pages' if hosts[k]["origin"] == 'pages' else 'vps') + '["' + k + '"]\n  id = "${var.zone_id}/' + v + '"\n}\n' for k,v in import_ids.items())
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config",type=Path)
    parser.add_argument("destination",type=Path,nargs="?")
    args = parser.parse_args()
    files = render(json.loads(args.config.read_text(encoding="utf-8-sig")))
    if not args.destination:
        print(files["map.json"])
        return
    target = args.destination
    if target.is_symlink() or target.exists() and any(target.iterdir()):
        parser.error("Escolha um diretório novo ou vazio. Use o gerador da stack para atualizar.")
    for key, value in files.items():
        p = target/key
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(value.encode())


if __name__ == "__main__":
    main()
