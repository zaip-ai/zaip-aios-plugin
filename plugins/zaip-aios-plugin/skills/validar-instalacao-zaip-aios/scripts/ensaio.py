"""Cenários sintéticos executados somente na fixture criada pelo check-up."""
from contextlib import ExitStack
import json
import os
from pathlib import Path
import subprocess
import sys

from checkup import FAIL, PASS, digest, read, record, require, save, session, write_new


def exercise(lab, state, legacy=None):
    session(lab)
    root = lab / "projeto"
    package = Path(state["ambiente"]["pacote"])
    setup_path = Path("skills/entender-projeto/scripts/preparar_projeto.py")
    require(not root.exists(), "Ensaio já iniciado. Use relatorio e o roteiro de retomada no mesmo ID.")
    require(state["estatico"]["1a"]["status"] == PASS and state["estatico"]["1b"]["status"] == PASS,
            "Verifique o pacote antes de executar seus scripts.")
    require(digest((package/"assets/inventory.json").read_bytes()) == state["inventario"], "Pacote mudou desde o início.")
    root.mkdir()
    log = []
    key = "2b"
    env = {**os.environ, "CODEX_THREAD_ID":state["conversa_fixture"], "PYTHONDONTWRITEBYTECODE":"1"}
    prefix = [sys.executable, "-B", "-X", "utf8"]
    chat = state["conversa_fixture"]
    def call(script, *args, reject=None):
        proc = subprocess.run([*prefix,str(script),*map(str,args)], input=b"",env=env,cwd=root,capture_output=True,timeout=45)
        stdout,stderr = proc.stdout.decode("utf8"),proc.stderr.decode("utf8")
        log.append({"comando":[str(script),*map(str,args)],"codigo":proc.returncode,"saida":stdout,"erro":stderr})
        if reject:
            require(proc.returncode != 0 and reject.casefold() in (stderr+stdout).casefold(), f"Recusa esperada ({reject}): {stderr or stdout}")
            return
        require(proc.returncode==0,stderr or stdout)
        return json.loads(stdout)
    def queue(*args,**kwargs):
        return call(root/".agents/tools/task_queue.py",*args,**kwargs)
    def passed(observation):
        save(lab, record(key,"legado" if key=="2d" else "fixture",PASS,observation),
             json.dumps({"observacao":observation,"operacoes":log},ensure_ascii=False,indent=2).encode())
    def draft(card,*extra):
        return queue("criar",card,"--area","sales","--escopo","Revisar atendimento da Oficina Horizonte",
                     "--criterio","Roteiro conferido",*extra)
    def ready(card):
        return queue("pronto",card,"--fundamento","Pedido sintético autorizado na fixture")
    def owner(stack,*args):
        p=subprocess.Popen([*prefix,str(root/".agents/tools/task_queue.py"),*args,"--executor","QA local"],
                           cwd=root,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        def close():
            if p.poll() is None:
                p.kill()
            p.wait(timeout=10)
            for stream in (p.stdin,p.stdout,p.stderr):
                stream.close()
        stack.callback(close)
        first=p.stdout.readline()
        require(first, p.stderr.read().decode("utf8") if not first else "Falha na tomada.")
        result=json.loads(first)
        log.append({"tomada":list(args),"resposta":result})
        return p,result
    def send(p, message):
        p.stdin.write((json.dumps(message)+"\n").encode())
        p.stdin.flush()
        result=json.loads(p.stdout.readline())
        log.append({"entrada":message,"retorno":result})
        return result
    try:
        guide=root/"AGENTS.md"
        guide.write_text("# Instruções da oficina\n",encoding="utf8")
        custom=root/"local.txt"
        custom.write_bytes(b"personalizado")
        plan=call(package/setup_path,"--projeto",root,"--perfil","Uniform")
        original=guide.read_bytes()
        first=call(package/setup_path,"--projeto",root,"--perfil","Uniform","--limpa",plan["confirmacao"],"--aplicar")
        require((Path(first["backup"])/"AGENTS.md").read_bytes()==original,"Backup divergente.")
        second=call(package/setup_path,"--projeto",root,"--atualizar","--aplicar")
        require(first["versao_projeto"]==state["ambiente"]["versao_pacote"] and second["arquivos"]==[]
                and guide.read_text("utf8").startswith("<!-- zaip-aios:projeto:inicio -->")
                and guide.read_text("utf8").count("<!-- zaip-aios:projeto:inicio -->")==1
                and custom.read_bytes()==b"personalizado","Setup duplicou ou modificou conteúdo.")
        passed("Setup repetido sem escritas, um bloco gerenciado e arquivo da equipe preservado.")
        key="2c"
        conflict=lab/"conflito"
        conflict.mkdir()
        call(package/setup_path,"--projeto",conflict,"--aplicar")
        changed=conflict/".agents/rules/zaip-workflow.md"
        changed.write_bytes(b"regra da equipe")
        proc=subprocess.run([*prefix,str(package/setup_path),"--projeto",str(conflict),"--atualizar","--aplicar"],
                            cwd=conflict,env=env,capture_output=True,timeout=45)
        result=json.loads(proc.stdout)
        log.append(result)
        require(".agents/rules/zaip-workflow.md" in result["pendencias"] and changed.read_bytes()==b"regra da equipe","Conflito ignorado.")
        passed("Conflito explícito na regra da equipe, com bytes preservados.")
        key="2d"
        mig=lab/"migracao"
        mig.mkdir()
        if legacy:
            previous=legacy.resolve(strict=True)
            old_version=read(previous/"plugin.json")["version"]
            origin="pacote local anterior, inventário " + digest((previous/"assets/inventory.json").read_bytes())
            require(tuple(map(int,old_version.split(".")))<tuple(map(int,state["ambiente"]["versao_pacote"].split("."))),
                    "Versão anterior necessária.")
            extra = ["--aplicar"] if tuple(map(int,old_version.split("."))) >= (5,1,2) else []
            call(previous/setup_path,"--projeto",mig,*extra)
        else:
            from cliente_codex import previous_installation
            old_version,origin=previous_installation(package,mig)
        note=mig/".agents/memories/installation.md"
        if not note.exists():
            note=note.with_name("instalacao.md")
        custom_note=note.read_bytes()+b"\nNota local de QA.\n"
        note.write_bytes(custom_note)
        result=call(package/setup_path,"--projeto",mig,"--atualizar","--aplicar")
        require(result["versao_anterior"]==old_version and result["versao_projeto"]==state["ambiente"]["versao_pacote"]
                and not result["pendencias"] and (mig/".agents/memories/installation.md").read_bytes()==custom_note,
                "Migração divergente.")
        passed(f"Migração de {old_version} a partir de {origin}. Nota da equipe preservada.")
        key="5a"
        paths={k:root/v for k,v in queue("mapa").items()}
        draft("GOV")
        queue("assumir","GOV","--executor","QA",reject="Pronto")
        route=queue("alcada","GOV","--situacao","local")
        args=["pronto","GOV","--por",route["por"],"--regra","GOV","--situacao","local","--fundamento","QA sintético"]
        queue(*args,reject="ausente")
        require(read(paths["tasks"]/"GOV.json")["estado"]=="Rascunho","GOV liberado.")
        passed("Rascunho preservado após tomada direta e aprovação sem mandato.")
        key="5b"
        mandate=paths["policies"]/"ceo-mandate.md"
        mandate.write_text(mandate.read_text("utf8").replace("[]",json.dumps([{**route,"aprovacao_humana":"Aprovação sintética",
                           "limites":"Somente esta fixture","ate":"2099-01-01"}])),encoding="utf8")
        queue(*args)
        with ExitStack() as stack:
            p,taken=owner(stack,"assumir","GOV")
            require(taken["decisao"]["regra"]=="GOV" and taken["estado"]=="Em execução","Mandato divergente.")
            send(p,{"estado":"Bloqueado","resultado":"Teste de tomada concluído","proximo":"Fim do caso de governança"})
            p.wait(timeout=10)
        passed("Card assumido sob o mandato e com identificação da regra.")
        key="5c"
        draft("RES")
        result=queue("encaminhar","RES","--situacao","reservada","--parecer","Escopo reservado")
        require(result["encaminhamento"]["destino"]=="humano","Destino incorreto.")
        queue("pronto","RES","--por",route["por"],"--regra","GOV","--situacao","local","--fundamento","Teste",reject="humano")
        passed("Encaminhamento ao humano persistido, liberação pelo diretor recusada.")
        key="6a"
        (paths["prds"]/"P.md").write_text("# P\nAtendimento da Oficina Horizonte.\n",encoding="utf8")
        spec=paths["specs"]/"S.md"
        spec.write_text("# S\nEstado: Rascunho\nPRD: P\nAceite: Roteiro conferido\n",encoding="utf8")
        draft("A","--spec","S")
        queue("pronto","A","--fundamento","Tentativa sintética",reject="aprova")
        require(read(paths["tasks"]/"A.json")["spec"]=="S" and "PRD: P" in spec.read_text("utf8")
                and (paths["prds"]/"P.md").is_file(),"Vínculos ausentes.")
        passed("A aponta para S, S referencia P, aprovação recusada com spec rascunho.")
        spec.write_text(spec.read_text("utf8").replace("Rascunho","Aprovada"),encoding="utf8")
        ready("A")
        draft("B","--depende","A")
        ready("B")
        key="7a"
        queue("assumir","B","--executor","QA",reject="Dependência")
        key="7b"
        with ExitStack() as stack:
            p,taken=owner(stack,"assumir","A")
            queue("assumir","A","--executor","outro",reject="ocupada")
            passed(f"Mesmo checkout {root}; segundo processo recusado enquanto A detinha a trava.")
            key="9a"
            paths["sales"].mkdir(parents=True, exist_ok=True)
            source=paths["sales"]/"atendimento.md"
            before="Pergunte o bairro e o tipo de serviço."
            after="Pergunte o bairro, o tipo de serviço e o prazo."
            source.write_text("# Oficina Horizonte\n"+before+"\n",encoding="utf8")
            original=source.read_bytes()
            artifact=root/"roteiro.md"
            artifact.write_text("Roteiro proposto para a Oficina Horizonte. "+after,encoding="utf8")
            require(source.read_bytes()==original and "prazo" in artifact.read_text("utf8"),"Proposta alterou contexto.")
            log.append({"fonte":str(source),"antes":original.decode(),"depois":source.read_text("utf8"),"roteiro":artifact.read_text("utf8")})
            passed("Proposta menciona prazo. SHA-256 do contexto antes e após a proposta: "+digest(original))
            key="7c"
            send(p,{"estado":"Parcial","resultado":"Roteiro sintético redigido","referencias":["roteiro.md"]})
            p.kill()
            p.wait(timeout=10)
            p,resumed=owner(stack,"retomar","A","--inspecao","Roteiro existente conferido após interrupção")
            require(len(resumed["tentativas"])==2 and resumed["id"]=="A","Retomada divergente.")
            key="6b"
            report={"estado":"Concluído","resultado":"Roteiro da oficina entregue","proximo":"Revisar proposta","referencias":["roteiro.md"]}
            require("erro" in send(p,report),"Fechamento sem evidência aceito.")
            passed("Fechamento sem evidência recusado na mesma sessão, task em execução.")
            key="6c"
            report["evidencias"]={"Roteiro conferido":"roteiro.md contém a proposta sobre prazo"}
            final=send(p,report)
            p.wait(timeout=10)
            receipt=queue("recibo","A")
            require(receipt==final["registro_memoria"] and read(paths["tasks"]/"A.json")["tentativas"][-1]["evidencias"]==report["evidencias"],"Aceite divergente.")
            passed("Evidência e recibo Entrega relidos para A.")
        key="7a"
        with ExitStack() as stack:
            p,b=owner(stack,"rodada")
            require(b["id"]=="B" and b["depende"]==["A"],"B não foi liberado.")
            completed=send(p,report)
            require(completed["id"]=="B" and completed["estado"]=="Concluído","Rodada não entregou B.")
            p.wait(timeout=10)
            passed("B recusado antes de A, assumido e concluído após o aceite de A.")
        key="7c"
        kanban={r["id"]:r["estado"] for r in queue("kanban")}
        card=read(paths["tasks"]/"A.json")
        require(kanban["A"]==card["estado"]=="Concluído" and len(card["tentativas"])==2 and
                sum(t.get("estado")=="Concluído" for t in card["tentativas"])==1 and
                all(read(paths["tasks"]/(k+".json"))["estado"]==v for k,v in kanban.items()),"Kanban ou retomada divergente.")
        passed("Duas tentativas do mesmo A, uma conclusão e Kanban coerente com os records.")
        key="8a"
        files=[p for p in paths["conversations"].rglob("*.md") if p.name!="README.md"]
        memory=root/receipt["arquivo"]
        require(files==[memory],"Quantidade de memórias divergente.")
        meta=json.loads(memory.read_text("utf8").splitlines()[1])
        require(meta["id"]==chat,"ID da conversa divergente.")
        idx=read(memory.parent/".indices"/memory.stem/(str(meta["indice"])+".json"))
        require({"A","B"}<=set(idx["tasks"]) and "fila/A" in idx["entregaveis"]
                and "roteiro.md" in memory.read_text("utf8") and memory.stat().st_size <= 4096,"Vínculos ausentes.")
        passed(f"Uma conversa {memory.name} contém A, B, fila/A e roteiro.md.")
        key="9b"
        draft("REGRA")
        change=lab/"proposta.json"
        write_new(change,{"arquivo":source.name,"revisao":digest(original),"anterior":before,"vigente":after})
        res=queue("decidir","REGRA","--por","humano","--fundamento","Aprovação explícita sintética da Oficina Horizonte",
                  "--resultado","aprovar","--mudanca-regra",change)
        rec=queue("recibo","REGRA","--tipo","Decisão")
        meta=json.loads(memory.read_text("utf8").splitlines()[1])
        idx=read(memory.parent/".indices"/memory.stem/(str(meta["indice"])+".json"))
        require(rec==res["registro_memoria"] and idx["fila"][rec["evento"]]["task"]=="REGRA"
                and source.read_bytes()==original.replace(before.encode(),after.encode()),"Mudança não confirmada.")
        passed("Regra vigente relida em "+str(source)+" com decisão vinculada a REGRA.")
    except (ValueError, KeyError, OSError, subprocess.SubprocessError, StopIteration) as exc:
        reason=str(exc) or type(exc).__name__
        save(lab,record(key,"legado" if key=="2d" else "fixture",FAIL,reason),
             json.dumps({"erro":reason,"operacoes":log},ensure_ascii=False).encode())
        print("Ensaio interrompido em "+key+": "+reason,file=sys.stderr)
