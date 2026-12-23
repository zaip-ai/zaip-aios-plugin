"""Prévia de escopo. Não carrega histórico, não executa e não aprova efeitos."""
import argparse
import json
import re
import sys
from pathlib import Path

from busca_motor import normalize, restricoes

TRACKS = {
    "conversa": "Responda no chat, sem registro.",
    "analise": "Use dados fornecidos, cite lacunas e limite a leitura à fonte indispensável.",
    "planejamento": "Proponha sequência e critérios no chat. Não abra fila nem execute.",
    "decisao": "Confira alçada e alternativas. Após aprovação explícita, use a ficha curta de decisions.md uma única vez.",
    "prd": "Delimite público, problema, evidência, objetivo e métrica. Aprovação não cria tarefas.",
    "spec": "Ligue requisitos, contratos e critérios ao PRD pertinente. Aprovação não libera deploy.",
    "tarefa": "Confira objetivo e entrega nas jornadas existentes, escopo, ambiente e critérios. Assuma antes de editar e confira o recibo.",
    "retomada": "Leia apenas o ID solicitado e dependências diretas. Confirme o último resultado antes de continuar.",
}
PREVIEW = {"gravar", "commit", "remover", "implementar", "abrir-tarefa", "executar"}
EXTERNAL = {"publicar", "push", "abrir-pr", "ativar", "enviar", "cobrar"}


# Só o pedido ativo participa da classificação. O destinatário real continua
# sendo resolvido pela busca, sem abrir o catálogo para dúvidas autocontidas.
QUESTION = (r"explique|explicar|o que|por que|porque|qual|quais|como|quando|quem|"
            r"vale a pena|e se|sera que|posso|devo|tenho uma duvida|sua opiniao|"
            r"pretendo|penso em|se eu|se eu fosse|e possivel|faz sentido")
PLAN = r"(?:so|apenas|somente) (?:quero |preciso de |monte |mostre |faca )?(?:o |um )?(?:plano|planeje|planejamento)"
DOCUMENT = (r"(?:(?:cri(?:e|ar)|escreva|escrever|redija|redigir|monte|prepare|"
            r"elabore|gere|revise|atualiz(?:e|ar)|aprove|aprovo) )?(?:(?:o|a|um|uma|novo|nova) )*")
ANALYSIS = (r"analis(?:e|ar)|avali(?:e|ar)|revis(?:e|ar)|compar(?:e|ar)|investig(?:ue|ar)|"
            r"audit(?:e|ar)|simul(?:e|ar)|diagnosti(?:que|car)|apur(?:e|ar)|calcul(?:e|ar)|"
            r"verifi(?:que|car)|confira|conferir|consult(?:e|ar)|identifi(?:que|car)|"
            r"meca|medir|estim(?:e|ar)|reconcilie|concilie|levante|resuma|liste|"
            r"separ(?:e|ar)|bat(?:a|er)|sinteti(?:ze|zar)|orden(?:e|ar)|cruz(?:e|ar)|"
            r"acompanhe|acompanhar|assist(?:a|ir)|ou(?:ca|ve|vir)|ve|veja|ver|olhe|"
            r"encontr(?:e|ar)|proponha|propor|projet(?:e|ar)|agrup(?:e|ar)|"
            r"interpret(?:e|ar)|diga|dizer|leia|ler|reuna|confront(?:e|ar)|mostre|apont(?:e|ar)|destaque|reconstrua|"
            r"revisite|detalhe|recolha|mensure|quantifique|rastreie|observe|relacione|"
            r"conte|explore|valide|consolide|isole|examine|procure|"
            r"repita|repetir|classifi(?:que|car)|cheque|vejam|pegue|pega|pegar|busque|buscar|descubra|descobrir|da uma olhada")
TASK = (r"acrescent(?:e|ar)|adicion(?:e|ar)|deix(?:e|ar) pront[oa]s?|ajust(?:e|ar)|implement(?:e|ar)|cri(?:e|ar)|atualiz(?:e|ar)|alter(?:e|ar)|"
        r"corrija|corrigir|publi(?:que|car)|ger(?:e|ar)|execut(?:e|ar)|test(?:e|ar)|"
        r"migr(?:e|ar)|mont(?:e|ar)|organiz(?:e|ar)|(?:re)?escrev(?:a|er)|"
        r"refator(?:e|ar)|prepar(?:e|ar)|elabor(?:e|ar)|edit(?:e|ar)|desenvolv(?:a|er)|"
        r"configur(?:e|ar)|instal(?:e|ar)|model(?:e|ar)|desenh(?:e|ar)|document(?:e|ar)|"
        r"produza|produzir|construa|construir|rode|rodar|faca|fazer|tarefa|deploy|"
        r"suba|subir|integr(?:e|ar)|transform(?:e|ar)|redija|redigir|inclua|incluir|"
        r"redesenh(?:e|ar)|instrument(?:e|ar)|garant(?:a|ir)|reduza|reduzir|refaca|refazer|"
        r"estrutur(?:e|ar)|preench(?:a|er)|poe|ponha|coloque|colocar|troque|trocar|"
        r"conect(?:e|ar)|process(?:e|ar)|mude|mudar|retir(?:e|ar)|revogue|revogar|"
        r"tir(?:e|ar)|organiza|monta|substitua|substituir|aplique|aplicar|convert(?:a|er)|adapte|adaptar|padronize|padronizar|"
        r"extrai(?:a|r)|defin(?:a|ir)|distribu(?:a|ir)|alocar|aloque|coorden(?:e|ar)|programe|programar|"
        r"consert(?:e|ar)|incorpor(?:e|ar)|feche|fechar|junte|juntar|passa|registre|registrar|reorganiz(?:e|ar)|passe|"
        r"deixe|deixar|mude|mudar|divida|dividir|selecione|centralize|atue|remova|retire|bloqueie|revogue|"
        r"torne|conduza|esboce|descreva|entregue|substitua|envie|"
        r"rascunhe|unifique|reformule|agende|reagende|aplique|"
        r"delegue|delegar|priorize|priorizar|reestruture|reestruturar|determine|determinar")

# A composição inclui os verbos dos métodos desta edição. Nenhum índice é
# aberto aqui. A palavra inicial apenas sinaliza uma busca em modo leitura.
METHOD_VERBS = ('acompanhar', 'acompanhe', 'acompanhem', 'adaptar', 'adapte', 'adaptem', 'analisar', 'analise', 'analisem', 'aplicar', 'aplique', 'apliquem', 'apoiar', 'apoie', 'apoiem', 'apurar', 'apure', 'apurem', 'ativar', 'ative', 'ativem', 'atualizar', 'atualize', 'atualizem', 'auditar', 'audite', 'auditem', 'avaliar', 'avalie', 'avaliem', 'calcular', 'calcule', 'calculem', 'checar', 'cheque', 'chequem', 'comparar', 'compare', 'comparem', 'conciliar', 'concilie', 'conciliem', 'conectar', 'conecte', 'conectem', 'configurar', 'configure', 'configurem', 'confirmar', 'confirme', 'confirmem', 'consolidar', 'consolide', 'consolidem', 'consultar', 'consulte', 'consultem', 'controlar', 'controle', 'controlem', 'coordenar', 'coordene', 'coordenem', 'criar', 'crie', 'criem', 'cruzar', 'cruze', 'cruzem', 'defina', 'definam', 'definir', 'desdobrar', 'desdobre', 'desdobrem', 'desenhar', 'desenhe', 'desenhem', 'detectar', 'detecte', 'detectem', 'diagnosticar', 'diagnostique', 'diagnostiquem', 'diagramar', 'diagrame', 'diagramem', 'distribua', 'distribuam', 'distribuir', 'documentar', 'documente', 'documentem', 'editar', 'edite', 'editem', 'elaborar', 'elabore', 'elaborem', 'encontrar', 'encontre', 'encontrem', 'ensaiar', 'ensaie', 'ensaiem', 'escalar', 'escale', 'escalem', 'especificar', 'especifique', 'especifiquem', 'estimar', 'estime', 'estimem', 'estruturar', 'estruture', 'estruturem', 'executar', 'execute', 'executem', 'extraia', 'extraiam', 'extrair', 'gerar', 'gere', 'gerem', 'gerenciar', 'gerencie', 'gerenciem', 'identificar', 'identifique', 'identifiquem', 'implementar', 'implemente', 'implementem', 'iniciar', 'inicie', 'iniciem', 'instalar', 'instale', 'instalem', 'instrumentar', 'instrumente', 'instrumentem', 'integrar', 'integre', 'integrem', 'investigar', 'investigue', 'investiguem', 'isolar', 'isole', 'isolem', 'liberar', 'libere', 'liberem', 'localizar', 'localize', 'localizem', 'mapear', 'mapee', 'mapeem', 'melhorar', 'melhore', 'melhorem', 'mensurar', 'mensure', 'mensurem', 'migrar', 'migre', 'migrem', 'modelar', 'modele', 'modelem', 'modularizar', 'modularize', 'modularizem', 'monitorar', 'monitore', 'monitorem', 'montar', 'monte', 'montem', 'operar', 'opere', 'operem', 'organizar', 'organize', 'organizem', 'otimizar', 'otimize', 'otimizem', 'pausar', 'pause', 'pausem', 'personalizar', 'personalize', 'personalizem', 'pesquisar', 'pesquise', 'pesquisem', 'planejar', 'planeje', 'planejem', 'preparar', 'prepare', 'preparem', 'priorizar', 'priorize', 'priorizem', 'processar', 'processe', 'processem', 'projetar', 'projete', 'projetem', 'publicar', 'publique', 'publiquem', 'qualificar', 'qualifique', 'qualifiquem', 'reconciliar', 'reconcilie', 'reconciliem', 'recuperar', 'recupere', 'recuperem', 'redesenhar', 'redesenhe', 'redesenhem', 'refatorar', 'refatore', 'refatorem', 'relatar', 'relate', 'relatem', 'reparar', 'repare', 'reparem', 'replanejar', 'replaneje', 'replanejem', 'reportar', 'reporte', 'reportem', 'revisar', 'revise', 'revisem', 'revogar', 'revogue', 'revoguem', 'segmentar', 'segmente', 'segmentem', 'separar', 'separe', 'separem', 'sincronizar', 'sincronize', 'sincronizem', 'sintetizar', 'sintetize', 'sintetizem', 'testar', 'teste', 'testem', 'transformar', 'transforme', 'transformem', 'triar', 'trie', 'triem', 'validar', 'valide', 'validem')


# Perguntas que exigem apuração sobre algo específico só permitem leitura.
CONTEXT = (r"\b(?:noss[ao]s?|minh[ao]s?|est[ae]s?|ess[ae]s?|dess[ae]s?|hoje|ontem|"
           r"ultim[ao]s?|ainda|ja|dados|temos|teve|ficaram|deram|sobra|pendente|"
           r"dependem|sobrepoem|deveriam?|devem?|precisam? de|rentavel|custos|"
           r"grupos?|usuarios?|percentual|propostas?|relatorios?|carteira|clientes?|conversa|faturas?|margem|em qual|"
           r"fontes|cenarios|sinais de|distribuir|repartir|\d+|\w+mos)\b")


def clause_track(text, context=""):
    wants = re.match(r"^(?:eu )?(?:quero|preciso|precisamos|gostaria de|me pass[ae]|me traga)\b", text)
    text = re.sub(r"^(?:por favor |me |pode |poderia |voce pode |preciso que |quero que |"
                  r"precis(?:o|amos) (?:de )?|quero |gostaria de |so |apenas |somente |"
                  r"eu |vamos |ajud[ae] (?:me )?a |traga )+", "", text)
    if re.match(r"(?:como funciona|como seria|como posso|qual (?:e )?a diferenca|"
                r"quais (?:sao )?as diferencas|quanto (?:e|sao) \d|o que |por que |"
                r"(?:uma? )?(?:duvida|opiniao|explicacao|exemplo)|saber )", text):
        return "conversa"
    if re.match(r"(?:como|qual|quais|por quais|em qual|quant[ao]s?|que|quem|ha|da pra|ja|ainda)\b", text) and re.search(CONTEXT, context or text):
        return "analise"
    if re.match(rf"(?:{QUESTION})\b", text):
        return "conversa"
    if re.match(r"(?:retom(?:e|ar|ada)|continu(?:e|ar)|prossiga|onde paramos)\b", text):
        return "retomada"
    if re.match(r"(?:planej(?:e|ar|amento)|(?:um |o )?plano (?:de|para)|(?:monte|elabore|prepare) (?:o |um )?plano)\b", text):
        return "planejamento"
    for track, term in (("spec", "spec|especificacao"), ("prd", "prd|documento de requisitos")):
        if re.match(rf"{DOCUMENT}(?:{term})\b", text):
            return track
    if re.match(r"(?:decisao|decida|decidir|aprovo|(?:registre|registrar|tome|rever|revogue) (?:a |uma )?decisao)\b", text):
        return "decisao"
    if re.match(rf"(?:{ANALYSIS})\b", text):
        return "analise"
    if re.match(r"^(?:faca|realize|fazer) (?:uma? |a )?(?:analise|auditoria|revisao|diagnostico)\b", text):
        return "analise"
    if re.match(rf"(?:{TASK})\b", text):
        return "tarefa"
    if text.partition(" ")[0] in METHOD_VERBS and " " in text:
        return "analise"
    if wants and text:
        return "tarefa" if re.match(r"uma? ", text) else "analise"
    return None


def classify(request):
    if re.match(r"^\s*zaip brain\s*\|", request, re.I):
        return "analise"
    # Preserve a pontuação até separar as negativas. Nomes de artefatos,
    # comandos citados e ações vetadas não são ordens de execução.
    parts = re.split(r"[,;.!?:\n—–]+|\b(?:mas|em vez disso)\b", request, flags=re.I)
    context = normalize(request)
    choice = None
    for raw in parts:
        text = normalize(raw)
        if re.match(r"^(?:nao|nem|sem|nunca|antes de)\b", text):
            text = re.split(r"\b(?=so |apenas |somente )", text, maxsplit=1)
            if len(text) == 1:
                continue
            text = text[1]
        if re.match(rf"(?:{PLAN})\b", text):
            return "planejamento"
        if choice:
            continue
        text = re.sub(r"^(?:peca|solicite|delegue|chame|acione) (?:(?:para|ao|a|o) )*\w+ (?:que |para )+", "", text)
        choice = clause_track(text, context)
        if not choice and re.match(r"^\s*(?:@\w+|[A-ZÀ-Ý][\w-]+)\s+", raw):
            # Vocativo sem vírgula, p.ex. "Rafa atualize...".
            choice = clause_track(text.partition(" ")[2], context)
    if choice:
        return choice
    if not re.match(r"(?:nao|nem|sem|nunca|antes de)\b", context) and re.search(CONTEXT, context):
        if "?" in request or re.search(r"\bprecisam? de\b", context):
            return "analise"
    return "conversa"


def scope(request, track=None):
    if not request.strip():
        raise ValueError("Informe um pedido sem dados privados.")
    selected = track or classify(request)
    blocked = set(restricoes(request))
    read_only = (selected in ("conversa", "planejamento", "analise") or
                 bool(blocked & {"gravar", "executar", "implementar"}) or
                 request.lstrip().lower().startswith("zaip brain |"))
    if read_only:
        blocked.update(PREVIEW | EXTERNAL)
    return dict(trilha=selected, origem="indicada" if track else "sugerida", instrucao=TRACKS[selected],
                leitura=read_only, memoria="por ID" if selected=="retomada" else "nenhuma automática",
                efeitos_proibidos=sorted(blocked), ambiente_padrao="local", autoriza_efeitos=False)


def entregas(data, setor=None):
    """Títulos operacionais do índice, sem corpo, identificadores ou perfis."""
    permitidas = set(data["setores"][setor]) if setor else set(data["indice"])
    return sorted({data["indice"][slug][0] for agent in data["equipe"]["agents"]
                   for slug in agent["primary_methods"] if slug in permitidas})


def resolve_delivery(data, title):
    # Título informado pelo agente a partir do índice, nunca extraído de uma fonte.
    labels = {slug for agent in data["equipe"]["agents"] for slug in agent["primary_methods"]}
    found = [slug for slug in labels if normalize(data["indice"][slug][0]) == normalize(title)]
    if (not title.strip() or len(title) > 180 or len(found) != 1
            or title.strip().casefold() != data["indice"][found[0]][0].casefold()):
        raise ValueError("Use um único título vigente do índice de entregas.")
    return found[0]


def preview(request, kind, track=None, method=None, host="chat", *, context=None, read=False, delivery=None):
    """A rota depende de uma escolha defensável. Não inicie nenhuma execução."""
    if delivery is not None and (method or context is not None or re.match(r"^\s*zaip brain\s*\|", request, re.I)):
        raise ValueError("Use entrega apenas em pedidos novos, sem cabeçalho, contexto ou método.")
    result = scope(request, track)
    if context is not None:
        if not context.strip() or len(context) > 512 or re.search(r"(?im)^\s*zaip brain\s*\|", context+"\n"+request):
            raise ValueError("Use um resumo da tarefa ativa, sem mensagens do Brain.")
        if not track:
            raise ValueError("Confirme --trilha antes de reaproveitar o contexto.")
        previous = scope(context, track)
        result["efeitos_proibidos"] = sorted(set(result["efeitos_proibidos"] + previous["efeitos_proibidos"]))
        result["leitura"] |= previous["leitura"]
        result["continuidade"] = "resumo explícito do mesmo objetivo"
    if result["trilha"] == "conversa" and not method:
        if delivery is None:
            return result
        # Uma indicação de entrega não autoriza ações nem transforma dúvidas em trabalho.
        inicio = normalize(request.split(",", 1)[-1] if re.match(r"^\s*@?\w+\s*,", request) else request)
        if re.match(rf"(?:{QUESTION}|nao|nem|sem|so uma opiniao|tenho uma duvida)\b", inicio):
            return result
        result.update(trilha="analise", origem="entrega indicada, apenas leitura",
                      instrucao=TRACKS["analise"])
    from orchestration import plan, verify, consultar, DIRECTORS
    from buscar import carregar, consultar as search
    root = Path.cwd()
    config = consultar(root)
    if not config["ativo"]:
        return dict(result, motivo="projeto pausado")
    data = carregar()
    if delivery is not None:
        method = resolve_delivery(data, delivery)
        result["selecao"] = "entrega identificada pelo agente"
    if context is None:
        match = search(data, request, metodo=method)
    else:
        # O resumo fornecido contém ação e objeto. Não mesclar termos de uma
        # correção curta com o índice, nem perder os vetos do turno atual.
        from buscar import equipe, intencao
        new_actor, _, _ = intencao(equipe(data)[0], request)
        match = search(data, context, agente=new_actor["name"] if new_actor else None, metodo=method)
    options = match.get("opcoes", [])
    blocked = sorted(set(match.get("efeitos_proibidos", [])) | set(result["efeitos_proibidos"]))
    result["efeitos_proibidos"] = blocked
    if not options:
        return dict(result, motivo="refine ação e objeto", opcoes=[])
    chosen = options[0]
    actor = match.get("agente")
    owner = chosen.get("agente")
    if not owner:
        return dict(result, motivo="sem titular confirmado", opcoes=options)
    # Dave é o próprio chat no modo Executive, inclusive quando citado.
    named = actor if actor and actor != "Dave" else None
    people = [named] if named else [owner]
    if named in DIRECTORS.values() and kind != "simples" and owner not in (named, "Dave"):
        people.append(owner)
    route = plan(config, kind, people, explicit=bool(named), compact=True, host=host,
                 method=chosen["skill"], prohibitions=blocked)
    verify(root, config, route)
    if read:
        from buscar import ler
        result["_guia"] = ler(data, chosen["skill"])
    return dict(result, destinatario=actor, diretor_solicitado=actor if actor in DIRECTORS.values() else None,
                coordenador=route["coordenador"], titular=owner, metodo=chosen["skill"],
                motivo=("título do índice" if delivery is not None else
                        "identificador confirmado" if method else "sugestão a conferir com ação e objeto"),
                alternativas=[item["skill"] for item in options[1:]], rotas=route["rotas"],
                chamadas_planejadas=route["chamadas_planejadas"], execucao=route["execucao"],
                chamadas_realizadas=0)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--entregas", nargs="?", const="todos",
                        choices=("todos","Tech","Finance","Growth","Produto","Ops","Geral"),
                        help="Listar só títulos para o agente interpretar o resultado pedido.")
    parser.add_argument("--entrega", help="Título de entrega escolhido pelo agente, sem alterar o pedido.")
    parser.add_argument("pedido",nargs="?",help="Resumo sanitizado ou - para stdin.")
    parser.add_argument("--trilha",choices=TRACKS)
    parser.add_argument("--tipo", choices=("simples","complexa","estrategia","conflito"),
                        help="Simular também a seleção e o retorno de uma única área.")
    parser.add_argument("--contexto", help="Resumo atual de ação, objeto, destinatário e limites do mesmo trabalho.")
    parser.add_argument("--ler", action="store_true", help="Ler o guia do plano na mesma consulta.")
    parser.add_argument("--metodo", help="ID confirmado, para uso com --tipo.")
    parser.add_argument("--host", choices=("chat","sequencial","aninhado"),default="chat")
    args=parser.parse_args()
    if args.entregas:
        if args.pedido or args.tipo or args.trilha or args.metodo or args.contexto or args.entrega or args.ler:
            parser.error("Use --entregas separadamente.")
        from buscar import carregar
        print("\n".join(entregas(carregar(), None if args.entregas == "todos" else args.entregas)))
        sys.exit(0)
    if not args.pedido or (args.entrega is not None and not args.tipo):
        parser.error("Informe o pedido. --entrega exige --tipo.")
    if (args.ler or args.contexto is not None) and not args.tipo:
        parser.error("--ler e --contexto exigem --tipo.")
    if args.metodo and not args.tipo:
        parser.error("Use --metodo com --tipo.")
    try:
        text = sys.stdin.read() if args.pedido == "-" else args.pedido
        result = (preview(text, args.tipo, args.trilha, args.metodo, args.host, context=args.contexto, read=args.ler, delivery=args.entrega) if args.tipo
                  else scope(text, args.trilha))
        guide = result.pop("_guia", None)
        print(json.dumps(result, ensure_ascii=False))
        if guide is not None:
            slug = result["metodo"]
            print(f"Guia do pacote · skills/{slug}/SKILL.md")
            print(guide)
            # O guia pode citar outras pessoas. Fechar a leitura com a rota
            # calculada evita trocar um titular por alguém apenas mencionado.
            handoff = {k: result[k] for k in ("metodo", "diretor_solicitado", "titular", "rotas",
                                               "execucao", "efeitos_proibidos", "autoriza_efeitos")}
            print("Plano local após o guia · " + json.dumps(handoff, ensure_ascii=False, separators=(",", ":")))
            print(f"Fim da leitura · {slug} · guia completo")
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))
