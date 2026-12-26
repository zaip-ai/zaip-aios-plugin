"""Complemento opcional por ID. Não reescreve a jornada, o PRD ou a Spec de origem."""
from effects import revision
from journeys import by_id, load, source_path
from task_queue import BACKLOG, atomic, exclusive, identifier, local, nonempty, now
from work_layout import detect, directory, document, writable
import json

MAIN = {"audience","problem","source","expected"}
CHILD = {"scope","exclusions","requirements","dependencies","tests"}


def file_for(root, item):
    layout=detect(root)
    if not layout.version:
        raise ValueError("Requer estrutura Work")
    kind = "subjourneys" if item["parent"] else "journeys"
    return local(directory(layout,kind) / ("brief-" + identifier(item["id"]) + ".json"))


def read(root,item):
    path=file_for(root,item)
    if not path.exists():
        return None
    data=document(path)
    if data.get("id")!=item["id"] or type(data.get("version")) is not int or data["version"]!=1:
        raise ValueError("Complemento incompatível")
    validate(item,data["details"])
    return data


def validate(item,details):
    fields = CHILD if item["parent"] else MAIN
    if not isinstance(details,dict) or not fields <= details.keys() or details.keys() - fields - {"references"}:
        raise ValueError("Campos incorretos para este nível")
    if not all(nonempty(details[name]) for name in fields):
        raise ValueError("Informe o conteúdo essencial")
    refs=details.get("references",[])
    if not isinstance(refs,list):
        raise ValueError("Referências inválidas")
    for ref in refs:
        source_path(ref)


def preview(root,key,details):
    item=by_id(load(root)["journeys"])[identifier(key)]
    validate(item,details)
    before=read(root,item)
    return dict(before=before, item=item, details=details, revision=revision([item,before,details]))


def update(root,key,details,expected,authorized):
    if authorized is not True:
        raise ValueError("Confirme o complemento")
    with exclusive(root,BACKLOG):
        writable(detect(root))
        plan=preview(root,key,details)
        if plan["revision"] != expected:
            raise ValueError("Prévia desatualizada")
        item,old=plan["item"],plan["before"]
        path=file_for(root,item)
        if old and old["details"] == details:
            return old
        history=[*old["history"],dict(at=old["at"],details=old["details"])] if old else []
        record=dict(version=1,id=key,at=now(),details=details,history=history)
        local(path.parent,True).mkdir(exist_ok=True,parents=True)
        atomic(path,json.dumps(record,ensure_ascii=False,indent=2).encode(),create=old is None)
        return record
