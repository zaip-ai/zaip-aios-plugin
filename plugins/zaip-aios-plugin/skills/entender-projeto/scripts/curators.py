"""Responsáveis locais. A escala não concede alçada sobre políticas ou sobre execução."""
from datetime import date
import json
from authority import nome_decisor
from effects import revision
from knowledge import AREAS
from task_queue import BACKLOG, exclusive, local, atomic, identifier, nonempty, now
from work_layout import document

DEFAULT={"version":1,"general":None,"areas":{},"journeys":{},"items":{},
         "routine":{"enabled":False,"host":"Codex","days":["mon","thu"],"urgent":False}}


def check(rules):
    if rules.keys()!=DEFAULT.keys() or type(rules["version"]) is not int or rules["version"]!=1:
        raise ValueError("Configuração incompatível")
    if rules["general"] is not None:
        nome_decisor(rules["general"])
    for section in ("areas","journeys","items"):
        for key,name in rules[section].items():
            nome_decisor(name)
            if section=="areas" and key not in AREAS:
                raise ValueError("Área desconhecida")
            if section=="items":
                kind,key=key.split("/",1)
                if kind not in ("tasks","decisions","journeys"):
                    raise ValueError("Referência inválida")
            identifier(key)
    routine=rules["routine"]
    if (routine.keys()!=DEFAULT["routine"].keys() or type(routine["enabled"]) is not bool
            or type(routine["urgent"]) is not bool or routine["host"] not in ("Codex","Dot")
            or not isinstance(routine["days"],list) or not 1<=len(routine["days"])<=2
            or len(set(routine["days"]))!=len(routine["days"])
            or set(routine["days"])-set("mon tue wed thu fri sat sun".split())):
        raise ValueError("Confira host e dias da rotina")
    return rules


def settings(root):
    path=local(root/".agents/zaip-aios/curators.json")
    if not path.exists():
        return json.loads(json.dumps(DEFAULT))
    data=document(path)
    return check(data["current"])


def responsible(rules,row):
    return (rules["items"].get(row["ref"]) or rules["journeys"].get(row.get("journey"))
            or rules["areas"].get(row["area"]) or rules["general"])


def require_owner(root,row,by):
    actual=nome_decisor(by)
    expected=responsible(settings(root),row)
    if expected and nome_decisor(expected).casefold()!=actual.casefold():
        raise ValueError("Responsável divergente para o item")
    return actual


def configure(root,rules,expected,authorized,by,reason):
    name=nome_decisor(by)
    if authorized is not True or not nonempty(reason):
        raise ValueError("Confirme a escala e a fonte da decisão")
    check(rules)
    path=local(root/".agents/zaip-aios/curators.json")
    with exclusive(root,BACKLOG):
        old=settings(root)
        if revision(old)!=expected:
            raise ValueError("Configuração alterada")
        if old["general"] and nome_decisor(old["general"]).casefold()!=name.casefold():
            raise ValueError("Alteração reservada ao responsável geral")
        history=document(path)["history"] if path.exists() else []
        data=dict(current=rules,history=[*history,dict(previous=old,at=now(),by=name,reason=reason)])
        local(path.parent,True).mkdir(exist_ok=True,parents=True)
        atomic(path,json.dumps(data,ensure_ascii=False,indent=2).encode(),create=not path.exists())
        return rules


def routine(root,day=None):
    opts=settings(root)["routine"]
    weekday="mon tue wed thu fri sat sun".split()[(day or date.today()).weekday()]
    return dict(host=opts["host"],due=opts["enabled"] and weekday in opts["days"],
                urgent=opts["enabled"] and opts["urgent"],command="curadoria pendencias",
                automatic_actions=False)
