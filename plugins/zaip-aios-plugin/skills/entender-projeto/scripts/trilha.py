"""Prévia de escopo. Não carrega histórico, não executa e não aprova efeitos."""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

from busca_motor import normalize, restricoes, rank_results, eligible_suggestion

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
SUMMARY_LIMIT = 512
INLINE_LIMIT = 24
SECTORS = ("Tech", "Finance", "Growth", "Produto", "Ops", "Geral")
DELIVERY_LABELS = {
    "configurar-meta-ads-mcp-no-chatgpt": "Cadastrar o conector MCP do Meta Ads no ChatGPT Work ou Dot",
    "conectar-meta-ads": "Conectar contas Meta Ads e testar acesso à API ou MCP existente",
    "configurar-google-ads-mcp-no-chatgpt": "Configurar o conector MCP do Google Ads no ChatGPT Sites",
    "checar-pixel-meta": "Auditar instalação, disparos e valores do Pixel Meta",
    "medir-conversoes-meta": "Conferir ou implementar deduplicação Meta do mesmo pedido entre Pixel do navegador e API do servidor",
    "processar-filas": "Implementar filas, consumidores, retentativas e fila de falhas",
    "configurar-ga4": "Criar e configurar propriedade, fluxo de dados e eventos no Google Analytics 4",
    "conectar-ga4": "Conectar conta existente do GA4 à integração e validar acesso",
    "configurar-acesso-grafana": "Configurar acesso, permissões e credenciais no Grafana",
    "investigar-no-brain": "Investigar o histórico e a origem de informações no Brain com evidências",
    "revisar-decisao-brain": "Revisar uma decisão registrada no Brain e propor alteração",
    "analisar-funil": "Comparar conversão e perdas entre as etapas do funil completo",
    "analisar-abandono": "Medir abandono e identificar desistências por etapa da jornada",
    "consultar-vigencia": "Consultar datas e validade de contrato, plano ou assinatura existente",
    "conciliar-estornos": "Conferir estornos e devoluções já registrados contra o extrato",
    "analisar-retencao-receita": "Medir receita recorrente retida na base inicial, expansão e cancelamentos",
}
DELIVERY_ALIASES = {
    "analisar-abandono": ("Diagnosticar onde e por que pessoas interrompem uma jornada",),
    "checar-pixel-meta": ("Checar Pixel do Facebook e Conversions API",
                          "Auditar Pixel Meta, valores e eventos duplicados"),
    "medir-conversoes-meta": ("Conferir Pixel e Conversions API",
                              "Implementar contrato de conversões Meta entre navegador e servidor"),
}


def context_budget(track, *, confirmed=False, read=False):
    """Limites desta consulta, não uma estimativa de tokens ou permissão de acesso."""
    active = track != "conversa"
    return dict(buscas=int(active and not confirmed), guias=int(active and read),
                memorias_automaticas=0, resumo_caracteres=SUMMARY_LIMIT if active else 0)


# Só o pedido ativo participa da classificação. O destinatário real continua
# sendo resolvido pela busca, sem abrir o catálogo para dúvidas autocontidas.
QUESTION = (r"explique|explicar|o que|por que|porque|qual|quais|como|quando|quem|"
            r"vale a pena|e se|sera que|posso|devo|tenho uma duvida|sua opiniao|"
            r"pretendo|penso em|se eu|se eu fosse|e possivel|faz sentido")
PLAN = r"(?:so|apenas|somente) (?:quero |preciso de |monte |mostre |faca )?(?:o |um )?(?:plano|planeje|planejamento)"
DOCUMENT = (r"(?:(?:cri(?:e|ar)|escreva|escrever|redija|redigir|monte|prepare|"
            r"elabore|gere|revise|atualiz(?:e|ar)|aprove|aprovo) )?(?:(?:o|a|um|uma|novo|nova) )*")
ANALYSIS = (r"analis(?:e|ar)|avali(?:e|ar)|revis(?:e|ar)|compar(?:e|ar)|investig(?:ue|ar)|"
            r"audit(?:e|ar)|simul(?:e|ar)|diagnosti(?:que|car)|apur(?:e|ar)|(?:re)?calcul(?:e|em|ar)|"
            r"descont(?:e|em|ar)|abat(?:a|am|er)|deduz(?:a|am|ir)|subtrai(?:a|am|r)|"
            r"(?:confirm|recuper|reavali|reestim|reconcili)(?:e|em|ar)|revej(?:a|am)|rever|"
            r"verifi(?:que|car)|confira|conferir|consult(?:e|ar)|identifi(?:que|car)|"
            r"meca|medir|estim(?:e|ar)|reconcilie|concilie|levante|resum(?:a|ir)|liste|"
            r"separ(?:e|ar)|bat(?:a|er)|sinteti(?:ze|zar)|orden(?:e|ar)|cruz(?:e|ar)|"
            r"acompanhe|acompanhar|assist(?:a|ir)|ou(?:ca|ve|vir)|ve|veja|ver|olhe|"
            r"encontr(?:e|ar)|proponha|propor|projet(?:e|ar)|agrup(?:e|ar)|"
            r"interpret(?:e|ar)|diga|dizer|leia|ler|reuna|confront(?:e|ar)|mostre|apont(?:e|ar)|destaque|reconstrua|"
            r"revisite|detalhe|recolha|mensure|quantifique|rastreie|observe|relacione|"
            r"conte|explore|valide|consolide|isole|examine|procure|"
            r"(?:ach|orient|localiz|monitor|pesquis|aconselh|recomend)(?:e|em|ar)|"
            r"mape(?:ie|iem|ar)|(?:pontu|cot|inspecion|levant|contabiliz|dimension)(?:e|ar)|catalogue|catalogar|checar|"
            r"(?:de|dar|atribua|atribuir) (?:uma? |a |o )?(?:nota|parecer|diagnostico|avaliacao|pontuacao)|"
            r"trac(?:e|ar)|prioriz(?:e|ar) riscos|"
            r"devolv(?:a|am|er)|retorn(?:e|em|ar)|mostr(?:em|ar)|rastrear|trazer|"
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
        r"rascunhe|unifique|reformule|agende|reagende|aplique|traduz(?:a|ir)|"
        r"(?:habilit|desabilit|ativ|desativ|liber|encaix|encaminh|remanej|reposicion)(?:e|em|ar)|"
        r"(?:vincul|desvincul|associ|sincroniz|cadastr|provision|implant|automatiz)(?:e|em|ar)|"
        r"(?:providenci|viabiliz|redirecion|agend|materializ)(?:e|em|ar)|"
        r"(?:encerr|finaliz|deslig|descontinu|empacot|compact|condens)(?:e|em|ar)|"
        r"interromp(?:a|am|er)|enxug(?:ue|uem|ar)|simplifi(?:que|quem|car)|encurt(?:e|em|ar)|"
        r"acess(?:e|em|ar)|entr(?:e|em|ar) (?:n[oa]s?|pel[oa]s?|via|com|em)|"
        r"delegue|delegar|priorize|priorizar|reestruture|reestruturar|determine|determinar")

# A composição inclui os verbos dos métodos desta edição. Nenhum índice é
# aberto aqui. A palavra inicial apenas sinaliza uma busca em modo leitura.
METHOD_VERBS = ('acompanhar', 'acompanhe', 'acompanhem', 'adaptar', 'adapte', 'adaptem', 'analisar', 'analise', 'analisem', 'aplicar', 'aplique', 'apliquem', 'apoiar', 'apoie', 'apoiem', 'apurar', 'apure', 'apurem', 'ativar', 'ative', 'ativem', 'atualizar', 'atualize', 'atualizem', 'auditar', 'audite', 'auditem', 'avaliar', 'avalie', 'avaliem', 'cadastrar', 'cadastre', 'cadastrem', 'calcular', 'calcule', 'calculem', 'checar', 'cheque', 'chequem', 'comparar', 'compare', 'comparem', 'conciliar', 'concilie', 'conciliem', 'conectar', 'conecte', 'conectem', 'configurar', 'configure', 'configurem', 'confirmar', 'confirme', 'confirmem', 'consolidar', 'consolide', 'consolidem', 'consultar', 'consulte', 'consultem', 'controlar', 'controle', 'controlem', 'coordenar', 'coordene', 'coordenem', 'criar', 'crie', 'criem', 'cruzar', 'cruze', 'cruzem', 'defina', 'definam', 'definir', 'desdobrar', 'desdobre', 'desdobrem', 'desenhar', 'desenhe', 'desenhem', 'destravar', 'destrave', 'destravem', 'detectar', 'detecte', 'detectem', 'diagnosticar', 'diagnostique', 'diagnostiquem', 'diagramar', 'diagrame', 'diagramem', 'distribua', 'distribuam', 'distribuir', 'documentar', 'documente', 'documentem', 'editar', 'edite', 'editem', 'elaborar', 'elabore', 'elaborem', 'encontrar', 'encontre', 'encontrem', 'ensaiar', 'ensaie', 'ensaiem', 'escalar', 'escale', 'escalem', 'especificar', 'especifique', 'especifiquem', 'estimar', 'estime', 'estimem', 'estruturar', 'estruture', 'estruturem', 'executar', 'execute', 'executem', 'extraia', 'extraiam', 'extrair', 'gerar', 'gere', 'gerem', 'gerenciar', 'gerencie', 'gerenciem', 'identificar', 'identifique', 'identifiquem', 'implantar', 'implante', 'implantem', 'implementar', 'implemente', 'implementem', 'iniciar', 'inicie', 'iniciem', 'instalar', 'instale', 'instalem', 'instrumentar', 'instrumente', 'instrumentem', 'integrar', 'integre', 'integrem', 'investigar', 'investigue', 'investiguem', 'isolar', 'isole', 'isolem', 'liberar', 'libere', 'liberem', 'localizar', 'localize', 'localizem', 'mapear', 'mapee', 'mapeem', 'melhorar', 'melhore', 'melhorem', 'mensurar', 'mensure', 'mensurem', 'migrar', 'migre', 'migrem', 'modelar', 'modele', 'modelem', 'modularizar', 'modularize', 'modularizem', 'monitorar', 'monitore', 'monitorem', 'montar', 'monte', 'montem', 'operar', 'opere', 'operem', 'organizar', 'organize', 'organizem', 'otimizar', 'otimize', 'otimizem', 'pausar', 'pause', 'pausem', 'perguntar', 'pergunte', 'perguntem', 'personalizar', 'personalize', 'personalizem', 'pesquisar', 'pesquise', 'pesquisem', 'planejar', 'planeje', 'planejem', 'preparar', 'prepare', 'preparem', 'priorizar', 'priorize', 'priorizem', 'processar', 'processe', 'processem', 'projetar', 'projete', 'projetem', 'provisionar', 'provisione', 'provisionem', 'publicar', 'publique', 'publiquem', 'qualificar', 'qualifique', 'qualifiquem', 'reagendar', 'reagende', 'reagendem', 'realizar', 'realize', 'realizem', 'reconciliar', 'reconcilie', 'reconciliem', 'recuperar', 'recupere', 'recuperem', 'redesenhar', 'redesenhe', 'redesenhem', 'refatorar', 'refatore', 'refatorem', 'registrar', 'registre', 'registrem', 'relatar', 'relate', 'relatem', 'reorganizar', 'reorganize', 'reorganizem', 'reparar', 'repare', 'reparem', 'replanejar', 'replaneje', 'replanejem', 'reportar', 'reporte', 'reportem', 'revisar', 'revise', 'revisem', 'revogar', 'revogue', 'revoguem', 'segmentar', 'segmente', 'segmentem', 'separar', 'separe', 'separem', 'sincronizar', 'sincronize', 'sincronizem', 'sintetizar', 'sintetize', 'sintetizem', 'testar', 'teste', 'testem', 'transformar', 'transforme', 'transformem', 'triar', 'trie', 'triem', 'unificar', 'unifique', 'unifiquem', 'validar', 'valide', 'validem')


# Processar material já fornecido no chat dispensa consulta ao catálogo.
# Só a instrução anterior ao material determina se há um destino externo.
TEXT_ACTION = re.compile(
    r"^(?:resum(?:a|ir|e)|sinteti(?:ze|zar)|traduz(?:a|ir)|reescrev(?:a|er)|"
    r"reformul(?:e|ar)|simplifi(?:que|car)|encurt(?:e|ar)|enxug(?:ue|ar)|condens(?:e|ar)|corrija|corrigir|"
    r"parafraseie|revise|reveja|rever|melhore|explique|(?:faca|fazer|monte|gere|quero|preciso de) "
    r"(?:um |uma |o |a )?(?:resumo|sintese|traducao|parafrase|correcao))\b")
TEXT_OBJECT = re.compile(
    r"\b(?:textos?|frases?|trechos?|paragrafos?|mensagem|mensagens|sentencas?|palavras?|"
    r"enunciado|conteudo|ortografia|gramatica|pontuacao)\b")
REMOTE_OR_ACTION = re.compile(
    r"\b(?:arquivos?|anexos?|pdf|docx?|planilha|link|url|site|pagina|repositorio|codigo|"
    r"banco de dados|memorias?|historico|relatorio|contrato|documento|projeto|crm|"
    r"producao|homologacao|sistema|aplicacao|campanha|landing page|posts?|cliente|"
    r"task|tarefa|ticket|suporte|gmail|whatsapp|drive|github|instagram|linkedin|"
    r"consulte|consultar|busque|buscar|salve|salvar|grave|gravar|envie|enviar|publique|"
    r"publicar|atualize|atualizar|registre|registrar|aplique|aplicar|delegue)\b")
POLITE_REQUEST = (r"(?:(?:voce |voces )?(?:consegue|conseguem|conseguiria|poderia|poderiam|pode|podem)|"
                  r"da (?:para|pra)|tem como) ")


def project_question(text):
    """Uma pergunta conceitual pode pedir a regra concreta da equipe."""
    return (re.match(r"^(?:(?:explique|diga|conte)(?: me)? )?(?:como funcionam?|o que (?:e|sao)|qual|quais)\b", text)
            and re.search(r"\b(?:noss[ao]s?|(?:da|na) empresa|(?:do|no) projeto|(?:desta|nesta) equipe)\b", text))


def self_contained(request):
    """Reconheça transformações do próprio chat, mantendo tarefas com efeito fora dele."""
    head = request
    prefix = re.match(r"^\s*(@?\w+)\s*[:,]\s+", request)
    if prefix and not TEXT_ACTION.fullmatch(normalize(prefix[1])):
        head = request[prefix.end():]
    parts = re.split(r'[:\n“«"]', head.strip(), maxsplit=1)
    text = normalize(parts[0])
    text = re.sub(rf"^(?:por favor |so |apenas |me |{POLITE_REQUEST}|"
                  r"quero que |preciso que )+", "", text)
    if re.fullmatch(r"(?:oi |ola )?(?:como (?:voce )?esta|tudo bem|como vai|quem e voce)", text):
        return True
    if project_question(text):
        return False
    if re.match(r"^(?:diga|dizer|conte|contar|explique|explicar|oriente|orientar) (?:me )?(?:sobre )?"
                r"(?:o que (?:e|significa)|a diferenca entre|como funciona)\b", text):
        return True
    if re.match(r"^(?:voce acha|na sua opiniao|qual (?:e )?a melhor forma de)\b", text):
        return True
    if "?" in head and re.match(r"^[a-z]+(?:ar|er|ir) .+ (?:e (?:seguro|possivel|recomendavel|uma boa ideia)|"
                               r"faz sentido|vale a pena)\b", text):
        return True
    if re.fullmatch(r"(?:(?:re)?calcule|desconte|deduza|subtraia|abata|quanto e|resolva|some) "
                    r"[\d ]+(?:(?:de|mais|menos|vezes|por|e) [\d ]+)*", text):
        return True
    if not TEXT_ACTION.match(text) or REMOTE_OR_ACTION.search(re.sub(r"\b(?:sem|nao) \w+\b", "", text)):
        return False
    return bool(TEXT_OBJECT.search(text)
                or re.search(r"\b(?:abaixo|a seguir|neste chat)\b", text)
                or (len(parts) > 1 and (TEXT_ACTION.fullmatch(text)
                    or re.search(r"\b(?:seguinte|isto|isso|para (?:o )?\w+)$", text))))


# Perguntas que exigem apuração sobre algo específico só permitem leitura.
CONTEXT = (r"\b(?:noss[ao]s?|minh[ao]s?|est[ae]s?|ess[ae]s?|dess[ae]s?|hoje|ontem|"
           r"ultim[ao]s?|ainda|ja|dados|temos|teve|ficaram|deram|sobra|pendente|"
           r"dependem|sobrepoem|deveriam?|devem?|precisam? de|rentavel|custos|"
           r"(?:estao|foram) (?:autorizad|habilitad|bloquead|liberad|aprovad|permitid)[oa]s|"
           r"grupos?|usuarios?|percentual|propostas?|relatorios?|carteira|clientes?|conversa|faturas?|margem|em qual|"
           r"fontes|cenarios|sinais de|distribuir|repartir|\d+|\w+mos)\b")
SOURCE = (r"\b(?:(?:n[oa]s?|d[oa]s?|pel[oa]s?|(?:segundo|conforme|diz|dizem|mostra|mostram|"
          r"indica|indicam|vence|vencem|revela|revelam) [oa]s?) "
          r"(?:arquivos?|planilhas?|extratos?|gravac(?:ao|oes)|relatorios?|contratos?|crm|logs?|"
          r"transcric(?:ao|oes)|video|painel|chamados?|repositorio|documentos?|conversas?|faturas?)|"
          r"anex(?:ad)?[oa]s?|enviad[oa]s?|noss[oa]s?|registrad[oa]s?|"
          r"(?:saldo|caixa|estoque|credito|dinheiro|orcamento) (?:disponivel|atual|restante)|"
          r"(?:(?:n?ess[ea]|n?est[ea]|mesm[oa]) (?:ritmo|patamar|volume|media|taxa)|"
          r"(?:ritmo|patamar|volume|media|taxa) atual)|"
          r"hoje|ontem|(?:n?est[ae]|n?ess[ae]|ultim[ao]|passad[ao]) (?:mes|ano|semana|quinzena|(?:bi|tri|se)mestre)|"
          r"(?:semana|mes|ano|quinzena|(?:bi|tri|se)mestre) passad[oa])\b")
INQUIRY = (r"(?:(?:por|em|de|com|a|para|ate|durante) )?"
           r"(?:qual|quais|quant[ao]s?|que|quem|onde|quando)|como|ha|da pra|ja|ainda")


def clause_track(text, context=""):
    wants = re.match(r"^(?:eu )?(?:quero|preciso|precisamos|gostaria de|me pass[ae]|me traga)\b", text)
    text = re.sub(rf"^(?:por favor |me |{POLITE_REQUEST}|preciso que |quero que |"
                  r"precis(?:o|amos) (?:de )?|quero |gostaria de |so |apenas |somente |"
                  r"eu |vamos |ajud[ae] (?:me )?a |traga )+", "", text)
    # Uma pergunta sobre evidências é uma análise, mesmo após uma premissa
    # negativa. Conceitos, instruções genéricas e hipóteses dispensam fontes.
    if re.match(r"(?:retom(?:e|ar|ada)|continu(?:e|ar)|prossiga|onde paramos)\b", text):
        return "retomada"
    if project_question(text) or re.match(r"^qual (?:era|foi) a (?:orientacao|regra|politica|decisao) anterior\b", text):
        return "analise"
    if re.match(r"^(?:consulta|consultar|consulte|releia|leia|mostre|recupere|explique|resuma|busque|"
                r"localize|relembre|recorde|lembre)(?: me)? (?:sobre |a |as |uma |da |das )*decis(?:ao|oes)\b", text):
        return "analise"
    if re.match(r"^(?:decisao (?:tomada|vigente|registrada|anterior)|qual (?:a |foi a )?decisao|"
                r"(?:o que |como )?(?:foi decidido|decidimos)|quem decidiu)\b", text):
        return "analise"
    if re.match(r"^(?:decida|escolha|tome uma decisao) (?:por (?:nos|mim) )?entre\b", text):
        return "decisao"
    if re.match(r"^consulta (?:sobre |a |ao |d[ao] )?(?:arquivo|relatorio|histori\w+|"
                r"dados|crm|situacao|saldo|contrato|status|extrato|base|cadastro|agenda)\b", text):
        return "analise"
    if re.fullmatch(r"(?:(?:isso|isto) )?(?:esta|ta) (?:cert[oa]|corret[oa]|bem|bom|ok)", text):
        return "conversa"
    if re.match(r"(?:e se|suponha|imagine|hipoteticamente|como (?:se |eu )?(?:faz|faco)|"
                r"o que (?:e|sao|significa|seria)|por que (?:devo|devemos|[a-z]+(?:ar|er|ir)))\b", text):
        return "conversa"
    if (re.match(r"^(?:como (?:se )?[a-z]+(?:ar|er|ir)|qual (?:a |e a )?formula|"
                 r"o que significa|como funciona|quando (?:usar|utilizar|vale a pena))\b", text)
            and not re.search(SOURCE, context or text)
            and not re.search(r"\b(?:\d+|entre .+ e|por (?:canal|etapa|grupo|dia)|com base)\b", context or text)):
        return "conversa"
    if (re.match(r"(?:o que|por que|porque|onde|quando|em que|qual|quais|quant[ao]s?)\b", text)
            and re.search(SOURCE, context or text)):
        return "analise"
    if (re.match(r"^(?:saber |entender |descobrir )?(?:o que|quem|quant[oa]s?|onde|qual|quais|como)\b", text)
            and not re.match(r"^(?:como (?:funciona|seria|posso)|qual (?:e )?a diferenca)\b", text)
            and re.search(r"\b(?:nos comentarios|nas atas|nos relatos|nos registros|nas mensagens|"
                          r"no brain|no grafana|no crm|nos chamados|ultimos? \w+|dados coletados)\b", context)):
        return "analise"
    if re.match(r"(?:como funciona|como seria|como posso|qual (?:e )?a diferenca|"
                r"quais (?:sao )?as diferencas|quanto (?:e|sao) \d|o que |por que |"
                r"(?:uma? )?(?:duvida|opiniao|explicacao|exemplo)|saber )", text):
        return "conversa"
    if re.match(rf"(?:{INQUIRY})\b", text) and re.search(rf"{CONTEXT}|{SOURCE}", context or text):
        return "analise"
    # Uma pergunta comparativa sobre resultados reais pede apuração. Definições,
    # opiniões e hipóteses continuam no chat antes desta regra.
    if (re.match(r"^(?:qual|quais|quem|quanto|quantos)\b", text)
            and re.search(r"\b(?:mais|menos|maior|menor|melhor|pior|minimo|maximo)\b", text)
            and re.search(r"\b(?:lucro|prejuizo|roas|faturamento|investido|vendeu|"
                          r"converte\w*|pedidos pagos|receita|vendas|vendedores|taxa de conversao)\b", text)
            and not re.search(r"\b(?:seria|seriam|poderia|hipotetico|exemplo|em geral|significa)\b", text)):
        return "analise"
    if re.match(rf"(?:{QUESTION})\b", text):
        return "conversa"
    # A forma imperativa pode pedir leitura de uma fonte específica. Não
    # autoriza nem inicia a ação mencionada no objeto da frase.
    if re.match(r"^(?:especifique|some|reparta|transfira|leve|alinhe|vista|facilite|limite|"
                r"receba|garanta|abra os desvios|me de um resumo|use o k6|encerre o acesso) \w+ \w", text):
        return "analise"
    if re.match(r"^(?:escute|ouca|escolha|sugira|conte|quantifique|examine|consulte|"
                r"abra o relatorio|use (?:o |a )?(?:quadro|arquivo|planilha|video|documento|gravacao))\b", text):
        return "analise"
    if re.match(r"^(?:puxe|extraia|colete|busque|inclua na analise|trie|priorize|segmente|ensaie|"
                r"saber quant[ao]s?|concluir o pedido|recuperar o pagamento|"
                r"abra as diferencas|explique o que o projeto faz|estude|descubra|formule uma hipotese|faca o ensaio)\b", text):
        return "analise"
    if re.match(r"^(?:assuma|cancele|estorne|automatize|restaure|reembolse|reative|suspenda|"
                r"acerte|vincule|personalize|diagrame|reorganize|padronize|sincronize|"
                r"entregue|deixe pronto|adapte|inclua|remonte|libere|publique|guarde|ligue|aumente|"
                r"parta d[oa] .+ e (?:diagrame|produza|gere|crie|monte)) ", text):
        return "tarefa"
    if re.match(r"^(?:use|utilize|aplique) .+ (?:para|e) (?:fazer|criar|montar|gerar|produzir|editar|crie|gere|produza)\b", text):
        return "tarefa"
    if re.match(r"^(?:ajude|ajudar) a (?:concluir|resolver|recuperar|finalizar|corrigir)\b", text):
        return "analise"
    # Distinguir a resposta a um destinatário da forma de responder no chat.
    if re.match(r"^respond(?:a|am|er) ", text) and re.search(
            r"\b(?:(?:pelo|via|no|por|ao) (?:whatsapp|e ?mail|telegram|instagram|sms|chamado|ticket)|"
            r"^respond(?:a|am|er) o (?:e ?mail|chamado|ticket)|"
            r"(?:ao?|para [oa]|d[oa])s? (?:cliente|fornecedor|consumidor|usuario|solicitante|lead|contato|paciente))s?\b",
            text):
        return "tarefa"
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
    if re.match(r"^(?:abra|acesse) .+ (?:e|para) (?:configur|ajust|cri|instal|atualiz)(?:e|ar)\b", text):
        return "tarefa"
    if re.match(r"^(?:realize|realizar|rode|de) (?:o |um )?(?:git )?(?:deploy|push)\b", text):
        return "tarefa"
    if re.match(rf"(?:{TASK})\b", text):
        return "tarefa"
    # Um resultado solicitado em linguagem indireta merece uma prévia.
    # Só o mandato original pode autorizar contato, cobrança ou alteração.
    if re.match(r"(?:atenda|percorra|poste|dispare|inspecione|extraia|estorne|"
                r"abra (?:o |a )?(?:material|apresentacao|documento)|"
                r"use (?:a mesma amostra|o canvas)|(?:envie|mande) automaticamente)\b", text):
        return "analise"
    # Verbos de resultado também podem pedir uma proposta ou preparação.
    # Confira o escopo antes de conceder acesso, alterar ou publicar algo.
    if re.match(r"^(?:desdobre|delimite|resolva|recorte|reforce|fixe|comece|solte|conduza|"
                r"toque (?:a|o|uma?|os|as)|conceda|informe) \w+ \w", text):
        return "analise"
    if re.match(r"^de (?:(?:ao|a|para) .+ )?(?:o |a |um |uma )?(?:acesso|permissoes|permissao)\b", text):
        return "analise"
    if re.match(r"responda\b", text) and re.search(
            r"\b(?:comentarios?|mencoes?|mensagem|chamado|cliente|e mail)\b", text):
        return "analise"
    if (re.match(r"(?:coteje|contraste|discrimine|confronte|classifique|relacione|aponte|"
                 r"resuma|converta|cruze|redija|ilustre|diagnostique|separe|melhore|otimize|"
                 r"sintetize|quantifique|investigue|reconcilie|extraia|priorize|identifique|"
                 r"proponha|interprete|dimensione|apure|descubra|estime|mensure|consolide)\b", text)
            and len(text.split()) >= 3):
        return "analise"
    if (re.match(r"(?:ajude (?:a|o|os|as) )?\w+ a (?:quitar|regularizar|recuperar|resolver|concluir|renovar)\b", text)
            or re.match(r"use (?:o|a|os|as) .+ para (?:propor|analisar|avaliar|decidir|identificar|recomendar)\b", text)):
        return "analise"
    verb, _, obj = text.partition(" ")
    # Em pedidos informais o indicativo também funciona como ordem ("configura a fila").
    if obj and (verb in METHOD_VERBS or (verb.endswith("a") and verb + "r" in METHOD_VERBS)):
        return "analise"
    if wants and text:
        return "tarefa" if re.match(r"uma? ", text) else "analise"
    return None


def indirect_delivery(request):
    """Reconheça escopo operacional em leitura, sem transformar hipóteses em ordens."""
    text = normalize(re.sub(r"^\s*@?\w+,\s*", "", request))
    if (re.search(r'["“«:\n]', request)
            or re.match(r"^(?:se|e se|suponha|imagine|exemplo|nao|sem|simule|explique|como seria|hipoteticamente)\b", text)):
        return False
    return bool(
        re.match(r"^(?:no|na|nos|nas|pelo|pela|para o|para a|dentro do|dentro da) "
                 r"(?:\w+ ){1,5}(?:confira|audite|verifique|analise|verifica|compare|calcule|revise|prepare|crie|monte|liste|corrija|atualize) \w", text)
        or re.match(r"^(?:arrume|conserte|corte o acesso|bloqueie o acesso|meca|rastreie|detalhe|avalie|levante|encontre|descubra|diagnostique|apresente|indique|mostre|localize|cheque|recalcule|reconstrua|organize|identifique) \w+ \w", text)
        or (re.search(r"\b(?:ga4|google ads|meta ads|google analytics|stripe|hotmart)\b", text)
            and re.search(r"\b(?:geraram|trouxeram|atrairam|vieram|exportei|exportacao|saldo|desempenho)\b", text))
        or (re.match(r"^quanto custa ", text) and re.search(r"\b(?:ia|api|tokens|modelo)\b", text))
        or re.match(r"^(?:me )?de (?:um |o )?resumo (?:da fila|das tarefas|dos cartoes)\b", text)
        or (re.search(r"\b(?:quanto|quais|quantos|qual|quando|onde|por que|ate que data)\b", text)
            and re.search(r"\b(?:nosso|nossa|enviad[oa]|anex[oa]|extrato|planilha|exportad[oa]|registrad[oa]s?|no crm|na base|no contrato|da carteira|na campanha)\b", text)
            and re.search(r"\b(?:ficaram|gerou|caiu|aumentou|perdeu|vence|expira|ainda vale|recebemos|pagaram|cancelaram|pararam|compraram|aparecem|constam|faltam|voltaram|vieram|convertem|gastamos|reter)\b", text))
        # Comparar alternativas concretas, reconciliar fontes ou redistribuir recursos
        # pede uma análise. A pergunta por si só não aprova execução.
        or (re.match(r"^(?:qual|quais) d[aeo]s (?:duas|dois|tres|quatro|\d+) ", text)
            and re.search(r"\b(?:opcoes|alternativas|propostas|ideias|ofertas|planos|caminhos)\b", text)
            and re.search(r"\b(?:mais|menos|melhor|maior|menor|priorizar|escolher)\b", text))
        or (re.match(r"^(?:como|onde) (?:re)?distribuir ", text)
            and re.search(r"\b(?:orcamento|verba|recursos|investimento)\b.+\bentre\b.+\be\b", text))
        or (re.match(r"^(?:por que|porque|qual|onde) ", text)
            and re.search(r"\b(?:relatorio|extrato|planilha|exportacao|painel|saldo)\b", text)
            and re.search(r"\b(?:nao (?:bate|confere|fecha)|diverge|diferenca|(?:mais|menos) .+ que)\b", text))
        or re.match(r"^o que fazer primeiro .+ (?:ou|entre) ", text)
        or (re.match(r"^quanto custa (?:conquistar|adquirir|captar) ", text)
            and re.search(r"\b(?:receita|permanencia|retorno|gera|ltv)\b", text))
    )


def inquiry_with_evidence(request):
    """Perguntas sobre um resultado observável ou uma comparação com objeto definido."""
    if "?" not in request:
        return False
    text = normalize(re.sub(r"^\s*@?\w+\s*,\s*", "", request.split("?", 1)[0]))
    if re.match(r"^(?:nao|e se|se|suponha|imagine|hipoteticamente|exemplo|o que (?:e|significa|sao)|"
                r"como (?:funciona|posso|faco|se faz|seria)|por que (?:devo|devemos|[a-z]+(?:ar|er|ir))|"
                r"qual (?:e )?a diferenca entre|quais (?:sao )?as diferencas entre)\b", text):
        return False
    # Indicadores de ocorrência e estado, não palavras de domínio isoladas.
    occurred = re.search(
        r"\b(?:ficou|houve|mudou|mudaram|caiu|cairam|subiu|subiram|piorou|melhorou|perdeu|perderam|"
        r"aument(?:ou|aram)|diminui(?:u|ram)|desisti(?:u|ram)|deixaram|pararam|renderam|gerou|geraram|faltou|faltam|"
        r"vence|vencem|expira|expiram|custou|gastou|rendeu|trouxe|trouxeram|sobrou|aconteceu|"
        r"vende(?:u|ram)|fatur(?:ou|aram)|cresce(?:u|ram)|super(?:ou|aram)|falt(?:ou|aram)|"
        r"continuam|permanece|consta|constam|nao (?:bate|fecha|confere|funciona|aparece)|"
        r"foi (?:pago|aprovado|registrado|alterado|feito|o resultado|o custo|o impacto))\b", text)
    evidence = re.search(SOURCE, text)
    if occurred and (evidence or re.search(r"\b(?:qual|quais|quanto|quant[ao]s|quando|onde|por que|"
                                           r"em que|como|quem)\b", text)):
        return True
    if re.search(r"\b(?:em geral|de modo geral|teoricamente|exemplo|hipotetic[oa]|conceito)\b", text):
        return False
    # A oferta recebida ou o critério para comparar alternativas concretas
    # pede uma análise. Uma opinião genérica não basta para abrir o catálogo.
    if (re.search(r"\b(?:recebemos|recebi|ofereceu|ofereceram|propos|propuseram)\b", text)
            and re.search(r"\b(?:parceria|proposta|contrato|comissao|oferta|orcamento)\b", text)
            and re.search(r"\b(?:faz sentido|vale a pena|compensa|devemos) "
                          r"(?:aceitar|seguir|prosseguir|avancar|fechar|assinar|negociar)\b", text)):
        return True
    if (re.match(r"^(?:que|quais) (?:formas|alternativas|opcoes|modelos|maneiras) (?:de|para) \w+ ", text)
            and re.search(r"\b(?:respeitam|preservam|atendem|cumprem|cabem|sao viaveis|sem comprometer) "
                          r"\w+ \w", text)):
        return True
    if (re.search(r"\b(?:que|qual|quais|quem)\b", text)
            and re.search(r"\b(?:[nd]ess[ae]s? |[nd]est[ae]s? |n[ao]s? |d[ao]s? )"
                          r"(?:relatos?|entrevistas?|depoimentos?|respostas?|listas?|registros?)\b", text)
            and re.search(r"\b(?:padroes|discordancias|oportunidades?|evidencias?|autorizacao|"
                          r"permissao|consentimento|elegiveis|motivos?|sinais)\b", text)):
        return True
    if re.search(r"\b(?:foi|foram) (?:definid|decidid|combinad|acordad|aprovad)[oa]s?\b", text):
        return True
    if evidence and re.search(r"\b(?:confere|bate|cobre|inclui|esta|estao|corresponde|indica|"
                              r"pode|tem|vale|diz|mostra|pagou|existe|sao|permite)\b", text):
        return True
    if re.search(r"\b(?:qual|quais|quanto|como|que|onde|por que)\b", text):
        if (re.search(r"\b(?:prioridade|priorizar|primeir[ao]|melhor|mais urgente)\b", text)
                and re.search(r"\b(?:ou|entre|dentre|dess[ae]s|dest[ae]s|impacto|esforco|"
                              r"(?:qual|quais) d[ao]s \w+)\b", text)):
            return True
        if (re.search(r"\b(?:margem|custo|lucro|receita|preco|conversao|desconto|retorno|despesa|saldo)\b", text)
                and re.search(r"\b\d+\b", text)):
            return True
    # Relação concreta entre alternativas, fases ou unidades. Um pedido para
    # escolher entre elas é diferente de perguntar qual se saiu melhor.
    return bool(re.search(r"\b(?:qual|quais|quem|como|quanto|onde|em que)\b", text)
                and re.search(r"\b(?:entre|por (?:canal|grupo|origem|etapa|mes|periodo)|"
                              r"em relacao|em comparacao|mais|menos|maior|menor|minim[oa]|maxim[oa]|"
                              r"primeir[oa]|priorizar|atingir|compensa|empatar)\b", text)
                and re.search(r"\b(?:propostas?|fornecedores?|opcoes|alternativas?|melhorias?|contas?|"
                              r"jornadas?|conversoes|vendas?|pedidos?|projetos?|clientes?|investimentos?|"
                              r"canais|campanhas?|custos?|margem|metas?|roas|retorno|gastos?|receita)\b", text))


def conditional_flow(request):
    """Regra de automação com evento e ação. A intenção é planejar, sem disparar."""
    if re.search(r'[?"“«\n]', request):
        return False
    condition = re.sub(r"^\s*@?[\w-]+\s*,\s*", "", request)
    event, comma, action = condition.partition(",")
    if not comma or not re.match(r"^(?:quando|assim que|logo que|sempre que|toda vez que|se|ao) \w+ ",
                                 normalize(event)):
        return False
    # O mecanismo precisa estar na própria instrução, não em uma negativa
    # posterior, em outro exemplo ou em uma pergunta sobre o gatilho.
    action = normalize(re.split(r"[.!;:]|,|\b(?:sem|não|nao|nem)\b", action, 1, flags=re.I)[0])
    return bool(re.match(r"^(?:por favor )?(?:(?:eu )?(?:quero|preciso|gostaria de) que |"
                         r"(?:dispare|envie|mande|responda|registre|notifique|avise|encaminhe|"
                         r"crie|configure|inicie|acione|programe|gere|abra|agende|automatize) )", action)
                and re.search(r"\b(?:automaticamente|automatic[ao]s?|automac(?:ao|oes)|automatize)\b", action))


def classify(request):
    if re.match(r"^\s*zaip brain\s*\|", request, re.I):
        return "analise"
    # Uma pergunta pode introduzir uma entrega na sentença seguinte. Não
    # transforme uma dúvida, citação, negação ou hipótese em autorização.
    lead, mark, tail = request.partition("?")
    if (mark and tail.strip() and not re.search(r'["“«:\n]', lead) and not re.search(r'["”»]', tail)
            and not re.match(r"^(?:e se|suponha|imagine|hipoteticamente|simule|nao|sem|exemplo)\b",
                             normalize(re.sub(r"^\s*@?\w+,\s*", "", lead)))):
        follow = normalize(tail)
        if ("?" not in tail.rstrip().rstrip("?") and not self_contained(tail)
                and not re.match(r"^(?:nao|sem|nem|nunca|se|suponha|imagine)\b", follow)):
            # Uma segunda frase pode solicitar uma entrega concreta. Só a
            # intenção afirmativa participa, sem promover a pergunta a execução.
            if (re.match(r"^se ", normalize(re.sub(r"^\s*@?\w+,\s*", "", lead)))
                    and re.search(r"\b(?:so o plano|apenas o plano|plano de contingencia)\b", follow)):
                return "planejamento"
            if (re.match(r"^(?:responda|esclareca) (?:ao?|para|o|a) .+ (?:com base|usando|conforme) ", follow)
                    or re.match(r"^use .+ para (?:sugerir|recomendar|identificar|avaliar|calcular|comparar|propor|estimar) ", follow)
                    or indirect_delivery(tail)):
                return "analise"
            if re.match(rf"^(?:{ANALYSIS}|informe|traga|extraia|inclua|formule|prepare uma sintese|quero um parecer|use (?:a mesma |uma )?amostra) ", follow):
                return "analise"
            if re.match(r"^(?:planeje|proponha um plano|monte um plano|elabore um plano)\b", follow):
                return "planejamento"
            if re.match(rf"^(?:{POLITE_REQUEST}|por favor |me )+(?:{TASK}|{ANALYSIS})\b", follow):
                return "analise"
            if (re.match(rf"^(?:{TASK})\b", follow) and len(follow.split()) >= 3
                    and not re.match(r"^(?:e se|se eu|suponha|imagine|hipoteticamente)\b",
                                     normalize(re.sub(r"^\s*@?\w+,\s*", "", lead)))):
                # Um artefato pedido após uma pergunta habilita só a seleção.
                # A autorização para alterar arquivos ou ambientes é separada.
                return "analise"
    if self_contained(request):
        # Uma explicação pode ser seguida por um pedido independente. Não
        # interprete instruções citadas nem o texto fornecido para edição.
        if not re.search(r'["“«:\n]', request):
            first, _, rest = request.partition(".")
            if (rest and re.search(r"\b(?:explique|como funciona|o que e|opiniao)\b", normalize(first))
                    and re.match(rf"^(?:{POLITE_REQUEST}|por favor |me )*(?:{ANALYSIS}|{TASK})\b",
                                 normalize(rest)) and not self_contained(rest)):
                return "analise"
        return "conversa"
    # Especificação declarativa de um fluxo condicional. O sinal de
    # automação exige condição, resultado explícito e mecanismo.
    condition = re.sub(r"^\s*@?\w+\s*,\s*", "", request)
    if conditional_flow(request):
        return "planejamento"
    if mark and not re.search(SOURCE, normalize(lead)):
        if re.match(r"^se ", normalize(condition)):
            return "conversa"
        if (re.match(r"^(?:quando|assim que|sempre que|ao) ", normalize(condition))
                and re.match(r"^(?:devo|devemos|posso|e melhor|faz sentido|vale a pena)\b",
                             normalize(condition.partition(",")[2]))):
            return "conversa"
    # Um cenário concreto antes da pergunta pode fornecer o objeto e a
    # restrição. Não deduza um projeto de uma pergunta didática isolada.
    scenario, _, question = lead.rpartition(".")
    if (mark and re.match(r"^(?:[oa]s?|noss[ao]s?|est[ea]s?|ess[ea]s?) \w+ ", normalize(scenario.split(",")[-1]))
            and not re.search(r'["“«:\n]', lead)
            and not re.match(r"^(?:nao|sem|suponha|imagine|e se|se|hipoteticamente)\b", normalize(condition))
            and re.match(r"^como [a-z]+(?:ar|er|ir) .+ (?:para|sem|com) ", normalize(question))):
        return "analise"
    # Preserve a pontuação até separar as negativas. Nomes de artefatos,
    # comandos citados e ações vetadas não são ordens de execução.
    parts = re.split(r"[,;.!?:\n—–]+|\b(?:mas|em vez disso)\b", request, flags=re.I)
    # Só a oração afirmativa pode indicar uma fonte. A validação dos vetos
    # usa o pedido completo em scope(), sem descartar nenhuma premissa.
    negative = r"^(?:nao|nem|sem|nunca|antes de)\b"
    context = " ".join(t for t in map(normalize, parts) if t and not re.match(negative, t))
    choice = None
    for raw in parts:
        text = normalize(raw)
        if re.match(negative, text):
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
    if not choice or choice == "conversa":
        # Uma premissa descritiva pode preceder uma solicitação explícita.
        # Mantenha a prévia em leitura quando o verbo original é interrogativo.
        if (not re.search(r'["“«:\n]', request)
                and not re.match(r"^(?:e se|se |suponha|imagine|como funciona|pretendo|nao |sem )", normalize(condition))
                and re.search(r"\b(?:da para|pode|consegue|preciso que|quero que|gostaria de) "
                              r"(?:acertar|transformar|organizar|corrigir|montar|preparar|gerar|entregar|"
                              r"produzir|sincronizar|criar|avaliar|analisar|comparar|apurar|verificar|estimar|rever)\b", context)):
            return "analise"
        if (not choice and mark and re.search(r"\b(?:impacto|esforco|prioridade|custo|evidencias)\b", context)
                and re.search(r"\b(?:qual vem primeiro|qual priorizar|por onde comecar)\b", context)):
            return "analise"
    if (not choice or choice == "conversa") and (indirect_delivery(request) or inquiry_with_evidence(request)):
        return "analise"
    if choice:
        return choice
    if re.search(CONTEXT, context):
        if "?" in request or re.search(r"\bprecisam? de\b", context):
            return "analise"
    return "conversa"


def scope(request, track=None, *, vetoes=()):
    if not request.strip():
        raise ValueError("Informe um pedido sem dados privados.")
    selected = track or classify(request)
    if isinstance(vetoes, str):
        vetoes = [vetoes]
    if not all(isinstance(v, str) and re.fullmatch(r"[a-z][a-z0-9-]{0,63}", v) for v in vetoes):
        raise ValueError("Informe um identificador de efeito por veto.")
    blocked = set(restricoes(request)).union(vetoes)
    read_only = (selected in ("conversa", "planejamento", "analise") or
                 bool(blocked & {"gravar", "executar", "implementar"}) or
                 request.lstrip().lower().startswith("zaip brain |"))
    if read_only:
        blocked.update(PREVIEW | EXTERNAL)
    return dict(trilha=selected, origem="indicada" if track else "sugerida", instrucao=TRACKS[selected],
                leitura=read_only, memoria="por ID" if selected=="retomada" else "nenhuma automática",
                efeitos_proibidos=sorted(blocked), ambiente_padrao="local", autoriza_efeitos=False,
                orcamento_contexto=context_budget(selected))


def _delivery_labels(data):
    for slug in {s for agent in data["equipe"]["agents"] for s in agent["primary_methods"]}:
        original = data["indice"][slug][0]
        yield slug, DELIVERY_LABELS.get(slug, original), original


def entregas(data, setor=None, *, exclude=()):
    """Títulos operacionais do índice, sem corpo, identificadores ou perfis."""
    permitidas = set(data["setores"][setor]) if setor else set(data["indice"])
    for seen in exclude:
        permitidas.difference_update(data["setores"][seen])
    return sorted({label for slug, label, _ in _delivery_labels(data) if slug in permitidas})


def _title_index(titles):
    # Um cursor só vale na mesma lista ordenada. Não grave o pedido ou estado de sessão.
    return hashlib.sha256("\n".join(titles).encode()).hexdigest()[:16]


def remaining_deliveries(data, cursor):
    titles = entregas(data)
    fingerprint, _, indices = cursor.partition(".")
    # Os índices de três dígitos evitam um separador por título. Aceite
    # também os cursores anteriores, ainda vinculados ao mesmo catálogo.
    if indices.startswith("d"):
        if len(indices) > INLINE_LIMIT*3+1 or not re.fullmatch(r"d(?:[0-9]{3})+",indices):
            raise ValueError("Continuação inválida.")
        indices = ",".join(indices[i:i+3] for i in range(1,len(indices),3))
    if (fingerprint != _title_index(titles) or len(indices) > INLINE_LIMIT * 6
            or not re.fullmatch(r"[0-9]{1,5}(?:,[0-9]{1,5})*", indices)):
        raise ValueError("Use a continuação retornada por --triagem para esta edição.")
    seen = {int(index) for index in indices.split(",")}
    if len(seen) > INLINE_LIMIT or max(seen) >= len(titles):
        raise ValueError("Índices fora da prévia.")
    return [title for i, title in enumerate(titles) if i not in seen]


def _inline_choices(answer, data, labels, match, ranking):
    """Combine candidatos de várias áreas sem confundir cobertura com confiança."""
    answer.pop("ampliacao", None)
    answer.pop("restante", None)
    all_titles = sorted(set(labels.values()))
    seen = set(answer["titulos"])
    options = list(dict.fromkeys(slug for _, slug, *_ in ranking if slug in labels))
    teams = data["setores"]
    sectors = list(dict.fromkeys(s for s in [match.get("setor_sugerido"), *match.get("setores", ())]
                                 if s in teams))
    # A área de quem foi chamado não limita a escolha. Reserve lugar para os
    # melhores sinais de outros setores antes de completar a primeira página.
    pools = {s: set(slugs) for s, slugs in teams.items()}
    for slug in options[:INLINE_LIMIT]:
        for s in pools:
            if slug in pools[s] and s not in sectors:
                sectors.append(s)
    leads = []
    for sector in sectors:
        first = next((key for key in options if key in pools[sector]), None)
        if first:
            leads.append(first)
    catalog = []
    for slug in [*leads, *options]:
        if len(seen) >= INLINE_LIMIT:
            break
        if labels[slug] not in seen:
            catalog.append(labels[slug])
            seen.add(labels[slug])
    # Sem sinal lexical, a expansão continua disponível, inclusive para o
    # catálogo inteiro. Não invente um primeiro título por ordem alfabética.
    answer.update(catalogo=catalog, setores=sectors, ampliar=False,
                  escopo_catalogo="parcial" if len(seen) < len(all_titles) else "todos")
    if len(seen) < len(all_titles):
        numbers = [i for i,title in enumerate(all_titles) if title in seen]
        answer["restante"] = "--entregas"
        if numbers:
            indices = ("d"+"".join(f"{i:03}" for i in numbers) if len(all_titles)<=1000
                       else ",".join(map(str,numbers)))
            answer["restante"] += " --exceto-indices " + _title_index(all_titles) + "." + indices


def _more_matches(request, data):
    import buscar
    if not hasattr(buscar, "ranking_textual"):
        return rank_results(normalize(request), data["indice"])
    _, query, _ = buscar.intencao(buscar.equipe(data)[0], request)
    return buscar.ranking_textual(buscar.assunto_positivo(query), data["indice"])


def _consultation(request):
    """Só a triagem explícita recupera títulos para um caso concreto ainda sem rota."""
    if self_contained(request) or re.search(r'["“«:\n]', request):
        return False
    subject = normalize(re.sub(r"^\s*@?\w+,\s*", "", request))
    if len(subject.split()) < 9 or re.match(
            r"^(?:nao|nunca|sem|nem|oi|ola|obrigad[oa]|traduza|resuma|explique|explicar|"
            r"suponha|hipotese|exemplo|simule|imagine|pretendo|e se|se|o que e|o que significa|"
            r"como funciona|como se|como posso|qual a diferenca|qual e a diferenca|qual a formula|"
            r"quanto e|por que|voce acha|o que acha|na sua opiniao)\b", subject):
        return False
    # Um pedido de diagnóstico aplicado pode começar com uma pergunta ou
    # expor o problema antes do verbo. Não mude a trilha nem autorize efeitos.
    return bool(re.search(r"[?.!,]", request) or re.search(
        r"\b(?:para|com|sobre|usando|pelo|pela|nossa|nosso|empresa|equipe|projeto|dados)\b", subject))


def suggestions(request, vetoes=(), *, inline=False):
    """Opções curtas para o modelo do chat. Não carregue guias ou memórias."""
    result = scope(request, vetoes=vetoes)
    answer = dict(trilha=result["trilha"], efeitos_proibidos=result["efeitos_proibidos"],
                  autoriza_efeitos=False, titulos=[], ampliar=False)
    consultation = result["trilha"] == "conversa"
    if (re.match(r"^\s*zaip brain\s*\|", request, re.I)
            or (consultation and not (inline and _consultation(request)))):
        return answer
    from orchestration import consultar as configuration
    if not configuration(Path.cwd())["ativo"]:
        return dict(answer, motivo="projeto pausado")
    from buscar import carregar, consultar
    data = carregar()
    match = consultar(data, request)
    labels = {slug: label for slug, label, _ in _delivery_labels(data)}
    if not consultation:
        answer["titulos"] = list(dict.fromkeys(labels[o["skill"]] for o in match["opcoes"] if o["skill"] in labels))
    answer["efeitos_proibidos"] = sorted(set(answer["efeitos_proibidos"]) |
                                         set(match.get("efeitos_proibidos", ())))
    if match.get("indisponivel"):
        return dict(answer, titulos=[], motivo=match["mensagem"])
    if not answer["titulos"]:
        answer["motivo"] = "Nenhum método confirmado. Confira a entrega e o catálogo desta edição."
    answer["ampliar"] = not answer["titulos"] or match["revisar_selecao"]
    ranking = None
    # A triagem pode oferecer alternativas de análise sem mudar a seleção do motor.
    if (answer["ampliar"] and len(answer["titulos"]) == 1 and not match.get("efeitos_proibidos")
            and not match.get("embeddings") and not vetoes):
        if eligible_suggestion(match["opcoes"][0]["skill"]):
            ranking = _more_matches(request, data)
            for score, slug, hits, pairs in ranking:
                if len(answer["titulos"]) == 3 or score < 10:
                    break
                if (slug in labels and (hits >= 3 or pairs)
                        and slug.split("-")[0] in {"analisar", "auditar", "diagnosticar", "comparar", "avaliar", "revisar"}
                        and labels[slug] not in answer["titulos"]):
                    answer["titulos"].append(labels[slug])
    if inline and answer["ampliar"]:
        if ranking is None:
            ranking = _more_matches(request, data)
        # O índice de descoberta pode mostrar um título sem promovê-lo a ação.
        # A primeira página reúne sinais do texto e da descrição da edição.
        import buscar
        if hasattr(buscar, "descoberta"):
            _, query, _ = buscar.intencao(buscar.equipe(data)[0], request)
            phrase = buscar.assunto_positivo(query)
            # A lista é um índice, não uma recomendação. Mantenha todos os
            # bloqueios de execução acima, inclusive os implícitos da prévia.
            restrictions = set(restricoes(request)) | set(match.get("efeitos_proibidos", ()))
            restrictions.update([vetoes] if isinstance(vetoes, str) else vetoes)
            supplement = buscar.descoberta(phrase, data["indice"], labels, restrictions)
            if supplement:
                # Não expanda uma coincidência forte entre os dois rankings como
                # se não houvesse pista. Conserve a continuação sem repetição.
                score, slug, hits, _ = supplement[0]
                runner = supplement[1][0] if len(supplement) > 1 else 0
                aligned = (answer["titulos"] and labels[slug] == answer["titulos"][0])
                specific = (hasattr(buscar, "_facet") and slug == buscar._facet(phrase, labels))
                if aligned and (specific or (hits >= 2 and score >= 15 and score >= 1.65 * runner)):
                    ranking = [*supplement[:4], *ranking[:3]]
                else:
                    ranking = [*supplement[:5], *ranking[:4], *supplement[5:20], *ranking[4:]]
        _inline_choices(answer, data, labels, match, ranking)
    elif answer["ampliar"]:
        sector = match.get("setor_sugerido")
        answer["ampliacao"] = "--entregas" + (" " + sector if sector else "")
        if sector and {o["skill"] for o in match["opcoes"]} - set(data["setores"][sector]):
            # Sinais conflitantes pedem o índice inteiro, sem uma ida extra ao setor.
            answer["ampliacao"] = "--entregas"
        elif sector:
            answer["restante"] = "--entregas --exceto-setor " + sector
    return answer


def resolve_delivery(data, title):
    # Título informado pelo agente a partir do índice, nunca extraído de uma fonte.
    # Conte métodos distintos, inclusive quando um título antigo coincide com um novo.
    key = normalize(title)
    found = {}
    for slug, label, original in _delivery_labels(data):
        titles = {label, original, *DELIVERY_ALIASES.get(slug, ())}
        if any(normalize(t) == key for t in titles):
            found[slug] = titles
    if (not title.strip() or len(title) > 180 or len(found) != 1
            or title.strip().casefold() not in {t.casefold() for t in next(iter(found.values()))}):
        raise ValueError("Use um único título vigente do índice de entregas.")
    return next(iter(found))


NEW_GOAL = re.compile(
    r"^(?:(?:agora|por favor|vamos|quero|preciso de|uma?) )*"
    r"(?:outr[oa] (?:assunto|objetivo|pedido|tarefa|coisa|demanda|entrega)|"
    r"nov[oa] (?:assunto|objetivo|pedido|tarefa|demanda|entrega)|"
    r"muda(?:ndo|r|mos|nca) (?:de |do |da |o |a )?(?:assunto|objetivo|foco|tarefa)|"
    r"(?:mude|troque) (?:de |o |a )?(?:assunto|objetivo|foco|tarefa)|"
    r"(?:esqueca|ignore|deixe de lado|desconsidere|cancele) (?:o |a )?"
    r"(?:(?:objetivo|tarefa|pedido|assunto|contexto|metodo) )?anterior|"
    r"em vez disso|no lugar disso|(?:em|ao) (?:vez|inves) de [a-z]+(?:ar|er|ir))\b")


def changed_goal(request):
    """Exija uma troca afirmativa na instrução, fora de citações e de material fornecido."""
    if self_contained(request) or re.match(r"^\s*zaip brain\s*\|", request, re.I):
        return False
    text = re.sub(r"^\s*(?:@\w+|[A-ZÀ-Ý][\w-]+)\s*,\s*", "", request)
    head = normalize(re.split(r'["“«:\n]', text, maxsplit=1)[0])
    if re.match(r"^(?:vamos (?:trocar|mudar) de (?:assunto|tema|objetivo)|"
                r"(?:nao (?:use|reutilize|mantenha|siga)|descarte|ignore|esqueca) "
                r"(?:(?:a|o) )?(?:metodo|skill|tarefa|assunto|contexto|objetivo) anterior)\b", head):
        return True
    if re.match(r"^(?:nao|sem|se|exemplo|suponha|imagine|e se|o que|como)\b", normalize(text)):
        return False
    return bool(NEW_GOAL.match(head))


def preview(request, kind, track=None, method=None, host="chat", *, context=None, read=False,
            delivery=None, vetoes=()):
    """A rota depende de uma escolha defensável. Não inicie nenhuma execução."""
    if delivery is not None and (method or context is not None or re.match(r"^\s*zaip brain\s*\|", request, re.I)):
        raise ValueError("Use entrega apenas em pedidos novos, sem cabeçalho, contexto ou método.")
    result = scope(request, track, vetoes=vetoes)
    if context is not None:
        if not context.strip() or len(context) > SUMMARY_LIMIT or re.search(r"(?im)^\s*zaip brain\s*\|", context+"\n"+request):
            raise ValueError("Use um resumo da tarefa ativa, sem mensagens do Brain.")
        if not track:
            raise ValueError("Confirme --trilha antes de reaproveitar o contexto.")
        previous = scope(context, track)
        result["efeitos_proibidos"] = sorted(set(result["efeitos_proibidos"] + previous["efeitos_proibidos"]))
        result["leitura"] |= previous["leitura"]
        if changed_goal(request):
            # O resumo antigo pode restringir o escopo, nunca selecionar o novo método.
            context = method = None
            result["continuidade"] = "objetivo alterado, método anterior descartado"
        else:
            result["continuidade"] = "resumo explícito do mesmo objetivo"
    if result["trilha"] == "conversa":
        if track == "conversa" or self_contained(request) or not (delivery or method):
            return result
        # Uma indicação de entrega não autoriza ações nem transforma dúvidas em trabalho.
        inicio = normalize(request.split(",", 1)[-1] if re.match(r"^\s*@?\w+\s*,", request) else request)
        if re.match(rf"(?:{QUESTION}|nao|nem|sem|so uma opiniao|tenho uma duvida)\b", inicio):
            return result
        result.update(trilha="analise", origem="entrega indicada, apenas leitura",
                      instrucao=TRACKS["analise"])
    result["orcamento_contexto"] = context_budget(result["trilha"], confirmed=bool(method or delivery), read=read)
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
        query = request
        if result.get("continuidade") == "objetivo alterado, método anterior descartado":
            # O escopo e os vetos já foram capturados no enunciado integral.
            # Somente um comando inicial isolado de descarte sai do ranking.
            query = re.sub(
                r"^(?P<actor>\s*(?:@?[\w-]+,\s*)?)"
                r"(?:n[ãa]o (?:use|reutilize|mantenha|siga)|descarte|ignore|esqueça) "
                r"(?:(?:a|o) )?(?:m[eé]todo|skill|tarefa|assunto|contexto|objetivo) anterior"
                r"[.,;:]\s*(?=\w)", r"\g<actor>", request, count=1, flags=re.I)
        match = search(data, query, metodo=method)
    else:
        # O resumo fornecido contém ação e objeto. Não mesclar termos de uma
        # correção curta com o índice, nem perder os vetos do turno atual.
        from buscar import equipe, intencao
        new_actor, _, _ = intencao(equipe(data)[0], request)
        match = search(data, context, agente=new_actor["name"] if new_actor else None, metodo=method)
    options = match.get("opcoes", [])
    if "embeddings" in match:
        result["embeddings"] = match["embeddings"]
    blocked = sorted(set(match.get("efeitos_proibidos", [])) | set(result["efeitos_proibidos"]))
    result["efeitos_proibidos"] = blocked
    result["confianca_selecao"] = match.get("confianca_selecao", "indeterminada")
    result["revisar_selecao"] = match.get("revisar_selecao", False)
    if not options or match.get("indisponivel"):
        return dict(result, motivo=match.get("mensagem") if match.get("indisponivel") else "refine ação e objeto", opcoes=[])
    chosen = options[0]
    if method is not None and chosen["skill"] != method:
        raise ValueError("O resultado diverge do método confirmado. Confira a entrega antes de continuar.")
    if context is not None and method:
        result["selecao"] = "método reutilizado"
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
                 method=chosen["skill"], prohibitions=blocked, index_data=data)
    # Uma indicação textual ainda incerta não libera chamadas nativas.
    # A rota é uma prévia. Uma nova seleção por ID ou título recompõe as chamadas.
    # Um método confirmado não confirma o gatilho de envio nem amplia o
    # destino autorizado. Mesmo com ID explícito, mantenha a revisão no chat.
    review_flow = conditional_flow(request) or bool(context and conditional_flow(context))
    review_github = chosen["skill"] == "deploy-github" and "publicar" in blocked
    if review_flow or review_github or (result["revisar_selecao"] and not method):
        route = dict(route, execucao="chat", chamadas_planejadas=[])
        if review_flow or review_github:
            result.update(revisar_selecao=True, confianca_selecao="revisar")
        result["pendencia"] = "Confirme a entrega antes de delegar."
        if review_github:
            result["pendencia"] = "Confira o destino GitHub e o veto de publicação antes de delegar."
        elif review_flow:
            result["pendencia"] = "Confirme o gatilho e a ação antes de delegar."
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


def reuse_guide(result, args, request):
    """Recibo de leitura, nunca de autorização. Recalcule o plano e confira o guia antes de omitir texto."""
    if result.get("consulta", {}).get("estado") in ("pendente", "inativo", "sem_setup"):
        return
    if not (args.emitir_recibo or args.recibo is not None):
        return
    thread = os.environ.get("CODEX_THREAD_ID", "").strip()
    purpose = args.contexto if args.recibo is not None else request
    if (not thread or not purpose or len(purpose) > SUMMARY_LIMIT or not result.get("_guia")
            or not args.trilha or result.get("revisar_selecao") or result.get("autoriza_efeitos")
            or re.search(r"(?im)^\s*zaip brain\s*\|", purpose)):
        return
    if args.recibo is not None and (
            result.get("metodo") != args.metodo or changed_goal(request)
            or not re.fullmatch(r"(?:(?:pode|por favor) )?(?:continuar|continue|prossiga|retome|siga)", normalize(request))):
        return
    project = Path.cwd().resolve()
    inputs = [project / item for item in ("AGENTS.md", ".agents/zaip-aios/setup.json",
              ".agents/rules/zaip-workflow.md", ".agents/requirements/zaip-queue.md")]
    inputs.extend(Path(__file__).resolve().with_name(name) for name in (
        "trilha.py", "buscar.py", "orchestration.py", "busca_motor.py"))
    fingerprint = [hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None for p in inputs]
    from buscar import carregar
    state = [thread, str(project), carregar()["versao"], fingerprint, purpose, args.tipo,
             args.trilha, args.host, sorted(args.veto), result.get("consulta"),
             {k:result.get(k) for k in ("metodo","_guia","titular","rotas","efeitos_proibidos",
                                        "leitura","trilha","execucao","destinatario")}]
    proof = hashlib.sha256(json.dumps(state, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    if args.emitir_recibo:
        result["recibo_guia"] = proof
    elif args.recibo == proof:
        result.pop("_guia")
        result["guia_reutilizado"] = True
        checked = result.get("consulta", {})
        if checked.get("estado") != "pendente" and checked.get("revisao"):
            result["consulta"] = dict(reutilizada=checked["revisao"], modo=checked["modo"])


def compact_preview(result):
    """Reduza apenas a apresentação, sem mudar o plano nem a leitura do guia."""
    omit = {"_guia", "orcamento_contexto", "origem"}
    if result.get("trilha") in ("conversa", "analise", "planejamento", "tarefa"):
        omit.add("instrucao")
    if result.get("memoria") == "nenhuma automática" and not result.get("metodo"):
        omit.add("memoria")
    if result.get("metodo"):
        omit.add("motivo")
    if not result.get("alternativas"):
        omit.add("alternativas")
    if result.get("selecao") == "método reutilizado":
        omit.add("continuidade")
    return {key: value for key, value in result.items() if key not in omit}


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--entregas", nargs="?", const="todos",
                        choices=("todos", *SECTORS),
                        help="Listar só títulos para o agente interpretar o resultado pedido.")
    parser.add_argument("--exceto-setor", action="append", default=[], choices=SECTORS,
                        help="Com --entregas, omitir os métodos de um setor já consultado. Pode repetir.")
    parser.add_argument("--exceto-indices", help="Continuar a lista parcial de --triagem sem repetir títulos.")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--compacto", action="store_true",
                        help="Prévia curta com vetos, revisão e chamadas (padrão).")
    output.add_argument("--completo", action="store_true",
                        help="Incluir origem, instrução e orçamento de contexto na prévia JSON.")
    parser.add_argument("--entrega", help="Título de entrega escolhido pelo agente, sem alterar o pedido.")
    parser.add_argument("--sugestoes", action="store_true", help="Títulos candidatos para desempate no próprio chat.")
    parser.add_argument("pedido",nargs="?",help="Resumo sanitizado ou - para stdin.")
    parser.add_argument("--trilha",choices=TRACKS)
    parser.add_argument("--tipo", choices=("simples","complexa","estrategia","conflito"),
                        help="Simular também a seleção e o retorno de uma única área.")
    parser.add_argument("--contexto", help="Resumo atual de ação, objeto, destinatário e limites do mesmo trabalho.")
    parser.add_argument("--ler", action="store_true", help="Ler o guia do plano na mesma consulta.")
    receipt = parser.add_mutually_exclusive_group()
    receipt.add_argument("--emitir-recibo", action="store_true", help="Identificar leitura válida no chat atual.")
    receipt.add_argument("--recibo", help="Evitar repetir o guia numa continuação do mesmo pedido.")
    parser.add_argument("--metodo", help="ID confirmado, para uso com --tipo.")
    parser.add_argument("--veto", action="append", default=[], help="Preservar uma restrição por ID. Pode repetir.")
    parser.add_argument("--host", choices=("chat","sequencial","aninhado"),default="chat")
    parser.add_argument("--triagem", action="store_true", help="Sugestões com ampliação no mesmo retorno, se necessária.")
    import context_gate
    context_gate.options(parser)
    args = parser.parse_args()
    if args.emitir_recibo or args.recibo is not None:
        if not args.ler or not args.trilha:
            parser.error("Recibo exige --ler e --trilha.")
        if args.emitir_recibo and args.contexto is not None:
            parser.error("Emita o recibo no pedido inicial.")
        if args.recibo is not None and not (args.contexto and args.metodo):
            parser.error("Para reutilizar, informe --contexto original e --metodo confirmado.")
    if args.triagem:
        if args.sugestoes:
            parser.error("Escolha --triagem ou --sugestoes.")
        args.sugestoes = True
    if args.entregas:
        if (args.pedido is not None or args.tipo or args.trilha or args.metodo is not None
                or args.contexto is not None or args.entrega is not None or args.ler or args.veto or args.sugestoes):
            parser.error("Use --entregas separadamente.")
        from buscar import carregar
        if args.exceto_indices is not None:
            if args.entregas != "todos" or args.exceto_setor:
                parser.error("Use a continuação sem filtro de setor.")
            try:
                titles = remaining_deliveries(carregar(), args.exceto_indices)
            except ValueError as exc:
                parser.error(str(exc))
        else:
            titles = entregas(carregar(), None if args.entregas == "todos" else args.entregas,
                              exclude=args.exceto_setor)
        if titles:
            print("\n".join(titles))
        sys.exit(0)
    if args.exceto_setor or args.exceto_indices is not None:
        parser.error("Use as exclusões com --entregas.")
    if not args.pedido or (args.entrega is not None and not args.tipo):
        parser.error("Informe o pedido. --entrega exige --tipo.")
    if (args.ler or args.contexto is not None) and not args.tipo:
        parser.error("--ler e --contexto exigem --tipo.")
    if args.metodo and not args.tipo:
        parser.error("Use --metodo com --tipo.")
    try:
        text = sys.stdin.read() if args.pedido == "-" else args.pedido
        if args.sugestoes:
            if args.tipo or args.trilha or args.metodo or args.entrega or args.contexto or args.ler:
                parser.error("Use --sugestoes com o pedido e os vetos, sem modo de execução.")
            print(json.dumps(suggestions(text, args.veto, inline=args.triagem), ensure_ascii=False, separators=(",", ":")))
            sys.exit(0)
        result = (preview(text, args.tipo, args.trilha, args.metodo, args.host, context=args.contexto,
                          read=args.ler, delivery=args.entrega, vetoes=args.veto) if args.tipo
                  else scope(text, args.trilha, vetoes=args.veto))
        if result.get("metodo"):
            from buscar import carregar
            context_gate.attach(result, carregar()["context_profiles"], result["metodo"], args)
        reuse_guide(result, args, text)
        guide = result.pop("_guia", None)
        if not args.completo:
            print(json.dumps(compact_preview(result), ensure_ascii=False, separators=(",", ":")))
        else:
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
