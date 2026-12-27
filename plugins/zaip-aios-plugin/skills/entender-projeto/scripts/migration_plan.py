"""Prévia sem efeitos. Nenhum caminho do relatório é autorização de escrita."""
from hashlib import sha256
from pathlib import Path
import json
import re

import journeys
import kanban
import task_queue as queue
from work_layout import checked, detect, snapshot, document, MIGRATION_PENDING
from knowledge import AREAS, CONTEXT, MEMORY, DERIVED, folders, records
from registro_instalacao import read_record, MARKER

VIEWS = [".agents/"+view+"/index.html" for view in ("dashboard","brain","mundi")]
EXTRA = ["AGENTS.md","ZAIP-AIOS Brain.html","ZAIP-AIOS Dashboard.html",".codex/agents",
         ".local/zaip-aios/storage.json",".local/zaip-aios/meetings.json"]


def digest(raw):
    return sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value,sort_keys=True,ensure_ascii=False,indent=2)+"\n").encode()


def inventory(root):
    files={}
    for name in [".agents",*EXTRA]:
        base=checked(root/name)
        if not base.exists():
            continue
        stack=[base]
        while stack:
            p=checked(stack.pop())
            if p.is_dir():
                stack.extend(p.iterdir())
                continue
            rel=p.relative_to(root).as_posix()
            if p.name.endswith((".lock",".pyc")) or "__pycache__" in p.parts:
                continue
            raw=p.read_bytes()
            files[rel]=dict(size=len(raw),sha256=digest(raw))
    return dict(sorted(files.items()))


def metrics(data):
    cards=data["cards"]
    index=data["index"] or {}
    return dict(tasks=len(cards),attempts=sum(len(c["tentativas"]) for c in cards.values()),
                states={state:sum(c["estado"]==state for c in cards.values())
                        for state in sorted({c["estado"] for c in cards.values()})},
                journeys=sum(not j["parent"] for j in index.get("journeys",[])),
                subjourneys=sum(bool(j["parent"]) for j in index.get("journeys",[])),
                links=len(index.get("links",{})),history=len(index.get("history",[])))


def decision_refs(row):
    """Os efeitos pertencem à área dona. As escolhas anteriores podem ser de outra área."""
    for relation in ("amends", "supersedes", "complements", "derived_from"):
        for value in row.get(relation, []):
            yield "decisions/" + queue.identifier(value.removeprefix("decisions/"))
    if row.get("superseded_by"):
        yield "decisions/" + queue.identifier(row["superseded_by"])
    if row.get("journey"):
        yield "journeys/" + queue.identifier(row["journey"].removeprefix("journeys/"))
    effects = row.get("effects", [])
    if not isinstance(effects, list):
        raise ValueError("Lista de efeitos inválida")
    for effect in [*effects, row.get("effect")]:
        if effect is None:
            continue
        if not isinstance(effect, dict) or effect.get("kind") not in CONTEXT:
            raise ValueError("Efeito inválido")
        yield row["area"] + "/" + effect["kind"] + "/" + queue.identifier(effect["id"])


def collections(root, state, files):
    """Preserve o conteúdo inteiro por ID. Confira referências tipadas sem ler originais."""
    identities, refs = {}, set()
    known = {"tasks/" + key for key in state["cards"]}
    known.update("journeys/" + item["id"] for item in (state["index"] or {}).get("journeys", []))
    # A mesma identidade que o Brain usa para conversas e análises históricas.
    # O nome de um recibo da fila nunca valida uma decisão homônima.
    for name in files:
        legacy = re.fullmatch(r"\.agents/memories/([^/]+)/(?:.*/)?([^/]+)\.md", name)
        if legacy and legacy[1] in MEMORY and legacy[2].lower() != "readme":
            known.add(legacy[1] + "/" + re.sub(r"^\d{4}_\d{1,2}_\d{1,2}_", "", legacy[2]))
    totals = dict(decisions=0, rules=0, knowledge=0, memories=0, decision_history=0)
    for path, row in records(root, ("decisions", *CONTEXT, *MEMORY)):
        kind = row["kind"]
        ref = kind + "/" + row["id"]
        known.add(ref)
        # As fontes de uma síntese mensal continuam endereçáveis, mas não
        # voltam à contagem de memórias ativas. Exija ID e conteúdo conferidos.
        if kind == "historical" and isinstance(row.get("source_index"), dict):
            month = (row.get("period") or {}).get("month", "")
            if re.fullmatch(r"[0-9]{4}-(?:0[1-9]|1[0-2])", month):
                for key, checksum in row["source_index"].items():
                    queue.identifier(key)
                    name = f".agents/memories/historical/{month.replace('-', '/')}/fontes/{key}.json"
                    if not checksum or files.get(name, {}).get("sha256") != checksum:
                        raise ValueError("Fonte histórica ausente ou divergente: " + key)
                    source = document(checked(root / name))
                    if source.get("id") != key or source.get("kind") != kind:
                        raise ValueError("Identidade histórica divergente: " + key)
                    known.add("historical/" + key)
        key = row["area"] + "/" + ref if kind in CONTEXT else ref
        known.add(key)
        identities[key] = digest(encode(row))
        totals[CONTEXT.get(kind, "decisions" if kind == "decisions" else "memories")] += 1
        if kind == "decisions":
            totals["decision_history"] += len(row.get("history", []))
            refs.update((key, reference) for reference in decision_refs(row))
        if kind in DERIVED:
            refs.add((key, "analyses/" + row["analysis_id"]))
        for item in [*row.get("related", []), *row.get("sources", []), *row.get("work_refs", []), row.get("current")]:
            if not isinstance(item, str):
                continue
            group, _, value = item.partition("/")
            if group in (*MEMORY, "decisions", "tasks", "journeys", *CONTEXT) and re.fullmatch(r"[\w-]+", value):
                refs.add((key, item))
    missing = [a + " → " + b + (" (autorreferência)" if a == b else "")
               for a, b in sorted(refs) if b not in known or a == b]
    return identities, dict(totals, references=len(refs)), missing


def record_moves(root, files):
    """Uma área dona. Respeite os IDs lógicos dos vínculos e os documentos antigos."""
    for name in files:
        found = re.fullmatch(r"\.agents/context/([^/]+)/(facts|policies)/([^/]+\.json)", name)
        if found and found[1] in AREAS:
            yield name, f".agents/context/{found[1]}/{CONTEXT[found[2]]}/{found[3]}"
        elif re.fullmatch(r"\.agents/memories/decisions/[^/]+\.json", name):
            row = document(root / name)
            if row.get("area") not in AREAS:
                raise ValueError("Área dona inválida em " + name)
            yield name, ".agents/decisions/" + row["area"] + "/" + Path(name).name


def directories(root):
    """Inclua também os pais criados pela migração para desfazer só pastas novas vazias."""
    agents = root / ".agents"
    return sorted({item.relative_to(agents).as_posix()
                   for path in folders(root) for item in (path, path.parent, path.parent.parent)
                   if item != agents and item.is_relative_to(agents)})


def diagnose(root):
    pending = checked(root / MIGRATION_PENDING)
    if pending.exists():
        # O índice antigo e a nova cópia podem divergir até a troca do marcador.
        # Nunca tente fundi-los ou criar outra prévia durante uma pausa.
        revision = document(pending)["revision"]
        if not re.fullmatch("[0-9a-f]{64}", revision):
            raise ValueError("Revisão de migração inválida")
        return dict(partial=True,revision=revision,blockers=["Retome ou reverta a migração " + revision])
    layout=detect(root)
    files=inventory(root)
    previous,baseline,*_=read_record((root/MARKER).read_bytes() if MARKER in files else None,"6.2.0")
    state=snapshot(layout)
    blockers=[]
    for k,c in state["cards"].items():
        if c["estado"]==queue.ACTIVE or c.get("pendencia_memoria") or c.get("jornada_pendente"):
            blockers.append(k)
        link=(state["index"] or {}).get("links",{}).get(k,{})
        if c["estado"]==queue.READY and link.get("status")=="confirmed" and "criterios_herdados" not in c:
            if f".agents/work/tasks/{k}.json" in files:
                blockers.append("Revisar origem e alçada de "+k)
            else:
                try:
                    queue.approval(dict(queue.paths(root,upgrading=True),tasks=root/".agents/memories/tasks"),c)
                except (ValueError,OSError):
                    blockers.append("Revisar aprovação de "+k)
    for name in ("decision-pending.json","meeting-pending.json"):
        if checked(root/".local/zaip-aios"/name).exists():
            blockers.append(name)
    if ".agents/zaip-aios/context-migration.json" in files:
        blockers.append("context-migration")
    for name in files:
        if re.match(r"^\.agents/(memories|work)/tasks/",name) and not (
                name.endswith(".json") or Path(name).name.lower() in ("readme.md",".gitkeep")):
            blockers.append(name)
    paths=queue.paths(root,upgrading=True)
    docs={k:kanban.documents(paths[k+"s"],k,root) for k in ("prd","spec")}
    moves={name:name.replace("/memories/","/work/",1) for name in files
           if re.fullmatch(r"\.agents/memories/(tasks|journeys|subjourneys)/[^/]+\.json",name)}
    convert_work = not layout.version or bool(moves)
    identities,counts,missing = collections(root,state,files)
    blockers.extend("Referência inválida " + ref for ref in missing)
    moves.update(record_moves(root, files))
    candidates=[name for name in files if name.endswith(".md") and
                (name.startswith(".agents/memories/decisions/") or
                 (name.startswith(".agents/context/") and not name.startswith(".agents/context/documents/")
                  and re.search("decis|polic|regra",name,re.I))) and
                Path(name).name.lower()!="readme.md" and not layout.version]
    present=[name for name in directories(root) if checked(root/".agents"/name).is_dir()]
    report=dict(installed=previous,work=layout.version,sources=list(layout.sources),directories=present,
                convert_work=convert_work,identities=identities,
                preserved_documents=[p for p in files if p.startswith(".agents/context/documents/")],
                partial=bool(convert_work and layout.version
                             or any(dest in files for dest in moves.values())
                             or "work" in layout.sources and not layout.version
                             or previous and any(p not in files for p in VIEWS)),
                files=files,totals=dict(metrics(state),**counts),moves=moves,candidates=candidates,
                documents={k:{key:d["arquivo"] for key,d in rows.items()} for k,rows in docs.items()},
                views={p:("missing" if p not in files else "registered" if baseline.get(p)==files[p]["sha256"]
                         else "preserve") for p in VIEWS},
                custom=[k for k,v in files.items() if k in baseline and baseline[k]!=v["sha256"]],
                blockers=blockers,undo="Verifique a cópia local e reverta pela revisão. Preserve mudanças posteriores.")
    from migration_analyses import migrate
    derived = migrate(root)
    if derived["moves"] or derived["pending"]:
        report["analysis_setup"] = dict(moves=derived["moves"], pending=derived["pending"],
            operation="Atualize pelo setup. Os resultados de análises ficam fora da transação de Work.")
    report["revision"]=digest(encode(report))
    return report
