"""ZAIP Brain. Escritas autorizadas em registrar ou na seleção com gravar_base."""
import argparse
import codecs
from contextlib import nullcontext
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from authority import aprovador
from conversation import approval_folder, chat_id, checked, digest, increment, decision_details, decision_line
from project_config import consultar
from task_queue import AREAS, BACKLOG, atomic, context_change, context_target, emit, exclusive, identifier, local, paths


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
    if path.parts[:2] == (".agents", "context"):
        from context_index import reference_path
        return reference_path(root, name)
    return local(root / path)


def _hash(value):
    return digest(json.dumps(value, separators=(",", ":"), sort_keys=True).encode())


def _stamp(path):
    try:
        stat = path.stat()
    except FileNotFoundError:
        return None
    return [stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_ino]


def _save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic(local(path), json.dumps(value, separators=(",", ":")).encode(), create=not path.exists())


def _compact(root, data, company, save):
    budget = data.get("orcamento", 12000)
    page = data.get("pagina", 1)
    names = data["fontes"]
    if (type(budget) is not int or budget < 512 or "base" in data
            or not isinstance(names, list) or not names or not all(isinstance(n, str) for n in names)):
        raise ValueError("Indique fontes explícitas e orçamento de pelo menos 512 bytes, sem base no pedido.")
    names = list(dict.fromkeys(names))
    files = [source(root, name) for name in names]
    stamps = [_stamp(path) for path in files]
    scope = _hash([str(root.resolve()), company, names])
    path = local(root / ".local/zaip-aios/brain" / (scope + ".json"))
    state = json.loads(path.read_bytes(), object_pairs_hook=unique) if path.exists() else {}
    if state and state.get("recorte") != scope:
        raise ValueError("Base incompatível com a seleção.")
    baseline = state.get("base", {})
    # A edição anterior usava índices de caracteres. Não reaproveitar o cursor como byte.
    revision = _hash(["byte-v1", scope, stamps, baseline, budget, save, data.get("integral", False)])
    start = offset = 0
    number = 1
    current = {}
    if not (type(page) is int and page == 1):
        try:
            n, i, j, signature = page.split(".")
            number, start, offset = int(n), int(i), int(j)
        except (AttributeError, ValueError):
            raise ValueError("Use proxima_pagina ou reinicie a seleção na página 1.") from None
        if (signature != _hash([revision, number, start, offset]) or number < 2
                or not 0 <= start < len(files) or offset < 0 or (save and page != state.get("proxima"))):
            raise ValueError("Página ou revisão divergente. Reinicie a seleção na página 1.")
        if save:
            current = state["parcial"]
    result = dict(ler={}, ausentes=[], bytes_lidos=0, pagina=number, proxima_pagina="0" * 96,
                  total_fontes=len(names), base_gravada=False)

    def fits():
        # emit usa JSON ASCII com espaços e pode terminar com CRLF.
        return len(json.dumps(result)) + 2 <= budget

    for index in range(start, len(names)):
        name, stamp, key = names[index], stamps[index], str(index)
        if stamp is None:
            result["ausentes"].append(name)
            if not fits():
                result["ausentes"].pop()
                break
            continue
        previous = baseline.get(key, {})
        if not data.get("integral") and previous.get("marca") == stamp:
            current[key] = previous
            continue
        # Reserve o caminho e os dígitos da contagem antes de abrir a fonte.
        result["ler"][name] = ""
        remaining = stamp[0] - offset
        if remaining < 0:
            raise ValueError("Cursor fora da fonte. Reinicie na página 1.")
        used = result["bytes_lidos"]
        digits = len(str(used + min(remaining, budget))) - len(str(used))
        space = budget - len(json.dumps(result)) - 2 - digits
        if space < 0 or (remaining and space < min(remaining, 4)):
            del result["ler"][name]
            break
        # O JSON ASCII ocupa pelo menos tantos bytes quanto o texto em UTF-8.
        # O decodificador guarda uma sequência incompleta para a próxima página.
        with files[index].open("rb", buffering=0) as stream:
            stream.seek(offset)
            raw = stream.read(min(remaining, space))
        result["bytes_lidos"] += len(raw)
        complete = len(raw) == remaining
        encoding = "utf-8" if offset else "utf-8-sig"
        text = codecs.getincrementaldecoder(encoding)().decode(raw, final=complete)
        if not offset and complete:
            current[key] = {"marca": stamp, "sha256": digest(raw)}
            if not data.get("integral") and current[key]["sha256"] == previous.get("sha256"):
                del result["ler"][name]
                continue
        result["ler"][name] = text
        if not complete or not fits():
            lo, hi = 0, len(text)
            while lo < hi:
                mid = (lo + hi + 1) // 2
                result["ler"][name] = text[:mid]
                if fits():
                    lo = mid
                else:
                    hi = mid - 1
            if lo:
                result["ler"][name] = text[:lo]
                consumed = len(text[:lo].encode("utf-8"))
                if not offset and raw.startswith(codecs.BOM_UTF8):
                    consumed += len(codecs.BOM_UTF8)
                offset += consumed
            else:
                del result["ler"][name]
            break
        # A triagem de uma fonte paginada usa a marca estável. Uma mudança
        # na marca obriga nova leitura. O registro confere o SHA da origem inteira.
        current.setdefault(key, {"marca": stamp})
        offset = 0
    else:
        result.update(proxima_pagina=None, base_gravada=save)
    if result["proxima_pagina"]:
        if not result["ler"] and not result["ausentes"]:
            raise ValueError("Aumente o orçamento para incluir o caminho da fonte.")
        token = _hash([revision, number + 1, index, offset])
        result["proxima_pagina"] = f"{number+1}.{index}.{offset}.{token}"
    if not fits():
        raise ValueError("Aumente o orçamento da página.")
    if stamps != [_stamp(file) for file in files]:
        raise ValueError("Fontes alteradas. Reinicie a seleção na página 1.")
    if save:
        if result["proxima_pagina"]:
            state = dict(recorte=scope, base=baseline, parcial=current, proxima=result["proxima_pagina"])
        else:
            state = dict(recorte=scope, base=current)
        _save(path, state)
    return result


def select(root, data):
    """A base anterior só orienta a triagem. A aprovação confere os bytes novamente."""
    company = checked(data["empresa"], 120, "empresa")
    if data.get("compacto"):
        save = data.get("gravar_base", False)
        if type(save) is not bool or data["compacto"] is not True:
            raise ValueError("Use booleanos para compacto e gravar_base.")
        with exclusive(root, BACKLOG) if save else nullcontext():
            return _compact(root, data, company, save)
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
    if kind != "analise" and "escopo" in item:
        summary += " · escopo " + checked(item["escopo"], 120, "escopo")
    if kind == "decisao" and "vigencia" in item:
        summary += " · vigência " + checked(item["vigencia"], 60, "vigencia")
    summary = checked(summary, 320, "texto")
    ref = checked(item["fonte"], 200, "fonte")
    current = {"id": key, "empresa": checked(data["empresa"], 120, "empresa"),
               "chat": chat_id(data["chat"]), "tipo": kind, "area": item["area"],
               "texto": summary, "fonte": ref}
    if "ficha" in item:
        if kind == "analise" or "escopo" not in item:
            raise ValueError("Uma ficha exige uma decisão com escopo.")
        current["ficha"] = decision_details(item["ficha"])
        if any(k in item for k in ("tipo_aprovador", "delegacao", "situacao", "por")):
            current["decisor"] = aprovador(item.get("por"), item.get("tipo_aprovador", "humano"),
                                           item.get("delegacao"), item.get("situacao", "local"))
            current["atribuicao"] = {k: item[k] for k in ("tipo_aprovador", "delegacao", "situacao", "por") if k in item}
        decision_line(summary, current["ficha"], current.get("decisor", "A"), ref, item.get("vigencia") if kind == "contexto" else None)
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
        target = context_target(layout, item["area"], filename)
        raw = target.read_bytes()
        revision = digest(raw)
        change = {"arquivo": filename, "anterior": item["anterior"], "revisao": revision,
                  "vigente": f"{summary} (Fonte: {ref}. Vigência: {valid}.)"}
        current.update(change, vigencia=valid)
        for line in raw.decode("utf-8-sig").splitlines():
            if (line.strip().startswith(summary + " (Fonte: ")
                    and line.strip().endswith(f". Vigência: {valid}.)")):
                current["duplicado_de"] = target.relative_to(root).as_posix()
                break
        else:
            context_change(layout, current, change)
    canonical = json.dumps([str(root), current], sort_keys=True, ensure_ascii=False).encode()
    return dict(current, assinatura=digest(canonical))


def _identity(plan):
    values = [plan.get(k) for k in ("empresa", "area", "tipo", "texto", "vigencia", "arquivo")]
    if prior := plan.get("ficha", {}).get("substitui"):
        values.append(prior)
    return _hash(values)[:32]


def _decision_receipts(layout, pattern):
    memory = layout["conversations"].parent
    for folder in (approval_folder(memory, False), memory / "receipts", memory / "decisions"):
        for path in local(folder, True).glob("*/*/*/" + pattern):
            if path.stem.count(".") == 1:
                yield local(path)


def _event(layout, plan):
    old = "B-" + plan["assinatura"][:32]
    if plan["tipo"] != "decisao":
        return old
    # Preserve o ID de uma aprovação anterior à introdução da chave de equivalência.
    if any(_decision_receipts(layout, f"*.{old}.md")):
        return old
    return "B-" + _identity(plan) + "-" + plan["assinatura"][:32]


def _duplicates(root, layout, plans):
    seen = {}
    for plan in plans:
        if plan["tipo"] == "analise":
            continue
        identity = _identity(plan)
        if identity in seen:
            plan["duplicado_de"] = seen[identity]
        elif plan["tipo"] == "decisao":
            event = _event(layout, plan)
            for path in _decision_receipts(layout, f"*.B-{identity}-*.md"):
                if path.stem.endswith("." + event):
                    continue  # increment confirma o recibo de uma repetição idempotente.
                lines = local(path).read_text("utf8").splitlines()
                if (lines and lines[-1].startswith((plan["texto"] + " · aprovação de ", plan["texto"] + " · Cenário: "))
                        and "Marco: " + path.stem.rsplit(".", 1)[1] in lines):
                    plan["duplicado_de"] = path.relative_to(root).as_posix()
                    break
        seen[identity] = plan.get("duplicado_de", plan["id"])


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
        _duplicates(root, layout, plans)
        return {"previa": plans}
    author = checked(data["por"], 100, "por")
    for plan in plans:
        if choices[plan["id"]] != plan["assinatura"]:
            raise ValueError("Fonte, destino ou proposta mudou. Refaça a prévia e confirme a alteração.")
    # A trava da fila cobre a consulta e a emissão. increment usa a trava de memória.
    with exclusive(root):
        _duplicates(root, layout, plans)
        return _register(root, layout, plans, author)


def _register(root, layout, plans, author):
    targets = set()
    calls = []
    duplicates = {}
    for plan in plans:
        key, kind = plan["id"], plan["tipo"]
        if "duplicado_de" in plan:
            duplicates[key] = plan["duplicado_de"]
            continue
        if kind == "contexto":
            target = (plan["area"], plan["arquivo"].casefold())
            if target in targets:
                raise ValueError("Revise uma mudança por documento em cada rodada.")
            targets.add(target)
        args = argparse.Namespace(id=plan["chat"], marco=_event(layout, plan),
            area=plan["area"], tipo="analise" if kind == "analise" else "decisao",
            resumo=plan["texto"], fonte=plan["fonte"], aprovado_por=None if kind == "analise" else author,
            contexto=plan.get("arquivo"), anterior=plan.get("anterior"), vigencia=plan.get("vigencia"),
            revisao_contexto=plan.get("revisao"), arquivo=None, revisao=None, encerrar_retomada=False)
        if "ficha" in plan:
            args.ficha = plan["ficha"]
            if "atribuicao" in plan:
                record = plan["atribuicao"]
                args.aprovado_por = record["por"]
                for field in ("tipo_aprovador", "delegacao", "situacao"):
                    if field in record:
                        setattr(args, field, record[field])
            named = plan["decisor"] if "decisor" in plan else aprovador(author)
            decision_line(args.resumo, args.ficha, named, args.fonte, args.vigencia)
        calls.append((key, args))
    receipts = []
    result = {"recibos": receipts}
    if duplicates:
        result["duplicados"] = duplicates
    for key, args in calls:
        try:
            receipt = increment(root, args)
            if not receipt.get("recibo"):
                raise ValueError("Sem recibo. Verifique o status da conversa.")
            receipts.append(dict(receipt, proposta=key))
        except (ValueError, OSError, RuntimeError) as error:
            return dict(result, pendente=key, erro=str(error))
    return result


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
