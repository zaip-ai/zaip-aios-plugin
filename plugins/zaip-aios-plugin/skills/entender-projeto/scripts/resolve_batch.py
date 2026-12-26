"""Aplique respostas humanas por referência e revisão, sem liberar execução."""
from datetime import date
from argparse import Namespace

import approval
from curators import require_owner
from effects import revision
from pending_items import items
from task_queue import BACKLOG, exclusive, identifier, nonempty, now, paths, read_cards, save, scope_hash, DRAFT, REFINED, guard_work
from knowledge import save as save_record
import journeys


def check(root, actions, by):
    if not isinstance(actions,list) or not actions or len(actions)>50:
        raise ValueError("Indique até cinquenta respostas individuais")
    current={row["ref"]:row for row in items(root)}
    seen=set()
    plans=[]
    effects=set()
    for action in actions:
        if not isinstance(action,dict) or action.keys()-{"ref","revision","action","reason","until","plan","expected"}:
            raise ValueError("Resposta incompatível")
        ref=action["ref"]
        if ref in seen or ref not in current:
            raise ValueError("ID ausente, repetido ou fora da seleção")
        seen.add(ref)
        row=current[ref]
        if row["revision"]!=action["revision"] or not nonempty(action.get("reason")):
            raise ValueError("Releia a pendência e informe o motivo")
        require_owner(root,row,by)
        kind,key,verb=row["kind"],row["id"],action["action"]
        if verb=="defer":
            date.fromisoformat(action["until"])
        elif "until" in action:
            raise ValueError("Data apenas para replanejamento")
        if (kind!="decisions" or verb!="approve") and ("plan" in action or "expected" in action):
            raise ValueError("Efeito não permitido")
        if kind=="decisions":
            if verb not in ("approve","reject","defer"):
                raise ValueError("Ação não permitida para proposta")
            if verb!="defer":
                options=action.get("plan",{})
                if not isinstance(options,dict) or options.keys()-{"spec","effective_at","expires_at","overlap_review","instruction"}:
                    raise ValueError("Prévia inválida")
                plan=approval.preview(root,key,verb,**options)
                if (options or plan["source_revisions"] or "expected" in action) and plan["revision"]!=action.get("expected"):
                    raise ValueError("Confirme a prévia exata do efeito")
                writes=approval.changes(plan,by,action["reason"])
                for _,change in writes:
                    slot=(change["area"],change["kind"],change["id"])
                    if slot in effects:
                        raise ValueError("Dois efeitos no mesmo destino")
                    effects.add(slot)
                plans.append((action,row,writes))
                continue
        elif kind=="tasks":
            if verb not in ("refine","reject","defer") or row["status"] not in (DRAFT,REFINED):
                raise ValueError("A curadoria não libera nem modifica execuções")
            card=read_cards(paths(root),only=key)[key]
            if "pendencia_memoria" in card or "jornada_pendente" in card:
                raise ValueError("Reconcilie primeiro a tarefa")
        elif kind=="journeys":
            if verb not in ("approve","reject"):
                raise ValueError("Revise explicitamente a jornada")
        plans.append((action,row,None))
    return plans


def resolve(root,actions,by,authorized=False):
    if authorized is not True:
        raise ValueError("Confirme cada item da resposta")
    with exclusive(root,BACKLOG):
        if approval.pending(root).exists():
            raise ValueError("Reconcilie a decisão anterior")
        layout=paths(root)
        guard_work(layout)
        plans=check(root,actions,by)
        changes=[]
        groups=journeys.load(root)
        oldrev=journeys.revision(root)
        for action,row,writes in plans:
            verb,key=action["action"],row["id"]
            event=dict(por=by,em=now(),motivo=action["reason"],action=verb)
            if writes:
                changes.extend(writes)
            elif row["kind"]=="decisions":
                before=approval.read(root,"decisions",key)
                changes.append((before,dict(before,revisit_at=action["until"],history=[*before["history"],event])))
            elif row["kind"]=="journeys":
                group=journeys.by_id(groups["journeys"])[key]
                prior=group.copy()
                group.update(state="active" if verb=="approve" else "archived",updated=now())
                journeys.remember(groups,"review",key,prior,dict(group,review=event))
        if changes:
            import json
            from task_queue import atomic
            journal=dict(revision=revision(actions),writes=changes,digest=revision(changes))
            atomic(approval.pending(root),json.dumps(journal).encode(),create=True)
            approval.replay(root,journal["revision"])
        if any(row["kind"]=="journeys" for _,row,_ in plans):
            journeys.store(root,groups,oldrev)
        for action,row,_ in plans:
            if row["kind"]!="tasks":
                continue
            key=row["id"]
            card=read_cards(layout,only=key)[key]
            if revision([card,groups["links"].get(key,{})])!=action["revision"]:
                raise ValueError("Tarefa modificada durante a revisão")
            event=dict(por=by,em=now(),motivo=action["reason"],action=action["action"])
            if action["action"]=="refine":
                card.setdefault("refinamentos",[]).append(dict(event,escopo=scope_hash(card)))
                card["estado"]=REFINED
                card.pop("revisit_at",None)
            elif action["action"]=="reject":
                card["estado"]="Cancelado"
            else:
                card["revisit_at"]=action["until"]
            card.setdefault("curadoria",[]).append(event)
            save(layout,card)
        return dict(updated=[a["ref"] for a,_,_ in plans],released=[])
