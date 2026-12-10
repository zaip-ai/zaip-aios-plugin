"""Render Supabase Auth, RLS and connection settings. No provider calls."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")


def render(config):
    domain = config["domain"]
    if config.get("profile", "single") != "single" or not isinstance(domain,str) or "." not in domain or len(domain)>253 or not all(LABEL.fullmatch(v) for v in domain.split(".")):
        raise ValueError("Perfil ou domínio inválido")
    cfg=config.get("supabase",{})
    if not isinstance(cfg,dict) or set(cfg)-{"beta","prod"}:
        raise ValueError("Use os ambientes beta e prod")
    overrides=config.get("edge",{}).get("hosts",{})
    hosts={key:overrides.get(role,role+"."+domain) for key,role in (("beta","beta"),("prod","app"))}
    if len(set(hosts.values()))!=2 or not all((h==domain or h.endswith("."+domain)) and all(LABEL.fullmatch(v) for v in h.split(".")) for h in hosts.values()):
        raise ValueError("Cada ambiente precisa de uma origem da zona distinta")
    data,files={},{}
    seen_refs,seen_keys=set(),set()
    for env in ("beta","prod"):
        explicit=cfg.get(env,{})
        if not isinstance(explicit,dict) or set(explicit)-{"project_ref","publishable_key_ref","server_key_ref"}:
            raise ValueError("Informe referências do ambiente, sem valores de chaves")
        fake="example"+hashlib.sha256((domain+":"+env).encode()).hexdigest()[:13]
        ref=explicit.get("project_ref",fake)
        anon=explicit.get("publishable_key_ref","SUPABASE_"+env.upper()+"_PUBLISHABLE_KEY")
        server=explicit.get("server_key_ref","SUPABASE_"+env.upper()+"_SERVER_KEY")
        if not re.fullmatch("[a-z0-9]{20}",ref) or ref in seen_refs:
            raise ValueError("Refs Supabase devem ser válidas e distintas")
        if not all(re.fullmatch("[A-Z][A-Z0-9_]{2,79}",k) for k in (anon,server)) or anon==server or {anon,server}&seen_keys:
            raise ValueError("Use nomes de segredo exclusivos por ambiente")
        seen_refs.add(ref)
        seen_keys.update((anon,server))
        site="https://"+hosts[env]
        data[env]={"project_ref":ref,"url":"https://"+ref+".supabase.co","site_url":site,
                   "redirects":[site+"/auth/callback",site+"/auth/recovery"],
                   "other_hosts":[hosts["prod" if env=="beta" else "beta"]],
                   "publishable_key_ref":anon,"server_key_ref":server,"example_only":"project_ref" not in explicit or ref.startswith("example")}
        files[env+"/frontend.env.example"]="PUBLIC_SUPABASE_URL="+data[env]["url"]+"\nPUBLIC_SUPABASE_KEY_REF="+anon+"\n"
        files[env+"/backend.env.example"]="SUPABASE_URL="+data[env]["url"]+"\nSUPABASE_PUBLISHABLE_KEY_REF="+anon+"\nSUPABASE_SERVER_KEY_REF="+server+"\n"
    files["environments.json"]=json.dumps(data,ensure_ascii=False,indent=2)+"\n"
    for filename in ("auth_settings.py","0001_account_scope.sql","client.mjs","check-rls.sql","OPERACAO.md"):
        files[filename]=(ROOT/"assets"/filename).read_text(encoding="utf-8")
    files["browser/environments.json"] = files["environments.json"]
    files["browser/client.mjs"] = files["client.mjs"]
    files["browser/.github/workflows/release.yml"] = (ROOT/"assets/browser-release.yml").read_text(encoding="utf-8")
    files["browser/verificar-build.mjs"] = (ROOT/"assets/verificar-build.mjs").read_text(encoding="utf-8")
    for source, target in (("browser.mjs","browser.mjs"),("browser.html","index.html"),("browser-package.json","package.json"),("browser-package-lock.json","package-lock.json"),("build-browser.mjs","build.mjs")):
        files["browser/"+target] = (ROOT/"assets"/source).read_text(encoding="utf-8")
    return files


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config",type=Path)
    parser.add_argument("destination",type=Path,nargs="?")
    args=parser.parse_args()
    files=render(json.loads(args.config.read_text(encoding="utf-8-sig")))
    if not args.destination:
        print(files["environments.json"])
        return
    target=args.destination
    if target.is_symlink() or target.exists() and any(target.iterdir()):
        parser.error("Escolha um diretório novo ou vazio. Use o gerador da stack para atualizar.")
    for key,value in files.items():
        p=target/key
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(value.encode())


if __name__=="__main__":
    main()
