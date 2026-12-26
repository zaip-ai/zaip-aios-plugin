"""Jornadas do projeto. Consultas não criam arquivos e sugestões não agrupam tarefas."""
import argparse
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata

from task_queue import (AREAS, BACKLOG, atomic, emit, exclusive, identifier, local, nonempty,
                        now, paths, read_cards, strings)

def index_path(root, write=False):
    from work_layout import detect, journey_path, writable
    layout = detect(root)
    return journey_path(writable(layout) if write else layout)


STATES = ("draft", "active", "paused", "done", "archived")
KINDS = ("decision", "delivery", "correction", "release", "documentation")
# Mantenha os marcos antigos na origem ao salvar vínculos e outras alterações.
STORED_KINDS = KINDS + ("rule", "update")
JOURNEY = {"id", "name", "objective", "criteria", "area", "state", "created", "updated", "parent"}
LINK = {"journey", "subjourney", "secondary", "status", "reason"}
EVENT = {"id", "journey", "subjourney", "kind", "title", "source", "date"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(row, keys):
    require(isinstance(row, dict) and row.keys() == keys, "Campos incompatíveis no registro de jornadas.")


def timestamp(value):
    require(nonempty(value), "Data ausente.")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(parsed.tzinfo is not None, "Informe o fuso horário.")
    return parsed


def normalize(value):
    plain = unicodedata.normalize("NFKD", value.casefold()).encode("ascii", "ignore").decode()
    return " ".join(re.findall(r"\w+", plain))


def by_id(rows):
    keys = [identifier(row["id"]) for row in rows]
    require(len(keys) == len({key.casefold() for key in keys}), "IDs repetidos ou ambíguos.")
    return dict(zip(keys, rows))


def check_target(index, row):
    main, child = identifier(row["journey"]), row["subjourney"]
    require(main in index and index[main]["parent"] is None, "A jornada principal precisa existir na raiz.")
    if child is not None:
        require(identifier(child) in index and index[child]["parent"] == main,
                "A subjornada deve pertencer à jornada indicada.")


def check_link(index, link, project):
    fields(link, LINK)
    require(link["status"] in ("confirmed", "suggested", "independent") and nonempty(link["reason"]),
            "Informe situação e motivo do vínculo.")
    second = link["secondary"]
    require(strings(second) and len(second) == len({x.casefold() for x in second}), "Vínculos secundários inválidos.")
    if link["status"] == "independent":
        require(link["journey"] is None and link["subjourney"] is None and not second,
                "Uma tarefa independente não pertence a uma jornada.")
    else:
        check_target(index, link)
        for item in second:
            if "/" in item:
                # É apenas uma referência. Nunca resolva esse valor como caminho no disco.
                other, key = item.split("/", 1)
                require(identifier(other).casefold() != project.casefold(), "No próprio projeto use o ID local.")
                identifier(key)
            else:
                require(item in index and item not in (link["journey"], link["subjourney"]),
                        "Vínculo secundário ausente ou igual ao principal.")


def source_path(value):
    require(nonempty(value), "Indique a fonte do marco.")
    if value.startswith("id:"):
        identifier(value[3:])
        return None
    path = Path(value)
    require(not path.anchor and ":" not in value and "\\" not in value and path.as_posix() == value
            and not set(value.casefold().split("/")) & {"", ".", "..", ".local", ".git"},
            "Use o caminho relativo de uma fonte compartilhável ou id:ID.")
    return path


def validate(data):
    try:
        fields(data, {"version", "company", "project", "journeys", "links", "events", "history"})
        require(type(data["version"]) is int and data["version"] == 1 and nonempty(data["project"])
                and isinstance(data["company"], str) and isinstance(data["links"], dict)
                and all(isinstance(data[k], list) for k in ("journeys", "events", "history")),
                "Formato ou versão de jornadas incompatível.")
        index = by_id(data["journeys"])
        for item in index.values():
            fields(item, JOURNEY)
            require(nonempty(item["name"]) and nonempty(item["objective"]) and item["criteria"]
                    and strings(item["criteria"]) and item["area"] in AREAS and item["state"] in STATES
                    and timestamp(item["created"]) <= timestamp(item["updated"]),
                    "Confira nome, objetivo, critérios, área, estado e datas da jornada.")
            parent = item["parent"]
            if parent is not None:
                require(parent in index and index[parent]["parent"] is None,
                        "Aceitam-se apenas jornadas e filhas diretas de uma raiz existente.")
        require(len({identifier(k).casefold() for k in data["links"]}) == len(data["links"]),
                "IDs de tarefas ambíguos.")
        for link in data["links"].values():
            check_link(index, link, data["project"])
        keys = set()
        for event in by_id(data["events"]).values():
            fields(event, EVENT)
            check_target(index, event)
            source_path(event["source"])
            timestamp(event["date"])
            require(event["kind"] in STORED_KINDS and nonempty(event["title"]), "Marco inválido.")
            key = event_key(event)
            require(key not in keys, "Marco repetido.")
            keys.add(key)
        return data
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValueError("Registro de jornadas incompatível.") from exc


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Chave JSON repetida.")
    return result


def revision(root):
    path = local(index_path(root))
    return sha256(path.read_bytes()).hexdigest() if path.exists() else "absent"


def load(root):
    path = local(index_path(root))
    if not path.exists():
        return dict(version=1, company="", project=Path(root).resolve().name, journeys=[], links={}, events=[], history=[])
    return validate(json.loads(path.read_bytes(), object_pairs_hook=unique))


def store(root, data, before):
    """Escritores compartilham BACKLOG. Uma edição externa também invalida a revisão lida."""
    validate(data)
    target = local(index_path(root, write=True))
    encoded = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
    local(target.parent, True).mkdir(parents=True, exist_ok=True)
    require(revision(root) == before, "O índice mudou. Releia as jornadas e revise a diferença.")
    atomic(target, encoded, create=before == "absent")
    return sha256(encoded).hexdigest()


def remember(data, action, key, old, new):
    data["history"].append(dict(date=now(), action=action, id=key, before=old, after=new))


def make_link(main, child, secondary, status, reason):
    return dict(journey=main, subjourney=child, secondary=secondary, status=status, reason=reason)


def prepare_task(root, args):
    """A criação da tarefa já mantém a trava da fila. Não inferir identidade por assunto."""
    data = load(root)
    require(args.id.casefold() not in {k.casefold() for k in data["links"]},
            "ID já vinculado no histórico. Confira a tarefa anterior.")
    if not args.jornada:
        require(not (args.subjornada or args.secundaria or args.sugerir), "Indique --jornada.")
        return None
    status = "suggested" if args.sugerir else "confirmed"
    link = make_link(args.jornada, args.subjornada, args.secundaria, status,
                     args.motivo_jornada or "Indicação na criação da tarefa.")
    index = by_id(data["journeys"])
    check_link(index, link, data["project"])
    require(all(index[k]["state"] in (("draft", "active") if args.sugerir else ("active",))
                for k in [args.jornada, args.subjornada] if k),
            "Selecione uma jornada ativa para a nova tarefa.")
    return link


def bind_task(root, key, link):
    before = revision(root)
    data = load(root)
    previous = data["links"].get(key)
    if previous == link:
        return
    require(previous is None, "Vínculo concorrente. Confira o registro antes de reconciliar.")
    data["links"][key] = link
    remember(data, "link", key, None, link)
    store(root, data, before)


def event_key(event):
    return tuple(event[k] for k in ("journey", "subjourney", "kind", "source", "title"))


def add_event(root, data, args):
    require(args.tipo in KINDS, "Tipo de marco inválido.")
    if args.tipo == "decision":
        require(args.aprovar, "Confirme a aprovação documentada da decisão com --aprovar.")
    path = source_path(args.fonte)
    if path is not None:
        require(not path.as_posix().casefold().startswith((".agents/memories/conversations/",
                                                            ".agents/memories/analyses/")),
                "Use como fonte a decisão ou a entrega vigente.")
        require(local(root / path).is_file(), "A fonte do marco deve existir.")
    event = dict(journey=args.jornada, subjourney=args.subjornada, kind=args.tipo, title=args.titulo.strip(),
                 source=args.fonte, date=now())
    check_target(by_id(data["journeys"]), event)
    key = event_key(event)
    for item in data["events"]:
        if event_key(item) == key:
            return item
    event["id"] = "EV-" + sha256(json.dumps(key).encode()).hexdigest()[:24]
    data["events"].append(event)
    return event


def check_task(layout, data, key):
    task = read_cards(layout, only=key)[key]
    require("jornada_pendente" not in task, "Reconcilie primeiro a criação da tarefa.")
    for field in ("project", "projeto"):
        require(not task.get(field) or task[field] == data["project"], "Tarefa de outro projeto.")
    for field in ("company", "empresa"):
        require(not task.get(field) or task[field] == data["company"], "Tarefa de outra empresa.")


def change_link(root, data, args):
    key = identifier(args.id)
    check_task(paths(root), data, key)
    old = data["links"].get(key)
    if args.action == "separar":
        link = make_link(None, None, [], "independent", args.motivo)
    elif args.action == "confirmar":
        require(old and old["status"] == "suggested", "Não há sugestão pendente para esta tarefa.")
        link = dict(old, status="confirmed", reason=args.motivo or old["reason"])
    else:
        require(not old or old["status"] != "confirmed" or args.action == "mover",
                "Use mover para corrigir um vínculo confirmado.")
        status = "confirmed" if args.aprovar else "suggested"
        link = make_link(args.jornada, args.subjornada, args.secundaria, status, args.motivo)
    check_link(by_id(data["journeys"]), link, data["project"])
    if link["status"] == "confirmed":
        index = by_id(data["journeys"])
        require(all(index[k]["state"] != "draft" for k in (link["journey"], link["subjourney"]) if k),
                "A jornada em rascunho só aceita sugestões.")
    if old != link:
        data["links"][key] = link
        remember(data, args.action, key, old, link)
    return link


def change_journey(data, args, before):
    index = by_id(data["journeys"])
    key = identifier(args.id)
    old = index.get(key)
    if args.action == "criar":
        require(not old, "ID já existente.")
        if before == "absent":
            data.update(company=args.empresa or "", project=args.projeto or data["project"])
        require(args.empresa in (None, data["company"]) and args.projeto in (None, data["project"]),
                "Empresa ou projeto divergente.")
        item = dict(id=key, created=now(), state="active", parent=args.pai)
    else:
        require(old, "Jornada ausente.")
        item = old.copy()
    for field, value in (("name", args.nome), ("objective", args.objetivo), ("criteria", args.criterio),
                         ("area", args.area), ("state", args.estado)):
        if value is not None:
            item[field] = value
    if old == item:
        return old
    item["updated"] = now()
    if old:
        data["journeys"][data["journeys"].index(old)] = item
    else:
        data["journeys"].append(item)
    remember(data, args.action, key, old, item)
    return item


def import_patch(root, data, before, path):
    patch = json.loads(local(path).read_bytes(), object_pairs_hook=unique)
    fields(patch, {"version", "project", "journeys", "links"} | ({"revision"} if "revision" in patch else set()))
    require(type(patch["version"]) is int and patch["version"] == 1 and patch["project"] == data["project"]
            and isinstance(patch["journeys"], list) and isinstance(patch["links"], dict),
            "Confirme o projeto e o formato das correções.")
    require(patch.get("revision", before) == before, "Arquivo desatualizado. Atualize o painel e revise novamente.")
    current = by_id(data["journeys"])
    count = 0
    for key, item in by_id(patch["journeys"]).items():
        fields(item, JOURNEY)
        old = current.get(key)
        if old == item:
            continue
        if old:
            require("revision" in patch and item["created"] == old["created"]
                    and item["updated"] == old["updated"], "Releia a revisão antes de alterar a jornada.")
            item["updated"] = now()
        current[key] = item
        remember(data, "import-journey", key, old, item)
        count += 1
    data["journeys"] = list(current.values())
    layout = paths(root)
    for key, link in patch["links"].items():
        old = data["links"].get(key)
        if old == link:
            continue
        require(old is None or "revision" in patch, "Releia a revisão antes de corrigir vínculos.")
        check_task(layout, data, key)
        data["links"][key] = link
        remember(data, "import-link", key, old, link)
        count += 1
    return {"alteracoes": count}


def run(root, args):
    if args.action == "listar":
        if args.completo and any(x is not None for x in (args.buscar, args.area, args.estado, args.tarefa)):
            raise ValueError("Use --completo isoladamente ou retire-o para consultar um recorte.")
        before = revision(root)
        data = load(root)
        require(revision(root) == before, "O índice mudou. Tente a consulta novamente.")
        rows = data["journeys"]
        if args.tarefa is not None:
            key = identifier(args.tarefa)
            link = data["links"].get(key)
            selected = set()
            if link:
                selected.update([link["journey"], link["subjourney"], *link["secondary"]])
                # Inclua as raízes de subjornadas secundárias locais, sem listar suas irmãs.
                selected.update(row["parent"] for row in rows if row["id"] in selected)
            rows = [row for row in rows if row["id"] in selected]
        if args.buscar is not None:
            needle = normalize(args.buscar)
            require(needle, "Informe um termo de busca.")
            rows = [row for row in rows if needle in normalize(" ".join(
                [row["id"], row["name"], row["objective"], *row["criteria"]]))]
        if args.area:
            rows = [row for row in rows if row["area"] == args.area]
        if args.estado:
            rows = [row for row in rows if row["state"] == args.estado]
        result = dict(version=1, project=data["project"], company=data["company"], revision=before, journeys=rows)
        if args.completo:
            events = [event for event in data["events"] if event["kind"] in KINDS]
            result.update(links=data["links"], events=events, history=data["history"])
        if args.tarefa is not None:
            result["links"] = {key: link}
        return result
    from project_config import consultar
    with exclusive(root, BACKLOG):
        require(consultar(root)["ativo"], "Projeto pausado.")
        before = revision(root)
        data = load(root)
        if args.revisao is not None:
            require(args.revisao == before, "A revisão mudou. Releia as jornadas.")
        original = len(data["history"]), len(data["events"])
        if args.action == "importar":
            result = import_patch(root, data, before, args.arquivo)
        elif args.action == "evento":
            result = add_event(root, data, args)
        elif args.action in ("criar", "editar"):
            result = change_journey(data, args, before)
        else:
            result = change_link(root, data, args)
        changed = original != (len(data["history"]), len(data["events"]))
        digest = store(root, data, before) if changed else before
        if changed:
            from dashboard import refresh_project
            refresh_project(root)
        return {"revision": digest, "alterado": changed, "resultado": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    query = commands.add_parser("listar")
    query.add_argument("--buscar")
    query.add_argument("--area", choices=AREAS)
    query.add_argument("--estado", choices=STATES)
    query.add_argument("--tarefa")
    query.add_argument("--completo", action="store_true")
    for action in ("criar", "editar", "vincular", "mover", "separar", "confirmar", "evento", "importar"):
        cmd = commands.add_parser(action)
        cmd.add_argument("--revisao", help="SHA-256 do índice consultado, ou absent")
        if action not in ("evento", "importar"):
            cmd.add_argument("id")
        if action in ("editar", "vincular", "mover", "separar", "confirmar", "importar"):
            cmd.add_argument("--aprovar", action="store_true", required=action != "vincular")
        if action in ("criar", "editar"):
            new = action == "criar"
            cmd.add_argument("--nome", required=new)
            cmd.add_argument("--objetivo", required=new)
            cmd.add_argument("--criterio", action="append", required=new)
            cmd.add_argument("--area", choices=AREAS, required=new)
            cmd.add_argument("--estado", choices=STATES)
            if new:
                cmd.add_argument("--pai")
                cmd.add_argument("--empresa")
                cmd.add_argument("--projeto")
        if action in ("vincular", "mover", "evento"):
            cmd.add_argument("--jornada", required=True)
            cmd.add_argument("--subjornada")
        if action in ("vincular", "mover"):
            cmd.add_argument("--secundaria", action="append", default=[])
        if action in ("vincular", "mover", "separar", "confirmar"):
            cmd.add_argument("--motivo", required=action != "confirmar")
        if action == "evento":
            cmd.add_argument("--tipo", choices=KINDS, required=True)
            cmd.add_argument("--titulo", required=True)
            cmd.add_argument("--fonte", required=True)
            cmd.add_argument("--aprovar", action="store_true", help="Atestar decisão já aprovada")
        if action == "importar":
            cmd.add_argument("arquivo", type=Path)
    try:
        root = Path.cwd()
        tool = Path(__file__).resolve()
        require(tool.parent.parts[-2:] != (".agents", "tools") or tool.parents[2] == root,
                "Execute na raiz do projeto responsável.")
        emit(run(root, parser.parse_args()))
    except (OSError, KeyError, ValueError, TypeError) as exc:
        parser.exit(1, f"Jornadas: {exc}\n")


if __name__ == "__main__":
    main()
