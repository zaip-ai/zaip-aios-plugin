"""Revisões de texto e exceções declaradas pela autoridade humana da regra.

Uma autorização registrada não autentica pessoas nem permite executar uma tarefa.
O projeto e as permissões de escrita continuam sendo a fronteira de confiança.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from uuid import uuid4

from authority import nome_decisor
from effects import revision
from knowledge import save, target, verify
from project_config import consultar
from retrieval import area_id, taxonomy
from search_records import instant, _live, scope
from task_queue import ACTIVE, BACKLOG, READY, atomic, exclusive, identifier, local, nonempty, now
from work_layout import detect, document, journey_path, task_paths, unique, writable


def current(root, area, key):
    if local(root / ".local/zaip-aios/decision-pending.json").exists():
        raise ValueError("Reconcilie a aprovação interrompida")
    rule = verify(document(target(root, "policies", key, area)))
    if (rule["kind"], rule["id"], rule["area"]) != ("policies", key, area):
        raise ValueError("Identidade de regra divergente")
    if type(rule.get("rule_version", 1)) is not int or rule.get("rule_version", 1) < 1:
        raise ValueError("Versão de regra inválida")
    return rule


def authority(rule):
    return nome_decisor(rule.get("authority") or rule["approved_by"])


def decision(rule, by, reason, authorized):
    person = nome_decisor(by)
    if authorized is not True or not nonempty(reason) or person.casefold() != authority(rule).casefold():
        raise ValueError("Exige confirmação e justificativa da autoridade da regra")
    if not _live(rule, rule["area"], datetime.now(timezone.utc)):
        raise ValueError("Regra fora da vigência")
    return person


def draft_path(root, candidate):
    return local(root / ".agents/work/rule-reviews" / (identifier(candidate) + ".json"))


def read_draft(root, rule, candidate, expected):
    draft = document(draft_path(root, candidate))
    if (draft["candidate"] != candidate or draft["area"] != rule["area"] or draft["key"] != rule["id"]
            or revision(draft) != expected or draft["base"] != revision(rule)):
        raise ValueError("Candidata ou regra alterada. Compare as versões e refaça a prévia")
    return draft


def preview(rule, draft):
    return dict(candidate=draft["candidate"], revision=revision(draft), base=draft["base"],
                previous=rule["text"], text=draft["text"], author=draft["author"], reason=draft["reason"],
                authority=authority(rule), rule_version=rule.get("rule_version", 1), status="pending")


def propose(root, rule, text, author, reason, *, candidate=None, expected=None):
    if not all(map(nonempty, (text, author, reason))) or text == rule["text"]:
        raise ValueError("Identifique autor, justificativa e novo texto")
    if bool(candidate) != bool(expected):
        raise ValueError("Identifique a candidata e sua revisão")
    old = read_draft(root, rule, candidate, expected) if candidate else None
    candidate = candidate or "REV-" + uuid4().hex
    path = draft_path(root, candidate)
    draft = dict(candidate=candidate, area=rule["area"], key=rule["id"], base=revision(rule),
                 text=text, author=author, reason=reason, at=now(), history=[])
    if old:
        draft["history"] = [*old["history"], {k:v for k,v in old.items() if k != "history"}]
    local(path.parent, True).mkdir(parents=True, exist_ok=True)
    atomic(path, json.dumps(draft, ensure_ascii=False, indent=2).encode(), create=not old)
    return preview(rule, draft)


def approve(root, rule, candidate, expected, by, reason, authorized=False):
    reviewer = decision(rule, by, reason, authorized)
    draft = read_draft(root, rule, candidate, expected)
    if not nonempty(draft["text"]):
        raise ValueError("Candidata sem texto")
    # Somente o texto passa da candidata para o escopo aprovado. Alçada,
    # nível, escopo e vencimento não são editáveis por este caminho.
    previous = {k:v for k,v in rule.items() if k != "history"}
    at = now()
    source = "work/rule-reviews/" + candidate
    updated = dict(rule, text=draft["text"], rule_version=rule.get("rule_version", 1)+1,
                   effective_at=at, approved_by=reviewer, approved_at=at, validity="active",
                   changes=dict(candidate=candidate, revision=expected, by=reviewer, reason=reason, at=at),
                   history=[*rule.get("history", []), previous],
                   sources=[*rule["sources"], source], exceptions=[])
    save(root, updated, create=False)
    return dict(status="approved", key=updated["id"], candidate=candidate, revision=revision(updated),
                rule_version=updated["rule_version"])


def _work(root, task, journey):
    """Leia apenas o vínculo indicado, nunca toda a fila ou o histórico."""
    if not (bool(task) ^ bool(journey)):
        raise ValueError("Indique exatamente uma tarefa ou jornada")
    layout = detect(root)
    if task:
        key = identifier(task)
        card = document(task_paths(layout, only=key)[key])
        if card["estado"] not in (READY, ACTIVE):
            raise ValueError("A tarefa precisa estar pronta ou em execução")
        return "tasks/" + key, card
    key = identifier(journey)
    from journeys import by_id, validate
    item = by_id(validate(document(journey_path(layout)))["journeys"])[key]
    if item["state"] != "active":
        raise ValueError("Jornada não está ativa")
    return "journeys/" + key, item


def binding(rule, *, area, agent, activity, entity, environment, task=None, journey=None):
    values = (agent, entity, environment, activity)
    if any(not nonempty(v) or "*" in v or v != v.strip() for v in values):
        raise ValueError("Delimite agente, entidade, ambiente e atividade")
    return dict(rule=rule["id"], rule_version=rule.get("rule_version", 1), owner=rule["area"], area=area,
                agent=agent, entity=entity, environment=environment, activity=activity, task=task, journey=journey)


def grant(root, rule, expected, by, reason, until, source, authorized=False, **scope_data):
    reviewer = decision(rule, by, reason, authorized)
    if expected != revision(rule):
        raise ValueError("Regra alterada. Confirme a versão vigente")
    if rule["level"] == "guideline":
        raise ValueError("Justifique a adaptação da orientação em verificar")
    ref, item = _work(root, scope_data.get("task"), scope_data.get("journey"))
    fields = binding(rule, area=area_id(item["area"]), **scope_data)
    expiry = instant(until)
    if (ref != source or expiry <= datetime.now(timezone.utc) or
            (rule.get("expires_at") and expiry > instant(rule["expires_at"])) or
            reviewer.casefold() == fields["agent"].casefold() or
            not _live(rule, fields["area"], datetime.now(timezone.utc)) or
            scope(rule, taxonomy(root), fields["activity"], fields["entity"], fields["environment"]) is not True):
        raise ValueError("Exceção fora de escopo, fonte, autoridade ou vigência")
    record = dict(fields, source=source, approved_at=now(), approved_by=reviewer, reason=reason, until=until)
    updated = dict(rule, exceptions=[*rule.get("exceptions", []), record])
    save(root, updated, create=False)
    return dict(status="granted", revision=revision(updated), exception=record)


def exemption(rule, at, *, root, area, agent, activity, entity, environment, task=None, journey=None,
              work_cache=None):
    """Somente registros persistidos no plano ou na regra, nunca permissões do pedido."""
    if root is None or not agent or not (task or journey) or not all((activity, entity, environment)):
        return None
    try:
        fields = binding(rule, area=area, agent=agent, entity=entity, activity=activity,
                         environment=environment, task=task, journey=journey)
        cache = {} if work_cache is None else work_cache
        if (task,journey) not in cache:
            cache[task,journey] = _work(root, task, journey)
        ref, item = cache[task,journey]
        owner = authority(rule)
        if area_id(item["area"]) != area or owner.casefold() == agent.casefold():
            return None
        for exc in [*rule.get("exceptions", []), *item.get("rule_exceptions", [])]:
            if (isinstance(exc, dict) and type(exc.get("rule_version")) is int
                    and exc.get("authorized", True) is True and not exc.get("revoked_at")
                    and all(exc.get(k) == v for k,v in fields.items()) and exc.get("source") == ref
                    and nonempty(exc.get("reason")) and nome_decisor(exc["approved_by"]).casefold() == owner.casefold()
                    and instant(rule.get("approved_at") or rule["effective_at"]) <= instant(exc["approved_at"])
                    and instant(exc["approved_at"]) <= at < instant(exc["until"])
                    and (not rule.get("expires_at") or instant(exc["until"]) <= instant(rule["expires_at"]))):
                return exc
    except (KeyError, TypeError, ValueError, OSError, AttributeError):
        return None
    return None


def check(root, rule, *, agent=None, entity=None, environment=None, activity=None,
          task=None, journey=None, reason=None):
    at = datetime.now(timezone.utc)
    area = rule["area"]
    if task or journey:
        _, item = _work(root, task, journey)
        area = area_id(item["area"])
    fit = scope(rule, taxonomy(root), activity, entity, environment)
    if not _live(rule, area, at) or fit is False:
        return dict(status="outside", rule=rule["id"])
    if fit is not True:
        return dict(status="scope_missing", rule=rule["id"], fields=fit)
    if rule["level"] == "guideline" and nonempty(reason):
        return dict(status="adapt", rule=rule["id"], reason=reason)
    grant = exemption(rule, at, root=root, area=area, agent=agent, activity=activity,
                      entity=entity, environment=environment, task=task, journey=journey)
    if grant:
        return dict(status="exception", rule=rule["id"], source=grant["source"], until=grant["until"])
    return dict(status="follow", rule=rule["id"], level=rule["level"], text=rule["text"])


COMMANDS = ("ver", "propor", "editar", "aprovar", "excecao", "verificar")


def dispatch(root, command, payload):
    data = dict(payload)
    area, key = area_id(data.pop("area")), identifier(data.pop("key"))
    if command in ("ver", "verificar"):
        rule = current(root, area, key)
        if command == "ver" and "candidate" in data:
            draft = document(draft_path(root, data["candidate"]))
            if (draft["candidate"], draft["area"], draft["key"]) != (data["candidate"], area, key):
                raise ValueError("Identidade de candidata divergente")
            status = ("approved" if rule.get("changes", {}).get("revision") == revision(draft)
                      else "stale" if draft["base"] != revision(rule) else "pending")
            return dict(preview(rule, draft), status=status)
        if command == "ver":
            return dict(revision=revision(rule), rule={k:v for k,v in rule.items() if k != "history"})
        return check(root, rule, **data)
    with exclusive(root, BACKLOG):
        if not consultar(root)["ativo"]:
            raise ValueError("Projeto pausado")
        layout = writable(detect(root))
        if not layout.version:
            raise ValueError("Conclua a migração para Work")
        rule = current(root, area, key)
        if command in ("propor", "editar"):
            required = {"text", "author", "reason"} | ({"candidate", "expected"} if command == "editar" else set())
            if set(data) != required:
                raise ValueError("Informe somente os campos da candidata")
            return propose(root, rule, **data)
        if command == "aprovar":
            return approve(root, rule, **data)
        if command == "excecao":
            return grant(root, rule, **data)
        raise ValueError("Operação desconhecida")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=COMMANDS)
    opt = cli.parse_args()
    try:
        root = Path.cwd().resolve()
        folder = Path(__file__).resolve().parent
        if folder.parts[-2:] == (".agents", "tools") and folder.parents[1] != root:
            raise ValueError("Execute na raiz do projeto")
        request = json.load(sys.stdin, object_pairs_hook=unique)
        if not isinstance(request, dict):
            raise ValueError("Informe objeto JSON")
        print(json.dumps(dispatch(root, opt.command, request), ensure_ascii=False))
    except (ValueError, OSError, TypeError, KeyError, AttributeError, RecursionError) as exc:
        cli.exit(1, f"Revisão interrompida. {exc}\n")
