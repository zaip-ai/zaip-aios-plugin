"""Projeção em leitura do Kanban de PRDs, specs e tasks do projeto."""
from collections import defaultdict
import re
from datetime import datetime, timedelta, timezone

from task_queue import ACTIVE, BLOCKED, DONE, DRAFT, REFINED, READY, approval, identifier, local, read_cards

DEFINITION, PLANNING, READY_COLUMN, EXECUTION = "Definição", "Planejamento", "Pronto para Executar", "Execução"
VERIFY, CANCELLED, FAILED = "Verificação", "Cancelado", "Falhado"
COLUMNS = (DEFINITION, PLANNING, READY_COLUMN, EXECUTION, VERIFY, DONE, BLOCKED, CANCELLED, FAILED)
TASK_COLUMNS = {DRAFT: PLANNING, REFINED: PLANNING, READY: READY_COLUMN, ACTIVE: EXECUTION, DONE: DONE,
                BLOCKED: BLOCKED, CANCELLED: CANCELLED, FAILED: FAILED}
DOCUMENT_COLUMNS = {
    "aprovada": READY_COLUMN, "aprovado": READY_COLUMN, "pronto": READY_COLUMN,
    "em execução": EXECUTION, "em verificação": VERIFY, "em revisão": VERIFY,
    "entregue": DONE, "concluído": DONE, "concluída": DONE,
    "bloqueado": BLOCKED, "bloqueada": BLOCKED, "cancelado": CANCELLED,
    "cancelada": CANCELLED, "falhou": FAILED, "falhado": FAILED, "falhada": FAILED,
}


def documents(folder, kind, root, cache=None):
    rows = {}
    for path in sorted([*folder.glob("*.md"), *folder.glob("[0-9]*/*/*/*.md")]):
        if path.name.casefold() == "readme.md":
            continue
        key = path.stem
        if path.parent != folder:
            parts = path.relative_to(folder).parts[:3]
            prefix = "_".join(parts) + "_"
            if not all(part.isdecimal() for part in parts) or not key.startswith(prefix):
                raise ValueError(f"Data divergente no caminho do documento: {path}")
            key = key[len(prefix):]
        identifier(key)
        if key in rows:
            raise ValueError(f"ID duplicado em {folder.name}: {key}")
        body = cache.get(path,lambda p:p.read_text("utf-8-sig")) if cache else local(path).read_text("utf-8-sig")
        fields = defaultdict(list)
        fence = ""
        for line in body.splitlines():
            line = line.strip()
            if fence:
                if re.fullmatch(re.escape(fence[0]) + "{" + str(len(fence)) + ",}", line):
                    fence = ""
                continue
            delimiter = re.match(r"(`{3,}|~{3,})", line)
            if delimiter:
                fence = delimiter[1]
                continue
            field, sep, value = line.partition(":")
            if sep and field.casefold() in ("estado", "prd", "prd relacionado", "prd relacionado (se houver)"):
                fields["estado" if field.casefold() == "estado" else "prd"].append(value.strip())
        states = fields["estado"]
        if len(states) > 1 or len(fields["prd"]) > 1:
            raise ValueError(f"Metadado ambíguo: {path}")
        status = states[0] if states else "Sem estado"
        initial = DEFINITION if kind == "prd" else PLANNING
        row = {"tipo":kind, "id":key, "estado":status, "coluna":DOCUMENT_COLUMNS.get(status.casefold(), initial),
               "arquivo":path.relative_to(root).as_posix()}
        if status.casefold() not in {"rascunho", *DOCUMENT_COLUMNS}:
            row["aviso"] = "Conferir Estado no documento."
        if kind == "spec" and row["coluna"] == READY_COLUMN and status != "Aprovada":
            row.update(coluna=PLANNING, aviso="A fila exige a linha Estado: Aprovada para a spec.")
        if kind == "spec" and fields["prd"] and fields["prd"][0] not in ("", "-", "[ID]"):
            row["prd"] = identifier(fields["prd"][0])
        rows[key] = row
    return rows


def aggregate(row, children):
    stages = {child["coluna"] for child in children}
    if row["coluna"] == DONE and stages - {DONE}:
        row.update(coluna=VERIFY, aviso="Documento encerrado com itens vinculados pendentes.")
    elif row["coluna"] in (READY_COLUMN, EXECUTION) and stages:
        if FAILED in stages or BLOCKED in stages or CANCELLED in stages:
            row["coluna"] = BLOCKED
        elif stages <= {VERIFY, DONE}:
            row["coluna"] = VERIFY
        elif stages & {EXECUTION, VERIFY, DONE}:
            row["coluna"] = EXECUTION


def board(root, layout, kind, cards=None, *, dashboard_cache=None):
    specs = documents(layout["specs"], "spec", root, dashboard_cache)
    prds = documents(layout["prds"], "prd", root, dashboard_cache)
    tasks = []
    per_spec, per_prd = defaultdict(list), defaultdict(list)
    if cards is None:
        cards = read_cards(layout)
    for card in cards.values():
        status = card["estado"]
        row = {"tipo":"task", "id":card["id"], "estado":status, "coluna":TASK_COLUMNS[status],
               "spec":card["spec"], "area":card["area"], "depende":card["depende"]}
        if status == ACTIVE and card["tentativas"][-1].get("fase") == VERIFY:
            row["coluna"] = VERIFY
        if status == READY:
            waiting = [dep for dep in card["depende"] if dep not in cards or cards[dep]["estado"] != DONE]
            if waiting:
                row.update(coluna=BLOCKED, aviso="Aguarda " + ", ".join(waiting))
            else:
                try:
                    approval(layout, card)
                except (OSError, ValueError) as exc:
                    row.update(coluna=BLOCKED, aviso=str(exc))
        if card.get("pendencia_memoria"):
            row.update(coluna=BLOCKED, aviso="Registro pendente de reconciliação.")
        if card["spec"]:
            per_spec[card["spec"]].append(row)
            if card["spec"] not in specs:
                row["aviso"] = "Spec vinculada ausente."
        tasks.append(row)
    for spec in specs.values():
        children = per_spec[spec["id"]]
        spec.update(tasks=len(children), tasks_concluidas=sum(c["coluna"] == DONE for c in children))
        aggregate(spec, children)
        if spec.get("prd"):
            per_prd[spec["prd"]].append(spec)
            if spec["prd"] not in prds:
                spec["aviso"] = "PRD vinculado ausente."
    for prd in prds.values():
        children = per_prd[prd["id"]]
        prd.update(specs=len(children), specs_concluidas=sum(c["coluna"] == DONE for c in children),
                   tasks=sum(c["tasks"] for c in children), tasks_concluidas=sum(c["tasks_concluidas"] for c in children))
        aggregate(prd, children)
    columns = {label: [] for label in COLUMNS}
    for row in (*prds.values(), *specs.values(), *tasks):
        if kind == "todos" or row["tipo"] == kind or (kind == "avulsa" and row["tipo"] == "task" and not row["spec"]):
            columns[row["coluna"]].append(row)
    return columns


def markdown(columns):
    def cell(row):
        label = row["tipo"].upper() + " " + row["id"]
        if "tasks" in row:
            label += f" · tasks {row['tasks_concluidas']}/{row['tasks']}"
        if "specs" in row:
            label += f" · specs {row['specs_concluidas']}/{row['specs']}"
        if row.get("aviso"):
            label += " · " + row["aviso"]
        return label
    values = list(columns.values())
    table = [list(columns), ["---"] * len(values)]
    for i in range(max(map(len, values), default=0)):
        table.append([cell(items[i]) if i < len(items) else "" for items in values])
    return "\n".join("| " + " | ".join(line) + " |" for line in table)


def summary(cards, args):
    zone = timezone.utc if args.utc else None
    today = datetime.now(timezone.utc).astimezone(zone).date()
    start, end = args.inicio, args.fim
    if args.periodo:
        if start or end:
            raise ValueError("Escolha período relativo ou limites explícitos.")
        end = today
        start = {"hoje":today, "ontem":today-timedelta(days=1),
                 "semana":today-timedelta(days=today.weekday()), "mes":today.replace(day=1),
                 "ultimos-7-dias":today-timedelta(days=6), "ultimos-30-dias":today-timedelta(days=29)}[args.periodo]
        if args.periodo == "ontem":
            end = start
    if start and end and start > end:
        raise ValueError("O início do período deve preceder o fim.")
    event = args.evento or ("criacao" if start or end else None)
    counts = dict.fromkeys(args.status or (DRAFT,REFINED,READY,ACTIVE,VERIFY,BLOCKED,DONE,CANCELLED,FAILED), 0)
    unknown = 0
    for card in cards.values():
        attempts = card["tentativas"]
        status = card["estado"]
        if status == ACTIVE and attempts[-1].get("fase") == VERIFY:
            status = VERIFY
        if status not in counts:
            continue
        if event:
            if event == "criacao":
                stamps = [card.get("criada_em")]
            elif event == "inicio":
                if not attempts:
                    continue
                stamps = [attempts[0].get("inicio")]
            elif event == "conclusao":
                if status != DONE:
                    continue
                stamps = [attempts[-1].get("fim")]
            else:
                stamps = [card.get("criada_em"),card.get("cancelamento",{}).get("data")]
                stamps.extend(move["em"] for move in card.get("movimentos",[]))
                stamps.extend(attempt.get(field) for attempt in attempts for field in ("inicio","fim"))
            dates = [datetime.fromisoformat(t.replace("Z","+00:00")).astimezone(zone).date() for t in stamps if t]
            if not dates:
                unknown += 1
                continue
            if not any((not start or d >= start) and (not end or d <= end) for d in dates):
                continue
        counts[status] += 1
    return {"total":sum(counts.values()),"por_status_atual":counts,"evento":event or "estoque",
            "inicio":str(start) if start else None,"fim":str(end) if end else None,
            "fuso":"UTC" if args.utc else "local","sem_data_comprovada":unknown}
