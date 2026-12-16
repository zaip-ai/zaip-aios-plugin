"""ZAIP Brain. Recebe JSON por stdin. Somente registrar com seleção explícita escreve."""
import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from conversation import chat_id, checked, digest, increment
from project_config import consultar
from task_queue import AREAS, context_change, emit, identifier, local, paths


def unique(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError("Campo ou ID duplicado.")
        data[key] = value
    return data


def source(root, name):
    path = Path(name)
    if (path.anchor or path.as_posix() != name or ":" in name or "\\" in name
            or path.suffix.lower() not in (".md", ".txt")
            or any(part.startswith(".") or part.rstrip(" .") != part for part in path.parts[1:])
            or not (path.parts[0] == "docs" or path.parts[:2] in (
                (".agents", "context"), (".agents", "memories")))):
        raise ValueError("Use um texto explícito de docs, .agents/context ou .agents/memories.")
    return local(root / path)


def select(root, data):
    """A base anterior só orienta a triagem. A aprovação confere os bytes novamente."""
    company = checked(data["empresa"], 120, "empresa")
    base = data.get("base", {})
    if base and base["empresa"] != company:
        raise ValueError("A síntese pertence a outra empresa.")
    previous = base.get("fontes", {})
    current, changed, missing, read = {}, {}, [], 0
    for name in dict.fromkeys(data["fontes"]):
        path = source(root, name)
        if not path.exists():
            missing.append(name)
            continue
        info = path.stat()
        stamp = [info.st_size, info.st_mtime_ns, info.st_ctime_ns, info.st_ino]
        old = previous.get(name, {})
        if not data.get("integral") and old.get("marca") == stamp:
            current[name] = old
            continue
        raw = path.read_bytes()
        read += len(raw)
        current[name] = {"marca": stamp, "sha256": digest(raw)}
        if data.get("integral") or current[name]["sha256"] != old.get("sha256"):
            changed[name] = raw.decode("utf-8-sig")
    return {"base": {"empresa": company, "fontes": current}, "ler": changed, "bytes_lidos": read,
            "fora_do_recorte": sorted(set(previous) - set(current) - set(missing)), "ausentes": missing}


def merge(data):
    """Agrupa as sínteses humanas ou do agente por assunto e mantém as divergências."""
    company = checked(data["empresa"], 120, "empresa")
    previous = data.get("anterior", {})
    if previous and previous["empresa"] != company:
        raise ValueError("A síntese pertence a outra empresa.")
    groups = {}
    for item in previous.get("itens", []) + data["novos"]:
        topic = checked(item["assunto"], 120, "assunto")
        value = checked(item["texto"], 320, "texto")
        validity = checked(item["vigencia"], 60, "vigencia")
        sources = item["fontes"]
        if not isinstance(sources, list) or not sources:
            raise ValueError("Identifique as fontes da síntese.")
        refs = groups.setdefault(topic, {}).setdefault((value, validity), [])
        for name in sources:
            ref = checked(name, 200, "fonte")
            if ref not in refs:
                refs.append(ref)
    return {"empresa": company, "itens": [
        {"assunto": topic, "texto": value, "vigencia": validity, "fontes": refs}
        for topic, variants in groups.items() for (value, validity), refs in variants.items()],
        "revisar": [topic for topic, variants in groups.items() if len(variants) > 1]}


def prepare(root, layout, data, item):
    """Vincula a prévia ao projeto, empresa, chat, conteúdo, origem e destino exatos."""
    kind = item["tipo"]
    if kind not in ("analise", "decisao", "contexto") or item["area"] not in AREAS:
        raise ValueError("Confira o tipo e a área da proposta.")
    key = identifier(item["id"])
    summary = checked(item["texto"], 320, "texto")
    ref = checked(item["fonte"], 200, "fonte")
    current = {"id": key, "empresa": checked(data["empresa"], 120, "empresa"),
               "chat": chat_id(data["chat"]), "tipo": kind, "area": item["area"],
               "texto": summary, "fonte": ref}
    if "origem" in item:
        raw = source(root, item["origem"]).read_bytes()
        current.update(origem=item["origem"], sha256=digest(raw))
    else:
        current["versao_externa"] = checked(item["versao_externa"], 120, "versao_externa")
    if kind == "contexto":
        valid = checked(item["vigencia"], 60, "vigencia")
        filename = item["arquivo"]
        if Path(filename).name != filename or any(c in filename for c in "/\\:") or filename.startswith("."):
            raise ValueError("Use um Markdown direto da área.")
        target = local(layout[item["area"]] / filename)
        revision = digest(target.read_bytes())
        change = {"arquivo": filename, "anterior": item["anterior"], "revisao": revision,
                  "vigente": f"{summary} (Fonte: {ref}. Vigência: {valid}.)"}
        context_change(layout, current, change)
        current.update(change, vigencia=valid)
    canonical = json.dumps([str(root), current], sort_keys=True, ensure_ascii=False).encode()
    return dict(current, assinatura=digest(canonical))


def review(root, data, apply):
    entries = {}
    for item in data["itens"]:
        key = identifier(item["id"])
        if key in entries:
            raise ValueError("ID repetido na prévia.")
        entries[key] = item
    choices = data["aprovados"] if apply else dict.fromkeys(entries)
    if not isinstance(choices, dict) or set(choices) - set(entries):
        raise ValueError("Confira os IDs da prévia.")
    if not choices:
        return {"recibos": []}
    layout = paths(root)
    plans = [prepare(root, layout, data, entries[k]) for k in choices]
    if not apply:
        return {"previa": plans}
    author = checked(data["por"], 100, "por")
    targets = set()
    calls = []
    for plan in plans:
        key, kind = plan["id"], plan["tipo"]
        if choices[key] != plan["assinatura"]:
            raise ValueError("Fonte, destino ou proposta mudou. Refaça a prévia e confirme a alteração.")
        if kind == "contexto":
            target = (plan["area"], plan["arquivo"].casefold())
            if target in targets:
                raise ValueError("Revise uma mudança por documento em cada rodada.")
            targets.add(target)
        args = argparse.Namespace(id=plan["chat"], marco="B-" + plan["assinatura"][:32],
            area=plan["area"], tipo="analise" if kind == "analise" else "decisao",
            resumo=plan["texto"], fonte=plan["fonte"], aprovado_por=None if kind == "analise" else author,
            contexto=plan.get("arquivo"), anterior=plan.get("anterior"), vigencia=plan.get("vigencia"),
            revisao_contexto=plan.get("revisao"), arquivo=None, revisao=None, encerrar_retomada=False)
        calls.append((key, args))
    receipts = []
    for key, args in calls:
        try:
            receipt = increment(root, args)
            if not receipt.get("recibo"):
                raise ValueError("Sem recibo. Verifique o status da conversa.")
            receipts.append(dict(receipt, proposta=key))
        except (ValueError, OSError, RuntimeError) as error:
            return {"recibos": receipts, "pendente": key, "erro": str(error)}
    return {"recibos": receipts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acao", choices=("selecionar", "sintetizar", "prever", "registrar"))
    action = parser.parse_args().acao
    root = Path.cwd()
    try:
        if not consultar(root)["ativo"]:
            raise ValueError("Projeto pausado.")
        data = json.load(sys.stdin.buffer, object_pairs_hook=unique)
        if action == "selecionar":
            result = select(root, data)
        elif action == "sintetizar":
            result = merge(data)
        else:
            result = review(root, data, action == "registrar")
        emit(result)
        return 2 if "pendente" in result else 0
    except (ValueError, OSError, KeyError, TypeError, AttributeError, RuntimeError) as error:
        emit({"erro": str(error)})
        return 2


if __name__ == "__main__":
    sys.exit(main())
