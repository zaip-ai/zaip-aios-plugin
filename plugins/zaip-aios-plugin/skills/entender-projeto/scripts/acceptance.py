"""Separe validação da entrega, critérios agregados e medição do resultado posterior."""
import json

from authority import nome_decisor
from task_queue import BACKLOG, DONE, atomic, exclusive, identifier, local, nonempty, paths, read_cards, now
from work_layout import detect, directory, document, writable
import journeys


def criteria(root,key):
    from brief import read
    row=read_cards(paths(root),only=identifier(key))[key]
    data=journeys.load(root)
    link=data["links"].get(key,{})
    groups=[]
    if link.get("status")=="confirmed":
        index=journeys.by_id(data["journeys"])
        for level in ("journey","subjourney"):
            if not link[level]:
                continue
            item=index[link[level]]
            extra=read(root,item) if detect(root).version else None
            details=extra["details"] if extra else {}
            groups.append(dict(id=item["id"],criteria=item["criteria"],objective=item["objective"],
                               expected=details.get("expected"),tests=details.get("tests")))
    last=row["tentativas"][-1] if row["tentativas"] else {}
    proof=last.get("evidencias",{})
    delivered=row["estado"]==DONE and all(nonempty(proof.get(c)) for c in row["criterios"])
    return dict(id=key,groups=groups,expected=row["escopo"],criteria=row["criterios"],
                evidence=proof,delivered=delivered,validation=row.get("validacao"),checks=list(row.get("checks",{})))


def outcome(root,key,metric,target,observed,source,by):
    """Registre uma observação sem encerrar, reabrir ou aprovar uma tarefa."""
    if not all(map(nonempty,(metric,target,observed,source))):
        raise ValueError("Informe métrica, meta, resultado e fonte")
    journeys.source_path(source)
    with exclusive(root,BACKLOG):
        layout=writable(detect(root))
        item=journeys.by_id(journeys.load(root)["journeys"])[identifier(key)]
        if not layout.version or item["parent"]:
            raise ValueError("Use a jornada principal em Work")
        path=local(directory(layout,"journeys")/("outcome-"+key+".json"))
        data=document(path) if path.exists() else dict(version=1,id=key,observations=[])
        if data["id"]!=key or data["version"]!=1:
            raise ValueError("Série divergente")
        data["observations"].append(dict(metric=metric,target=target,observed=observed,source=source,
                                         at=now(),by=nome_decisor(by)))
        atomic(path,json.dumps(data,ensure_ascii=False,indent=2).encode(),create=not path.exists())
        return data
