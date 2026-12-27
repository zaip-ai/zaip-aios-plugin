"""Arquivamento profundo optativo de registros encerrados e restauração verificável."""
from hashlib import sha256
import json
import re

from consolidation import historical
from history_manual import diagnose, ensure_manual
from knowledge import DERIVED, validate_origin
from migration_analyses import protected_analyses
from task_queue import BACKLOG, exclusive, identifier, local, atomic
from work_layout import detect, document, writable

ALLOWED={"work":{"tasks"},"memories":{"analyses","insights","learnings","deliveries"}}


def digest(path):
    return sha256(local(path).read_bytes()).hexdigest()


def locations(root,query,expected,entry):
    if not re.fullmatch("[0-9a-f]{64}",expected):
        raise ValueError("Revisão inválida")
    kind,key=entry["ref"].split("/",1)
    domain=query["domain"]
    if kind not in ALLOWED[domain]:
        raise ValueError("Origem protegida")
    name=identifier(key)+".json"
    base=root/".agents"/domain
    origin=local((base/"analyses" if kind in DERIVED else base)/kind/name)
    legacy = kind in DERIVED and entry["source"]==f".agents/memories/{kind}/{name}"
    if not legacy and entry["source"]!=origin.relative_to(root).as_posix():
        raise ValueError("Origem divergente")
    copy=local(historical(root,query)/"originals"/expected[:24]/kind/name)
    return origin,copy


def selection(root,query,expected,refs):
    folder=historical(root,query)
    if not isinstance(expected,str) or not re.fullmatch("[0-9a-f]{64}",expected):
        raise ValueError("Informe a revisão integral")
    mapping=document(local(folder/(expected[:24]+".json")))
    if (mapping.get("version")!=1 or mapping["query"]!=query or mapping["revision"]!=expected
            or not local(folder/(expected[:24]+".md")).is_file()):
        raise ValueError("Consolide e confira o recorte antes do arquivo profundo")
    if not isinstance(refs,list) or not refs or len(set(refs))!=len(refs):
        raise ValueError("Confirme cada referência uma vez")
    index={entry["ref"]:entry for entry in mapping["entries"]}
    if set(refs)-index.keys():
        raise ValueError("Referência fora da prévia")
    return [(index[ref],*locations(root,query,expected,index[ref])) for ref in refs]


def restore(root,query,expected,refs,*,manual=False,authorized=False):
    ensure_manual(manual)
    if authorized is not True:
        raise ValueError("A restauração exige autorização")
    with exclusive(root), exclusive(root,BACKLOG):
        layout=writable(detect(root))
        if query["domain"]=="work" and not layout.version:
            raise ValueError("Restauração de tarefas exige Work confirmado")
        chosen=selection(root,query,expected,refs)
        for entry,path,copy in chosen:
            if digest(copy)!=entry["sha256"] or (path.exists() and digest(path)!=entry["sha256"]):
                raise ValueError("Conflito ou arquivo alterado")
            row=document(copy)
            if row["id"]!=path.stem:
                raise ValueError("Identidade divergente")
            if query["domain"]=="memories":
                if row.get("kind")!=path.parent.name:
                    raise ValueError("Tipo de memória divergente")
                if row["kind"] in DERIVED:
                    validate_origin(root,row)
                    if local(root/".agents/memories"/row["kind"]/path.name).exists():
                        raise ValueError("Concilie primeiro a cópia anterior do resultado")
        if query["domain"]=="work":
            from task_queue import paths, read_cards, graph
            projected=read_cards(paths(root))
            for _,path,copy in chosen:
                restored=read_cards({"tasks":copy.parent},only=path.stem)
                if any(k.casefold()==path.stem.casefold() and k!=path.stem for k in projected):
                    raise ValueError("Identidade ambígua")
                projected.update(restored)
            graph(projected)
        for entry,path,copy in chosen:
            if not path.exists():
                local(path.parent,True).mkdir(exist_ok=True,parents=True)
                atomic(path,copy.read_bytes(),create=True)
            if digest(path)!=entry["sha256"]:
                raise ValueError("Restauração não conferida")
        return dict(restored=refs)


def referenced(root, entry, path):
    """Proteja referências explícitas em contexto, memórias e planejamento local."""
    label=entry["ref"]
    wanted=(label, entry["source"], "id:"+path.stem)
    if label.startswith("analyses/"):
        origins = protected_analyses(root)
        if path.stem in origins or None in origins:
            return True
    for name in ("context","memories","decisions","work"):
        base=local(root/".agents"/name,True)
        if not base.exists():
            continue
        for candidate in base.rglob("*"):
            if (candidate==path or candidate.suffix.lower() not in (".md",".json")
                    or "historical" in candidate.relative_to(base).parts):
                continue
            text=local(candidate).read_text("utf8")
            if any(v in text for v in wanted):
                return True
    return False


def archive(root,query,expected,refs,*,manual=False,authorized=False,confirmed_paths=None):
    ensure_manual(manual)
    if authorized is not True:
        raise ValueError("O arquivamento profundo exige autorização específica")
    with exclusive(root), exclusive(root,BACKLOG):
        if not writable(detect(root)).version:
            raise ValueError("Use a estrutura Work já migrada")
        plan=diagnose(root,manual=True,**query)
        if plan["revision"]!=expected:
            raise ValueError("Prévia desatualizada")
        eligible={row["ref"]:row["digest"] for row in plan["selected"] if row["deep"]}
        chosen=selection(root,query,expected,refs)
        if confirmed_paths!=[entry["source"] for entry,_,_ in chosen]:
            raise ValueError("Confirme os caminhos exatos a retirar da área ativa")
        for entry,path,copy in chosen:
            if eligible.get(entry["ref"])!=entry["sha256"] or digest(path)!=entry["sha256"]:
                raise ValueError("Registro protegido ou alterado")
            if query["domain"]=="work" and document(path)["depende"]:
                raise ValueError("Preserve tarefas com dependências")
            if referenced(root,entry,path):
                raise ValueError("Há referência ativa ao registro")
            local(copy.parent,True).mkdir(parents=True,exist_ok=True)
            if not copy.exists():
                atomic(copy,path.read_bytes(),create=True)
            if digest(copy)!=entry["sha256"] or document(copy)["id"]!=path.stem:
                raise ValueError("Recuperação não confirmada")
            # Ensaie a restauração antes de tocar em qualquer original.
            from tempfile import TemporaryDirectory
            from pathlib import Path
            with TemporaryDirectory(dir=copy.parent) as trial:
                restored=Path(trial)/path.name
                atomic(restored,copy.read_bytes(),create=True)
                if digest(restored)!=entry["sha256"] or document(restored)!=document(path):
                    raise ValueError("Ensaio de recuperação divergente")
        removed=[]
        try:
            for entry,path,copy in chosen:
                if digest(path)!=entry["sha256"] or digest(copy)!=entry["sha256"]:
                    raise ValueError("Edição concorrente")
                if entry["ref"].startswith("analyses/") and referenced(root,entry,path):
                    raise ValueError("Análise com referência ativa")
                path.unlink()
                removed.append((path,copy))
        except BaseException:
            for path,copy in removed:
                if not path.exists():
                    atomic(path,copy.read_bytes(),create=True)
            raise
        return dict(archived=refs,bytes_removed=sum(p.stat().st_size for _,_,p in chosen),
                    recoverable=all(digest(p)==r["sha256"] for r,_,p in chosen))
