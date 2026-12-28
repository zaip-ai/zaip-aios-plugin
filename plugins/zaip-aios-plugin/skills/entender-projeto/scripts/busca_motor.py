"""Consulta em memória à edição distribuída do catálogo ZAIP."""
from __future__ import annotations

import base64
import hashlib
import json
import math
import posixpath
import re
import runpy
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


TEXT_PAGE = 3600  # Unicode code points; never split a UTF-8 sequence.
BINARY_PAGE = 3072  # Divisible by three, so full base64 pages concatenate.
OPTIONS_PAGE = 8
MATERIALS_PAGE = 20
SKILL_COUNT = 590
INVENTORY_SHA256 = "72bc94f5997514ed2108a3556b1e67e5ea309b24573a269ecd4ad857bca705fc"
LINK = re.compile(r"\]\(([^\s)]+)\)")
METHOD_MENTION = re.compile(r"`([a-z][a-z0-9-]+)`")
SAFE_PATH = re.compile(r"skills/[a-z0-9-]+/(?:[A-Za-z0-9_-][A-Za-z0-9_.-]*/)*(?:[A-Za-z0-9_-][A-Za-z0-9_.-]*|\.gitignore|\.node-version)")
BINARY_MIME = {
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".png": "image/png",
    ".woff2": "font/woff2",
}

STOPWORDS = set("""
a ao aos as ate co com como da das de do dos e em entre eu me meu meus minha minhas
na nas no nos o os ou para pela pelo por preciso qual quais que quem quero se sem
ser sobre tem tenho um uma umas uns voce voces gostaria favor ajuda ajude metodo
metodos skill skills zaip consultar consulta buscar pesquise pesquisar
esta estao sao dele dela desse dessa esse essa num numa muito mais
""".split())
ALIASES = {
    "crie": "criar", "criacao": "criar", "monte": "criar",
    "montar": "criar", "elabore": "criar", "produzir": "criar", "faca": "criar",
    "atualize": "atualizar", "revise": "atualizar", "revisar": "atualizar",
    "analise": "analisar", "avalie": "avaliar", "calcule": "calcular",
    "configure": "configurar", "planeje": "planejar", "prepare": "preparar",
    "conecte": "conectar", "otimize": "otimizar", "sincronize": "sincronizar",
    "grafano": "grafana",
    "site": "web", "mobile": "celular", "conteiner": "container",
}
ACTIONS = set(ALIASES.values()) - {"web", "celular", "container", "grafana"}
# Sinônimos de objetos participam da pontuação temática, ao contrário dos verbos.
SUBJECT_ALIASES = {
    "aplicativo": "aplicacao", "app": "aplicacao",
    "influencer": "influenciador", "rentavel": "rentabilidade",
    "lucrativo": "rentabilidade", "lucrativa": "rentabilidade",
    "gravada": "gravado", "gravacao": "gravado",
}
# Search vocabulary for terms a user may know better than the method's
# Portuguese label. Results still display the original catalog description.
SEARCH_TERMS = {
    "remover-conteudo-brain": "excluir apagar deletar retirar memória contexto decisão cérebro archive history",
    "reparar-referencias-brain": "corrigir links quebrados dependências índices conexões histórico Git cérebro",
    "refatorar-projeto": "refatore refatoração refaturação repatorar código legado comportamento quebre arquivo linhas contratos dividir função migrar Astro rotas formulários caracterização remova código morto duplicado frontend backend organize reorganize pastas repositórios diferentes",
    "separar-comandos-consultas": "separe leitura escrita CQRS comandos consultas",
    "auditar-arquitetura-projeto": "auditoria revise organização pastas imports apps modules packages dependências circulares acesso dados privados limites linhas",
    "auditar-orquestracao-agentes": "auditoria chat orquestração subagentes delegações nomes papéis chamadas retornos evidências",
    "auditar-fronteiras-dados": "auditoria fronteiras tabelas schemas gravar permissões escrita produtos responsáveis",
    "otimizar-contexto-projeto": "otimização de contexto redundância duplicação de arquivos trechos repetidos economia de tokens memória do projeto",
    "refatorar-decisoes-antigas": "refatorar decisões antigas migrar registros legados reescrever DEC no novo modelo ficha curta memórias e chats aprovação original",
    "otimizar-decisoes-projeto": "decisões duplicadas vigentes contraditórias revogadas histórico conflitos exceções e regras substituídas",
    "iniciar-projeto-software": "inicie novo repositório estrutura pastas frontend backend Hono Kysely BullMQ React Vite",
    "criar-modulo": "implemente módulo domínio contrato público composição",
    "mapear-dependencias-codigo": "mapeie importações imports grafo impacto consumidores dependências transitivas",
    "modularizar-funcionalidade": "modularize modularização extrair extraível desacoplar recurso legado",
    "validar-isolamento-modulo": "valide isoladamente isolado independente simulado simuladores teste serviços internos",
    "planejar-testes": "planeje testes funcionalidade cenários casos",
    "testar-regressao": "regressões suíte comportamento anterior mudança funcionalidades quebraram",
    "validar-seguranca-release": "segurança pré-release riscos impeditivos liberação versão publicação",
    "testar-pos-deploy": "teste jornada publicada smoke test pós-deploy login fila worker produção homologação",
    "planejar-reversao-release": "planeje rollback reversão voltar versão anterior compatibilidade filas",
    "validar-contratos-modulos": "compatibilidade produtores consumidores módulos contratos eventos interfaces versões transição sistemas",
    "validar-migracao-banco": "migration migrações SQL schema tabelas banco dados compatibilidade",
    "analisar-incidente-producao": "postmortem pós-incidente causa raiz cronologia indisponibilidade produção",
    "validar-consumo-cobranca": "consumo créditos franquias limites cobrança medição funcionalidade duplicidade faturamento próprio vendas clientes",
    "validar-permissoes-produto": "permissões matriz acesso produto funcionalidades habilitação plano perfil",
    "avaliar-qualidade-ia": "avaliação qualidade respostas prompts agentes modelos latência regressão conjunto referência privacidade destino dados enviados",
    "revisar-entrega": "code review revisão código local diff mudanças",
    "revisar-pr-github": "review PR pull request GitHub checks merge",
    "preparar-projeto-externo": "exporte exportar cópia limpa repositório isolado arquivos autorizados fornecedor terceirizar",
    "validar-projeto-externo": "valide confira vazamento segredos dados antes compartilhar enviar cópia fornecedor",
    "revisar-entrega-externa": "compare comparar devolução fornecedor código recebido base fornecida alterações escopo",
    "integrar-entrega-externa": "integre incorporar aplique aplicar mudanças aprovadas branch interna conflitos concorrentes encerramento revogar acessos freelancer",
    "investigar-empresa": "aprender empresa sites documentos histórico conversas cérebro",
    "sintetizar-conhecimento-empresa": "resumir compactar otimizar memória contexto poupar tokens duplicações",
    "revisar-propostas-de-memoria": "aprovar descartar guardar fatos selecionados autorização",
    "diagramar-brandbook": "gerar PDF visual interno externo word aprovado",
    "criar-mockups-de-marca": "camiseta uniforme aplicação logotipo",
    "criar-ia-gestora-de-marca": "assistente virtual plugin privado avatar branding",
    "acompanhar-fluxo-de-caixa": "previsto realizado entradas saídas fechamentos",
    "cruzar-vendas-competencia-e-caixa": "descasamento repasses recebimentos competência lucro vendas dinheiro",
    "estimar-folego-e-necessidade-de-capital": "quantos meses caixa sobra aporte necessário runway",
    "integrar-aplicacao-infra-compartilhada": "vários repositórios mesma VPS containers integrar infra compartilhada",
    "mapear-jornada-do-cliente-no-crm": "ponta dados relacionamento CRM cliente integração visão 360 linha tempo contato",
    "auditar-preenchimento-crm": "vendedores preenchem corretamente qualidade campos CRM",
    "planejar-estrategia-de-influenciadores": "influencers criadores influenciadores escolher estratégia",
    "analisar-campanha-de-influenciadores": "cupons vendas retorno campanha criadores influenciadores",
    "documentar-processo": "documente procedimento passo a passo POP equipe",
    "documentar-processo-por-video": "transforme transformar gravação tela procedimento passo a passo POP equipe tutorial gravei",
    "analisar-ligacao-comercial": "ligação call vendedor venda cliente negócio negociação avançou perdeu fechamento conversa áudio",
    "revisar-video-publicitario": "revisão técnica vídeo áudio legenda sincronia cortes anúncio",
    "analisar-jornada-gravada": "usuário sessão gravada gravação cadastro usabilidade travam abandono jornada",
    "analisar-demonstracao-produto": "demo demonstração gravada tela produto benefício prometido",
    "analisar-criativo-video": "anúncio vídeo gancho oferta CTA desempenho criativo conversão",
    "extrair-cortes-video": "recortes clipes podcast reels minutos shorts cortes live",
    "deploy-github": "pré-release no beta release estável em produção publicar tag no GitHub",
    "criar-apresentacao-executiva": "montar deck para decisão reunião comercial exposição de resultados",
    "atualizar-apresentacao-executiva": "refaça reformule adapte deck existente",
    "investigar-problema": "depuração debugging debug investigar bug encontrar erro falha em produção",
    "coordenar-trabalho": "retomar tarefa interrompida pelo id card fila do projeto modo persistente execução prolongada",
    "otimizar-performance-web": "LCP INP CLS carregamento clique responsividade gargalo",
    "otimizar-conversao-lp": "priorizar testes conversão landing page CRO experimentos",
    "configurar-bull-board": "Bull Board BullMQ painel de filas monitorar jobs ver jobs em espera atrasados falhos workers Redis filas.dominio.com",
    "instalar-stack-1-vps": "subir VPS instalar Hostinger servidor único uma máquina implantação",
    "proteger-stack-1-vps": "segurança básica do servidor endurecer hardening SSH firewall painéis",
    "instalar-stack-2-vps": "instalar duas VPS dois servidores ativo reserva continuidade contingência",
    "proteger-stack-2-vps": "proteger rede entre dois hosts túnel isolamento partição escritor único fencing",
    "configurar-dominios-da-stack": "escolher subdomínios DNS rotas domínio stack endpoints callbacks",
    "configurar-supabase-por-ambiente": "Supabase branches beta produção separar chaves Auth RLS",
    "ensaiar-restauracao-da-stack": "restaurar backup cifrado ensaiar recuperação cofre banco Docker vazio",
    "promover-vps-de-contingencia": "trocar para VPS reserva recuperar uma máquina perdida failover failback",
    "preparar-container": "Docker Dockerfile contêiner de aplicação",
}


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold())
    return " ".join(re.findall("[a-z0-9]+", "".join(c for c in value if not unicodedata.combining(c))))


@lru_cache(maxsize=8192)
def singular(word):
    """Normalize famílias regulares sem retirar o 's' de siglas e palavras curtas."""
    if len(word) >= 5:
        if word.endswith("oes"):
            return word[:-3] + "ao"
        if word.endswith(("ores", "eres")):
            return word[:-2]
        if word.endswith("ais"):
            return word[:-3] + "al"
        if word.endswith(("aveis", "iveis")):
            return word[:-3] + "el"
        if word.endswith("agens") or word == "itens":
            return word[:-3] + "em"
        if word.endswith("s"):
            return word[:-1]
    return word


def terms(value: str) -> set[str]:
    normalized = normalize(value)
    # Portuguese labels used in briefs for the same digital marketing asset.
    normalized = re.sub(r"\bpaginas? de (?:captura|captacao|destino|campanha)\b", "landing page", normalized)
    normalized = re.sub(r"\b(?:manual|guia) (?:da|de) (?:marca|identidade visual)\b", "brandbook", normalized)
    words = set()
    for word in normalized.split():
        if word in STOPWORDS:
            continue
        word = singular(word)
        words.add(ALIASES.get(word, SUBJECT_ALIASES.get(word, word)))
    return words


PLUGIN_ID = "zaip-aios-plugin"
_guards = runpy.run_path(str(Path(__file__).resolve().parent / "limites.py"))
limits = _guards["limits"]
search_subject = _guards["search_subject"]
EXTERNAL_ROUTES = {"deploy-github": "push", "reportar-erro-zaip": "enviar", "publicar-instagram": "publicar",
                   "publicar-linkedin": "publicar", "publicar-youtube": "publicar", "publicar-tiktok": "publicar",
                   "publicar-facebook": "publicar", "publicar-campanha-autorizada": "publicar",
                   "executar-campanha-whatsapp": "enviar", "submeter-template-aprovacao-meta": "enviar"}


INSTALL_QA = "validar-instalacao-zaip-aios"


_EXTERNAL = {"push", "abrir-pr", "publicar", "enviar", "ativar", "cobrar"}
_ANALYSIS = _EXTERNAL | {"commit", "gravar", "executar", "implementar", "abrir-tarefa", "remover"}
_ONLY = r"(?:so|somente|apenas|exclusivamente)"
_DENY = r"(?:sem|nem|nunca|nada de|nao(?: quero| pode| deve| e para)?)"
_SCOPE = (r"(?:(?:mex(?:er|a)|tocar|toque|test(?:ar|e)|rod(?:ar|e)|execut(?:ar|e)|alter(?:ar|e)|"
          r"us(?:ar|e)|acess(?:ar|e)|publicar|deploy) )?(?:(?:os )?testes? )?"
          r"(?:(?:no|na|em|o|a|ao|para|de|ambiente) ){0,3}")
_LOCAL = (rf"\b{_ONLY} (?:(?:leitura|arquivos|documentos|no projeto|ambiente|em|no|aqui|os|estes|meus|o) )*"
          r"(?:localmente|local|locais|localhost)\b|\bleitura local\b")
_STAGING = r"(?:homologacao|homolog|staging|hml|beta)"
_PLAN = (rf"\b{_ONLY} (?:(?:quero|preciso|de|prepare|preparar|monte|montar|elabore|mostre|faca|fazer|a|o|um|uma|em) )*"
         r"(?:plano|planejamento|proposta|diagnostico|analise|leitura|previa|simulacao)\b"
         r"|\b(?:em leitura exclusiva|modo de leitura|leitura local|sem executar nada)\b")
_CHANGE = r"(?:alter(?:ar|e)|edit(?:ar|e)|mud(?:ar|e)|atualiz(?:ar|e)|revog(?:ar|ue)|revis(?:ar|e)|refator(?:ar|e)|reescrev(?:er|a)|escrev(?:er|a)|mex(?:er|a)|tocar|toque|modifi(?:car|que))"
_RECORD_CHANGE = (rf"{_CHANGE}(?: (?:ou|e|nem) {_CHANGE})* "
                  r"(?:(?:a|o|as|os|em|n[oa]s?|nenhuma?|qualquer|ess[ae]s?|est[ae]s?|minhas?|meus?|noss[oa]s?|suas?|seus?) ){0,3}(?:memorias?|decisao|decisoes|"
                  r"dec \d+|registros?|contexto|documentos?)")
_VETOES = {
    "hooks": r"(?:(?:usar|ativar|instalar|criar) )?hooks?",
    "gravar": (_RECORD_CHANGE + r"|escrita|gravacoes|gravacao|edicao|alteracoes|mudancas|"
               r"(?:mud(?:ar|e)|mex(?:er|a)|tocar|toque|alter(?:ar|e)|edit(?:ar|e)|modifi(?:car|que)) "
               r"(?:(?:em|no|nos|os|o|nenhum|qualquer|meus|meu) ){0,3}(?:nada|arquivos?|codigo|repositorio|projeto|fontes?)"),
    "executar": r"execut(?:ar|e)(?! (?:o )?deploy\b)|execucao|aplicar|aplique|rodar|rode|acoes reais|acao real",
    "implementar": r"implementar|implemente|implementacao|codificar|codifique",
    "abrir-tarefa": (r"(?:abrir|abra|criar|crie|registrar|registre|enfileirar|enfileire) "
                     r"(?:uma? |a |as |novas? )*(?:tasks?|tarefas?|cards?|fila)"),
    "delegar": r"delegar|delegue|delegacao|delegacoes|(?:usar |chamar |acionar )?(?:outros? )?subagentes?",
    "rede": r"(?:usar |acessar )?(?:a )?(?:rede|internet)",
    "servidor": _SCOPE + r"servidor",
    "producao": _SCOPE + r"(?:prod|producao)",
    "homologacao": _SCOPE + _STAGING,
    "backend": _SCOPE + r"back ?end",
    "frontend": _SCOPE + r"front ?end",
    "api": _SCOPE + r"api(?! oficial)",
}


# Preserve pontuação para não propagar uma negativa a outra instrução.
_LIST_ITEM = re.compile(
    r"(?:(?:usar|use|instalar|instale|ativar|ative|ligar|ligue|habilitar|habilite|fazer|executar) )?"
    r"(?:(?:o|a|os|as) )?(?:(?:modo )?(?P<fast>(?:ultra ?)?fast)(?! food\b)|(?P<hooks>hooks?)|"
    r"(?P<publicar>deploy|publicar|publicacao)|(?P<push>push)|(?P<commit>commit)|"
    r"(?P<rede>rede|internet)|(?P<delegar>subagentes?|delegar)|(?P<producao>producao|prod)|"
    r"(?P<homologacao>homologacao|homolog|staging))\b")
_LIST_JOIN = re.compile(r"(?: *, *(?:(?:e|ou|nem) )?| (?:e|ou|nem) )")


def _negative_list(request):
    for clause in re.split(r"[.!?;:\n]", request):
        line = ",".join(normalize(part) for part in clause.split(","))
        for start in re.finditer(rf"\b{_DENY} ", line):
            pos = start.end()
            while item := _LIST_ITEM.match(line, pos):
                yield item.lastgroup
                join = _LIST_JOIN.match(line, item.end())
                if not join:
                    break
                pos = join.end()


def restricoes(pedido: str) -> list[str]:
    """Restrições do pedido integral para busca e planejamento. Nunca concedem autorização."""
    blocked = set(limits(pedido)[1])
    blocked.update(_negative_list(pedido))
    text = normalize(pedido)
    if re.search(rf"\b{_DENY} (?:registrar|registre|salvar|salve|gravar|grave|registro(?! de\b))\b", text):
        blocked.update(("gravar", "abrir-tarefa"))
    for effect, pattern in _VETOES.items():
        if re.search(rf"\b{_DENY} (?:{pattern})\b", text):
            blocked.add(effect)
    if re.search(rf"\b{_DENY} (?:fazer|executar|execute|realizar) (?:o )?deploy\b", text):
        blocked.add("publicar")
    if re.search(_PLAN, text) or BRAIN_PREFIX.match(pedido):
        blocked.update(_ANALYSIS)
    if re.search(_LOCAL, text):
        blocked.update(_EXTERNAL | {"rede", "producao", "homologacao"})
    if re.search(rf"\b(?:{_ONLY} (?:em |na |no |no ambiente de )?{_STAGING}|{_STAGING} {_ONLY})\b", text):
        blocked.add("producao")
    if re.search(rf"\b{_ONLY} (?:em |no )?front ?end\b", text):
        blocked.add("backend")
    if re.search(rf"\b{_ONLY} (?:em |no )?back ?end\b", text):
        blocked.add("frontend")
    if re.search(rf"\b{_DENY} (?:efeitos?|acoes?|alteracoes) extern[ao]s?\b", text):
        blocked.update(_EXTERNAL)
    if re.search(BRAIN_VETO, text):
        blocked.add("remover")
    if preview_request(text):
        blocked.update(("publicar", "enviar"))
        if re.search(r"\bdeploy\b", text):
            blocked.update(("commit", "push"))
    return sorted(blocked)


def github_with_app_veto(original, blocked):
    """Permita consultar o guia do GitHub apenas com destinos inequívocos."""
    if "publicar" not in blocked or {"push", "commit", "rede", "enviar", "gravar", "executar"}.intersection(blocked):
        return False
    # O veto final deve nomear o aplicativo ou seu ambiente. Outro veto,
    # uma publicação genérica ou o próprio GitHub como destino não servem.
    target = r"(?:app|aplicativo|aplicacao|sistema|site|servico)"
    environment = r"(?:servidor|producao|prod|homologacao|staging)"
    end = re.search(
        rf"\b{_DENY} (?:(?:fazer|faca|executar|execute) )?(?:o |a )?"
        rf"(?:deploy|publicar|publique|publicacao) "
        rf"(?:(?:(?:o|a|do|da) )?{target}(?: (?:no|na|em|para o|para a) {environment})?"
        rf"|(?:no|na|em|para o|para a) {environment})$", original)
    if not end:
        return False
    positive = original[:end.start()].strip()
    if re.search(rf"\b(?:{_DENY}|antes de|antes do|antes da)\b", positive):
        return False
    return bool(re.search(r"\b(?:faca|execute|realize|de|rode) (?:o |um )?(?:git )?(?:deploy|push) "
                          r"(?:no|via|pelo|para o|para) github\b", positive))


# Vocabulário das atribuições, separado dos verbos de execução dos métodos.
SQUAD_TOPICS = {
    "gestao-estrategia": "capital alocacao investimento planejamento estrategico prioridade",
    "gestao-financeiro": "contabil contabilidade fiscal fechamento fechar mes impostos tesouraria",
    "gestao-juridico": "contrato minuta consentimento dados pessoais risco juridico compliance LGPD",
    "gestao-payments-billing": "pagamento assinatura fatura cobranca acesso estorno inadimplencia",
    "growth-aquisicao": "trafego campanha aquisicao conversao funil midia desempenho CRO",
    "growth-conteudo": "conteudo comunidade canais comentarios moderacao redes sociais editorial",
    "growth-revops": "CRM receita reconciliacao pipeline comercial dados vendas RevOps",
    "growth-vendas": "prospeccao prospectar parcerias revendas B2B leads qualificacao fechamento negociar",
    "operacoes-clientes": "chamado atendimento suporte cancelamento acompanhamento sucesso cliente",
    "operacoes-entrega": "implantacao implantar servico capacidade cronograma aceite entrega",
    "operacoes-pessoas": "pessoas RH colaboradores admissao integracao onboarding administracao administrativos",
    "operacoes-qualidade": "qualidade auditoria auditar entregas reproducao aceite reteste falha",
    "produto-branding": "branding marca posicionamento reposicionamento tom identidade visual logotipo",
    "produto-experiencia": "entrevistas experiencia pesquisa telas interface UX usabilidade prototipo",
    "produto-portfolio": "priorizar portfolio requisitos funcionalidades roadmap backlog produto",
    "produto-retencao": "retencao ativacao retorno recorrencia adocao coortes",
    "tecnologia-dados": "ingestao modelagem tabelas armazem warehouse lakehouse ETL banco dados",
    "tecnologia-engenharia": "engenharia app site codigo testes revisao mobile frontend backend",
    "tecnologia-infra": "infraestrutura seguranca servidores nuvem CPU permissoes acesso VPS",
    "tecnologia-plataforma": "plataforma integracao compatibilidade API contrato versao refatoracao",
}


def role_title(agent):
    """Aceite tanto a ficha de origem quanto o índice compacto de uma edição."""
    title = agent.get("title")
    if title:
        return normalize(title)
    nickname = normalize(agent.get("nickname", ""))
    return nickname.removeprefix(normalize(agent["name"]) + " ").removesuffix(" zaip agent")


def team_request(phrase, options):
    """Restrinja a equipes somente quando a pessoa pedir uma equipe pelo problema."""
    if not re.match(r"^(?:por favor )?(?:(?:qual|que|quais) (?:squads?|equipes?|times?)|"
                    r"(?:preciso de|chame|acione|indique|escolha|recomende) (?:uma? |[ao] )?(?:squad|equipe|time))\b", phrase):
        return None
    words = terms(phrase)
    ranked = []
    for team, topics in SQUAD_TOPICS.items():
        slug = "squad-" + team
        if slug in options:
            title = options[slug]["titulo"]
            hits = words & terms(topics + " " + title)
            if hits:
                ranked.append((-(len(hits) + int(normalize(title) in phrase) * 5), slug))
    return [slug for _, slug in sorted(ranked)] or None


def positive_request(text):
    """Separe proibições de criação ou conexão do pedido afirmativo, sem alterar os vetos originais."""
    # O ambiente proibido não é o destino. Um veto de execução não pede testes.
    text = re.sub(rf"\b{_DENY} {_SCOPE}(?:prod|producao|{_STAGING}|back ?end|front ?end)\b", " ", text)
    text = re.sub(rf"\b{_DENY} (?:executar|execute|rode|rodar|implementar|implemente)\b"
                  r"(?: (?:os )?testes?)?", " ", text)
    return re.sub(
        r"\b(?:nao|sem|nem) (?:quero |deve |precisa )?(?:cri(?:e|ar)|conect(?:e|ar)|instal(?:e|ar))\b"
        r"[^,;.!?\n]*?(?=[,;.!?\n]|$|\b(?:apenas|somente|so|mas|em vez disso|e analise|e avalie)\b)",
        " ", text).strip(" ,;.!?\n")


def preview_request(text):
    """Reconheça a simulação como ação pedida, não como conteúdo para publicar."""
    if re.match(r"^(?:por favor )?(?:publique|poste|envie|dispare) (?:[ao] |uma? )?"
                r"(?:simulacao|previa|rascunho)\b", text):
        return False
    if re.search(_PLAN, text) and re.search(r"\b(?:plano|planejamento) (?:de|do|para o) deploy\b", text):
        return True
    return re.search(
        r"\b(?:simule|simular|simulacao (?:de|da|do)|(?:previa|rascunho) (?:de|da|do)|"
        r"(?:so|apenas|somente) (?:uma? )?(?:previa|rascunho|simulacao)|"
        r"(?:deploy|envio|publicacao) simulad[oa])\b", text)


def ordered_subject(text):
    """Preserve a ordem e o qualificador ZAIP, que a busca por termos normalmente ignora."""
    for word in text.split():
        if word == "zaip":
            yield word
        else:
            yield from terms(word)


@lru_cache(maxsize=1024)
def object_label(slug):
    return tuple(ordered_subject(slug.partition("-")[2].replace("-", " ")))


@lru_cache(maxsize=256)
def regular_commands(verb):
    """Aceite pedidos no infinitivo ou imperativo regular da ação do próprio catálogo."""
    if verb == "extrair":
        return (verb, "extraia", "extraiam")
    if verb in {"distribuir", "definir"}:
        return (verb, verb[:-2] + "a", verb[:-2] + "am")
    if not verb.endswith("ar"):
        return ()
    stem = verb[:-2]
    for ending, substitute in (("c", "qu"), ("g", "gu")):
        if stem.endswith(ending):
            stem = stem[:-1] + substitute
            break
    return (verb, stem + "e", stem + "em")


OPERATIONS = {
    "criar": r"crie|criar|monte|montar|elabore|produza|escreva|conceba|projete|redija|prepare|desenhe|estruture|estruturar",
    "atualizar": r"atualiz\w*|revise|rever|altere|alteracao|mude|troque|corrija|substitua|edite|ajuste",
    "conectar": r"conect\w*|conexao", "instalar": r"instal\w*",
    "analisar": r"analis\w*|compare", "avaliar": r"avali\w*",
    "planejar": r"planej\w*", "preparar": r"prepar\w*", "gerar": r"gerar|gere",
    "otimizar": r"otimiz\w*", "gerenciar": r"gerenci\w*", "investigar": r"investig\w*",
    "segmentar": r"segment\w*", "relatar": r"relat\w*", "definir": r"defin\w*",
    "revisar": r"revis\w*", "aplicar": r"apliqu\w*|aplicar",
}


_CART = r"carrinhos?|cestas?|sacolas?|check ?outs?"


def explicit_method(phrase, options):
    """Prefira o objeto encomendado a termos incidentais das perguntas seguintes."""
    phrase = re.sub(r"\ba b\b", "ab", phrase)
    phrase = re.sub(r"\b(?:post|publicacao)\b", "conteudo", phrase)
    phrase = re.sub(r"\b(?:texto|copy) (?:do |de |para |da )?(?:artigo|newsletter|blog)\b", "copy conteudo", phrase)
    phrase = re.sub(r"\bscript de vendas\b", "script comercial", phrase)
    phrase = re.sub(r"\b(?:plano comercial|planos comerciais|planejamento comercial)\b", "plano de vendas", phrase)
    phrase = re.sub(r"\bcrescimento\b", "growth", phrase)
    phrase = re.sub(r"\b(?:uma unica|uma|unica|um unico) vps\b", "1 vps", phrase)
    phrase = re.sub(r"\b(?:duas|dois) vps\b", "2 vps", phrase)
    words = list(ordered_subject(phrase))
    verbs = {op for op, pattern in OPERATIONS.items() if re.search(r"\b(?:" + pattern + r")\b", phrase)}
    if re.search(r"\b(?:sem|nao) (?:atualiz\w*|alter\w*|edit\w*)\b", phrase):
        verbs.discard("atualizar")
    if re.search(r"\b(?:submissao|submeta|submeter|publique|publicar)\b", phrase):
        verbs.discard("criar")
    existing = re.search(r"\b(?:atual|vigente|existente|ja escrit[oa]|ja criad[oa])\b", phrase)
    # A encomenda de um artefato novo também pode vir sem o verbo "criar".
    if not existing and not verbs and re.match(
            r"^(?:quero|gostaria de|preciso de|precisamos de) uma? (?:nov[oa] )?", phrase):
        verbs.add("criar")
    if existing and "criar" not in verbs and re.search(r"\b(?:renome\w*|falta|adicione|inclua|substitu\w*)\b", phrase):
        verbs.add("atualizar")
    leading = set(phrase.split()[:4])
    candidates = []
    for slug in options:
        op = slug.partition("-")[0]
        if op not in verbs and (op in OPERATIONS or slug in EXTERNAL_ROUTES or leading.isdisjoint(regular_commands(op))):
            continue
        label = object_label(slug)
        if not label or label[0] not in words:
            continue
        start = words.index(label[0])
        if start > 4:
            continue
        end = start
        for token in label[1:]:
            if token not in words[end+1:end+4]:
                break
            end = words.index(token, end+1)
        else:
            # Uma ordem literal com seu objeto direto prevalece sobre detalhes incidentais.
            # Não confundir, por exemplo, o artefato pedido com a marca descrita no briefing.
            direct_object = (start <= 1 and re.match(
                rf"^(?:{'|'.join(regular_commands(op))}) (?:(?:o|a|os|as|um|uma|novo|nova|primeiro) )*"
                rf"{re.escape(slug.partition('-')[2])}\b", phrase))
            if len(label) == 1 and not direct_object and (start > 2 or (op != "conectar" and slug.split("-", 1)[1] not in {
                    "imagem", "documento", "relatorio", "effectuation", "indicadores", "empresa", "site",
                    "campanha", "automacao"})):
                continue
            if slug == "criar-automacao" and re.search(rf"\b(?:comentario\w*|{_CART}|boas vindas|pos compra)\b", phrase):
                continue
            if slug == "planejar-campanha" and re.search(r"\b(?:ads|whatsapp|email|influenciadores)\b", phrase):
                continue
            if slug == "otimizar-site" and re.search(r"\b(?:lcp|cls|inp|ttfb|core web vitals)\b", phrase):
                continue
            candidates.append((len(label), -start, int(op == "atualizar" and bool(existing)), slug))
    if candidates:
        return max(candidates)[-1]
    return None


# Dois ou mais sinais independentes para pedidos que descrevem o resultado.
# Reconhecer um assunto isolado (p.ex. "compra") não basta para mudar o método.
DELIVERY_SIGNALS = {
    "criar-sequencia-nutricao": (
        r"nutricao|nutrir|educar leads", r"regua|sequencia|serie|cadencia|mensagens|emails"),
    "priorizar-contas-prospeccao": (
        r"prospeccao|prospects?|outbound", r"priori[dz]\w*|ranking|classifi\w*|ordene|ordem de abordagem"),
    "corrigir-codificacao-texto": (
        r"codificacao|utf ?8|mojibake|encoding|acentuacao", r"acentos?|caracteres|ilegivel|corrij\w*|consert\w*|quebrad\w*"),
    "atualizar-brandbook": (
        r"brandbook|manual de marca", r"incorpore|substitua|ja usamos|vigente|inclua|atualiz\w*", r"tipografia|paleta|cores|tom de voz|logotipo"),
    "validar-contratos-modulos": (
        r"contratos?|interfaces?", r"modulos?|produtores?|consumidores?", r"compativ\w*|compatibil\w*|conviv\w*|versoes"),
    "distribuir-orcamento-departamentos": (
        r"ratei\w*|repart\w*|reservar|aloca\w*|distribu\w*|divid\w*|destin\w*",
        r"areas?|departamentos?|centros? de custo|setores|diretorias", r"mil|reais|trimestre|ano|orcamento|verba"),
    "preparar-fechamento-contabil": (
        r"contador\w*|contabilidade|fechamento contabil", r"document\w*|comprovantes?|fech\w*|lancamentos?|competencia"),
    "validar-elegibilidade-contato": (
        r"podem receber|pode receber|elegiveis|aptos a receber", r"autorizac\w*|descadastro|opt out|consentimento",
        r"lista|base|nomes|destinatarios|contatos", r"e mail|email|newsletter"),
    "diagnosticar-cobranca-e-acesso": (
        r"compr\w*|pagou|pagamento|cartao|fatura", r"aulas?|curso|plataforma|assinatura|acesso",
        r"trancad\w*|nao liber\w*|nao abre|continua bloquead\w*|deixou de liberar|sem acesso"),
    "validar-consumo-cobranca": (
        r"consumo|utilizacao|uso|excedente", r"franquia|cota|limite do plano", r"conta|fatura|valor|cobran\w*|tarif\w*"),
    "planejar-estrategia-de-influenciadores": (
        r"influenciadores?|criadores? de conteudo", r"perfis|selecao|estrategia|primeira acao", r"formatos?|briefing|campanha|publico"),
    "monitorar-entregabilidade-email": (
        r"caixa de entrada|e ?mail|smtp|mailing", r"reputacao|entregabilidade|spam|bounces?|rejeic\w*|bloqueio do dominio"),
    "transformar-video-longo-em-shorts": (
        r"shorts|videos curtos verticais", r"longo|aula|palestra|entrevista|webinar|podcast|minutos"),
    "detectar-fadiga-criativos": (
        r"anuncios?|criativos?|publicidade", r"desgast\w*|fadiga|satura\w*|cansou"),
    "ler-teste-ab": (
        r"a b|a e b|experimento|variantes?", r"encerrou|encerrad\w*|terminou|concluido|inconclusiv\w*|significancia", r"resultados?|vencedor\w*|convers\w*|evidencia"),
    "identificar-objecoes-comerciais": (
        r"vendas?|comercial|prospects?|compradores?", r"motivos|razoes|resistencias|objecoes",
        r"nao fechar|recusa\w*|desist\w*|nao comprar|nao contratar|perdemos"),
    "analisar-desempenho-vendedores": (
        r"consultores|vendedores|representantes|equipe comercial", r"compare|comparar|por pessoa|por vendedor|ranking",
        r"conversao|fechad\w*|metas?|negocios|propostas?"),
    "qualificar-parceria-comercial": (
        r"parceir\w*|parceria|distribuidor\w*", r"revend\w*|indicac\w*|canal de vendas", r"avali\w*|viabilidade|riscos?|avancar"),
    "calcular-cac-ltv": (
        r"cac|aquisicao|atrair|captar|trazer|conquistar", r"ltv|vida util|ao longo|permanencia|ciclo de vida", r"assinantes?|clientes?|usuarios?|cac"),
    "analisar-concorrencia": (
        r"concorrentes?|rivais|competidores?", r"posicion\w*|precos?|diferenciais|ofertas?|promessas?"),
    "conduzir-implantacao-de-servico": (
        r"cliente|contrato|consultoria", r"kick ?off|reuniao de abertura|implantacao|integracao inicial",
        r"primeira entrega|aceite|responsaveis|cronograma"),
    "encontrar-horarios-google-calendar": (
        r"google agenda|agenda google|google calendar", r"janelas?|livres?|disponibilidade|horarios?"),
    "preparar-notas-de-versao": (
        r"versao|release|atualizacao", r"novidades|changelog|notas da versao|mudancas da versao",
        r"usuari\w*|clientes?|correcoes|texto|notas"),
    "avaliar-saude-da-conta": (
        r"cliente|conta|contrato", r"churn|cancelar|cancelamento|nao renovar|perder o cliente", r"sinais|riscos?|indicadores|saude"),
    "triar-caixa-omnichannel": (
        r"urgencia|triagem|prioridade", r"central|omnichannel|canais", r"mensagens?|conversas?|chamados?|tickets?"),
    "testar-regressao": (
        r"rode|repita|reexecute|execute", r"testes?|cenarios?|suite", r"antigos?|passava|quebrou|regressao|versao anterior"),
    "desenvolver-alternativas-monetizacao": (
        r"monetiz\w*|gerar receita|rentabiliz\w*", r"modelos?|alternativas?|formas|opcoes", r"gratuito|produto|recurso|cobranca|assinatura"),
    "criar-brief-de-produto": (
        r"ficha de produto|brief(?:ing)? (?:de|do) produto", r"primeir\w*|nov[ao]|do zero", r"problema|publico|escopo|aceite|aceitar"),
    "criar-plataforma-de-marca": (
        r"essencia|identidade estrategica", r"promessa|valores|atributos", r"posicionamento"),
    "criar-storyboard-video": (
        r"quadros?|storyboard|plano a plano", r"roteiro|video|filme", r"cenas?|enquadramento|planos?|duracao"),
    "testar-usabilidade-prototipo": (
        r"prototipo|wireframe", r"usuarios?|participantes?|usabilidade", r"test\w*|observ\w*|tarefa\w*"),
    "configurar-gtm": (
        r"google tag manager|gtm", r"disparo|acionador|gatilho|variavel", r"prepare|crie|configure|instale|implemente"),
    "analisar-retencao-por-coorte": (
        r"safra|turmas?|mes de entrada|coortes?|mes de cadastro", r"continu\w*|retencao|volta\w*|retorn\w*", r"usuarios?|clientes?|assinantes?|cadastrad\w*"),
    "revisar-pr-github": (
        r"pull request|pr \d+", r"diff|alteracoes|linhas|arquivos", r"revise|leia|analise|avalie|riscos?|regressao"),
    "separar-comandos-consultas": (
        r"leitura|consulta|listagem", r"alteracao|escrita|mutacao|atualizacao", r"separ\w*|divid\w*|distint\w*|desacopl\w*"),
    "planejar-reversao-release": (
        r"versao|release|implantacao|liberacao", r"reversao|rollback|retorno|volta\w*|reverter", r"roteiro|plano|checagens|planej\w*"),
    "sincronizar-lead-crm": (
        r"crm|kommo", r"leads?|interessados|formulario|contato\w*", r"duplic\w*|atualiz\w*|sincron\w*|vincul\w*|deduplic\w*"),
    "modelar-dados": (
        r"tabelas?|entidades", r"relacionamentos?|cardinalidade|chaves estrangeiras", r"desenh\w*|model\w*|proponha|defin\w*|estrutur\w*"),
}


# Vocabulário de entregas. Cada alternativa exige todos os grupos de sinais.
# A consulta usa o pedido normalizado localmente e não carrega guias ou histórico.
DOMAIN_CUES = {
    "projetar-meta-semanal": (
        (r"semana|semanal|por semana", r"dias uteis|restantes|faltam", r"conversao|contatos|leads|oportunidades|taxa", r"meta|objetivo|precisamos"),
    ),
    "configurar-autonomia-agentes": (
        (r"agentes?|assistentes?", r"permissoes|autonomia|alcadas|limites", r"aprov\w*|sem pedir|aval|sozinhos|autoriza\w*|podem"),
    ),
    "estruturar-vendas-crm": (
        (r"pre vendas|sdr|qualificacao", r"passagem|entregar|transferencia|passar|etapas", r"vendedor|closer|executivo de vendas|comercial"),
    ),
    "criar-roteiro-comercial": (
        (r"roteiro|script", r"telefonema|ligacao|primeiro contato|primeira conversa|abordagem", r"vendas|prospects?|interessad\w*|lead\w*|clientes|negociacao|comercial"),
    ),
    "configurar-kommo-pelo-navegador": (
        (r"kommo", r"navegador|interface web|pela tela|painel", r"configure|organize|ajuste|entre|personalize|monte"),
    ),
    "investigar-empresa": (
        (r"empresa|companhia|organizacao", r"publico|publicas|fontes abertas|informacoes publicas|busca publica", r"investigue|levante|descubra|pesquise|visita|reuniao"),
    ),
    "atender-cliente-whatsapp": (
        (r"whatsapp", r"responda|responder|atenda|de uma resposta", r"cliente|pessoa|pedido|aguard\w*|esperando|comprador\w*|paciente|alun\w*|passageir\w*|usuario"),
    ),
    "testar-pos-deploy": (
        (r"ja foi publicad\w*|depois do deploy|apos a publicacao|pos deploy|acabou de subir|nova versao no ar", r"teste|smoke|valide|teste de fumaca", r"fluxo|login|endereco|funciona|cadastr\w*|cadastro|entrar|pedido|checkout|visitante"),
    ),
    "analisar-criativo-video": (
        (r"criativ\w*|peca|video|filme", r"anuncio|publicidade|campanha|trafego pago", r"gancho|trecho|chamada|segundos|abertura|demonstracao|atencao|primeiros", r"avalie|analis\w*|critique|revise"),
    ),
    "triar-caixa-omnichannel": (
        (r"caixa (?:unificada|de entrada)|mensagens de varios canais|pedidos misturados", r"triagem|priorize|ordene|separe|classifique|distribua", r"atendimento|chat|mensagens|whatsapp|e mail|messenger"),
    ),
    "gerenciar-expansao-receita": (
        (r"clientes?|assinantes?|base atual", r"capacidad\w*|espaco|licencas?|usuarios|planos?|pacotes?|adicionais", r"extra|adicional|mais espaco|aumentar o plano|expansao|upgrade|venda adicional"),
    ),
    "analisar-vendas": (
        (r"vendas|faturamento", r"balanco|desempenho|variacao|crescimento|mudanca", r"preco|unidades|volume|mix|vender mais"),
    ),
    "acompanhar-fluxo-de-caixa": (
        (r"fluxo de caixa|movimento de caixa|saldo de caixa|caixa realizado|saldos? por conta", r"realizad\w*|fechamento|feche|ontem|passad\w*|recebidos|pagos|movimentacoes do dia|acompanh\w*|saldo final", r"saldo\w*|entradas?|saidas?|recebimentos?|pagamentos?|realizad\w*|contas bancarias|bancos?"),
    ),
    "adaptar-conteudo-multicanal": (
        (r"blog|newsletter|artigo|material|conteudo", r"canais|linkedin|redes sociais", r"adapt\w*|versoes|reaproveit\w*|desdobr\w*|transforme"),
        (r"adapte|transforme|converta|reaproveite|desdobre", r"texto|materia|post|artigo|nota", r"whatsapp|newsletter|instagram", r"linkedin|e mail|blog|facebook"),
    ),
    "analisar-atendimento-gravado": (
        (r"gravac\w*|gravad\w*|video|audio", r"atendimento|suporte|sac|ligacao de suporte", r"escuta|clareza|resolucao|qualidade|tom de voz|avali\w*|encaminhamento|empatia|pontue"),
    ),
    "analisar-campanha-brevo": (
        (r"brevo|sendinblue", r"abertur\w*|clique\w*|descadastro\w*|taxa\w*|desempenho|resultados|analise"),
    ),
    "analisar-campanha-de-influenciadores": (
        (r"influenciador\w*|creators?|influencers?", r"resultado\w*|desempenho|cupons|retorno|alcance|engajamento|vendas", r"compar\w*|avali\w*|analis\w*|apur\w*"),
    ),
    "analisar-campanhas-google-ads": (
        (r"google ads|rede de pesquisa", r"relat\w*|desempenho|resultados|gasto|cliques|termos de pesquisa|conjuntos|palavras chave", r"analis\w*|compar\w*|diagnosti\w*|identifi\w*|quais"),
    ),
    "analisar-campanhas-meta": (
        (r"meta ads|facebook ads|gerenciador de anuncios", r"anuncio\w*|campanha\w*|conjuntos", r"menor preco|menor custo|melhor desempenho|maior retorno|mais vendas|mais conversas"),
    ),
    "analisar-dados-ga4": (
        (r"ga4|google analytics(?: 4)?", r"relat\w*|origem|fontes?|dados|canais|trafego|paginas|sess\w*|visitantes|engajamento|aquisicao"),
    ),
    "analisar-demonstracao-produto": (
        (r"demonstracao|demo", r"grav\w*|video|reuniao|produto|software|sistema", r"avali\w*|analis\w*|aponte|identifi\w*|sugira|melhor\w*"),
    ),
    "analisar-desempenho-vendedores": (
        (r"vendedores|representantes|consultores|cada vendedor|equipe comercial", r"ranking|desempenho|compar\w*|produtividade|taxas?|metas?|resultados?"),
    ),
    "analisar-feedback-clientes": (
        (r"opinioes|comentarios|sugestoes|depoimentos|avaliacoes", r"agrupe|classifique|organize|temas|frequentes", r"hospedes|clientes|pesquisa|consumidores|usuarios"),
        (r"feedbacks?|reclamacoes|comentarios|depoimentos?|avaliacoes|relatos|sugestoes", r"clientes?|consumidores?|usuarios?|nps|pesquisa de satisfacao", r"temas?|padroes?|agrupe|classifi\w*|categor\w*|recorr\w*|fric\w*|analis\w*|identifi\w*|motivos?|principais|frequentes?|causas?"),
        (r"comentarios|avaliacoes|resenhas|feedback\w*|reclamacoes", r"classifi\w*|agrup\w*|tema\w*|recorrent\w*|frequent\w*|padroes", r"clientes|usuarios|aplicativos|produto|loja|app"),
    ),
    "analisar-funil": (
        (r"etapas|funil|estagios|pipeline", r"gargalos?|desist\w*|perd\w*|abandon\w*|quedas?|taxas? de passagem|conversao entre"),
    ),
    "analisar-incidente-producao": (
        (r"producao|ambiente real|clientes afetados", r"incidente\w*|indisponibilidade|queda|fora do ar|interrupcao|falha generalizada|pico de erros", r"investig\w*|analis\w*|causa|impacto|diagnosti\w*|linha do tempo|post mortem"),
    ),
    "analisar-jornada-gravada": (
        (r"gravac\w*|gravado|gravada|replay|video de tela", r"jornada|navegacao|sessao|fluxo do usuario|uso do produto|abandono|onde (?:trav\w*|desist\w*)|hesit\w*"),
    ),
    "analisar-ligacao-comercial": (
        (r"ligacao|chamada|telefonema", r"vendas?|comercial|vendedor|negociacao", r"ouca|escute|gravacao|analise|avalie"),
    ),
    "analisar-midia-multicanal": (
        (r"(?:google|youtube)(?: ads)?", r"meta|facebook|instagram|tiktok", r"compar\w*|custo|desempenho|retorno|investimento"),
    ),
    "analisar-retencao-por-coorte": (
        (r"compare|agrupe|separe|acompanhe", r"mes|semana|trimestre", r"comecaram|cadastraram|ativaram|primeiro uso|data de entrada", r"voltaram|continuam|ainda|permanecem|retor\w*|retencao"),
        (r"retencao|retorn\w*|volt\w* a usar|continu\w* (?:usando|ativos?)|permanec\w*", r"coortes?|safras?|grupos? de entrada|(?:mes|semana|data|periodo) de (?:cadastro|entrada|adesao|ativacao|inscricao|aquisicao)|d7|d30"),
    ),
    "analisar-retencao-video": (
        (r"videos?|gravacao|youtube", r"desistem|abandon\w*|param de assistir|queda|retencao|perdemos|espectadores", r"segundos?|trechos?|minutos?|pontos?|momentos?|audiencia|curva"),
    ),
    "analisar-treinamento-gravado": (
        (r"gravac\w*|gravad\w*|videos?|audios?|transcricao", r"treinamento|capacitacao|aula|workshop|curso", r"didatica|aprendizagem|aprendizado|exercicios|avaliacao|avali\w*|analis\w*|melhorias|conteudo|trilha|modulos"),
    ),
    "analisar-video-concorrente": (
        (r"concorrent\w*|rival|concorrencia", r"video|comercial|filme|anuncio", r"gancho|atencao|roteiro|segundos|cenas|assista|narrativa"),
    ),
    "aplicar-identidade-de-marca": (
        (r"identidade visual|brandbook|manual da marca|padrao visual|identidade da marca", r"apli\w*|adeq\w*|adapte|personaliz\w*|padroniz\w*|seguindo", r"materiais|material|apresentacao|pecas?|documentos?|posts?|artes?|slides?|propostas?|campanha"),
        (r"identidade|marca|brandbook", r"cores|fontes|tipografia|paleta", r"aplique|adapte|padronize|adeque"),
    ),
    "apurar-receita-diaria": (
        (r"receitas?|faturamento|faturamos|vendemos|vendas?|quanto entrou", r"ontem|hoje|do dia|diari[ao]s?|fechamento diario|dia anterior|ultimas 24 horas", r"apur\w*|descont\w*|estornos?|liquid\w*|quanto|feche|totalize|some|por produto|por canal|por moeda"),
    ),
    "atualizar-api-http": (
        (r"api http|api rest\w*|endpoints?|rota (?:get|post|put|patch|delete)|contrato da api", r"atualiz\w*|corrij\w*|corrig\w*|modifi\w*|alter\w*|ajust\w*|substitu\w*|inclua|acrescente|revis\w*|reformul\w*|edite|mude|reflita|ja existente|em vigor|vigente|ja aprov\w*|que ja temos|que ja existe|existente"),
        (r"alter\w*|modifi\w*|atualiz\w*|acrescente|adicione", r"rota|endpoint|requisicao", r"filtros?|parametros?|resposta|existente|paginacao|compatib\w*|http"),
    ),
    "atualizar-apresentacao-executiva": (
        (r"apresentacao executiva|apresentacao da diretoria|power ?point|pptx?|slides|deck", r"atualiz\w*|revis\w*|refaca|substitua|ajuste|modifi\w*|inclua|troque|reorganize|corrij\w*|reformule|existente|aprovad[ao]s?"),
    ),
    "atualizar-brief-de-produto": (
        (r"brief(?:ing)? (?:do|de) produto|brief(?:ing)? (?:do|de) recurso|brief(?:ing)? (?:da|de) funcionalidade", r"atualiz\w*|corrij\w*|corrig\w*|modifi\w*|alter\w*|ajust\w*|substitu\w*|inclua|acrescente|revis\w*|reformul\w*|edite|mude|reflita|ja existente|em vigor|vigente|ja aprov\w*|que ja temos|que ja existe|existente"),
        (r"brief|briefing", r"ajuste|revise|altere|inclua|atualiz\w*|ja temos", r"produto|escopo|requisitos|funcionalidade|criterios"),
    ),
    "atualizar-calendario-editorial": (
        (r"calendario|cronograma|grade", r"posts|publicacoes|pautas|editorial", r"reorganize|reagende|reprograme|altere|atualize|adiamento|remarque"),
    ),
    "atualizar-copy-anuncio-meta": (
        (r"anuncio|criativo|publicidade|campanha", r"instagram|facebook|meta", r"reescreva|revise|altere|ajuste|atualize", r"chamada|texto|titulo|copy"),
    ),
    "atualizar-copy-site": (
        (r"site|pagina inicial|home|pagina institucional|institucional", r"textos?|copy|titulos?|chamadas?|headline", r"reescre\w*|atualiz\w*|mud\w*|altere|adapte|reformul\w*|substitu\w*"),
    ),
    "atualizar-ensaio-fotografico": (
        (r"ensaio fotografico|sessao de fotos|ensaio de fotos|serie de retratos", r"atualiz\w*|corrij\w*|corrig\w*|modifi\w*|alter\w*|ajust\w*|substitu\w*|inclua|acrescente|revis\w*|reformul\w*|edite|mude|reflita|ja existente|em vigor|vigente|ja aprov\w*|que ja temos|que ja existe|existente"),
    ),
    "atualizar-guia-de-arquitetura": (
        (r"guia (?:da |de )?arquitetura|documentacao (?:da|de) arquitetura|architecture md|documente a arquitetura", r"atualiz\w*|corrij\w*|corrig\w*|modifi\w*|alter\w*|ajust\w*|substitu\w*|inclua|acrescente|revis\w*|reformul\w*|edite|mude|reflita|ja existente|em vigor|vigente|ja aprov\w*|que ja temos|que ja existe|existente"),
    ),
    "atualizar-guia-de-design-system": (
        (r"guia (?:do |de )?(?:design system|sistema de design)|manual de componentes|documentacao (?:de|dos) (?:componentes|tokens)|design system md", r"atualiz\w*|corrij\w*|corrig\w*|modifi\w*|alter\w*|ajust\w*|substitu\w*|inclua|acrescente|revis\w*|reformul\w*|edite|mude|reflita|ja existente|em vigor|vigente|ja aprov\w*|que ja temos|que ja existe|existente"),
        (r"design system|biblioteca de componentes", r"guia|documentacao|manual", r"acrescente|adicione|revise|ajuste|inclua|atualiz\w*"),
        (r"sistema de design|design system", r"documentacao|guia|manual", r"inclua|revise|adicione|atualiz\w*|altere"),
    ),
    "atualizar-guia-de-stack": (
        (r"guia (?:da |de )?stack|guia de tecnologias|documentacao da stack|stack md|inventario de tecnologias|documente a stack", r"atualiz\w*|corrij\w*|corrig\w*|modifi\w*|alter\w*|ajust\w*|substitu\w*|inclua|acrescente|revis\w*|reformul\w*|edite|mude|reflita|ja existente|em vigor|vigente|ja aprov\w*|que ja temos|que ja existe|existente"),
    ),
    "atualizar-imagem": (
        (r"foto|imagem|fotografia", r"remova|apague|retire|substitua|edite|recorte", r"fundo|preserve|mantenha|anexo|anexada|original"),
    ),
    "atualizar-landing-page": (
        (r"landing page|lp|pagina de captura|pagina de campanha|pagina de destino", r"atualiz\w*|corrij\w*|corrig\w*|modifi\w*|alter\w*|ajust\w*|substitu\w*|inclua|acrescente|revis\w*|reformul\w*|edite|mude|reflita|ja existente|em vigor|vigente|ja aprov\w*|que ja temos|que ja existe|existente"),
        (r"landing page|pagina de (?:captura|conversao|campanha|destino|inscricao)", r"atualiz\w*|altere|mude|troque|existente|ja esta|atual|vigente|substitu\w*|modifi\w*"),
    ),
    "atualizar-manual-de-operacoes": (
        (r"manual (?:de |da |das )?(?:operacoes|operacao|operacional|rotinas operacionais)|guia operacional|playbook operacional", r"atualiz\w*|revise|reorganize|reescreva|inclua|altere|corrij\w*|ajuste|vigente|existente|versao atual"),
        (r"manual|procedimento operacional", r"vigente|ja usamos|ja temos|em uso|existente", r"ajuste|inclua|modifique|substitua|altere"),
    ),
    "atualizar-matriz-de-governanca": (
        (r"matriz de (?:governanca|alcadas|aprovac\w*|autoridade|responsabilidades)|tabela de alcadas|matriz raci|alcadas de aprovacao", r"atualiz\w*|alter\w*|ajust\w*|revise|revej\w*|inclu\w*|mude|substitu\w*|vigente|aprovada"),
    ),
    "atualizar-mcp-local": (
        (r"mcp", r"stdio|localmente|local|nesta maquina|no meu computador", r"atualiz\w*|adicione|altere|corrija|inclua|estend\w*|ja existente|nova ferramenta"),
        (r"mcp", r"local|maquina|stdio|computador", r"acrescente|adicione|ja roda|atualize|modifique|altere"),
    ),
    "atualizar-plataforma-de-marca": (
        (r"plataforma (?:da|de) marca|posicionamento (?:da|de) marca|estrategia de marca|fundamentos da marca", r"atualiz\w*|corrij\w*|corrig\w*|modifi\w*|alter\w*|ajust\w*|substitu\w*|inclua|acrescente|revis\w*|reformul\w*|edite|mude|reflita|ja existente|em vigor|vigente|ja aprov\w*|que ja temos|que ja existe|existente"),
    ),
    "atualizar-previsao-receita": (
        (r"previsao|forecast|projecao", r"receitas?|faturamento|vendas", r"ajust\w*|revise|recalcule|atualiz\w*|reprojete|refaca|corrij\w*|reestime"),
    ),
    "atualizar-relatorio": (
        (r"relatorio executivo|relatorio de desempenho|relatorio gerencial|relatorio de resultados|relatorio (?:atual|existente|mensal|trimestral|aprovado|anterior)", r"atualiz\w*|inclua|incorpore|ajuste|revis\w*|corrij\w*|substitua|recalcule|novos numeros|novos dados"),
    ),
    "atualizar-skill": (
        (r"skill|arquivo skill md", r"skill (?:existente|atual|vigente|publicada)|atualiz\w* (?:a |uma )?skill|altere a skill|corrij\w* a skill|modifi\w* a skill|revise a skill|inclua .{1,60} na skill"),
    ),
    "auditar-arquitetura-projeto": (
        (r"arquitetura|camadas?|estrutura de pastas|limites dos modulos", r"audite|avalie|revise|auditoria|desvios?|violac\w*|aderencia|inconsistencias?"),
    ),
    "auditar-cobertura-grafana": (
        (r"grafana", r"cobertura|lacunas?|ausent\w*|faltam|faltando|sem monitoramento|pontos cegos", r"metricas?|monitoramento|paineis|dashboards?|alertas?|cobertura"),
    ),
    "auditar-fronteiras-dados": (
        (r"schemas?|tabelas?|bancos?|camadas de dados", r"acessos?|leituras?|escritas?|gravac\w*|ler|gravar", r"audite|audit\w*|identifique|mapeie|quem|indevid\w*|fora da politica|fronteiras?"),
        (r"modulos?|produtos?|servicos?", r"lendo|acessando|escrevendo|consultando|leitura|gravacao", r"tabelas|dados privados|banco de dados", r"privadas?|indevid\w*|fronteiras?|alheios|interfaces|direto"),
    ),
    "auditar-orquestracao-agentes": (
        (r"subagentes?|orquestracao|agentes acionados|agentes chamados|delegac\w*", r"rota\w*|papeis|chamad\w*|encaminhamento|delegou|retornos|acionou|especialistas|quem participou", r"audit\w*|confir\w*|avali\w*|investig\w*|verifi\w*|analise|revis\w*|conversa"),
    ),
    "auditar-preenchimento-crm": (
        (r"crm|oportunidades|negocios", r"campos?|registros?|cadastros?", r"incomplet\w*|falt\w*|vazios?|obrigatorios?|sem responsavel|pendencias|preench\w*"),
    ),
    "auditar-processo-gravado": (
        (r"gravacao|gravad\w*|screencast|video", r"pop|checklist|procedimento|manual|processo padrao|norma operacional", r"desvios?|aderencia|conformidade|nao conformidades|audit\w*|compar\w*|confront\w*|descumpri\w*|etapas puladas|irregularidades"),
    ),
    "auditar-resultado-operacao-autonoma": (
        (r"rotinas automaticas|execucoes automaticas|operacao autonoma|agentes autonomos", r"previst\w*|resultado\w*|conforme|limites|esperado", r"audite|confira|verifique|avalie|revise"),
        (r"operacao autonoma|operacao automatica|rotinas autonomas|gestao autonoma", r"desempenho|custos|gastos|decisoes|resultados|intervencoes|falhas|painel administrativo", r"audit\w*|compar\w*|resum\w*|avali\w*|relatorio|revise|confira|verifi\w*|balanco"),
    ),
    "auditar-seguranca-repositorio": (
        (r"repositorio|repo|codigo fonte", r"seguranca|segredos expostos|dependencias vulneraveis|credenciais expostas", r"audit\w*|confir\w*|revis\w*|verifi\w*|avali\w*"),
    ),
    "auditar-seo": (
        (r"seo|busca organica|posicionamento organico|indexacao|aparecer no google", r"audite|auditoria|diagnosti\w*|analis\w*|revis\w*|avali\w*|confir\w*|verifi\w*|erros?|problemas?"),
    ),
    "auditar-sobreposicao-skills": (
        (r"skills|metodos do catalogo|guias do catalogo", r"sobrepo\w*|concorre\w*|colis\w*|disput\w*|duplic\w*|conflit\w*|redund\w*|sobreposic\w*|ambigui\w*|mesmos pedidos|mesma demanda"),
    ),
    "auditar-tokens-instrucoes": (
        (r"tokens?|janela de contexto|consumo de contexto", r"instrucoes|skills?|guias?|regras|prompts?|agents md|arquivos de orientacao", r"audit\w*|meca|mensur\w*|consumo|conte|contagem|estim\w*|quant\w*|compar\w*|avalie|custo|calcule"),
        (r"janela de contexto|gasto de tokens|custo de tokens|tokens", r"agentes|orientacoes|instrucoes|agents md|regras", r"mec\w*|quant\w*|audite|avalie|revise|consum\w*"),
    ),
    "avaliar-qualidade-conversa": (
        (r"chat|conversa|dialogo|transcricao", r"atendimento|venda|suporte|comercial|vendedor|atendente|com o cliente", r"pontu\w*|nota|avali\w*|qualidade|audit\w*|pontos fortes|empatia|clareza|escuta ativa"),
    ),
    "avaliar-qualidade-ia": (
        (r"modelos de ia|llms?|prompts?|assistentes de ia|respostas da ia|respostas do modelo|respostas dos agentes|modelos de linguagem", r"qualidade|precisao|acerto|alucinac\w*|falhas criticas|taxa de erro|assertividade|latencia", r"avali\w*|compar\w*|mensur\w*|meca|classifi\w*|pontu\w*|benchmark|nota"),
        (r"assistente|chatbot|agente|modelo|ia", r"respostas|alucin\w*|invent\w*|acertos|precisao", r"compar\w*|avalie|gabarito|teste\w*|qualidade|versoes"),
    ),
    "avaliar-rentabilidade-operacao": (
        (r"operacao|unidade de negocio|unidade operacional|filial|linha de negocio", r"rentabil\w*|lucrativ\w*|da lucro|se paga|retorno financeiro|viabilidade economica", r"avali\w*|continu\w*|encerrar|expandir|encolher|manter|compensa|sustentavel|vale a pena"),
        (r"faturamento|receita|custos", r"aluguel|despesas|equipe|fixos", r"vale manter|vale a pena|compensa|rentavel|rentabilidade|da lucro"),
    ),
    "avaliar-viabilidade-promocao": (
        (r"descontos?|promocao|promocoes|cupons?|oferta promocional", r"margem|prejuizo|lucro|ponto de equilibrio|vendas adicionais|volume incremental|volume extra|rentabilidade", r"maxim\w*|sustentavel|viavel|viabilidade|quanto|compensa|preserv\w*|necessari\w*|simul\w*|pode\w*"),
        (r"promocao|oferta|desconto|pelo preco de", r"se paga|viavel|viabilidade|sobra|compensa|prejuizo|margem|vale a pena"),
    ),
    "calcular-cac-ltv": (
        (r"ltv|valor (?:vitalicio|do cliente)|vida (?:do cliente|util)|tempo de permanencia", r"cac|aquisicao|conquistar|adquirir"),
    ),
    "calcular-cpl-cpo-cpv": (
        (r"cpl|cpo|cpv|leads?|oportunidades", r"custo por|quanto cust\w*|gasto|investimento", r"calcule|apure|descubra|quanto|divida"),
    ),
    "calcular-lucro-por-canal": (
        (r"lucros?|lucrativ\w*|rentabilidade|resultado liquido|quanto sobra", r"por canal|cada canal|por origem|cada origem|canais de venda|qual canal|canal mais|por marketplace|entre canais|cada marketplace"),
        (r"lucro|sobra|liquid\w*|quanto sobra|lucrativ\w*", r"canais|marketplace\w*|loja propria|lojas|revenda", r"comiss\w*|custos?|descont\w*|fretes?|despesas?|impostos?"),
    ),
    "calcular-margem-contribuicao": (
        (r"quanto (?:sobra|fica)|margem de contribuicao", r"preco|vendid\w*|venda|diaria|unidade", r"variaveis|porcentagem|percentual|custos?|insumos?|comissao|descont\w*"),
        (r"margem de contribuicao|contribuicao unitaria|contribuicao por venda|custos variaveis|despesas variaveis", r"calcul\w*|apure|determine|quanto sobra|por produto|por pedido|por unidade|preco de venda|margem unitaria|por servico|antes e depois"),
        (r"cobrir|pagar|contribui\w*", r"custos fixos|despesas fixas|gastos fixos", r"quanto|calcule|sobra|descont\w*|fica"),
    ),
    "calcular-roas-equilibrio": (
        (r"roas|retorno (?:da|sobre a|em) midia|cac maximo|retorno dos anuncios", r"equilibrio|empatar|cobrir os custos|sem prejuizo|nao perder|minimo|limite de aquisicao|pagar a conta|pagar por cliente|break even"),
        (r"roas|retorno|anuncios?|midia", r"minimo|equilibrio|nao perder|empatar|zero a zero|sem prejuizo", r"receita|vendas?|margem|custo\w*|roas"),
        (r"menor retorno|retorno minimo|quanto vender|quanto (?:tem|precisa) vender", r"midia|anuncios?|campanha|trafego", r"prejuizo|zero a zero|empate|custos?|equilibrio"),
    ),
    "checar-disponibilidade-kuma": (
        (r"kuma", r"disponibilidade|uptime|monitores?|servicos?|indisponive\w*|fora do ar|alertas?"),
    ),
    "checar-pixel-meta": (
        (r"pixel|fbevents|pixel helper", r"meta|facebook|instagram|fbq|pixel do site", r"confir\w*|chec\w*|audit\w*|verifi\w*|test\w*|valid\w*|dispar\w*|duplic\w*|recebendo|falhando|funcionando"),
        (r"pixel|capi|conversions api", r"facebook|meta|instagram", r"audite|verifi\w*|cheque|confira|recebendo|dispar\w*|checagem|diagnosti\w*"),
    ),
    "checar-tagueamento-ga4": (
        (r"ga4|google analytics|analytics 4", r"eventos?|disparos?|tags?|parametros?|tagueamento|debugview", r"verifi\w*|chec\w*|confir\w*|valid\w*|teste|audit\w*|duplic\w*|faltando|nao cheg\w*|recebendo"),
        (r"ga4|analytics", r"tags?|tagueamento|eventos?|parametros?|debugview|dispar\w*", r"verific\w*|confir\w*|chequ\w*|duplic\w*|ausent\w*|errad\w*|falt\w*|audit\w*|falh\w*|cheg\w*"),
    ),
    "conciliar-movimentacoes-financeiras": (
        (r"extratos?|repasses?|lancamentos? bancarios?|transacoes bancarias|movimentacoes financeiras", r"concil\w*|reconcil\w*|cruz\w*|bat\w*|sem vinculo|sem correspondencia|nao casam|divergenc\w*|diferencas?|compar\w*", r"pagamentos?|recebimentos?|contas? a (?:pagar|receber)|lancamentos?|financeiro|liquidac\w*|taxas?|banco|vendas?|sistema|recebiveis"),
    ),
    "conduzir-chamado-ate-resolucao": (
        (r"chamado|ticket|incidente de suporte|caso de suporte", r"ate (?:o |a )?(?:fim|encerramento|resolucao|fechamento|solucao|aceite)|confirmacao (?:da|de) resolucao|confirmar a recuperacao|encerramento|fechar o chamado|acompanhe|acompanhar|evidencia de resolucao|confirmacao do cliente", r"suporte|cliente|resol\w*|responsavel|aceite|condu\w*|acompanh\w*|fechamento|organiz\w*"),
        (r"chamados?|tickets?|solicitacoes de suporte", r"assum\w*|conduz\w*|acompanhe", r"solucao|resol\w*|confirm\w*|fechamento"),
    ),
    "conferir-rota-worker-cloudflare": (
        (r"cloudflare|workers dev", r"workers?|rota\w* do worker", r"rota\w*|dominio\w*|encaminh\w*|direcion\w*|url|caminho"),
    ),
    "configurar-acesso-grafana": (
        (r"grafana", r"acesso\w*|permissoes|permissao|usuarios?|credenciais|login|leitura", r"configur\w*|conced\w*|liber\w*|restring\w*|ajust\w*|prepar\w*"),
    ),
    "configurar-bull-board": (
        (r"bull board|bullboard|painel de filas", r"bullmq|redis|bull board|bullboard", r"instale|configure|monte|integre|habilite|exiba"),
    ),
    "configurar-github": (
        (r"github|repositorio git|git remoto|origin", r"vincul\w*|conect\w*|configure|clon\w*|associe|inicializ\w*|primeira vez", r"repositorio|pasta|projeto|remoto|git"),
    ),
    "configurar-supabase-por-ambiente": (
        (r"supabase", r"ambientes?|homologacao|staging|producao", r"separ\w*|configur\w*|projetos distintos|isol\w*|variaveis|credenciais"),
    ),
    "consolidar-aprendizado-experimento": (
        (r"experimentos?|teste a b|variante vencedora", r"licao|licoes|registr\w*|document\w*|aprend\w*|consolid\w*|reutiliz\w*"),
    ),
    "consultar-documentacao-tecnica": (
        (r"documentacao oficial|docs oficiais|referencia oficial|manual tecnico|notas de versao", r"consulte|pesquise|confira|procure|verifique|compare|busque|localize|descubra|qual|como"),
    ),
    "consultar-status-template-whatsapp": (
        (r"whatsapp", r"modelos?|templates?", r"liberou|situacao|aprovou|reprov\w*|motivo da rejeicao|status|foi aprovado"),
    ),
    "controlar-frequencia-contato": (
        (r"frequencia|limites?|excesso|quantas vezes|intervalo|insistir", r"tentativas?|abordagens?|contatos?|mensagens?|ligacoes"),
    ),
    "coordenar-movimentacao-de-pessoas": (
        (r"admissao|desligamento|mudanca de cargo|mudanca de area|movimentacao interna|troca de funcao|transferencia|transferir|promocao interna|offboarding|entrada de um novo", r"funcionari\w*|colaborador\w*|empregad\w*|gerente\w*|analistas?|profissional|rh|membro da equipe|pessoal|lider|coordenador\w*", r"checklist|transicao|acessos?|organiz\w*|planej\w*|responsaveis|prazos|data efetiva|coordene|permissoes|passagem"),
    ),
    "corrigir-conteudo-brain": (
        (r"brain|memoria do projeto|contexto da empresa|registro de memoria", r"inconsisten\w*|informacao incorreta|dado incorreto|erro factual|informacao errada|referencia quebrada|dado errado|informacoes divergentes", r"corrij\w*|corrigir|repar\w*|correcao|ajust\w*|confira"),
    ),
    "criar-api-http": (
        (r"api http|api rest\w*|endpoints?|rota (?:get|post|put|patch|delete)|contrato da api", r"crie|criar|escreva|monte|construa|desenvolva|elabore|gere|estruture|redija|primeir\w*|do zero"),
    ),
    "criar-apresentacao-executiva": (
        (r"apresentacao executiva|apresentacao (?:da|para a) diretoria|power ?point|pptx?|slides|deck executivo", r"monte|elabor\w*|crie|gere|prepare|transform\w*|converta|produza|primeira versao|do zero"),
    ),
    "criar-automacao-carrinho-abandonado": (
        (r"carrinho|checkout", r"abandon\w*|saiu|nao finaliz\w*|nao conclui\w*|desistiu", r"automatiz\w*|automatic\w*|fluxo|regua|sequencia"),
    ),
    "criar-automacao-comentario-conversao": (
        (r"coment\w*", r"mensagem privada|direct|inbox|privado", r"automatic\w*|automaticamente|automatiz\w*", r"venda|compras?|pedidos?|conversao"),
    ),
    "criar-automacao-pos-compra": (
        (r"pos compra|apos a compra|depois da compra|confirmacao da compra|pagamento aprovado|novos compradores|novo comprador", r"automac\w*|automatiz\w*|regua|sequencia de mensagens|fluxo automatico|cadencia de boas vindas", r"ativacao|primeiro resultado|boas vindas|orientac\w*|onboarding|acesso|primeiro uso|primeiros passos|comprador\w*"),
    ),
    "criar-automacao-reativacao": (
        (r"reativ\w*|reengaj\w*|recuper\w*|trazer de volta|voltar a comprar|retomar contato", r"inativos?|clientes parados|base fria|leads frios|sem comprar|sem interagir|dormentes?|sem atividade|sem resposta", r"fluxo|automac\w*|regua|sequencia|cadencia|automatiz\w*"),
        (r"nao entram|inativos|pararam de|nao voltam|sem acesso ha", r"trazer de volta|reativ\w*|voltar|retorn\w*", r"sequencia|automatic\w*|automatiz\w*|fluxo"),
    ),
    "criar-brief-de-produto": (
        (r"brief(?:ing)? (?:do|de) produto|brief(?:ing)? (?:do|de) recurso|brief(?:ing)? (?:da|de) funcionalidade", r"crie|criar|escreva|monte|construa|desenvolva|elabore|gere|estruture|redija|primeir\w*|do zero"),
        (r"brief|briefing", r"funcionalidade|produto|usuarios?|problema", r"primeir\w*|do zero|inicial|novo"),
    ),
    "criar-calendario-editorial": (
        (r"posts?|publicacoes|conteudos|pautas|redes sociais|postagens", r"semanas?|mes|dias|datas?|quinzena|quando", r"grade|cronograma|calendario|distribu\w*|planej\w*|organiz\w*|pautas"),
    ),
    "criar-copy-site": (
        (r"site|pagina inicial|home|pagina institucional", r"textos?|copy|headline", r"crie|escreva|redija|primeir\w*"),
    ),
    "criar-ensaio-fotografico": (
        (r"ensaio fotografico|sessao de fotos|ensaio de fotos|serie de retratos", r"crie|criar|escreva|monte|construa|desenvolva|elabore|gere|estruture|redija|primeir\w*|do zero"),
    ),
    "criar-guia-de-arquitetura": (
        (r"guia (?:da |de )?arquitetura|documentacao (?:da|de) arquitetura|architecture md|documente a arquitetura", r"crie|criar|escreva|monte|construa|desenvolva|elabore|gere|estruture|redija|primeir\w*|do zero"),
    ),
    "criar-guia-de-design-system": (
        (r"guia (?:do |de )?(?:design system|sistema de design)|manual de componentes|documentacao (?:de|dos) (?:componentes|tokens)|design system md", r"crie|criar|escreva|monte|construa|desenvolva|elabore|gere|estruture|redija|primeir\w*|do zero"),
    ),
    "criar-guia-de-stack": (
        (r"guia (?:da |de )?stack|guia de tecnologias|documentacao da stack|stack md|inventario de tecnologias|documente a stack", r"crie|criar|escreva|monte|construa|desenvolva|elabore|gere|estruture|redija|primeir\w*|do zero"),
        (r"linguagens|tecnologias|stack", r"bibliotecas|ferramentas|frameworks|versoes", r"documente|primeir\w*|crie|escreva|monte", r"guia|referencia|documentacao"),
    ),
    "criar-ia-gestora-de-marca": (
        (r"agente|assistente|ia|gpt", r"gestor\w* de marca|guardiao da marca|gerencia\w* a marca|cuid\w* da marca|identidade da marca|diretrizes de marca"),
    ),
    "criar-imagem-produto-higgsfield": (
        (r"higgsfield", r"imagens?|imagem|foto\w*|produtos?|packshot"),
    ),
    "criar-kit-de-marca": (
        (r"kit|pacote de arquivos|brand kit|conjunto de ativos", r"marca|logotipo|logo|identidade visual|brand kit"),
    ),
    "criar-landing-page": (
        (r"landing page|lp|pagina de captura|pagina de campanha|pagina de destino", r"crie|criar|escreva|monte|construa|desenvolva|elabore|gere|estruture|redija|primeir\w*|do zero"),
    ),
    "criar-lp-com-template-padrao": (
        (r"lp|landing page|pagina de captura|pagina de campanha", r"modelo (?:aprovado|padrao|da empresa)|template (?:oficial|padrao|aprovado)|template da (?:empresa|marca)|padrao de lp", r"crie|monte|gere|construa|prepare"),
    ),
    "criar-manual-de-operacoes": (
        (r"manual (?:de |da |das )?(?:operacoes|operacao|operacional|rotinas operacionais)|guia operacional|playbook operacional", r"crie|escreva|monte|elabore|estruture|primeira versao|do zero|redija"),
        (r"manual|procedimento padrao", r"primeiro|do zero|inicial|ainda nao tem", r"operacoes|abertura|turnos|procedimentos|rotinas|operacional"),
    ),
    "criar-matriz-de-governanca": (
        (r"matriz de (?:governanca|alcadas|aprovac\w*|autoridade|responsabilidades)|tabela de alcadas|quem (?:aprova|autoriza|pode aprovar)|matriz raci", r"crie|desenhe|primeira versao|do zero|estruture|monte|defina|estabeleca"),
        (r"alcadas?|governanca|quem (?:pode |deve )?(?:autorizar|aprova\w*)", r"matriz|tabela|limites?|faixas?|responsabilidades", r"crie|monte|defina|primeir\w*|estabele\w*"),
    ),
    "criar-mcp-local": (
        (r"mcp", r"stdio|localmente|local|nesta maquina|no meu computador", r"crie|criar|transform\w*|monte|construa|implement\w*|exponha|desenvolv\w*"),
        (r"mcp", r"na minha maquina|stdio|entrada e saida padrao|no meu computador", r"servidor|crie|implemente|construa"),
    ),
    "criar-mcp-remoto": (
        (r"mcp", r"remoto|streamable http|https|via http|acessivel pela internet", r"crie|criar|transform\w*|monte|construa|implement\w*|exponha|desenvolv\w*"),
    ),
    "criar-mockups-de-marca": (
        (r"marca|logo|simbolo|logotipo", r"bordad\w*|impress\w*|estampad\w*|aplicad\w*", r"simule|simulac\w*|visualiz\w*|mostre|realista"),
        (r"mock ?ups?|simul\w*|visualiz\w*|como (?:fica|ficaria)\w*", r"marca|logo|logotipo|identidade visual", r"mock ?ups?|camisetas?|sacolas?|canecas?|fachadas?|embalagens?|embalagem|uniformes?|cartao|papelaria|aplicacoes|aplicacao|adesivos?|brindes?|produtos?"),
        (r"simbolo|logo|logotipo|marca|identidade", r"simulac\w*|realist\w*|mockups?|aplicad\w*", r"fachada|embalage\w*|sacola\w*|camiseta\w*|papelaria|copos?|uniformes?"),
    ),
    "criar-modulo": (
        (r"modulo|pacote interno", r"crie|novo|nova unidade|adicione|construa|implemente", r"contrat\w*|responsabilidade|estrutura|isolad\w*|independente|aplicacao|sistema|repositorio|projeto"),
    ),
    "criar-plataforma-de-marca": (
        (r"plataforma (?:da|de) marca|posicionamento (?:da|de) marca|estrategia de marca|fundamentos da marca", r"crie|criar|escreva|monte|construa|desenvolva|elabore|gere|estruture|redija|primeir\w*|do zero"),
    ),
    "criar-previsao-receita": (
        (r"previsao|forecast|projecao|estime|projete|preveja", r"receitas?|faturamento|vendas futuras", r"pipeline|oportunidades|funil|proximos meses|proximo trimestre|cenarios|premissas|do zero|primeira versao"),
        (r"estimativa|previsao|projecao", r"faturamento|receita|vendas", r"primeira|ainda nao|do zero|inedita"),
    ),
    "criar-programa-indicacao": (
        (r"indique e ganhe|indicacoes|indicacao|indicados|indicar amigos", r"desenhe|crie|estruture|conceba|proponha", r"programa|mecanica|regras|premios"),
        (r"indicarem|indicacao|indicacoes|indique|indicar", r"amigos|familiares|conhecidos|novos clientes", r"bonific\w*|beneficio\w*|premi\w*|recompens\w*"),
    ),
    "criar-relatorio": (
        (r"relatorio executivo|relatorio de desempenho|relatorio gerencial|relatorio de resultados", r"monte|elabore|crie|gere|prepare|produza|redija|primeira versao|do zero", r"periodo|resultados|indicadores|achados|desempenho|recomendacoes|executivo|mensal"),
    ),
    "criar-sequencia-nutricao": (
        (r"nutrir|educar|aquec\w*|ainda nao|nao est\w* pront\w*|amadurec\w*|material|baix\w*", r"sequencia|serie|regua|cadencia", r"e ?mails?|mensagens?|leads?"),
    ),
    "criar-skill": (
        (r"skill|metodo reutilizavel|habilidade reutilizavel", r"crie (?:uma |a )?(?:nova )?skill|nova skill|skill nova|skill reutilizavel|mont\w* uma skill|transform\w* .{1,60} em (?:uma )?skill|skill do zero"),
    ),
    "criar-storyboard-video": (
        (r"story ?board|quadros? (?:de|do) video|cena a cena|sequencia de quadros", r"video|filme|comercial|animacao|cenas?|enquadramento|planos?"),
    ),
    "criar-template-whatsapp": (
        (r"whatsapp|waba", r"template|modelo de mensagem|mensagem modelo|modelo transacional", r"redija|prepare|monte|escreva|elabore|crie|rascunh\w*|estruture"),
    ),
    "criar-thumbnail-youtube": (
        (r"thumbnail|capa|miniatura", r"youtube|video", r"desenhe|crie|gere|proponha|monte"),
    ),
    "cruzar-vendas-competencia-e-caixa": (
        (r"competencia|receita reconhecida|reconhecimento da receita", r"caixa|recebimentos?|efetivamente recebido|entrou no banco|dinheiro que entrou|valor recebido|dinheiro recebido", r"vendas?|faturas?|pedidos?|parcelas?|repasses?|descasamento"),
        (r"vendas?|vendid\w*|competencia|faturamento", r"receb\w*|caixa|parcelas?|pagament\w*", r"cruze|compare|relacione|comparar|reconcili\w*|concil\w*|meses|diferenca|periodos"),
    ),
    "definir-cache": (
        (r"cache|redis", r"expiracao|invalidac\w*|ttl|estrategia|politica|desatualiz\w*|tempo de vida|o que guardar|o que armazenar"),
    ),
    "definir-marco-de-ativacao": (
        (r"ativacao|primeiro valor|primeira experiencia de valor|momento aha|usuario ativado", r"eventos?|marco|indicador|criteri\w*|defin\w*|consider\w*|sinal|quando|qual acao"),
        (r"ativacao|comportamento inicial|primeira acao|primeiro uso", r"valor|proveito|beneficio|engajamento|sucesso", r"qual|identifique|defina|escolha|sinal"),
    ),
    "desenhar-arquitetura": (
        (r"arquitetura|desenho tecnico|diagrama de componentes", r"desenh\w*|projete|defina|propon\w*|planej\w*|modele", r"aplicacao|sistema|plataforma|componentes?|servicos?|modulos?|integracoes|camadas?|software"),
    ),
    "desenvolver-alternativas-monetizacao": (
        (r"receitas?|faturamento|monetiz\w*|rentabiliz\w*|ganhar dinheiro", r"novas? (?:formas?|fontes?|maneiras?|frentes?|modelos?|opcoes?|oportunidades?)|alternativas?|outras? formas?|novos? modelos?|diversific\w*|abaixo da meta|cobrir a diferenca|como cobrar"),
    ),
    "desenvolver-frontend": (
        (r"frontend|front end|tela\w*|bot\w*|menu|componente visual|barra lateral|sidebar|modal|cabecalho|rodape|formulario|interface", r"implement\w*|ajust\w*|corrij\w*|corrig\w*|mude|alter\w*|adicione|remov\w*|centraliz\w*|alinhe|esconda|exiba|construa|crie|desenvolva", r"layout|css|responsiv\w*|mobile|celular|estados?|margens?|espacamento|posicao|alinhamento|visual|desktop|clique|botao|menu|frontend|front end"),
        (r"painel web|pagina|interface|frontend", r"implemente|programe|adicione|construa", r"tabela|modal|paginacao|formularios?|estado vazio|botao|menu"),
    ),
    "design-system-maker": (
        (r"design system|design md|sistema de design", r"maker|url|site publico|site de referencia|pagina publica", r"extra\w*|derive|inferir|gere|crie|maker|reconstru\w*"),
    ),
    "diagnosticar-saude-supabase": (
        (r"supabase", r"saude|diagnost\w*|lentidao|conexoes|checkup|desempenho|gargalos?|instabilidade"),
    ),
    "diagramar-brandbook": (
        (r"manual (?:da |de )?(?:marca|identidade)|brandbook|brand book", r"diagram\w*|paginacao|organize as paginas|monte o pdf|layout|projeto grafico"),
    ),
    "distribuir-orcamento-departamentos": (
        (r"mil|milhao|milhoes|reais|orcamento|verba", r"divisao|reparticao|proponha um rateio|divida|distribua|rateio", r"pesquisa|atendimento|comercial|suporte|tecnologia|marketing|setores|areas"),
        (r"dividir|repartir|distribuir|alocar|ratear", r"teto|gastos|orcamento|verba|mil|reais", r"equipes?|areas?|departamentos?|setores?|diretorias?"),
    ),
    "documentar-processo": (
        (r"procedimento|passo a passo|pop|fluxo de trabalho|processo|rotina operacional|troca de turno|handoff", r"document\w*|formaliz\w*|padroniz\w*|transform\w*|descrev\w*|escrev\w*", r"responsaveis|excecoes|insumos|entradas|saidas|etapas|checklist|procedimento|pop|conferencia|passos|instrucoes|notas"),
    ),
    "documentar-processo-por-video": (
        (r"gravacao de tela|screencast|video|demonstracao gravada|gravacao operacional|videoaula", r"passo a passo|procedimento|pop|manual de uso|tutorial|instrucoes de trabalho|checklist operacional", r"document\w*|converta|transform\w*|derive|extraia|monte|crie|gere|escrev\w*"),
    ),
    "elaborar-dre-gerencial": (
        (r"dre|demonstrativo de resultado\w*|demonstracao d[oe] resultado\w*", r"elabore|feche|apure|crie|monte|prepare|gere|consolid\w*|gerencial|mensal|competencia|receita liquida|lucro operacional"),
    ),
    "ensaiar-restauracao-da-stack": (
        (r"backups?|copia de seguranca", r"restaure|restauracao|recupere|recuperacao", r"descartavel|isolad\w*|cronometre|ensaio|simulacao|teste"),
    ),
    "escalar-campanhas-rentaveis": (
        (r"escal\w*|aument\w*|ampli\w*", r"campanhas?|anuncios?|investimento", r"lucrativ\w*|rentave\w*|roas|margem|positiv\w*"),
    ),
    "especificar-tela-figma": (
        (r"figma", r"tela\w*|frames?|interface\w*|componentes?|layout", r"especifi\w*|detalh\w*|handoff|estados?|medidas|interacoes|entrega (?:para|ao) (?:dev|desenvolvedor)"),
        (r"figma", r"componentes|estados|espacamentos|medidas", r"desenvolvedor|handoff|especifi\w*|implementacao"),
    ),
    "estimar-folego-e-necessidade-de-capital": (
        (r"runway|folego|quantos meses|quanto tempo|necessidade de capital|aporte|capital de giro", r"caixa|reserva financeira|queima mensal|burn rate|saldo atual|dinheiro em conta|capital necessario"),
    ),
    "executar-followup-comercial": (
        (r"retome|retorne|acompanhe|follow up", r"propostas?|orcamentos?|cotacoes?", r"nao responderam|sem resposta|nao retornaram|pendente|sem retorno"),
    ),
    "executar-qa-entrega": (
        (r"qa funcional|aceite funcional|criterios de aceite|fluxo alterado|entrega implementada", r"teste\w*|valid\w*|confer\w*|verifi\w*|exercite|execute|confira", r"evidencia\w*|entrega|fluxo|resultado esperado|funcionalidade|comportamento|cenarios"),
    ),
    "extrair-acoes-reuniao-tactiq": (
        (r"tactiq|transcricao da reuniao|reuniao transcrita", r"encaminhamentos|tarefas|acoes|responsaveis|prazos|proximos passos|decisoes", r"extraia|extra\w*|transform\w*|separe|organiz\w*|identifi\w*|monte|resuma|recupere|liste"),
    ),
    "gerar-checkout-personalizado": (
        (r"pagina de pagamento|checkout|link de pagamento", r"exclusiv\w*|personaliz\w*|orcamento|sob medida", r"sinal|entrad\w*|parcel\w*|saldo|desconto"),
        (r"link|checkout", r"pagamento|pagar|compra", r"personaliz\w*|descont\w*|parcelamento|condicoes|valor combinado"),
    ),
    "gerar-legendas-dinamicas": (
        (r"legendas?|subtitulos?", r"sincron\w*|fala|palavra por palavra|animad\w*|dinamic\w*"),
    ),
    "gerar-video-avatar-heygen": (
        (r"heygen|apresentador virtual|avatar", r"videos?|gravacao|roteiro|falando"),
    ),
    "gerenciar-assinatura-cliente": (
        (r"plano|assinatura", r"reduza|diminui\w*|aument\w*|trocar|migrar|mudar|alterar|ajuste", r"proxima (?:fatura|cobranca)|proximo ciclo|ciclo pago|renovacao|recorrencia"),
        (r"assinatura|plano recorrente", r"cancele|suspenda|reative|encerre|altere", r"ciclo|recorrente|proxima cobranca|mensalidade|assinante|fim do periodo"),
    ),
    "gerenciar-consentimento-comunicacao": (
        (r"permissao|consentimento|autorizacao|opt out", r"recus\w*|retir\w*|revog\w*|cancelou|nao quer mais", r"e mail|novidades|whatsapp|marketing|comunicacao"),
    ),
    "gerenciar-programa-indicacao": (
        (r"indicacoes|indicacao|indicados", r"codigos|recompensas|premios|bonus|regulamento|ja existe|vigente|em curso", r"confir\w*|apure|valide|acompanhe|gerencie|verifi\w*|monitore"),
    ),
    "identificar-desvios-financeiros": (
        (r"orcad\w*|orcamento|previst\w*|planejad\w*", r"realizad\w*|gasto real|gastamos|gastos efetivos|custos reais|despesas reais|desembolso efetivo", r"desvios?|variac\w*|diferenc\w*|estour\w*|estouros?|diverg\w*|compar\w*|explique|acima|abaixo|por que"),
        (r"custos|despesas|orcamento", r"orcad\w*|previst\w*|planejad\w*", r"reais|efetiv\w*|realizad\w*|desvios|estouro|excedente"),
    ),
    "identificar-objecoes-comerciais": (
        (r"vendas?|negociac\w*|compr\w*|propostas?|prospects?", r"objecoes|recus\w*|resistencias?|motivos|imped\w*", r"identifi\w*|liste|agrup\w*|classifi\w*|recorrent\w*"),
        (r"resistencias?|objecoes|adiar|impedimentos|recusa\w*", r"contratacao|compras?|comerciais|propostas?|negociacao", r"frequencia|vezes|recorrent\w*|motivos|alegam|extraia|identifique"),
    ),
    "identificar-oportunidade-produto": (
        (r"necessidades?|problemas?|dores?|demandas?|pedidos?|lacunas?|oportunidades?", r"nao atendid\w*|mal atendid\w*|sem solucao|nao resolve\w*|oportunidade de produto|proximo produto|hipotese comercial|virar (?:um )?produto|oportunidade de mercado"),
        (r"produto|funcionalidade|usuarios", r"oportunidade|necessidade\w*|demanda\w*|problemas", r"nao atendid\w*|vale|prioriz\w*|investigar|explorar|resolver primeiro"),
    ),
    "implementar-backend": (
        (r"backend|back end|lado do servidor|camada de servico|logica no servidor", r"implemente|adicione|programe|construa|desenvolva|crie", r"regra\w* de negocio|validac\w*|persistencia|permiss\w*|calculo|servico"),
    ),
    "iniciar-projeto-software": (
        (r"projeto|aplicacao|app|sistema", r"do zero|estrutura inicial|primeiro commit|esqueleto|repositorio vazio|base inicial|novo projeto", r"inicie|inicializ\w*|crie|configure|prepare|monte|comece"),
    ),
    "integrar-apis-webhooks": (
        (r"webhooks?|apis? externas?|sistemas? externos?", r"integr\w*|receb\w*|conect\w*|sincroniz\w*|assina\w*|process\w*", r"eventos?|notificacoes|servicos?|webhooks?|sistemas?|assinatura"),
    ),
    "investigar-bug-por-video": (
        (r"video|gravacao de tela|gravacao|screencast|captura de tela gravada", r"erro|falha|bug|defeito|trav\w*|quebra|nao funciona", r"reprodu\w*|passos|diagnost\w*|isol\w*|investig\w*|recri\w*|resultado esperado|comportamento|teste de regressao"),
        (r"gravacao|video|filmou|screencast", r"falha|erro|bug|fecha sozinho|trav\w*", r"reproduz\w*|diagnosti\w*|identifi\w*|investig\w*"),
    ),
    "isolar-acesso-por-conta": (
        (r"contas?|tenants?|organizacoes|empresas|clientes", r"isol\w*|imped\w*|garant\w*|evit\w*|restrinj\w*", r"acess\w*|arquivos?|dados|enxerg\w*|visualiz\w*|leitura"),
    ),
    "ler-teste-ab": (
        (r"teste a b|duas versoes|variantes", r"ganho|resultado|significancia|vencedor\w*|diferenca", r"interprete|leia|analise|incerteza|confianca"),
    ),
    "localizar-briefing-google-drive": (
        (r"google drive|no drive|do drive|pasta compartilhada", r"briefing|brief|documento de requisitos", r"localiz\w*|encontr\w*|busqu\w*|ache|versao correta|versao aprovada|mais recente|confira"),
    ),
    "localizar-contato-google-contacts": (
        (r"google contacts|contatos do google|agenda do google", r"ache|encontre|localize|busque|telefone|e mail|numero"),
    ),
    "manter-catalogo-produtos": (
        (r"catalogo|portfolio de produtos|cadastro de produtos", r"produtos?|servicos?|ofertas?|modulos?", r"manten\w*|registre|atualiz\w*|exclu\w*|adicion\w*|retir\w*|corrij\w*|revis\w*|inclu\w*|cadastre|descontinu\w*|alter\w*|confira"),
    ),
    "mapear-dependencias-codigo": (
        (r"dependencias?|importacoes|imports?|quem usa|quem chama|consumidores?", r"map\w*|grafo|identifi\w*|levant\w*|descubra|relacione", r"codigo|arquivos?|classes?|pacotes?|servicos?|modulos?|funcoes?|funcao|biblioteca"),
    ),
    "mapear-jornada-do-cliente-no-crm": (
        (r"crm|kommo", r"caminho|jornada|percorre|trajeto|percurso|pontos de contato", r"desenhe|mapeie|descreva|represente|documente"),
    ),
    "medir-conversoes-google-ads": (
        (r"google ads|adwords", r"convers\w*|compra\w*|vendas?|leads?|gclid", r"medir|rastre\w*|configur\w*|impl\w*|import\w*|atribui\w*|registr\w*|envi\w*|contabiliz\w*|offline|acompanhar"),
        (r"google ads|adwords", r"convers\w*|pedidos?|compras?", r"valor|identificador|medicao|rastre\w*|tag|contabiliz\w*|conte|importe|configur\w*"),
    ),
    "medir-conversoes-meta": (
        (r"meta|facebook", r"convers\w*|capi|events manager", r"implemente|integr\w*|configur\w*|envie|event id|identidade do evento|contrato de eventos|conversions api"),
        (r"meta|facebook", r"convers\w*|pixel|capi", r"implemente|configure|contrato|integre|instrumente|envie"),
        (r"meta|facebook", r"pixel|navegador", r"servidor|capi|api de conversoes", r"mesmo pedido|mesma venda|mesmo evento|event id|deduplic\w*|duplicidade"),
    ),
    "melhorar-formulario-lp": (
        (r"formulario|campos? de cadastro", r"landing page|lp|pagina de captura|pagina de destino", r"melhor\w*|otimiz\w*|simplifi\w*|convers\w*|abandono|reduz\w*|atrito"),
    ),
    "migrar-banco": (
        (r"banco de dados|schema|tabela\w*|banco|colunas?|sql", r"migr\w*|migration\w*|alter\w* o esquema|renomeie", r"prepare|crie|gere|implemente|escreva|migre|transforme|renomeie"),
    ),
    "modelar-dados": (
        (r"model\w* de dados|modele|diagrama entidade relacionamento|erd|esquema relacional|estrutura do banco", r"tabelas?|entidades?|relacionamentos?|chaves?|atributos?|cardinalidade|dados|banco"),
    ),
    "modularizar-funcionalidade": (
        (r"modulariz\w*|extrair|extraia|isol\w*|desacopl\w*|separ\w*|divid\w*|desmembr\w*|retir\w*", r"funcionalidade|recurso|monolito|codigo|tela|fluxo|logica", r"modulos?|pacote independente|componente independente|unidade independente|modulariz\w*"),
        (r"extraia|separe|isole|tire|transforme|desacople", r"modulo|modulos|pacote independente", r"funcao|arquivo|codigo|funcionalidade|responsabilidade"),
    ),
    "monitorar-comentarios-instagram": (
        (r"instagram|reels", r"comentarios|comentaram|comentou", r"monitore|identifique|pendentes|acompanhe|resuma|confira|revise|liste"),
    ),
    "monitorar-comentarios-youtube": (
        (r"youtube|canal de videos", r"comentarios|comentaram|comentou", r"monitore|identifique|pendentes|acompanhe|resuma|confira|revise|liste"),
    ),
    "monitorar-custo-operacional-ia": (
        (r"ia|llms?|inteligencia artificial|modelos generativos|agentes de ia|inferencia|modelos de linguagem|tokens", r"custos?|gastos?|despesa\w*|quanto custa|quanto gastamos|quanto estamos gastando|consumo financeiro", r"por (?:agente|tarefa|resultado|chamada|conversa|execucao|modelo|entrega|cliente)|operacional|mensal|diario|monitor\w*|fatura de ia|em reais|em dolares"),
    ),
    "monitorar-directs-instagram": (
        (r"instagram|insta", r"mensagens privadas|mensagens diretas|directs?|dms?|caixa de entrada|inbox"),
    ),
    "monitorar-entregabilidade-email": (
        (r"emails?|e mails?|dominio|remetente", r"spam|bounce\w*|rejeic\w*|devoluc\w*|entregabilidade|caixa de entrada|reputacao"),
    ),
    "monitorar-messenger-facebook": (
        (r"facebook|messenger", r"inbox|mensagens|privad\w*|caixa de entrada|conversas"),
    ),
    "monitorar-qualidade-whatsapp": (
        (r"whatsapp|waba", r"qualidade|saude|reputacao", r"numero|conta|mensagens|alertas?|limites?"),
    ),
    "montar-avaliacao-nine-box": (
        (r"nine box|9 box|9box|ninebox|nove quadrantes|9 quadrantes|matriz de talentos", r"desempenho|potencial|calibrac\w*|avaliacao|classific\w*|talentos|competencias?|criterios|equipe|lideres|colaborador\w*"),
    ),
    "montar-canvas-da-validacao": (
        (r"canvas|quadro", r"validacao de hipoteses|canvas de validacao|canvas da validacao|hipotese mais arriscada|suposicao mais arriscada"),
    ),
    "montar-canvas-proposta-de-valor": (
        (r"canvas|mapa de valor|quadro", r"proposta de valor|value proposition|ganhos e dores|dores e ganhos"),
    ),
    "montar-diagrama-de-ishikawa": (
        (r"ishikawa|espinha de peixe|causa e efeito|diagrama de causas|6 m|6m", r"diagrama|causa\w*|investig\w*|map\w*|mont\w*|estrutur\w*|organiz\w*|constru\w*|analise|elabor\w*|desenh\w*"),
    ),
    "montar-lean-canvas": (
        (r"lean|enxut\w*", r"canvas|modelo de negocio em nove blocos"),
    ),
    "montar-mapa-da-empatia": (
        (r"empatia|pensa e sente|ve e ouve", r"mapa|quadro|persona"),
    ),
    "montar-mvp-canvas": (
        (r"mvp|produto minimo viavel", r"canvas|quadro"),
    ),
    "montar-pdi-de-lideranca": (
        (r"desenvolvimento (?:individual|da lideranca|de lideres)|plano individual de desenvolvimento|pdi", r"lider\w*|coordenador\w*|gestor\w*|gerentes?|competencias?|evolucao|plano de acao|avaliacao|objetivos|acompanhamento|feedback"),
    ),
    "montar-pm-canvas": (
        (r"pm canvas|project model|finocchio|treze blocos|13 blocos", r"canvas|quadro de projeto"),
    ),
    "organizar-design-system": (
        (r"padroes?|componentes?|tokens?|estilos?", r"consolid\w*|organiz\w*|unifi\w*|extra\w*|padroniz\w*|catalog\w*", r"interfaces?|telas?|cores|tipografia|espacamentos?|design system|biblioteca visual"),
    ),
    "organizar-dia-de-trabalho": (
        (r"meu dia|dia de trabalho|agenda (?:de hoje|do dia|de amanha)|prioridades (?:de hoje|do dia|para hoje)|minha agenda|minha rotina de hoje", r"monte|planej\w*|organiz\w*|prioriz\w*|ordene|distribu\w*|estruture|prepare|o que fazer primeiro"),
        (r"tarefas|pendencias|trabalho", r"blocos|prioridades|encaixe|organize|distribua", r"hoje|dia|manha|tarde", r"reunioes|horarios?|agenda"),
    ),
    "otimizar-contexto-projeto": (
        (r"contexto do projeto|arquivos de contexto|documentos de contexto|pasta de contexto|agents context|base de contexto", r"duplic\w*|redundan\w*|repet\w*|sobreposic\w*|reduz\w*|enxug\w*|economiz\w*|otimiz\w*|consolid\w*|similares"),
    ),
    "otimizar-decisoes-projeto": (
        (r"decisoes|registros de decisao|historico de decisoes", r"redundant\w*|repetid\w*|duplicad\w*|conflit\w*|contraditori\w*|substituid\w*|sobrepostas|desatualizadas|obsolet\w*", r"identifi\w*|organiz\w*|consolid\w*|otimiz\w*|localiz\w*|encontre|elim\w*|reduz\w*|unifi\w*|compare|vigencia|indice"),
    ),
    "otimizar-imagens": (
        (r"imagem|imagens|fotos?|png|jpeg|jpg", r"comprim\w*|compressao|otimiz\w*|webp|avif|menor peso|reduz\w*|dimin\w*|mais leves?|redimension\w*", r"site|pagina|tamanho|qualidade|peso|resolucao|webp|avif|bytes|mb|kb|carregamento"),
    ),
    "otimizar-instrucoes-pt-br": (
        (r"instrucoes|regras|guia de uso|texto da skill|mensagens de uso|orientacoes", r"encurt\w*|enxug\w*|simplifi\w*|otimiz\w*|compact\w*|reescrev\w*|mais curt\w*|reduz\w*", r"portugues|pt br|sem perder|sem mudar|preserv\w*|sem alterar|mais clar\w*|linguagem simples|mais concis\w*|leigos"),
    ),
    "otimizar-performance-web": (
        (r"site|pagina\w*|landing page|navegador|web|frontend", r"web vitals|lighthouse|lcp|inp|cls|fcp|pagespeed|tempo de carregamento|carreg\w* (?:mais )?rapid\w*|demora (?:para|pra|a) (?:abrir|carregar)|carregamento lento|lentidao no celular|primeira pintura"),
        (r"lcp|cls|inp|core web vitals|renderizacao|lighthouse", r"melhore|otimiz\w*|reduza|acelere|diminu\w*"),
    ),
    "otimizar-site": (
        (r"site|portal|website", r"otimiz\w*|melhor\w*|corrij\w*", r"seo e conversao|desempenho e seo|desempenho e conversao|velocidade e conversao|seo e desempenho|seo e experiencia"),
    ),
    "personalizar-jornada-conversao": (
        (r"pagina|checkout|jornada de compra|experiencia de compra|fluxo de compra|landing page", r"personaliz\w*|adapt\w*|vari\w*|diferent\w*|mud\w* conforme", r"origem|recorrente\w*|retorn\w*|estagio|primeira visita|campanha de entrada|visitantes? nov\w*|ja visit\w*"),
        (r"adapte|personaliz\w*|diferenci\w*", r"caminho|fluxo|jornada|pagina", r"visitantes?|perfil|segmento|primeira vez|recorrentes"),
    ),
    "planejar-entrevista-de-produto": (
        (r"entrevist\w*|pesquisa qualitativa|conversas? de descoberta", r"roteiro|perguntas?|planej\w*|prepar\w*|participantes?|recrut\w*", r"usuarios?|clientes?|produto|descoberta|validacao|pesquisa"),
        (r"perguntas|roteiro", r"entrevista\w*|conversar com|ouvir", r"descobrir|entender|investigar|explorar|validar"),
    ),
    "planejar-mensuracao": (
        (r"plano|planeje|desenhe|estruture|mapa", r"mensuracao|metrificacao|tracking|medicao|como medir|quais eventos", r"funil|jornada|indicadores?|fontes?|eventos?|metricas?|conversoes?"),
        (r"mapa|plano|planeje|especifique|defina", r"mensuracao|medicao|eventos", r"jornad\w*|metricas|acompanhar|rastrear|propriedades|parametros|funil"),
    ),
    "planejar-mudanca": (
        (r"spec|especificacao funcional|especificacao da mudanca|especificacao de produto", r"mudanc\w*|requisitos?|criterios? de aceite|escopo|funcionalidade\w*|comportamento esperado|regras? de negocio"),
    ),
    "planejar-recuperacao": (
        (r"recuperacao|desastre\w*|continuidade|indisponibilidade", r"plano|planej\w*|estrategia|objetivos?|rto|rpo", r"backup\w*|banco|dados|prazo de retorno|tempo de retorno|perda aceitavel|rto|rpo"),
    ),
    "planejar-reversao-release": (
        (r"reversao|rollback|voltar (?:para |a )?a? ?versao anterior|desfazer a publicacao", r"release|publicacao|deploy|versao|implantacao", r"gatilhos?|plano|planej\w*|criterios?|roteiro|procedimento|como voltar"),
    ),
    "planejar-testes": (
        (r"testes?|validacao|homologacao", r"plano|planej\w*|matriz|roteiro|cenarios?|casos de teste|cobertura necessaria|estrategia", r"falha\w*|fluxo\w*|regressao|criticos?|prioridade|cobertura|casos|criterios|testes?"),
    ),
    "preparar-ambiente-dev": (
        (r"ambiente de desenvolvimento|ambiente local|setup local|rodar localmente|rodar na minha maquina|subir localmente|inicializacao local", r"prepare|configure|monte|instale|reproduz\w*|inici\w*|dependencias|projeto|aplicacao|rodar|subir"),
    ),
    "preparar-container": (
        (r"dockerfile|containers?|docker|dockeriz\w*|conteiner\w*", r"crie|monte|prepare|empacote|containeriz\w*|dockeriz\w*|construa|imagem docker|gere|rodar"),
    ),
    "preparar-email": (
        (r"e ?mail (?:comercial|de campanha|de apresentacao|de convite|operacional)|corpo do e ?mail|linha de assunto", r"redij\w*|escrev\w*|monte|prepare|rascunh\w*|elabore|crie", r"assunto|chamada para acao|texto|cta|destinatarios|corpo|pre cabecalho|saudacao"),
        (r"(?:um |o )?e mail|email", r"redija|rascunhe|escreva|redigir|rascunho", r"inform\w*|comunic\w*|explic\w*|pedindo|solicitando|avisando|convidando"),
    ),
    "preparar-faturamento-de-servicos": (
        (r"faturar|faturamento|cobrar|pre faturamento|memoria de cobranca|base de cobranca|preparar a cobranca", r"horas? (?:trabalhadas?|prestadas?|de consultoria|de suporte|apontadas?|faturaveis)|servicos? prestados?|apontamentos? de horas?|consultorias?|horas? e despesas|servicos? executados?|horas? contratadas?", r"prepare|mont\w*|organiz\w*|apur\w*|gere|consolid\w*|calcule|feche|quanto|valor|cliente"),
        (r"aceite|medicao|contrato|servicos prestados|concluid\w*", r"fatur\w*|emitir\w*|nota fiscal", r"requisitos?|pend\w*|falta\w*|liberad\w*|pront\w*|separe|autorizad\w*"),
    ),
    "preparar-feedback-qoica": (
        (r"feedback|devolutiva|conversa dificil", r"qoica|construtiv\w*|comportamento observado|colaborador\w*|subordinad\w*|liderad\w*|episodio|impacto e acao|sem julgamento", r"prepar\w*|estrutur\w*|roteiro|ensaie|organiz\w*|monte|planej\w*|formul\w*|revis\w*"),
    ),
    "preparar-pipeline-github": (
        (r"github|github actions", r"pipeline|workflows?|ci cd|integracao continua|actions", r"monte|crie|prepare|automatiz\w*|configure|implemente"),
    ),
    "preparar-reuniao": (
        (r"reuniao|encontro de alinhamento|comite|reuniao de alinhamento", r"pauta|agenda|topicos|perguntas|assuntos|decisoes a tomar|pontos para discutir|ordem do dia", r"planej\w*|monte|prepare|crie|organize|estruture|elabore|defina|sugira"),
    ),
    "priorizar-carteira": (
        (r"carteira de clientes|carteira de contas|clientes da carteira|base de clientes|carteira de cs", r"priori[sz]\w*|ordene|ranking|ordem de contato|fila de acoes|quem abordar|quem atender|primeiro|ordem de atendimento"),
    ),
    "priorizar-contas-prospeccao": (
        (r"prospeccao|prospects|outbound|empresas alvo", r"orden\w*|ranking|priori\w*|primeiro|antes das demais"),
    ),
    "priorizar-melhoria-produto": (
        (r"mudancas|sugestoes|melhorias|pedidos|funcionalidades", r"priorizar|prioridade|primeiro|proximo ciclo", r"fila|impacto|beneficio|esforco|custo|risco"),
        (r"backlog|melhorias?|funcionalidades?|features?|roadmap", r"escolh\w*|prior\w*|orden\w*|primeir\w*|qual atacar|maior (?:impacto|retorno|valor)|proxima entrega|custo beneficio"),
        (r"sugestoes|melhorias|funcionalidades|backlog", r"prioridade|primeiro|priorize|priorizar|proximo ciclo", r"impacto|esforco|custo beneficio"),
    ),
    "processar-filas": (
        (r"filas?|bullmq|rabbitmq|sqs|jobs?|tarefas? em segundo plano|processamento assincrono", r"tentativas?|repetir|repetic\w*|retry|retries|retentativas?|reprocess\w*|concorrencia|idempoten\w*|consumidor\w*|dead letter|dlq|workers?|backoff"),
    ),
    "processar-reembolso-autorizado": (
        (r"reembolso|estorno", r"aprovou|autorizou|aprovad\w*|autorizad\w*", r"processe|faca|execute|realize|efetue"),
        (r"estorne|reembolse|devolva", r"aprovad\w*|autorizad\w*", r"pagamento|transacao|cartao|valor"),
    ),
    "produzir-locucao-elevencreative": (
        (r"narracao|locucao|narre|ler em voz alta", r"voz|audio|eleven\w*|entona\w*"),
    ),
    "projetar-caixa-e-cenarios": (
        (r"saldo|caixa", r"cada mes|proximos meses|fim do mes|cenario\w*", r"se|caso|simule|projet\w*|preveja", r"transferencia\w*|transferir\w*|pagarem|receb\w*|atrasarem|despesas|custos"),
        (r"caixa|saldo bancario|saldo diario|saldo em conta|disponibilidade financeira", r"projete|projec\w*|preveja|previsao|cenarios?|vai faltar|faltara|simule|saldo futuro|primeiro deficit|primeiro saldo negativo|proxim(?:as|os) \d+ dias", r"receb\w*|pagamentos?|entradas?|saidas?|atrasos?|parcelas?|a pagar|a receber|vencimentos?|inadimplencia|proxim(?:as|os)|deficit|falta de caixa"),
    ),
    "promover-variante-vencedora": (
        (r"variante|versao|variacao", r"vencedor\w*|ganhou|venceu", r"adote|promova|padrao|todos os visitantes"),
    ),
    "qualificar-parceria-comercial": (
        (r"parceiro|parceria|parceira|alianca", r"qualifi\w*|avalia\w*|avalie|vale a pena|potencial|compatibilidade|sinergia"),
    ),
    "reconciliar-infra-terraform": (
        (r"terraform|tfstate", r"diverg\w*|reconcili\w*|drift|diferencas?|estado real|estado remoto|infraestrutura real|fora do codigo"),
    ),
    "redesenhar-interface": (
        (r"redesenh\w*|reorganiz\w*|moderniz\w*|repens\w*|novo (?:layout|visual)|reformul\w*|redesign|melhor\w* a usabilidade|nova proposta visual", r"interfaces?|telas?|paineis|painel|ui|navegacao|dashboard|layout|fluxo visual|menu", r"hierarquia|navegacao|legibilidade|visual|usabilidade|layout|redesenh\w*|redesign|reformul\w*|moderniz\w*|prototipo"),
        (r"visual|layout|desenho|design|prototipo", r"telas?|interface|painel", r"refaca|redesenhe|reorganize|repense|novo desenho"),
    ),
    "redistribuir-verba-midia": (
        (r"verba|orcamento|investimento", r"redistribu\w*|realoc\w*|remanej\w*|repart\w*", r"canais?|campanhas?|anuncios?|midia"),
    ),
    "refatorar-decisoes-antigas": (
        (r"decisoes antigas|decisoes legadas|registros antigos de decisao|historico de decisoes|decisao antiga|decisao legada|dec \d+", r"refator\w*|migr\w*|reescrev\w*|convert\w*|padroniz\w*|converta|adapt\w*|reformate|passe", r"modelo|padrao|ficha|formato|memorias?|conversas?|chats?|fontes originais"),
    ),
    "refatorar-projeto": (
        (r"refator\w*|reorganiz\w*|reestrutur\w*", r"codigo|pastas|projeto|repositorio|estrutura|aplicacao", r"preserv\w*|sem (?:mudar|alterar)|comportamento|contratos?|duplic\w*|legibilidade|manutencao|divida tecnica"),
    ),
    "resolver-solicitacao-pos-venda": (
        (r"pos venda|apos a compra|depois da compra|cliente ja comprou|comprador", r"reclamacao|solicitacao|cancelamento|problema|duvida de uso|pedido de troca|troca de produto|devolucao", r"organiz\w*|solucao|resolv\w*|resoluc\w*|encaminhamento|orientac\w*|plano de atendimento"),
    ),
    "responder-duvida-produto": (
        (r"duvida do cliente|cliente perguntou|cliente quer saber|pergunta do cliente|duvida sobre o produto", r"funcionalidade\w*|limitac\w*|recursos?|plano inclui|produto|condicoes de uso", r"respond\w*|esclare\w*|resposta|orient\w*|explique"),
    ),
    "resumir-consumo-servidor": (
        (r"servidor|vps|host", r"memoria|cpu|ram|disco|processador|recursos", r"resum\w*|consumo|quanto|utilizacao|relatorio|gastos?|uso atual"),
    ),
    "resumir-tarefas": (
        (r"tarefas?|cards?|cartoes|kanban|fila de trabalho|fila do projeto", r"quant\w*|contagem|total|saldo|resumo|balanco|consolid\w*|panorama|relacao|resuma|liste", r"por status|por estado|iniciad\w*|abert\w*|concluid\w*|movimentad\w*|encerrad\w*|criad\w*|finalizad\w*|em andamento|nesta semana|no mes|por situacao"),
    ),
    "revisar-apresentacao-canva": (
        (r"canva", r"apresentacao|slides?|deck", r"avalie|revise|corrija|revisao|analise|confira|melhor\w*"),
    ),
    "revisar-contrato-comercial": (
        (r"minuta|contrato comercial|aditivo|contrato de (?:servico\w*|prestacao|fornecimento)|clausulas?", r"proposta|escopo aprovado|obrigacoes|versao aprovada|divergencias|prazos?|riscos juridicos|multas?|condicoes comerciais", r"compar\w*|revi\w*|analis\w*|identifi\w*|avalie|confira|aponte|verifi\w*|confronte"),
    ),
    "revisar-entrega-externa": (
        (r"extern[ao]\w*|terceiri\w*|fornecedor\w*|freelancer\w*", r"entrega|codigo|pacote|implementacao|repositorio", r"revis\w*|avali\w*|confira|compare|aceite"),
    ),
    "revisar-pr-github": (
        (r"pull request|pr (?:numero )?\d+|pr do github|este pr|esse pr|o pr", r"analise|revis\w*|avali\w*|parecer|confira|riscos?|regress\w*|merge"),
    ),
    "revisar-prontidao-site": (
        (r"site|portal|website|landing page|paginas? publicas?", r"antes de (?:entregar|publicar|lancar|colocar no ar)|antes da (?:entrega|publicacao|estreia)|pront\w*|pode ir ao ar|liberar o site|pre lancamento", r"revis\w*|confir\w*|valid\w*|avali\w*|verifi\w*|audit\w*|teste|checklist|check list|rotas?|links?|acessibilidade"),
    ),
    "revisar-propostas-de-memoria": (
        (r"memoria|brain|contexto da empresa", r"propostas?|pendente\w* de aprovacao|sugestoes de registro|antes de salvar|antes de gravar|o que sera salvo|o que pretende guardar", r"revise|liste|confira|mostre|avali\w*|verifi\w*|analise|aprovacao por item"),
    ),
    "revisar-testes-agente-elevenlabs": (
        (r"eleven ?labs|eleven agents", r"testes?|execucoes|avaliacoes?|falhas?|cenarios?|casos de teste", r"revise|avali\w*|investig\w*|analise|examin\w*|verifi\w*|diagnosti\w*|confira"),
    ),
    "revisar-video-publicitario": (
        (r"video|filme|spot|comercial gravado", r"publicitari\w*|campanha|anunci\w*|propaganda", r"revise|avalie|analise|confira|revisao|parecer|melhor\w*"),
    ),
    "revogar-acesso-produto": (
        (r"acesso|permissao|licenca", r"expir\w*|venc\w*|encerrad\w*|cancelad\w*", r"retire|encerre|revogue|remova|desative|bloqueie"),
        (r"acessos?|permiss\w*", r"revogue|retire|desabilite|bloqueie|remova", r"venc\w*|temporari\w*|encerramento|expir\w*|cancelad\w*"),
    ),
    "segmentar-base-contatos": (
        (r"contatos|lista|listas|compradores|clientes|leads|base", r"segmentos?|grupos?|separ\w*|divida|classifique|segmente|agrupe", r"compr\w*|perfil|interesse|comportamento|recencia|engajamento"),
    ),
    "separar-comandos-consultas": (
        (r"leitura|leituras|consultas?|queries|query", r"escrita\w*|comandos?|gravacao|alteracoes|cqrs", r"separ\w*|divid\w*|desacopl\w*|isol\w*|cqrs"),
    ),
    "sincronizar-documentos": (
        (r"word|docx", r"markdown|arquivo md|versao md|fonte md|formato md", r"sincron\w*|reconcil\w*|concili\w*|diverg\w*|alinhe|mescle|igual\w*|mudancas|nos dois formatos|editei|edicao manual|esta faltando"),
    ),
    "sincronizar-lead-crm": (
        (r"crm|kommo", r"leads?|contatos?|cadastros?", r"sincroniz\w*|replicar|dedupli\w*|sem duplicar|evitar duplic\w*|atualizar ou criar|upsert"),
    ),
    "sintetizar-conhecimento-empresa": (
        (r"conhecimento da empresa|conhecimento corporativo|brain|fontes da empresa|informacoes da empresa|fontes internas", r"sintese|sintetiz\w*|consolid\w*|cruz\w*|resum\w*|reuna", r"novidades|divergencias|evidencias|aprendizados|fontes|o que mudou|mudancas"),
    ),
    "sintetizar-entrevistas": (
        (r"entrevistas?|transcricoes de usuarios|relatos das conversas", r"agrupe|consolid\w*|sintetiz\w*|sintese|padroes?|achados?|temas?|resuma|evidencias?|aprendizados?"),
    ),
    "testar-capacidade-servidor": (
        (r"teste de carga|stress test|teste de estresse|quant\w* (?:usuarios|acessos|requisicoes)|capacidade", r"servidor|vps|aplicacao|requisicoes por segundo|usuarios simultaneos|concorrencia"),
    ),
    "testar-usabilidade-prototipo": (
        (r"usabilidade|teste com usuarios|testar com usuarios|navegacao", r"prototi\w*|wireframe|figma|participantes?|usuarios? reais|tarefas? de teste"),
    ),
    "transformar-conversas-em-melhorias": (
        (r"conversas|atendimentos|chats|historico de suporte|historico de contatos", r"objecoes|duvidas recorrentes|reclamacoes|atritos|motivos de perda|padroes|friccoes", r"melhorias|mude|mudancas|ajustes|experimentos|testes|otimiz\w*|hipoteses"),
        (r"conversas|atendimentos|dialogos|chats?", r"acoes|propostas|recomendacoes|sugestoes", r"melhorar|melhorias|corrigir|aprimorar|evitar"),
    ),
    "validar-elegibilidade-contato": (
        (r"consentimento|autorizad\w*|opt in|permissao|aceitaram|preferencias|podem receber", r"campanha|receber|whatsapp|e ?mail|ofertas?|contat\w*"),
    ),
    "validar-instalacao-zaip-aios": (
        (r"zaip aios|aios|plugin zaip|zaipaios", r"instalac\w*|instalado|instalada|setup|pos instalacao", r"confir\w*|chec\w*|check ?up|valid\w*|audit\w*|verifi\w*|qa|diagnostic\w*|corret\w*"),
    ),
    "validar-isolamento-modulo": (
        (r"modul\w*", r"isolamento|isolad\w*|independente\w*|sem (?:o |os )?demais modulos|sem (?:o )?resto do sistema", r"test\w*|confir\w*|garant\w*|valid\w*|verifi\w*"),
    ),
    "validar-migracao-banco": (
        (r"migracao|migration\w*", r"banco|schema|sql|tabelas?|colunas?|dados", r"revis\w*|valid\w*|test\w*|confir\w*|riscos?|chec\w*|verifi\w*|ensaie"),
    ),
    "validar-tracking-ponta-a-ponta": (
        (r"tracking|rastreamento|rastreabilidade|atribuicao|utm\w*|origem", r"de ponta a ponta|ponta a ponta|do clique|ate (?:o |a )?(?:venda|compra|crm|pagamento|conversao)|todo o funil|do anuncio ao", r"valid\w*|teste|confir\w*|verifi\w*|acompanhe|audite|garant\w*|rastre\w*"),
        (r"rastreamento|tracking|origem|utm\w*|atribuicao|identificador", r"ponta a ponta|ate (?:o |a )?(?:crm|pagamento|venda|pedido|compra)|perd\w* no caminho"),
        (r"campanha|anuncio|clique|utm", r"crm|pagamento|compra|funil", r"cadastro de teste|origem|atribuicao|ponta a ponta|preservad\w*|perdemos"),
    ),
}


# Um nome de plataforma isolado não determina a intenção. Os grupos
# complementares exigem evidência do objeto e do resultado solicitado.
RESULT_CUES = {
    "priorizar-melhoria-produto": (r"prioriz\w*|vem primeiro|orden\w*|ranking", r"melhoria\w*|funcionalidades?|backlog", r"esforco|impacto|evidencias"),
    "identificar-desvios-financeiros": (r"previsto|orcado|orcamento", r"realizado|gasto real", r"desvio\w*|rubrica\w*|diferencas?|variacoes"),
    "preparar-fechamento-contabil": (r"fech\w*", r"contabilidade|contabil", r"documentos|notas|centros? de custo|pendencias|competencia"),
    "criar-mockups-de-marca": (r"mock ?ups?", r"simbolo|logotipo|logo|marca|identidade", r"crie|faca|produza|monte|gere"),
    "conectar-stripe": (r"stripe", r"vincule|ligue|integre|conecte|autorize", r"loja|conta|acesso|credenciais|sistema"),
    "escalar-campanhas-rentaveis": (r"campanhas?|anuncios?", r"aument\w*|amplie|expand\w*|escal\w*", r"verba|orcamento|investimento",r"lucro|rentave\w*|roi|roas"),
    "entender-projeto": (r"repositorio|projeto", r"o que faz|o que o projeto faz|como se organiza|por onde comecar", r"zaip aios|ambiente|setup|trabalhar"),
    "preparar-faturamento-de-servicos": (r"contrat\w*|servicos?|medicao", r"faturar|faturamento|emitir a nota", r"aceit\w*|entreg\w*|aprovad\w*|horas"),
    "gerenciar-consentimento-comunicacao": (r"preferencia\w*|cancelar inscricao|sair d[oa]|opt out", r"ofertas|boletim|newsletter|avisos|mensagens", r"registre|atualize|revogue|altere|remova"),
    "monitorar-integridade-funil": (r"alertas?|avisos?|monitor\w*", r"cliques|funil|etapas|conversoes", r"queda|interromp\w*|pararam|falhas|anomalia\w*"),
    "pausar-anuncios-deficitarios": (r"pause|pausar|interrompa|suspenda", r"anuncios?|campanhas?|conjuntos?", r"prejuizo|deficit\w*|regra de corte|nao rentave\w*"),
    "liberar-acesso-produto": (r"libere|liberar|conceda", r"licencas?|acessos?|permissoes", r"aprovad\w*|elegibilidade|pagamento confirmado"),
    "consultar-metricas-grafana": (r"grafana", r"series|metricas|latencia|cpu|memoria|picos?|promql", r"puxe|consult\w*|busque|traga|investig\w*|extra\w*"),
    "configurar-gtm": (r"google tag manager|gtm", r"gatilhos?|tags?|camada de dados|data ?layer|conteiner|container", r"prepare|configur\w*|implement\w*|crie|defina"),
    "testar-capacidade-servidor": (r"k6|locust|jmeter|simultane\w*|concorrentes", r"servidor|vps|aplicacao|latencia", r"carga|aguenta|suporta|limite|teste|ensaio"),
    "preparar-ambiente-dev": (r"ambiente de desenvolvimento|ambiente local|rodar localmente", r"clon\w*|repositorio|dependencias|setup", r"prepare|configure|acerte|organize|mont\w*"),
    "apurar-receita-diaria": (r"receita|faturamento|vendas", r"ontem|hoje|dia|diari\w*|domingo|segunda|terca|quarta|quinta|sexta|sabado", r"apur\w*|some|totalize|feche|quanto entrou"),
    "recuperar-pagamento-pendente": (r"pix|boleto|pagamento|cobranca", r"expir\w*|pendente|vencid\w*|recusad\w*", r"concluir|finalizar|terminar|retomar|recuper\w*"),
    "identificar-oportunidades-receita": (r"oportunidades? de receita|novas fontes de receita|receita adicional", r"quais|qual|prioriz\w*|identifi\w*|avalie|potencial"),
    "identificar-oportunidade-produto": (r"hipotese de produto|oportunidade de produto|necessidade nao atendida", r"relatos?|entrevistas?|tecnicos?|usuarios?|clientes?|problema"),
    "triar-caixa-omnichannel": (r"fila unica|caixa (?:de entrada|unificada)|omnichannel", r"mensagens|comentarios|conversas|chamados", r"separe|priorize|classifique|triagem|distribua"),
    "conectar-facebook-messenger": (r"messenger", r"facebook|pagina", r"vincul\w*|conect\w*|integr\w*|autorize"),
    "validar-elegibilidade-contato": (r"quem pode|quem podemos|podem receber|elegiveis", r"whatsapp|e ?mail|campanha|convite|oferta", r"contatos?|lista|base|clientes?|compradores"),
    "personalizar-jornada-conversao": (r"personaliz\w*|adapte", r"caminho|jornada|fluxo", r"conversao|pagamento|compra|checkout"),
    "planejar-estrategia-de-influenciadores": (r"criadores|influenciador\w*|creators", r"planeje|estrategia|plano|selecione", r"verba|orcamento|parceria|divulgacao|alcance"),
    "monitorar-comentarios-youtube": (r"youtube", r"comentarios|perguntas", r"publico|respond\w*|duvidas|monitore|acompanhe"),
    "revisar-video-publicitario": (r"comercial|publicitario|anuncio", r"cortes|sincronia|legendas|audio", r"confira|revis\w*|avalie|procure"),
    "sincronizar-documentos": (r"word|docx", r"markdown|md", r"sincron\w*|acertar|conciliar|diverg\w*|versoes|preserv\w*"),
    "monitorar-custo-operacional-ia": (r"ia|llm|inferencias|tokens", r"gasto\w*|gastando|custos?|despesa\w*", r"por hora|por uso|por tarefa|por chamada|por cliente|unitario|operacional"),
    "avaliar-prontidao-aplicacao": (r"aplicacao|sistema|produto", r"pront[oa]|prontidao|go no go", r"lancamento|publico|producao|parecer|liberacao"),
}


@lru_cache(maxsize=1)
def compiled_cues():
    def group(pattern):
        return re.compile(r"\b(?:" + pattern + r")\b")
    rules = dict(DOMAIN_CUES)
    for slug, extra in RESULT_CUES.items():
        rules[slug] = (*rules.get(slug, ()), extra)
    return tuple((slug, tuple(tuple(group(p) for p in rule) for rule in groups))
                 for slug, groups in rules.items())


def domain_intent(text, options):
    """Exija evidências distintas. Em empate deixe o classificador normal decidir."""
    strengths = {}
    for slug, rules in compiled_cues():
        if slug not in options or slug in EXTERNAL_ROUTES:
            continue
        for rule in rules:
            positions = set()
            for pattern in rule:
                occurrence = pattern.search(text)
                if not occurrence:
                    break
                positions.add(occurrence.start())
            else:
                if len(positions) >= 2:
                    strengths[slug] = max(len(positions), strengths.get(slug, 0))
    if not strengths:
        return None
    best = max(strengths.values())
    matches = {slug for slug, score in strengths.items() if score == best}
    if len(matches) > 1:
        if "criar-lp-com-template-padrao" in matches:
            matches -= {"criar-landing-page", "atualizar-landing-page"}
        if re.search(r"\b(?:ja existe|ja roda|ja temos|vigente|reorganize|acrescente|atualize|reagende)\b", text):
            matches -= {m for m in matches if m.startswith("criar-") and
                        m.replace("criar-", "atualizar-", 1) in matches}
        # Separe o pedido de criação inicial dos verbos que descrevem o conteúdo.
        if re.search(r"\b(?:primeir[ao]|do zero|nunca tivemos)\b", text):
            matches -= {m for m in matches if m.startswith("atualizar-") and
                        m.replace("atualizar-", "criar-", 1) in matches}
        if "redesenhar-interface" in matches and "desenvolver-frontend" in matches:
            matches.discard("desenvolver-frontend")
        action = operation_family(text)
        narrowed = {slug for slug in matches if slug.partition("-")[0] in action}
        if narrowed:
            matches = narrowed
    return next(iter(matches)) if len(matches) == 1 else None


# Índice de pesquisa local por resultado. Os textos são descritores editoriais
# dos métodos públicos. Nenhuma consulta, conversa ou resposta entra no índice.
VOCABULARY = {
    "acompanhar-fluxo-de-caixa": "Feche o fluxo de caixa realizado, confira saldos por conta, entradas recebidas, pagamentos efetuados, movimento do período e diferenças para a previsão anterior.",
    "adaptar-conteudo-multicanal": "reaproveitar entrevista aprovada, transformar webinar em posts, desdobrar case para várias redes, adaptar mensagem por canal, formatos e públicos diferentes",
    "adaptar-video-para-plataformas": "redimensionar vídeo pronto, exportar versões vertical horizontal quadrada, ajustar enquadramento duração resolução proporção, adaptar arquivo para feed stories reels plataformas",
    "analisar-atendimento-gravado": "Ouça a gravação do suporte, avalie a ligação do atendente, escuta ativa, acolhimento, clareza, solução apresentada, encaminhamento e trechos do áudio.",
    "analisar-campanha-brevo": "conferir disparo Brevo, boletim enviado, quantos abriram a newsletter, taxa de abertura, link mais clicado, destinatários únicos, descadastros e rejeições",
    "analisar-campanha-de-influenciadores": "comparar influenciadores contratados, retorno das parcerias, resultado por criador, cupons usados, links rastreados, vendas atribuídas, entregas combinadas, cachês e estornos",
    "analisar-campanhas-google-ads": "entender resultados Google Ads, termos pesquisados, intenção de busca, campanhas de pesquisa Performance Max, custo por conversão, qualidade após clique",
    "analisar-campanhas-meta": "interpretar relatório Meta Ads, comparar conjuntos e anúncios, resultados Facebook Instagram por posicionamento, explicar queda no retorno, CPM alcance frequência",
    "analisar-concorrencia": "pesquisar concorrentes diretos, alternativas do mercado, comparar preços e propostas rivais, diferenciais competitivos, posicionamento, público mal atendido, decidir segmento",
    "analisar-criativo-video": "avaliar vídeo publicitário, primeiros segundos do anúncio, força do gancho, promessa clara, ritmo da edição, oferta convincente, chamada para comprar",
    "realizar-analise": "analisar esta reunião, investigar uma questão ou um gargalo, examinar evidências de uma conversa, registrar análise com insights, aprendizados e perguntas em aberto",
    "analisar-dados": "explorar tabela enviada, analisar planilha CSV, calcular indicadores, cruzar colunas, agrupar registros, encontrar padrões e desvios, interpretar dados fornecidos",
    "analisar-dados-ga4": "interpretar relatórios Google Analytics GA4, origem das visitas, canais de aquisição, sessões engajadas, páginas acessadas, caminho dos visitantes, eventos principais",
    "analisar-demonstracao-produto": "Avaliar gravação da demonstração do produto, clareza da demo, benefícios percebidos, dúvidas do público, funcionalidades mostradas e pontos de melhoria",
    "analisar-desempenho-vendedores": "comparar desempenho individual dos vendedores, produtividade por representante, carteira recebida, maturidade das oportunidades, taxa de fechamento, metas e capacidade comercial",
    "analisar-feedback-clientes": "Agrupar reclamações e comentários de usuários por tema, analisar relatos dos clientes, identificar causas de insatisfação, dificuldades recorrentes e sugestões",
    "analisar-funil": "descobrir onde perdemos clientes, gargalo do funil, passagem entre etapas, taxas de conversão, abandono, tempo até venda, oportunidades por coorte",
    "analisar-impactos-brain": "O que muda se alterarmos uma decisão do Brain, registros afetados, dependências, consequências, tarefas ligadas, efeitos em cadeia, documentos dependentes",
    "analisar-incidente-producao": "Sistema caiu em produção, indisponibilidade real, clientes afetados, falha generalizada, reconstruir linha do tempo, causa raiz, impacto, mitigação, pós-incidente",
    "analisar-insights-brain": "interpretar painel Insights do Brain, matriz de atividade, calendário de eventos, padrões recorrentes, tendências, lacunas de cobertura, recomendações ligadas aos nós",
    "analisar-jornada-gravada": "Assistir gravação de sessão do usuário, observar navegação real, localizar onde hesitou, travou ou abandonou o fluxo, evidências no vídeo",
    "analisar-ligacao-comercial": "revisar gravação de ligação comercial, ouvir conversa de vendas, transcrição da chamada, perguntas do vendedor, objeções do cliente, próximo passo combinado",
    "analisar-midia-multicanal": "comparar canais de mídia paga, reconciliar gastos Google e Meta, evitar dupla atribuição, vendas reais, mesma janela, qual canal trouxe clientes",
    "analisar-pitch-gravado": "Assista ao vídeo do pitch para investidores, avalie a apresentação gravada da startup, narrativa, proposta de valor, tração e clareza do pedido de investimento.",
    "analisar-retencao-por-coorte": "Comparar usuários por mês de cadastro, calcular quantos voltaram após sete dias, retenção por safra de entrada, retorno semanal e abandono",
    "analisar-retencao-video": "descobrir onde o público abandona o vídeo, queda de audiência por minuto, curva de retenção, trechos revistos, picos e saídas",
    "analisar-swot": "Monte matriz FOFA, identifique forças e fraquezas internas, oportunidades e ameaças externas, cruze fatores favoráveis e riscos na análise SWOT do negócio.",
    "analisar-treinamento-gravado": "Revise a aula gravada, didática do instrutor, sequência das explicações, pontos confusos, exercícios práticos, trilha de aprendizado e avaliação da capacitação.",
    "analisar-vendas": "explicar variação das vendas, faturamento caiu, comparar receita mensal, volume vendido, ticket médio, composição por produto, canal e carteira",
    "analisar-video-concorrente": "estudar vídeo da concorrência, destrinchar anúncio rival, argumentos usados, demonstração do produto, promessa do concorrente, referências para diferenciar nossa abordagem",
    "aplicar-effectuation": "Quero empreender mas ainda não sei com o quê, conduza oficina de Effectuation, recursos disponíveis, quem conheço, habilidades, perda aceitável e primeiros parceiros.",
    "aplicar-identidade-de-marca": "Adaptar material existente à identidade visual da marca, aplicar cores, tipografia e logotipo oficiais, padronizar peças conforme manual aprovado",
    "apoiar-decisao": "Ajude a escolher entre alternativas, compare opções usando critérios ponderados, riscos, benefícios, premissas e consequências, recomende qual caminho seguir com justificativa.",
    "apurar-receita-diaria": "Quanto vendemos ontem, feche o faturamento do dia, calcule receita líquida diária descontando estornos, separe vendas por produto, moeda e canal.",
    "atender-cliente-email": "Responda ao cliente por email, acompanhe a troca de mensagens do suporte, trate a reclamação recebida por correio eletrônico e confirme a solução.",
    "atender-cliente-whatsapp": "Atenda o cliente pelo WhatsApp oficial, continue a conversa recebida no zap, consulte o histórico do contato, oriente e resolva a solicitação.",
    "ativar-operacao-autonoma": "Ative o funcionamento autônomo recorrente da empresa, coloque os agentes para tocar o negócio sozinhos, rotinas automáticas de gestão com supervisão.",
    "atualizar-api-http": "Alterar endpoint existente, incluir campo na resposta, aceitar parâmetro novo, modificar rota HTTP preservando clientes antigos, compatibilidade do contrato REST",
    "atualizar-apresentacao-executiva": "Revise os slides existentes, ajuste o PowerPoint aprovado, troque números e gráficos no deck da diretoria, atualize o arquivo PPTX mantendo o visual.",
    "atualizar-automacao": "Altere o horário da rotina existente, sincronize o agendamento anterior, mude a frequência da automação configurada mantendo o estado pausado ou ativo.",
    "atualizar-brandbook": "Revisar manual de marca vigente, incorporar nova paleta e tipografia, sincronizar mudanças no Word e Markdown, regenerar PDFs interno e externo",
    "atualizar-brief-de-produto": "Ajustar briefing de produto existente, atualizar público e objetivo, corrigir critérios de aceite, refletir mudança de escopo no documento aprovado",
    "atualizar-calendario-editorial": "revisar calendário editorial existente, remanejar pautas aprovadas, trocar datas dos posts, atualizar programação mensal, incluir nova campanha na grade atual",
    "atualizar-conteudo-instagram": "ajustar post orgânico do Instagram já escrito, revisar legenda pronta, refazer carrossel existente, trocar abertura do Reel, preservar tom aprovado",
    "atualizar-conteudo-linkedin": "revisar publicação pronta do LinkedIn, melhorar post profissional existente, ajustar texto corporativo, reescrever primeira linha, atualizar dados do artigo aprovado",
    "atualizar-copy-anuncio-meta": "reescrever anúncio atual do Facebook, melhorar texto patrocinado Instagram, trocar título da campanha Meta Ads, revisar descrição e chamada existente",
    "atualizar-copy-conteudo": "revisar texto editorial existente, melhorar rascunho de conteúdo, encurtar introdução, reescrever artigo pronto, ajustar linguagem e preservar mensagem aprovada",
    "atualizar-copy-site": "reescrever texto atual do site, melhorar título da página inicial, ajustar chamada do botão, revisar copy da landing page existente",
    "atualizar-criativo-anuncio-instagram": "Alterar arte existente do anúncio patrocinado no Instagram, mudar composição visual, trocar imagem do criativo, adaptar peça aprovada para stories",
    "atualizar-dependencias": "Subir versões das bibliotecas, atualizar pacotes desatualizados, dependências obsoletas, upgrade do framework, compatibilidade entre versões, gerenciador de pacotes, lockfile",
    "atualizar-documento": "Edite o documento existente, incorpore alterações no arquivo aprovado, corrija a versão atual do texto, ajuste as seções preservando formato e conteúdo.",
    "atualizar-ensaio-fotografico": "Revisar ensaio fotográfico existente, substituir fotos da campanha, corrigir série de retratos, preservar iluminação e direção visual do conjunto aprovado",
    "atualizar-estrategia-de-growth": "revisar estratégia de crescimento vigente, repensar canais prioritários, atualizar hipóteses de aquisição, recalibrar retenção e expansão, ajustar direcionamento de growth",
    "atualizar-guia-de-arquitetura": "Corrigir documentação de arquitetura vigente, registrar mudanças nas camadas, atualizar diagramas existentes e decisões técnicas após reorganização dos serviços",
    "atualizar-guia-de-design": "Atualizar documentação de design de produto, rever princípios de interação, incorporar novas jornadas e regras de acessibilidade ao guia vigente",
    "atualizar-guia-de-design-system": "Revisar manual de componentes existente, incluir tokens novos no guia do design system, corrigir estados e variantes da biblioteca visual",
    "atualizar-guia-de-stack": "Revisar guia da stack atual, substituir tecnologias antigas, registrar versões novas das ferramentas, corrigir inventário técnico depois da migração",
    "atualizar-imagem": "Editar foto enviada, retirar objeto da imagem, substituir fundo, corrigir iluminação, mudar enquadramento, preservar aparência original e detalhes da referência",
    "atualizar-landing-page": "Ajustar página de captura existente, modificar LP publicada, trocar seção, deslocar formulário, mudar chamada para ação, página de destino atual",
    "atualizar-manual-de-operacoes": "Revise o manual operacional vigente, inclua novos procedimentos, substitua regras antigas, atualize o guia de rotinas da equipe preservando capítulos aprovados.",
    "atualizar-matriz-de-governanca": "Revise a matriz de governança vigente, atualize limites de aprovação, altere alçadas existentes, responsáveis e regras de escalonamento mantendo decisões aprovadas.",
    "atualizar-mcp-local": "Estender servidor MCP local existente, adicionar ferramenta, alterar parâmetros de chamada, corrigir integração stdio já instalada nesta máquina",
    "atualizar-memoria-empresa": "Atualize um dado já registrado da empresa, substitua a informação desatualizada na memória, corrija o material vigente, localize foto ou relatório anterior.",
    "atualizar-plano-anual-growth": "replanejar ano de growth, revisar metas anuais existentes, redistribuir iniciativas entre trimestres, atualizar projeções mensais, ajustar prioridades do próximo semestre",
    "atualizar-plano-cro": "revisar programa CRO existente, reordenar hipóteses de conversão, atualizar fila de otimizações, recalibrar prioridade dos testes do funil e site",
    "atualizar-plano-de-analise": "ajustar plano analítico existente, revisar perguntas de pesquisa, substituir fonte de dados, corrigir recortes e indicadores, atualizar metodologia já definida",
    "atualizar-plano-de-marketing": "reformular plano de marketing vigente, ajustar canais e campanhas previstos, revisar calendário promocional, atualizar verba e públicos do planejamento atual",
    "atualizar-plano-de-vendas": "revisar plano comercial atual, recalibrar cotas de vendas, adequar metas à equipe disponível, redistribuir carteiras, corrigir projeções e cobertura comercial",
    "atualizar-plano-testes-ab": "revisar desenho de teste A/B existente, alterar duração prevista, recalcular amostra, ajustar hipótese, critério de parada e métrica principal",
    "atualizar-plataforma-de-marca": "Revisar posicionamento atual da marca, ajustar promessa e propósito, redefinir diferenciais para novo público, incorporar decisões à plataforma estratégica existente",
    "atualizar-playbook-de-vendas": "modernizar manual de vendas existente, corrigir playbook comercial atual, incorporar novas objeções, atualizar regras de abordagem e exemplos para vendedores",
    "atualizar-plugin": "Alterar manifesto existente, incluir componentes, atualizar pacote portátil de plugin, corrigir versão preservando identificador, compatibilidade e instalação anterior",
    "atualizar-plugins-usados": "Registrar plugins usados pela equipe, recomendar extensões, consultar relação de integrações adotadas, documentar uso confirmado no repositório, atualizar lista compartilhada",
    "atualizar-previsao-receita": "Recalcule a previsão comercial existente, revise o forecast de faturamento aprovado com oportunidades perdidas, novas vendas, mudanças de prazo e premissas atualizadas.",
    "atualizar-processo-receita-previsivel": "revisar máquina de receita previsível, ajustar divisão atual entre prospecção e fechamento, corrigir passagem SDR vendedor, atualizar cadências outbound existentes",
    "atualizar-relatorio": "Atualize o relatório mensal existente, acrescente os indicadores recentes, substitua dados do período anterior, revise conclusões e gráficos mantendo a estrutura aprovada.",
    "atualizar-roteiro-comercial": "melhorar roteiro comercial pronto, reescrever abordagem de ligação existente, ajustar abertura e encerramento da conversa, atualizar falas da demonstração",
    "atualizar-roteiro-spin-selling": "revisar roteiro SPIN existente, reformular perguntas de descoberta, aprofundar implicações do problema, ajustar sequência de diagnóstico e necessidade de solução",
    "atualizar-skill": "Ajuste uma skill existente, altere instruções do método portátil, melhore a descrição de descoberta, revise SKILL.md e preserve integrações atuais.",
    "auditar-arquitetura-projeto": "Confrontar arquitetura planejada com código real, verificar separação de camadas, responsabilidades misturadas, dependências circulares, desvios estruturais, componentes acoplados",
    "auditar-automacoes": "Inventariar automações ativas, conferir rotinas em funcionamento, gatilhos duplicados, tarefas agendadas quebradas, integrações silenciosas, execuções repetidas, responsáveis e falhas",
    "auditar-cobertura-grafana": "Quais serviços estão sem monitoramento no Grafana, lacunas de observabilidade, painéis incompletos, métricas ausentes, comparar backend com alertas existentes",
    "auditar-fronteiras-dados": "Quem realmente lê ou grava cada tabela, acesso cruzado entre produtos, bancos compartilhados, permissões entre schemas, fronteiras violadas, gravações indevidas",
    "auditar-orquestracao-agentes": "Confira quais agentes foram chamados nesta conversa, verifique delegações, subagentes acionados, diretoria responsável, rota prevista, retornos dos especialistas e desvios de orquestração.",
    "auditar-preenchimento-crm": "verificar preenchimento do CRM, campos obrigatórios vazios, registros incompletos, atraso dos vendedores, negócios sem próxima ação, falhas de cadastro por etapa",
    "auditar-processo-gravado": "Compare o vídeo da execução com o procedimento oficial, confira se seguiram o POP, localize etapas puladas, desvios e controles ausentes do checklist.",
    "auditar-resultado-operacao-autonoma": "Analise o que a operação autônoma fez, resultados das rotinas, decisões automáticas, custos, falhas, intervenções necessárias e resumo do painel administrativo.",
    "auditar-seguranca-repositorio": "Verificar riscos no repositório, segredos expostos, credenciais versionadas, bibliotecas vulneráveis, configuração insegura de arquivos, revisão preventiva de código fonte",
    "auditar-seo": "Site não aparece no Google, visibilidade orgânica, rastreamento, indexação, resultados de busca, títulos duplicados, sitemap, metadados, diagnóstico SEO técnico",
    "auditar-sobreposicao-skills": "Descubra quais skills competem pelos mesmos pedidos, métodos redundantes, descrições parecidas, conflito de intenção, sobreposição no catálogo e ambiguidade na escolha.",
    "auditar-tokens-instrucoes": "Meça quantos tokens consomem as instruções, estime peso dos guias e regras, compare versões de prompts, trechos repetidos e economia de leitura.",
    "avaliar-apresentacao-comercial": "avaliar apresentação comercial gravada, revisar pitch de vendas, sequência dos slides, clareza da fala, reação do comprador durante a demonstração",
    "avaliar-prontidao-aplicacao": "Aplicação aguenta entrar em produção, avaliar prontidão operacional antes do lançamento, critérios de liberação, bloqueios, estabilidade, recuperação e suporte",
    "avaliar-qualidade-conversa": "Dê uma nota ao diálogo transcrito, avalie a conversa comercial ou de suporte, abordagem, empatia, clareza, resolução e exemplos de respostas melhores.",
    "avaliar-qualidade-ia": "Compare respostas de modelos, prompts e agentes de inteligência artificial, taxa de acerto, alucinações, erros críticos, precisão, custo por resposta e latência.",
    "avaliar-rentabilidade-operacao": "Avalie se vale a pena manter essa operação, veja se a unidade dá lucro, compare rentabilidade, custos fixos, alternativas de expansão, redução ou encerramento.",
    "avaliar-saude-da-conta": "Identifique risco de perder o cliente, sinais de cancelamento, baixa adoção, uso em queda, renovação próxima, churn, health score e plano de retenção.",
    "avaliar-viabilidade-promocao": "Simule se a promoção compensa, calcule desconto máximo sustentável, limite do cupom, vendas extras necessárias para manter lucro e preservar a margem.",
    "calcular-cac-ltv": "calcular CAC e LTV, quanto custa conquistar cliente, valor ao longo da vida, margem acumulada, relação entre aquisição e retorno",
    "calcular-cpl-cpo-cpv": "calcular CPL CPO CPV, investimento dividido por volume, custo por lead captado, oportunidade gerada ou venda fechada em cada etapa",
    "calcular-lucro-por-canal": "Descubra qual canal de vendas deixa mais dinheiro, calcule lucro líquido por origem, rentabilidade de cada marketplace, descontando comissões e custos atribuídos.",
    "calcular-margem-contribuicao": "Quanto sobra por venda, calcule margem de contribuição unitária, preço líquido menos custos variáveis, impostos, comissões e despesas antes e depois da aquisição.",
    "calcular-roas-equilibrio": "Qual retorno mínimo dos anúncios para empatar, calcule ROAS de equilíbrio, CAC máximo, quanto pagar por cliente sem prejuízo com mídia.",
    "checar-deploy-producao": "Já publiquei, confirmar versão no ar, conferir se deploy chegou em produção, teste rápido após publicação, endereço público, revisão servida",
    "checar-disponibilidade-kuma": "Verificar no Uptime Kuma quais monitores estão fora do ar, serviços indisponíveis, alertas recentes, tempo de resposta, histórico de quedas",
    "checar-pixel-meta": "Auditar instalação do Pixel da Meta, conferir disparo do evento de compra no Facebook, verificar valor e moeda, parâmetros incorretos",
    "checar-tagueamento-ga4": "auditar tags do Analytics, GA4 não registra eventos, conferir disparos no DebugView, propriedade errada, consentimento bloqueando coleta, parâmetros ausentes",
    "checkup-infra": "Avaliar instalação da infraestrutura, checkup VPS única ou par ativo reserva, nota de segurança, diagnóstico geral, pontuar saúde dos servidores",
    "comparar-campanhas-chatgpt-ads": "comparar resultados no ChatGPT Ads Manager, campanhas com poucos cliques, gasto concentrado, custo por clique, eficiência dos anúncios no mesmo período",
    "comparar-fontes-brain": "Confrontar documentos do Brain, identificar divergências entre registros, fontes contraditórias, qual versão está vigente, inconsistências entre memória e decisão",
    "compor-musica-suno": "criar jingle com Suno, compor trilha original da campanha, letra em português, refrão marcante, música instrumental, versões para escolher",
    "conciliar-faturas-stripe": "Liste faturas abertas na Stripe, separe vencidas, pagas e a vencer por cliente e moeda, cruze invoices com pagamentos registrados e aponte divergências.",
    "conciliar-movimentacoes-financeiras": "Bata o extrato bancário com lançamentos internos, concilie repasses, contas a pagar e receber, taxas descontadas, pagamentos parciais e movimentos sem vínculo.",
    "conduzir-chamado-ate-resolucao": "Acompanhe o ticket aberto até fechar, identifique responsável pelo incidente, próximos passos, evidência de recuperação e confirmação do cliente antes do encerramento.",
    "conduzir-implantacao-de-servico": "Organize a entrada de um novo cliente, kickoff do contrato fechado, plano de implantação do serviço vendido, cronograma, marcos, aceite e passagem para CS.",
    "conduzir-venda-consultiva": "conduzir negociação consultiva, entender necessidade do comprador, orientar conversa em andamento, relacionar solução ao problema, combinar próximo passo com cliente",
    "conectar-asaas": "Configure integração com Asaas, confira acesso à conta, valide credenciais da API em sandbox, consulte cobranças de teste e verifique conexão do provedor.",
    "conectar-crm": "Integrar conta do CRM ao projeto, autorizar acesso à carteira comercial, testar leitura dos negócios, conexão com funil e contatos",
    "conectar-email": "Vincular caixa postal, integrar correio eletrônico, autorizar consulta da caixa de entrada, conectar Gmail ou Outlook, testar acesso às mensagens",
    "conectar-facebook-messenger": "Habilitar atendimento pelo Messenger de página do Facebook, conectar mensagens privadas, autorizar aplicativo, testar recebimento de conversas da página",
    "conectar-ga4": "conectar conta Google Analytics, vincular propriedade GA4, testar acesso de leitura, conferir permissões do conector, verificar se retorna dados",
    "conectar-google-ads": "conectar conta Google Ads pela API, testar acesso MCP, vínculo com conta administradora MCC, permissões do anunciante, consultar relatório autorizado",
    "conectar-hotmart": "Vincular conta Hotmart ao projeto, integrar plataforma de cursos, autorizar consulta de produtos digitais, testar acesso às vendas de infoprodutos",
    "conectar-instagram": "Vincular perfil profissional do Instagram, conta comercial ou criador, autorizar acesso às mídias, testar conexão com perfil empresarial",
    "conectar-meta-ads": "integrar conta de anúncios Meta, conectar Marketing API ou MCP, listar contas acessíveis, testar permissões do gerenciador e leitura de campanhas",
    "conectar-servico-api-mcp": "Ligar serviço externo ao agente, autorizar acesso via API ou conector MCP, configurar credenciais de integração disponível, testar primeira consulta",
    "conectar-stripe": "Conecte a conta Stripe ao sistema, valide integração e permissões da API, confira ambiente de testes para checkout, cobranças e assinaturas.",
    "conectar-whatsapp-cloud-api": "Ativar conexão oficial do WhatsApp Business pela Cloud API, vincular número comercial, registrar webhook, verificar recebimento de mensagens, WABA",
    "conectar-youtube": "Associar canal do YouTube à equipe, conceder acesso ao canal, configurar autorização Google, testar consulta dos vídeos publicados",
    "conferir-rota-worker-cloudflare": "Descobrir qual Worker da Cloudflare atende esta URL, conferir rota por caminho, domínio associado, endereço respondendo pelo serviço errado",
    "configurar-acesso-grafana": "Permitir que agente consulte Grafana, configurar conta de serviço, credencial de leitura, acesso restrito aos painéis e fontes de dados",
    "configurar-autonomia-agentes": "Defina até onde cada agente pode decidir sozinho, restrições por cargo e área, autonomia dos especialistas, ações permitidas e aprovação humana obrigatória.",
    "configurar-bull-board": "Montar painel Bull Board para filas BullMQ, visualizar processamento Redis, tentativas pendentes, trabalhos travados, falhas definitivas, interface de acompanhamento",
    "configurar-central-omnichannel": "Monte uma central integrada de atendimento, conecte canais de mensagens, contas e caixas de entrada, confira conectores disponíveis, permissões e testes por canal.",
    "configurar-dominios-da-stack": "Vincular domínios próprios aos serviços da stack, configurar subdomínios, endereços públicos da aplicação, roteamento de entrada, proxy reverso e certificados",
    "configurar-ga4": "implementar eventos no GA4, configurar Google Analytics no site, enviar parâmetros personalizados, medir clique no botão, marcar conversão como evento principal",
    "configurar-github": "Conectar pasta local ao repositório vazio do GitHub, configurar Git pela primeira vez, clonar projeto, conferir origem remota e identidade",
    "configurar-google-ads-mcp-no-chatgpt": "instalar Google Ads no ChatGPT Work usando Sites, cadastrar plugin MCP privado, autenticar pelo navegador, autorizar OAuth Google e testar integração",
    "configurar-gtm": "preparar contêiner Google Tag Manager, revisar arquivo exportado GTM, configurar camada de dados dataLayer, variáveis, gatilhos, acionadores e regras de consentimento",
    "configurar-kommo-pelo-navegador": "Ajustar Kommo pela interface web, abrir painel no navegador, configurar etapas do funil comercial, campos personalizados e automações visuais",
    "configurar-meta-ads-mcp-no-chatgpt": "instalar MCP Meta Ads Gestão no ChatGPT Work ou Dot, cadastrar servidor de anúncios pelo navegador, retomar conexão na aba autenticada",
    "configurar-supabase-por-ambiente": "Separar projetos Supabase de desenvolvimento, homologação e produção, usar URLs e chaves distintas, evitar apontar ambiente de teste para base real",
    "confirmar-pagamento": "Confira se o cliente pagou de verdade, consulte o provedor, confirme quitação da cobrança, Pix recebido, valor e pedido correspondente antes da entrega.",
    "consolidar-aprendizado-experimento": "documentar aprendizado do experimento, registrar conclusão reutilizável, guardar hipótese e resultado, condições de validade, limites para repetir o teste",
    "consultar-documentacao-tecnica": "Conferir documentação oficial, pesquisar manual de referência, verificar comportamento da biblioteca nesta versão, notas de lançamento, recurso descontinuado, fonte técnica",
    "consultar-metricas-grafana": "Consultar Grafana por intervalo, puxar série histórica, uso de CPU e memória ontem, gráficos de latência, requisições e erros do servidor",
    "consultar-status-template-whatsapp": "Verifique se a Meta aprovou o modelo de mensagem do WhatsApp, consulte situação do template, rejeição, pausa, motivo e mudança de categoria.",
    "controlar-frequencia-contato": "impedir mensagens excessivas ao mesmo contato, limitar frequência entre canais, intervalo mínimo, evitar sobreposição WhatsApp e email, respeitar período de descanso",
    "coordenar-movimentacao-de-pessoas": "Organize entrada ou saída de funcionário, admissão, transferência interna, promoção, mudança de cargo, desligamento de colaborador, transição de responsabilidades e acessos de RH.",
    "coordenar-trabalho": "Organize trabalho entre áreas, retome uma tarefa pelo identificador, coordene várias entregas, prepare PRD ou especificação, planeje execução longa em modo persistente.",
    "corrigir-codificacao-texto": "Conserte letras estranhas no arquivo, acentos quebrados, caracteres ilegíveis, cedilha corrompida, texto embaralhado, problemas de codificação, mojibake, BOM e conversão para UTF-8.",
    "corrigir-conteudo-brain": "Confira informação incorreta no Brain, encontre a fonte válida, repare inconsistência factual na memória, ajuste referências quebradas preservando o registro original.",
    "criar-api-http": "Expor recurso novo por API REST, criar primeiro endpoint HTTP, implementar rotas de cadastro e consulta, definir respostas, validação e erros",
    "criar-apresentacao-executiva": "Monte uma apresentação nova para diretoria, transforme o conteúdo em slides executivos, crie PowerPoint, deck de resultados em PPTX seguindo modelo visual.",
    "criar-automacao": "Automatize uma atividade repetitiva, crie uma rotina agendada no Codex, execute periodicamente um processo manual com gatilho, frequência e resultado definidos.",
    "criar-automacao-boas-vindas": "Montar fluxo automático de boas-vindas após cadastro, receber novos usuários, enviar primeira mensagem, orientar primeiros passos e estimular ativação",
    "criar-automacao-carrinho-abandonado": "Recuperar compras interrompidas, sequência automática de lembretes para quem colocou produto no carrinho e saiu sem pagar, parar após conversão",
    "criar-automacao-comentario-conversao": "Quem comentar palavra-chave recebe mensagem automática no privado, resposta ao comentário com link, enviar direct, transformar interação em lead",
    "criar-automacao-pos-compra": "Monte sequência automática depois da compra, boas vindas ao comprador, confirmação do pedido, primeiros passos, orientações de acesso e ativação até o primeiro resultado.",
    "criar-automacao-reativacao": "Crie fluxo para trazer clientes inativos de volta, régua automática de reengajamento, contatos sem interação, compradores parados e mensagens de retorno.",
    "criar-brandbook": "Criar primeiro manual da marca, reunir identidade visual e verbal, regras de uso do logotipo, paleta, tipografia, tom de voz e aplicações",
    "criar-brief-de-produto": "Escrever briefing de produto do zero, descrever público, problema, objetivo e escopo da nova funcionalidade, critérios de aceite para desenvolvimento",
    "criar-calendario-editorial": "montar calendário editorial do zero, planejar pautas semanais, organizar datas de postagem, formatos por rede, temas do mês e responsáveis",
    "criar-campanha-chatgpt-ads": "montar nova campanha no ChatGPT Ads Manager, preparar grupo de anúncios, definir audiência, orçamento, mensagem patrocinada e página de destino",
    "criar-campanha-email-marketing": "criar campanha de email marketing no Brevo, montar newsletter, escrever assunto e prévia, selecionar lista de destinatários, enviar mensagem de teste",
    "criar-campanha-google-ads": "montar nova campanha Google Ads pausada, criar grupos de anúncios de pesquisa, Display ou Performance Max, definir palavras negativas e orçamento",
    "criar-campanha-meta-ads": "criar campanha pausada no gerenciador Meta Ads, montar conjuntos de anúncios Facebook Instagram, definir objetivo, público, verba, posicionamentos e peças",
    "criar-conteudo-facebook": "escrever post orgânico para página do Facebook, criar publicação que gere conversa, contar história, convidar seguidores a comentar e compartilhar",
    "criar-conteudo-instagram": "criar post orgânico Instagram, escrever legenda nova, montar carrossel slide por slide, ideia para Reel, preparar sequência de stories",
    "criar-conteudo-linkedin": "escrever post novo para LinkedIn, transformar experiência profissional em publicação, artigo de liderança, carrossel corporativo para perfil pessoal ou empresa",
    "criar-conteudo-tiktok": "criar conteúdo nativo TikTok, ideia de vídeo vertical, explorar tendência, abertura rápida, linguagem espontânea, descoberta na página Para Você",
    "criar-conteudo-youtube": "criar pauta YouTube, planejar conteúdo do canal, escolher tema do próximo vídeo, promessa ao espectador, ideia para Short ou episódio",
    "criar-copy-anuncio-meta": "escrever textos para anúncios patrocinados Meta Ads, variações de título, descrição e texto principal, chamadas para Facebook e Instagram",
    "criar-copy-conteudo": "redigir conteúdo original a partir de tema, escrever artigo informativo, desenvolver texto editorial, introdução atraente, linguagem adequada ao leitor",
    "criar-copy-site": "escrever textos do site do zero, criar copy para landing page, título principal, benefícios e botões por seção, layout aprovado",
    "criar-criativo-anuncio-instagram": "Criar arte inédita para anúncio no Instagram, peça visual patrocinada para feed e stories, composição de imagem e chamada para ação",
    "criar-documento": "Transforme estas anotações em um documento novo, redija uma primeira versão formal a partir do briefing, prepare arquivo editável com seções organizadas.",
    "criar-ensaio-fotografico": "Produzir ensaio de fotos para marca, nova série fotográfica coerente, definir cenários, poses, iluminação, enquadramentos e direção de arte",
    "criar-estrategia-de-growth": "desenhar estratégia de growth inicial, definir como crescer, escolher alavancas de aquisição, ativação, retenção e expansão, priorizar canais de crescimento",
    "criar-guia-de-arquitetura": "Escrever primeiro documento de arquitetura do sistema, registrar camadas, fronteiras técnicas, responsabilidades dos componentes, fluxos e decisões estruturais",
    "criar-guia-de-design": "Documentar princípios de design de produto, primeiro guia de interação, padrões de navegação, acessibilidade, jornadas e regras de experiência do usuário",
    "criar-guia-de-design-system": "Criar documentação do design system, escrever manual de componentes, registrar tokens, variantes, estados dos botões, regras de uso da biblioteca visual",
    "criar-guia-de-stack": "Documentar tecnologias adotadas do zero, inventariar linguagens e frameworks, montar guia da stack, dependências principais, ferramentas e versões utilizadas",
    "criar-ia-gestora-de-marca": "Criar assistente de inteligência artificial guardiã da marca, personagem com avatar, orientar equipe, revisar materiais com base no brandbook e arquétipos",
    "criar-imagem": "Gerar imagem inédita a partir da descrição, criar ilustração, fotografia realista ou cena visual do zero, composição, estilo e enquadramento",
    "criar-imagem-produto-higgsfield": "Produzir fotografia de produto no Higgsfield, gerar imagem comercial da embalagem, cenário de estúdio, iluminação e fidelidade ao item de referência",
    "criar-kit-de-marca": "Montar kit da identidade visual, pacote de arquivos da marca para equipe, versões do logo, paleta de cores, fontes e ativos gráficos",
    "criar-landing-page": "Construir página de captura nova, montar LP para campanha, criar página de destino com oferta, formulário e botão de conversão",
    "criar-lp-com-template-padrao": "Criar landing page usando template aprovado, reaproveitar modelo padrão de LP, seguir estrutura oficial da empresa para página de campanha",
    "criar-manual-de-operacoes": "Crie do zero o manual operacional da equipe, reúna procedimentos, padrões de trabalho, responsabilidades, controles e exceções num guia de operações.",
    "criar-matriz-de-governanca": "Defina quem pode aprovar o quê, monte a primeira matriz de responsabilidades e alçadas por valor, decisões, responsáveis, limites e fluxo de aprovação.",
    "criar-mcp-local": "Transformar script em ferramenta MCP local, criar servidor stdio nesta máquina, expor operação local ao Codex, descoberta e chamada de ferramentas",
    "criar-mcp-plugin-openai": "Criar MCP exclusivo de suporte do plugin ZAIP no diretório OpenAI, canal de erro com ferramenta única para reportar falha crítica",
    "criar-mcp-remoto": "Criar servidor MCP remoto acessível por HTTPS, disponibilizar ferramentas configuráveis pela internet, endpoint compartilhado, Streamable HTTP e autenticação",
    "criar-memoria-empresa": "Guarde pela primeira vez um fato permanente aprovado da empresa, crie memória institucional, registre informação duradoura para consulta em futuras conversas.",
    "criar-mockups-de-marca": "Simular como fica o logotipo aplicado em camisetas, papelaria, embalagens, sacolas e fachada, criar mockups realistas com a identidade visual",
    "criar-modulo": "Criar módulo novo dentro do sistema, adicionar unidade independente com responsabilidade definida, interface pública, organização inicial de pastas e contratos",
    "criar-oferta-irresistivel": "montar oferta irresistível, avaliar proposta de valor Hormozi, aumentar desejo e confiança, reduzir esforço percebido, empilhar bônus, garantia e promessa",
    "criar-plano-anual-growth": "montar plano anual de crescimento, desdobrar metas de growth em quatro trimestres, iniciativas mensais, orçamento e responsáveis para doze meses",
    "criar-plano-cro": "estruturar programa de otimização de conversão CRO, levantar hipóteses de melhoria do funil, priorizar experimentos no site, definir métricas de sucesso",
    "criar-plano-de-analise": "elaborar plano de análise dos dados, definir perguntas investigativas, fontes necessárias, dimensões, indicadores, períodos comparáveis, recortes e método de cálculo",
    "criar-plano-de-marketing": "elaborar primeiro plano de marketing, definir público alvo, posicionamento, canais de divulgação, ações promocionais, cronograma de campanhas, orçamento e indicadores",
    "criar-plano-de-vendas": "montar plano de vendas, transformar meta comercial em cotas por vendedor, estimar equipe necessária, dimensionar carteira e cobertura do funil",
    "criar-plano-testes-ab": "planejar teste A/B antes de rodar, formular hipótese, dimensionar amostra, distribuir participantes, definir métrica principal, duração e regra de decisão",
    "criar-plataforma-de-marca": "Construir estratégia de marca do zero, definir posicionamento, propósito, valores, personalidade, promessa central, diferenciais e público prioritário",
    "criar-playbook-de-vendas": "criar playbook comercial, montar manual de vendas para treinar equipe, documentar etapas, argumentos, respostas a objeções, abordagens e boas práticas",
    "criar-plugin": "Construir plugin portátil do zero, reunir skills e ferramentas em extensão reutilizável, gerar manifesto, pacote instalável e estrutura de distribuição",
    "criar-plugin-kommo-crm": "Montar plugin privado Kommo CRM com API v4, integrar ChatGPT Work ou Codex via ChatGPT Sites, acesso aos negócios comerciais",
    "criar-plugin-zaip": "Empacotar novo plugin da ZAIP para diretório da OpenAI, seguir padrão institucional, incluir skills locais, identidade visual, submissão e testes",
    "criar-previsao-receita": "Projete quanto vamos faturar nos próximos meses, monte cenários de receita comercial a partir das oportunidades abertas, probabilidade de fechamento e ciclo de vendas.",
    "criar-processo-receita-previsivel": "implantar modelo receita previsível, separar prospecção outbound de fechamento, especializar SDR e executivo, definir cadências e critérios de passagem",
    "criar-programa-indicacao": "criar programa de indicação entre clientes, campanha indique um amigo, definir recompensas, códigos individuais, links rastreáveis, elegibilidade e regras antifraude",
    "criar-promocao-comercial": "montar promoção comercial por tempo limitado, definir desconto máximo, cupom, validade, condições de participação, estoque e limite de margem",
    "criar-relatorio": "Monte um relatório executivo de resultados, consolide o desempenho do período em indicadores, principais achados, conclusões, recomendações e próximos passos para gestão.",
    "criar-roteiro-comercial": "escrever roteiro de conversa comercial, montar script para primeira ligação, preparar falas de abordagem, perguntas de descoberta e fechamento da reunião",
    "criar-roteiro-spin-selling": "criar roteiro de diagnóstico SPIN Selling, formular perguntas de situação problema implicação e necessidade, explorar consequências e benefícios esperados pelo comprador",
    "criar-roteiro-video-curto": "criar roteiro de vídeo curto, escrever falas para Reel ou Short, gancho inicial, cenas rápidas, uma ideia em poucos segundos",
    "criar-roteiro-video-longo": "roteirizar vídeo longo, estruturar episódio completo, desenvolver narrativa por capítulos, escrever falas do apresentador, transições, demonstração detalhada e encerramento",
    "criar-sequencia-nutricao": "criar régua de nutrição de leads, sequência educativa de emails, aquecer contatos até a oferta, intervalos, gatilhos e conteúdos progressivos",
    "criar-skill": "Transforme uma rotina repetida em uma skill reutilizável, crie método portátil para agentes, escreva SKILL.md com instruções, exemplos e descrição de descoberta.",
    "criar-storyboard-video": "Planejar vídeo quadro a quadro, montar sequência visual das cenas, descrever enquadramento, movimento de câmera, transições e duração de cada plano",
    "criar-template-whatsapp": "Escreva um novo modelo de mensagem para WhatsApp Business, prepare template com variáveis, botões, exemplos de preenchimento e categoria de utilidade ou marketing.",
    "criar-thumbnail-youtube": "criar thumbnail para YouTube, desenhar capa de vídeo, miniatura legível no celular, composição visual, contraste, imagem principal e texto curto",
    "criar-variacao-oferta": "propor segunda versão da oferta atual, variar bônus ou garantia, alternativa de preço ou pacote, manter comparação com proposta original",
    "cruzar-vendas-competencia-e-caixa": "Compare o que foi vendido, receita reconhecida por competência e dinheiro recebido em caixa, identifique diferenças por pedido, parcelas vencidas e repasses pendentes.",
    "definir-cache": "Evitar consultas repetidas, decidir o que guardar temporariamente, tempo de validade, estratégia de cache, expiração TTL, invalidação de dados antigos",
    "definir-marco-de-ativacao": "Quando considerar usuário ativado, escolher evento que comprova primeiro valor percebido, ação inicial significativa, critério de ativação e prazo esperado",
    "definir-metas-empresariais": "Transforme objetivos estratégicos da empresa em metas mensuráveis, indicadores de sucesso, valor alvo, prazo, fonte de dados e responsável pelo resultado.",
    "deploy-github": "Subir alterações para GitHub, publicar entrega no repositório remoto, fazer commit e push, enviar mudanças aprovadas, conferir branch publicada",
    "desdobrar-metas-semanais": "Quebre a meta mensal em objetivos semanais, distribua pelas semanas úteis, calcule quantas vendas, oportunidades e leads precisamos por semana em cada etapa.",
    "desenhar-arquitetura": "Propor desenho técnico da solução, escolher componentes, dividir responsabilidades entre serviços, definir comunicação, dependências e limites para nova funcionalidade",
    "desenvolver-alternativas-monetizacao": "Explorar novas fontes de receita, outras formas de ganhar dinheiro, modelos de cobrança, diversificar faturamento abaixo da meta, monetizar produto",
    "desenvolver-frontend": "Implementar tela no sistema, corrigir menu lateral, ajustar botão, alinhamento CSS, interface responsiva no celular, componentes visuais e estados de interação",
    "design-system-maker": "Extrair sistema de design de site público pela URL, reconstruir padrões visuais da página, gerar DESIGN.md ou diagnóstico em PDF",
    "detectar-fadiga-criativos": "detectar desgaste do anúncio, público cansou da mesma peça, frequência subiu e cliques caíram, saturação criativa, hora de trocar material",
    "diagnosticar-cobranca-e-acesso": "Cliente pagou mas continua sem acesso, curso bloqueado mesmo após cobrança confirmada, investigue falha na liberação cruzando fatura, assinatura, pagamento e matrícula.",
    "diagnosticar-performance-aplicacao": "Investigar por que sistema ficou lento, requisições demoram segundos, localizar gargalo da API, latência elevada, demora no processamento do backend",
    "diagnosticar-saude-supabase": "Verificar saúde do projeto Supabase, diagnosticar conexões esgotadas, consultas lentas no Postgres, uso de recursos, instabilidade e limites da base",
    "diagramar-brandbook": "Diagramar conteúdo já aprovado do manual de marca, organizar páginas, hierarquia tipográfica, acabamento editorial do brandbook e exportação em PDF",
    "distribuir-orcamento-departamentos": "Reparta a verba disponível entre áreas e departamentos, planeje rateio do orçamento por centro de custo, limites por equipe e reserva para imprevistos.",
    "documentar-api-swagger": "Gerar documentação interativa Swagger UI, especificação OpenAPI dos endpoints existentes, exemplos de respostas, contratos HTTP e parâmetros das rotas",
    "documentar-processo": "Transforme anotações em procedimento operacional padrão, descreva o passo a passo do trabalho, responsáveis, entradas, exceções, critérios de conclusão e checklist.",
    "documentar-processo-por-video": "Assista à gravação de tela e transforme a demonstração em tutorial escrito, documente cada clique do vídeo, passos, decisões e exceções do procedimento.",
    "editar-video-automaticamente": "editar vídeo automaticamente, montar gravações brutas, remover silêncios e erros, juntar cenas, inserir transições e trilha, exportar arquivo final",
    "elaborar-dre-gerencial": "Monte a demonstração de resultado do exercício, DRE gerencial mensal por competência, receita líquida, despesas operacionais, margens, lucro e diferenças em relação ao caixa.",
    "encontrar-horarios-google-calendar": "Cruze as agendas dos participantes no Google Calendar, ache horários livres em comum, proponha janelas de reunião considerando duração, conflitos e fuso horário.",
    "ensaiar-restauracao-da-stack": "Simular restauração completa da stack em ambiente isolado, recuperar backup de banco e arquivos, medir tempo de retorno, comprovar integridade",
    "entender-projeto": "Conhecer este repositório, explicar estrutura da pasta, preparar projeto para agentes, iniciar configuração local do ZAIP-AIOS, identificar stack e comandos",
    "escalar-campanhas-rentaveis": "aumentar investimento nas campanhas lucrativas, escalar anúncios vencedores, subir orçamento aos poucos, acompanhar retorno marginal, preservar rentabilidade durante expansão",
    "escrever-copy": "transformar mensagem em texto persuasivo, escrever copy de venda, convencer leitor a agir, destacar benefícios, quebrar objeções, chamada para ação",
    "especificar-tela-figma": "Detalhar tela do Figma para desenvolvimento, especificar medidas, estados, componentes e interações do frame, preparar passagem para implementação",
    "estimar-folego-e-necessidade-de-capital": "Quanto tempo dura nossa reserva, quantos meses de caixa restam, calcule runway, queima mensal, quando acaba o dinheiro e qual aporte de capital necessário.",
    "estruturar-vendas-crm": "estruturar pipeline de vendas no CRM, desenhar etapas e campos, qualificar oportunidades, definir roteiro de atendimento e encaminhamento ao vendedor",
    "executar-campanha-whatsapp": "disparar campanha de WhatsApp autorizada, enviar mensagens em lote pela API oficial, usar modelo aprovado, conferir consentimento e status por destinatário",
    "executar-ciclo-gestao-diario": "Faça a rodada diária da direção, abra o dia de gestão com números de ontem, indicadores, decisões prioritárias, responsáveis e impedimentos da operação.",
    "executar-followup-comercial": "retomar contato com cliente após proposta, fazer follow up comercial, negociação parada, prospect sumiu, cobrar retorno apresentando informação útil",
    "executar-qa-entrega": "Valide a entrega implementada, percorra o fluxo alterado, faça QA funcional, confira critérios de aceite, cenários de uso, resultados esperados e evidências.",
    "executar-reuniao-semanal-diretoria": "Conduza o fechamento semanal da diretoria, reveja compromissos e resultados da semana, metas, bloqueios, decisões dos diretores e prioridades para a próxima semana.",
    "executar-teste-ab-anuncios": "rodar teste A/B de anúncios, dividir audiência entre dois criativos, comparar versões patrocinadas, manter público e verba equivalentes, grupo controle",
    "executar-teste-ab-atendimento": "testar duas abordagens de atendimento, distribuir conversas entre roteiros alternativos, preservar histórico do cliente, medir resolução e conversão por grupo",
    "executar-teste-ab-email": "executar teste A/B de email, dividir lista de destinatários, experimentar dois assuntos ou botões, comparar grupos de envio e cliques",
    "executar-teste-ab-landing-page": "rodar experimento na landing page, dividir tráfego entre duas versões da página, comparar formulários ou títulos, acompanhar conversão por visitante",
    "executar-teste-ab-oferta": "testar duas ofertas comerciais, distribuir visitantes entre pacotes ou preços alternativos, comparar margem por visitante, preservar condições de cada proposta",
    "executar-teste-ab-template-whatsapp": "executar teste A/B no WhatsApp, comparar dois templates aprovados pela Meta, separar destinatários em grupos, medir respostas e conversões por mensagem",
    "extrair-acoes-reuniao-tactiq": "Leia a transcrição do Tactiq, extraia decisões da reunião, compromissos, quem ficou responsável por cada ação, prazos combinados e encaminhamentos pendentes.",
    "extrair-aprendizados-brain": "Transformar resultados de jornadas do Brain em lições reutilizáveis, registrar o que funcionou ou falhou, evidências, exceções e recomendações futuras",
    "extrair-cortes-video": "extrair melhores trechos de podcast, entrevista ou live, marcar minuto inicial e final, selecionar falas completas, recortar clipes para redes",
    "gerar-checkout-personalizado": "Prepare um link de pagamento específico para o cliente, gere checkout personalizado da oferta aprovada, preço combinado, parcelamento e condições de compra.",
    "gerar-legendas-dinamicas": "gerar legendas animadas, sincronizar texto com áudio do vídeo, destacar palavras conforme a fala, ajustar tempo de leitura e transcrição",
    "gerar-video-avatar-heygen": "gerar vídeo falado no HeyGen, usar avatar escolhido como apresentador virtual, gravar roteiro aprovado, sincronizar voz e acompanhar renderização",
    "gerenciar-assinatura-cliente": "Trate alteração de assinatura do cliente, troca de plano, renovação contratual, cancelamento da recorrência, mudança de mensalidade, upgrade ou downgrade e data efetiva.",
    "gerenciar-calendario-multicanal": "coordenar execução do calendário multicanal, acompanhar publicações agendadas, resolver conflito de horários entre redes, controlar aprovações e pendências da equipe",
    "gerenciar-campanha-autonoma": "coordenar campanha comercial autônoma, distribuir tarefas entre áreas, acompanhar rodadas de execução, retomar objetivo de vendas, verificar limites e resultados",
    "gerenciar-comunidade-clientes": "moderar comunidade de clientes, acolher novos membros, estimular participação no grupo, organizar dúvidas frequentes, mediar conflitos e incentivar conversas",
    "gerenciar-consentimento-comunicacao": "Registre autorização ou recusa para receber mensagens, atualize preferências de comunicação por finalidade e canal, descadastro, opt out e lista de supressão.",
    "gerenciar-expansao-receita": "Identifique oportunidades de vender mais à base atual, expansão de contratos, aumento de ticket, planos superiores, produtos complementares, upsell e venda cruzada.",
    "gerenciar-programa-indicacao": "administrar programa de indicações ativo, conferir convidados convertidos, conciliar prêmios devidos, identificar fraude, reverter bônus após cancelamento da compra",
    "gerir-segredos": "Organizar credenciais e variáveis de ambiente, guardar chaves fora do código, separar configurações sensíveis, rotacionar segredos, arquivo de exemplo seguro",
    "google-ads": "revisar estrutura Google Ads, conferir palavras chave e negativas, termos de pesquisa, correspondência dos anúncios, lances, orçamento e páginas de destino",
    "identificar-desvios-financeiros": "Compare orçamento previsto com gasto realizado, explique por que as despesas passaram do limite, identifique variações financeiras por categoria e diferenças nos repasses.",
    "identificar-gargalo-negocio": "Descubra o que impede a empresa de crescer, identifique a principal trava do negócio entre aquisição de clientes, vendas, capacidade de entrega e retenção.",
    "identificar-objecoes-comerciais": "levantar objeções recorrentes em várias ligações, classificar motivos de recusa, contar resistência a preço ou prazo, comparar respostas dos vendedores",
    "identificar-oportunidade-produto": "Descobrir necessidade ainda não atendida, transformar problema recorrente de clientes em hipótese comercial, qual dor pode virar próximo produto",
    "identificar-oportunidades-receita": "encontrar oportunidades de receita adicional, ativos pouco explorados, clientes inativos, expansão de contratos, vendas complementares, priorizar novas fontes de faturamento",
    "implementar-backend": "Programar regra de negócio no servidor, validar dados recebidos, implementar lógica interna de serviço, persistência, tratamento de erros no backend",
    "implementar-uploads": "Permitir anexar arquivos, enviar documentos ao sistema, upload com limite de tamanho, validar formatos aceitos, acesso privado e download autorizado",
    "iniciar-projeto-software": "Começar aplicação do zero, criar esqueleto de projeto novo, estruturar repositório vazio, preparar base de código inicial e primeira execução",
    "instalar-plugins-do-projeto": "Instalar plugins recomendados neste repositório, preparar extensões da equipe nesta máquina, conferir quais integrações salvas ainda faltam na pasta",
    "instalar-stack-1-vps": "Montar toda a stack em uma única VPS, hospedar aplicação e serviços no mesmo servidor Linux, instalação inicial de nó único",
    "instalar-stack-2-vps": "Instalar infraestrutura em duas VPS, configurar servidor principal e reserva, topologia com contingência, montar par de nós ativo e passivo",
    "instrumentar-aplicacao": "Adicionar telemetria ao serviço, registrar logs estruturados, métricas de requisições, rastrear erros e tempo de resposta, traces distribuídos e observabilidade",
    "integrar-apis-webhooks": "Receber notificações de serviço externo, implementar webhook de eventos, integrar sistemas pela API, validar assinatura, tratar entregas repetidas e falhas",
    "integrar-aplicacao-infra-compartilhada": "Encaixar nova aplicação na infraestrutura compartilhada, aproveitar VPS existente, integrar serviço ao proxy e rede sem afetar projetos vizinhos",
    "integrar-entrega-externa": "Incorporar código aprovado do fornecedor, trazer pacote externo para branch interna, preservar mudanças paralelas, preparar homologação e encerrar acessos temporários",
    "investigar-bug-por-video": "Veja a gravação de tela com erro, investigue o travamento mostrado no vídeo, identifique o instante da falha e passos para reproduzir o bug.",
    "investigar-empresa": "Pesquise o negócio nos sites e documentos disponíveis, descubra o que a empresa faz, lacunas de informação e propostas para enriquecer o Brain.",
    "investigar-no-brain": "Explicar origem de decisão no Brain, investigar nó específico, recuperar justificativa, consultar memória vinculada e verificar se entrega foi implementada",
    "investigar-problema": "Algo parou de funcionar, reproduzir defeito, descobrir causa do erro, comparar comportamento esperado e observado, isolar bug intermitente antes de corrigir",
    "investigar-qualidade-com-data": "investigar qualidade da base com Data, validar planilha antes do cálculo, conferir duplicatas, campos vazios, junções inconsistentes, denominador e confiabilidade",
    "isolar-acesso-por-conta": "Impedir que cliente veja dados alheios, separar organizações, restringir acesso por conta, isolamento entre empresas, autorização por tenant no servidor",
    "ler-teste-ab": "interpretar resultado de teste A/B, saber se houve vencedor, diferença significativa, efeito absoluto e relativo, intervalo de confiança, métricas de proteção",
    "liberar-acesso-produto": "Conceda acesso depois da compra confirmada, ative a licença, libere matrícula do aluno, habilite o curso ou produto adquirido para o comprador.",
    "localizar-briefing-google-drive": "Encontre o briefing na pasta compartilhada do Google Drive, identifique qual versão vale, confira conteúdo e extraia requisitos do documento correto.",
    "localizar-contato-google-contacts": "procurar email profissional ou telefone no Google Contacts, consultar agenda por nome e empresa, distinguir homônimos, confirmar destinatário correto",
    "manter-catalogo-produtos": "Atualizar catálogo de produtos e serviços no Brain, cadastrar nova oferta, corrigir descrição, retirar módulo descontinuado, conferir cobertura do portfólio",
    "mapear-dependencias-codigo": "Descobrir quem usa esta função, mapear chamadas e importações, arquivos dependentes, grafo de módulos, identificar consumidores antes de alterar código",
    "mapear-jornada-do-cliente-no-crm": "reconstruir jornada do cliente no CRM, visão 360 por conta, histórico de interações, linha do tempo desde aquisição até pós-venda",
    "medir-conversoes-google-ads": "verificar conversões no Google Ads, configurar ação de conversão primária, distinguir tag direta e importação GA4, vendas offline, contagem duplicada",
    "medir-conversoes-meta": "Meta Conversions API CAPI, mesmo pedido enviado pelo navegador e servidor, pareamento dos eventos, deduplicação por event_id, compra duplicada contada duas vezes",
    "melhorar-formulario-lp": "Simplificar formulário da página de captura, reduzir campos obrigatórios, abandono no preenchimento, melhorar conversão da landing page e mensagens de validação",
    "mensurar-impacto-brain": "medir impacto de decisão registrada no Brain, comparar indicadores antes e depois da aprovação, efeitos observados, período equivalente, limites de atribuição",
    "meta-ads": "revisar estrutura Meta Ads, planejar conjuntos de anúncios Facebook Instagram, públicos e exclusões, posicionamentos, orçamento, objetivo de otimização e criativos",
    "migrar-banco": "Escrever migração SQL, adicionar coluna à tabela, alterar esquema do banco, transformar registros existentes, preservar dados e preparar reversão",
    "modelar-dados": "Desenhar modelo de dados, definir entidades, tabelas e relacionamentos, chaves primárias e estrangeiras, cardinalidade, diagrama relacional e restrições de unicidade",
    "modularizar-funcionalidade": "Extrair funcionalidade do monólito, separar recurso em módulo independente, desacoplar lógica da tela, criar fronteira própria preservando interfaces atuais",
    "monitorar-comentarios-instagram": "acompanhar comentários públicos no Instagram, listar respostas em posts e Reels, separar perguntas e reclamações, identificar interações pendentes sem repetir",
    "monitorar-comentarios-youtube": "reunir comentários dos vídeos do YouTube, consultar respostas nas discussões do canal, agrupar dúvidas dos espectadores, identificar mensagens ainda sem retorno",
    "monitorar-custo-aquisicao": "acompanhar evolução do CAC, alertar quando custo de aquisição sobe, comparar canais por semana, desvio da meta, encarecimento de clientes novos",
    "monitorar-custo-operacional-ia": "Meça quanto gastamos com inteligência artificial, monitore custo por tarefa de cada agente, tokens cobrados, geração de mídia, ferramentas utilizadas e despesa mensal.",
    "monitorar-directs-instagram": "organizar caixa de entrada do Instagram, verificar directs e DMs, mensagens privadas sem resposta, separar pedidos comerciais e suporte por urgência",
    "monitorar-entregabilidade-email": "investigar emails caindo no spam, taxa de entrega baixa, devoluções e bounces, reputação do remetente, bloqueio do domínio, saúde da lista",
    "monitorar-infraestrutura": "Montar dashboard de infraestrutura no Grafana, acompanhar CPU, memória, disco e rede, identificar serviço Docker responsável por pico de consumo",
    "monitorar-integridade-funil": "verificar se funil parou de funcionar, leads sumiram, interrupção silenciosa entre anúncio formulário pagamento e acesso, identificar etapa quebrada",
    "monitorar-messenger-facebook": "acompanhar mensagens privadas da página do Facebook, organizar caixa de entrada Messenger, recuperar contexto da conversa, encaminhar pendências ao atendimento",
    "monitorar-qualidade-whatsapp": "Cheque a saúde do número de WhatsApp Business, classificação de qualidade da Meta, bloqueios, denúncias, limites de envio e falhas na entrega de mensagens.",
    "montar-alpa-canvas": "Estruture uma startup pelo método Alpa Canvas de David Alpa, percorra nove etapas, hipótese do problema, MVP, validação de vendas e pitch para investidores.",
    "montar-avaliacao-nine-box": "Organize avaliação de desempenho e potencial dos colaboradores, matriz de talentos Nine Box, nove quadrantes, critérios de classificação e calibração dos gestores.",
    "montar-business-model-canvas": "Desenhe o modelo de negócios em nove blocos, Business Model Canvas, BMC, segmentos de clientes, proposta de valor, canais, parceiros, receitas e custos.",
    "montar-canvas-da-validacao": "Montar Canvas da Validação de hipóteses, escolher suposição mais arriscada da startup, desenhar experimento e definir evidência mínima de sucesso",
    "montar-canvas-proposta-de-valor": "Preencher Canvas da Proposta de Valor, mapear tarefas do cliente, dores e ganhos, relacionar benefícios da oferta às necessidades do público",
    "montar-diagrama-de-ishikawa": "Investigue causas possíveis de problema recorrente com diagrama de causa e efeito, espinha de peixe, Ishikawa, fatores contribuintes e hipóteses por categoria.",
    "montar-lean-canvas": "Estruturar modelo de negócio enxuto da startup em nove blocos, Lean Canvas, problema, solução, vantagem competitiva, custos e canais",
    "montar-mapa-da-empatia": "Construir mapa da empatia da persona, o que pensa e sente, vê e ouve, fala e faz, dores e desejos",
    "montar-mvp-canvas": "Planejar produto mínimo viável no MVP Canvas, selecionar funcionalidades essenciais da primeira versão, público inicial, jornadas e resultados esperados",
    "montar-pdi-de-lideranca": "Crie plano de desenvolvimento individual para cada gestor, PDI de liderança com competências a desenvolver, metas de evolução, ações práticas e acompanhamento.",
    "montar-pm-canvas": "Facilitar Project Model Canvas de Finocchio, preencher treze blocos do planejamento de projeto, justificativas, entregas, equipe, riscos, prazos e custos",
    "operar-com-dot": "Executar tarefa no Dot ou Codex, usar aplicativos abertos, navegar pela interface, manipular arquivos locais e comprovar resultado da sessão",
    "organizar-design-system": "Consolidar padrões extraídos das telas fornecidas, unificar cores e espaçamentos, transformar estilos repetidos em tokens e componentes visuais reutilizáveis",
    "organizar-dia-de-trabalho": "Organize meu dia de trabalho, monte agenda pessoal de hoje, priorize pendências, compromissos, mensagens e tarefas, distribua blocos de tempo e intervalos.",
    "otimizar-conteudo-por-desempenho": "identificar quais posts repetir, ajustar pauta pelos resultados, comparar formatos e temas, usar alcance retenção e vendas para melhorar conteúdo",
    "otimizar-contexto-projeto": "Encontre documentos redundantes na pasta de contexto, identifique trechos duplicados entre arquivos do projeto, consolide fontes repetidas e estime a redução de tokens.",
    "otimizar-conversao-lp": "melhorar conversão da landing page existente, muitos acessos e poucos cadastros, reduzir atrito no formulário, revisar promessa, oferta e botão",
    "otimizar-decisoes-projeto": "Identifique decisões repetidas, conflitantes ou superadas, consolide regras ainda válidas, organize índice de vigência, referências e exceções sem perder o histórico.",
    "otimizar-imagens": "Comprimir fotos para site, reduzir peso das imagens sem perder qualidade, converter PNG e JPEG para WebP ou AVIF, redimensionar arquivos",
    "otimizar-instrucoes-pt-br": "Encurte instruções em português brasileiro, simplifique o texto das regras, torne orientações mais claras para leigos, elimine palavras desnecessárias preservando o comportamento.",
    "otimizar-midia-paga": "otimizar tráfego pago, sugerir ajustes de campanhas, reduzir custo por resultado, melhorar retorno dos anúncios, rever segmentação, verba e criativos",
    "otimizar-performance-web": "Acelerar carregamento da página, site demora para abrir no celular, melhorar Lighthouse e PageSpeed, Core Web Vitals, reduzir LCP e CLS",
    "otimizar-script-comercial": "aprimorar script de vendas com base em perdas, corrigir abordagem que trava negociações, incorporar respostas às objeções observadas em ligações",
    "otimizar-site": "Melhorar site inteiro, corrigir experiência de navegação, desempenho, SEO e conversão em conjunto, otimização geral das páginas e jornada de compra",
    "otimizar-video-publicado": "melhorar vídeo já publicado, testar outro título e capa, aumentar taxa de cliques sem prejudicar retenção, recuperar desempenho no YouTube",
    "pausar-anuncios-deficitarios": "interromper anúncios que dão prejuízo, pausar campanhas deficitárias, cortar gastos ao atingir limite de perda, conferir regra de parada aprovada",
    "personalizar-jornada-conversao": "Adaptar página e passagem ao checkout conforme origem da campanha, visitante novo ou recorrente, estágio da compra e comportamento de retorno",
    "pesquisar-perfis-disc-mbti": "Planeje pesquisa de perfis comportamentais dos líderes, interprete relatórios DISC e MBTI, estilos de comunicação, preferências individuais e acordos de convivência.",
    "planejar-campanha": "montar proposta de campanha a partir do briefing, definir objetivo, público, oferta, conceito criativo, canais, peças necessárias e critério de sucesso",
    "planejar-conteudo-cinco-niveis-consciencia": "planejar pautas pelos cinco níveis de consciência, público inconsciente, descoberta do problema, conhecimento da solução, produto e prontidão para compra",
    "planejar-entrevista-de-produto": "Preparar roteiro de entrevista de descoberta com usuários, selecionar participantes, perguntas abertas para entender comportamento, necessidades e problemas com o produto",
    "planejar-estrategia-de-influenciadores": "planejar parceria com influenciadores, selecionar criadores de conteúdo, estimar cachês, negociar entregas, briefing, direitos de uso e campanha piloto",
    "planejar-growth-revops": "planejar experimento de crescimento em RevOps, resolver gargalo entre marketing vendas e receita, definir hipótese operacional, responsável e critério de sucesso",
    "planejar-infraestrutura": "Escolher hospedagem, dimensionar servidores, comparar opções de nuvem, estimar capacidade e custo mensal, definir topologia de infraestrutura antes da implantação",
    "planejar-integracao-ferramentas": "Planejar conexão com ferramenta externa, avaliar conector adequado, levantar recursos, definir permissões mínimas, pré-requisitos e teste inicial de integração",
    "planejar-mensuracao": "desenhar plano de mensuração, definir o que medir, mapa de eventos e conversões por etapa, indicadores, fontes de dados e responsáveis",
    "planejar-mudanca": "Escrever especificação curta da mudança, transformar pedido em SPEC, delimitar escopo, comportamento esperado, caminho normal, falha e critérios de aceite",
    "planejar-outbound-whatsapp": "planejar prospecção ativa pelo WhatsApp, desenhar cadência outbound, público autorizado, abordagem inicial, limites de envio e critérios para interromper contato",
    "planejar-recuperacao": "Elaborar plano de recuperação de desastre, definir frequência de backup, perda máxima de dados, prazo de retorno, objetivos RTO e RPO",
    "planejar-reversao-release": "Preparar plano de rollback da versão, definir quando desfazer deploy, voltar ao código anterior, reverter configurações e banco em conjunto",
    "planejar-rollback-brain": "Planejar retorno ao estado anterior no Brain, desfazer mudança de contexto, recuperar versão prévia de decisão ou memória, preservar histórico",
    "planejar-testes": "Criar plano de testes, listar cenários críticos, casos de falha e regressão, preparar massa de dados fictícios, cobertura e critérios de aceite",
    "preparar-ambiente-dev": "Fazer projeto existente rodar na minha máquina, configurar ambiente local de desenvolvimento, instalar requisitos, corrigir inicialização e reproduzir versões necessárias",
    "preparar-cloudflare": "Configurar zona Cloudflare, registros DNS, regras de proxy, certificados TLS, apontamento do domínio, preparar borda e origem da aplicação",
    "preparar-container": "Empacotar aplicação em contêiner, escrever Dockerfile, montar imagem Docker, configurar Compose, variáveis e portas para executar serviço isoladamente",
    "preparar-email": "Redija um email a partir destas informações, escreva assunto, saudação, corpo da mensagem, pedido principal, chamada para ação e fechamento para o destinatário.",
    "preparar-faturamento-de-servicos": "Prepare a cobrança pelos serviços prestados, feche horas de consultoria, confira apontamentos, etapas entregues e marcos aceitos pelo cliente antes de faturar.",
    "preparar-fechamento-contabil": "Organize a documentação do mês para o contador, monte dossiê de fechamento contábil, notas fiscais, comprovantes, conciliações, documentos faltantes e pendências por responsável.",
    "preparar-feedback-qoica": "Prepare uma conversa de feedback construtivo com o colaborador, devolutiva sobre comportamento observado, impacto do episódio, técnica QOICA e combinado de melhoria.",
    "preparar-notas-de-versao": "Escreva notas de lançamento, changelog, o que mudou na nova versão para usuários, novidades, correções, compatibilidade, migração e limitações conhecidas.",
    "preparar-pipeline-github": "Automatizar testes e entrega com GitHub Actions, criar fluxo de CI e CD, preparar pipeline de build por branch e versão",
    "preparar-projeto-externo": "Separar parte do código para fornecedor ou IA externa, exportar recorte autorizado, montar repositório isolado sem histórico privado",
    "preparar-resposta-gmail": "Leia o histórico da conversa no Gmail, prepare uma resposta à última mensagem recebida e deixe um rascunho no mesmo tópico sem enviar.",
    "preparar-reuniao": "Monte pauta para a reunião, objetivos do encontro, tópicos de discussão, perguntas, tempo por assunto, decisões necessárias e compromissos dos participantes.",
    "priorizar-carteira": "Ordene a carteira de clientes, escolha quais contas abordar primeiro, crie fila de contatos prioritários por urgência, compromisso, estágio e potencial.",
    "priorizar-contas-prospeccao": "ordenar empresas para prospecção, definir quais contas abordar primeiro, aderência ao perfil ideal ICP, sinais recentes de compra, prioridade comercial",
    "priorizar-melhoria-produto": "Ordenar melhorias do backlog, decidir qual funcionalidade fazer primeiro, comparar impacto, esforço e valor esperado, escolher próxima entrega do produto",
    "processar-filas": "Implementar consumidor de fila, trabalho assíncrono em segundo plano, novas tentativas, falhas temporárias, mensagens esgotadas separadas, concorrência, idempotência e reprocessamento",
    "processar-reembolso-autorizado": "Processe a devolução do dinheiro com aprovação registrada, confira pedido original, valor autorizado, saldo reembolsável, estorno integral ou parcial e comprovante do reembolso.",
    "produzir-locucao-elevencreative": "gerar locução no ElevenCreative, transformar texto aprovado em áudio narrado, voz em português, ajustar pronúncia, ritmo, entonação e pausas",
    "produzir-video-marketing": "produzir vídeo de marketing completo, transformar briefing em peça audiovisual, apresentar produto, combinar gravação de tela, apresentador ou avatar e demonstração",
    "projetar-caixa-e-cenarios": "Projete o saldo futuro de caixa, simule quando vai faltar dinheiro, cenários de atraso nos recebimentos, entradas previstas, pagamentos e compromissos a vencer.",
    "projetar-meta-semanal": "prever fechamento da semana, estimar se vamos bater a meta, ritmo diário de vendas, oportunidades abertas, projeção comercial e valor faltante",
    "promover-variante-vencedora": "aplicar versão vencedora do teste, tornar variante validada padrão para todos, ampliar exposição gradualmente, monitorar resultado e preparar reversão",
    "promover-vps-de-contingencia": "Assumir tráfego pelo segundo servidor, ativar VPS reserva, isolar nó principal antigo, executar troca manual por falha, recuperação de contingência",
    "proteger-stack-1-vps": "Reforçar segurança de uma VPS Linux, restringir portas abertas, proteger acesso remoto SSH, firewall e permissões no servidor único",
    "proteger-stack-2-vps": "Proteger dois servidores Linux, restringir comunicação entre nós ativo e reserva, revisar firewall e chaves SSH nas duas VPS de contingência",
    "publicar-campanha-autorizada": "ativar campanha já aprovada, tirar anúncios da pausa, iniciar veiculação, colocar mídia no ar, conferir conta, período e orçamento autorizado",
    "publicar-em-comunidades": "compartilhar contribuição em grupos autorizados, publicar na comunidade do YouTube, adaptar postagem às regras locais, participar da discussão com contexto",
    "publicar-facebook": "agendar post pronto na página do Facebook, colocar publicação aprovada no ar, confirmar página de destino, horário e endereço publicado",
    "publicar-instagram": "publicar carrossel aprovado no Instagram, postar Reel ou foto pronta na conta profissional, enviar mídia ao feed, confirmar publicação pelo identificador",
    "publicar-linkedin": "postar material aprovado no LinkedIn, compartilhar publicação pronta no perfil profissional ou página da empresa, confirmar autoria e link publicado",
    "publicar-tiktok": "subir vídeo pronto no TikTok, enviar arquivo como rascunho, publicar na conta autorizada, configurar visibilidade e conferir status da postagem",
    "publicar-youtube": "enviar vídeo ao canal YouTube, subir Short pronto, agendar publicação do episódio, definir privacidade e confirmar processamento do arquivo",
    "qualificar-lead-automaticamente": "classificar automaticamente lead recebido, pontuar potencial de compra, verificar perfil e interesse, definir próximo passo no CRM, encaminhar oportunidade qualificada",
    "qualificar-parceria-comercial": "avaliar possível parceria comercial, complementaridade de públicos, capacidade do parceiro, viabilidade econômica, potencial de negócios conjuntos, encaminhar para vendas",
    "reconciliar-infra-terraform": "Comparar infraestrutura real com Terraform, conciliar estado remoto e código, mudanças manuais fora do plano, detectar divergência e corrigir drift",
    "recuperar-pagamento-pendente": "Ajude o cliente a concluir pagamento pendente, oriente sobre Pix expirado, boleto vencido, cartão recusado, nova tentativa e recuperação de mensalidade em atraso.",
    "redesenhar-interface": "Refazer layout de tela existente, reproduzir interface de referência, reorganizar hierarquia visual, modernizar painel, simplificar navegação e melhorar usabilidade",
    "redistribuir-verba-midia": "redistribuir orçamento entre campanhas, mover saldo de um canal para outro, realocar verba disponível, manter investimento total dentro do teto",
    "refatorar-decisoes-antigas": "Migre decisões antigas para o novo padrão, reescreva fichas legadas recuperando cenário, justificativa, aprovação e fontes nas memórias e conversas originais.",
    "refatorar-projeto": "Reorganizar código existente sem alterar comportamento, reduzir duplicação, melhorar legibilidade, reestruturar pastas por etapas, preservar contratos e consumidores",
    "relatar-indicadores": "transformar dados fornecidos em relatório de indicadores, montar painel executivo, mostrar tendência, comparar metas e realizado, destacar desvios e decisões",
    "remover-conteudo-brain": "Retirar registro obsoleto do Brain, excluir conteúdo incorreto, apagar memória selecionada, conferir vínculos antes de remover documento específico",
    "reparar-referencias-brain": "Corrigir referências quebradas no Brain, reparar links internos, caminhos antigos após renomear arquivos, registros órfãos, reconectar fontes e evidências",
    "replanejar-meta-em-risco": "Estamos atrasados na meta, recalcule o esforço necessário, desenhe plano de recuperação para atingir o objetivo no prazo restante com o orçamento disponível.",
    "reportar-erro-zaip": "Prepare relato autorizado de falha crítica do plugin ZAIP-AIOS, informe o problema ao suporte da ZAIP, descreva reprodução e impacto sem dados sensíveis.",
    "resolver-solicitacao-pos-venda": "Organize a solução de uma reclamação depois da compra, trate pedido de pós venda, cobrança, uso, acesso ou cancelamento solicitado pelo comprador.",
    "responder-duvida-produto": "Esclareça uma pergunta do cliente sobre o produto, explique quais recursos o plano inclui, como funciona a ferramenta, condições de uso e limitações.",
    "responder-interacao-canal": "redigir resposta a comentário ou mensagem recebida, escolher canal correto, tratar reclamação individual, preparar retorno público ou privado, confirmar destinatário",
    "resumir-consumo-servidor": "Quanto o servidor está consumindo, resumo de uso da VPS, memória RAM disponível, espaço em disco, carga de CPU e capacidade restante",
    "resumir-tarefas": "Mostre o resumo da fila de tarefas do projeto, quantos cartões foram criados, iniciados ou concluídos no período, contagem por situação do Kanban.",
    "revisar-apresentacao-canva": "Revisar slides no Canva, conferir alinhamento, legibilidade, consistência visual e sequência da apresentação existente, apontar correções no arquivo",
    "revisar-contrato-comercial": "Compare a minuta do contrato e aditivos com a proposta comercial aprovada, aponte cláusulas divergentes, prazos, multas, obrigações e diferenças de escopo.",
    "revisar-decisao-brain": "Proponha alterar ou revogar uma decisão registrada no Brain, substitua a regra vigente, preserve aprovação anterior, motivo da mudança e vínculo com o histórico.",
    "revisar-entrega": "Conferir alterações locais, revisar diff do código, comparar entrega com pedido original, apontar regressões, riscos e requisitos esquecidos antes de aceitar",
    "revisar-entrega-externa": "Avaliar pacote devolvido por terceiro, revisar implementação do fornecedor, comparar entrega externa com escopo contratado, indicar pendências antes da integração",
    "revisar-integracao-meta": "Diagnosticar integração Graph API da Meta, permissões do aplicativo, webhooks não recebidos, revisão de app, configuração e evidências para aprovação",
    "revisar-pr-github": "Revisar pull request do GitHub, conferir mudanças propostas na branch, preparar comentários para o PR, identificar bloqueios antes do merge",
    "revisar-prontidao-site": "Site pronto para entrar no ar, conferir páginas e links antes da publicação, rotas quebradas, acessibilidade, conteúdo, navegação e formulários",
    "revisar-propostas-de-memoria": "Mostre sugestões pendentes de registro no Brain, revise o que será guardado na memória, aprove ou rejeite cada item antes de gravar.",
    "revisar-seguranca-aplicacao": "Revisar controles de segurança da aplicação, autenticação, sessões, autorização, validação das entradas, privacidade de dados e acesso a recursos",
    "revisar-testes-agente-elevenlabs": "Examine as execuções de teste do agente de voz no ElevenLabs, identifique quais cenários falharam e que comportamento da conversa precisa de ajuste.",
    "revisar-video-publicitario": "Avaliar acabamento do vídeo de anúncio, verificar cortes, áudio, legendas, ritmo, enquadramento, identidade visual e qualidade final do comercial",
    "revogar-acesso-produto": "Retire o acesso ao produto após cancelamento confirmado, encerre licença expirada, suspenda matrícula por estorno e confira fim do direito de uso.",
    "segmentar-base-contatos": "dividir base de contatos em segmentos, criar listas por comportamento e perfil, definir filtros de inclusão e exclusão, remover sobreposição",
    "separar-comandos-consultas": "Separar leitura e escrita, dividir comandos que alteram estado das consultas, aplicar padrão CQRS, modelos distintos para gravar e consultar",
    "sincronizar-documentos": "Concilie as versões Word e Markdown, incorpore edições manuais do DOCX no arquivo MD, sincronize o par de documentos e identifique trechos divergentes.",
    "sincronizar-lead-crm": "Enviar contatos para CRM sem duplicar, sincronizar leads e interações, atualizar cadastro existente, manter histórico comercial, vincular origem e negociação",
    "sintetizar-conhecimento-empresa": "Consolide o conhecimento da empresa, compare fontes internas, reúna novidades, divergências e evidências numa síntese para revisão e atualização incremental do Brain.",
    "sintetizar-entrevistas": "Consolidar achados de entrevistas já realizadas, agrupar transcrições por tema, identificar padrões entre participantes, evidências e necessidades recorrentes",
    "submeter-template-aprovacao-meta": "Enviar modelo de mensagem do WhatsApp para análise da Meta, submeter template previamente revisado, solicitar aprovação oficial e registrar protocolo",
    "testar-capacidade-servidor": "Quantos usuários simultâneos o servidor suporta, teste de carga controlado, medir requisições por segundo, limite de concorrência, estresse e saturação",
    "testar-pos-deploy": "Rode testes depois da publicação, valide jornadas em produção após o deploy, confira erros, tempo de resposta e latência comparados à versão anterior.",
    "testar-regressao": "Repita cenários que funcionavam antes da alteração, compare versões, verifique se algo quebrou, diferencie regressões novas de falhas antigas e testes instáveis.",
    "testar-usabilidade-prototipo": "Avaliar protótipo com usuários, definir tarefas para participantes, observar erros de navegação, dificuldade para concluir ações, testar usabilidade antes de desenvolver",
    "transferir-atendimento-humano": "Passe a conversa para um atendente humano, encaminhe o caso ao operador, transfira o histórico de suporte e pause as respostas do robô.",
    "transformar-conversas-em-melhorias": "Agrupe objeções e dificuldades recorrentes nas conversas com clientes, transforme padrões de atendimento em propostas de melhoria e hipóteses de teste no funil.",
    "transformar-video-longo-em-shorts": "transformar vídeo longo em Shorts verticais, adaptar episódio completo para clipes independentes, reenquadrar cenas, criar abertura e fechamento por trecho",
    "triar-achados-daybreak": "Classificar resultados existentes do Daybreak, priorizar alertas por impacto, separar falsos positivos, definir ordem de correção dos achados de segurança",
    "triar-caixa-omnichannel": "Reúna mensagens recebidas em vários canais numa fila única, classifique atendimentos por urgência, separe comentários, emails e chats, priorize o que responder primeiro.",
    "validar-consumo-cobranca": "Confira se a fatura bate com o uso real de cada funcionalidade, valide franquia do plano, consumo de créditos, limites, excedentes cobrados e estornos.",
    "validar-contratos-modulos": "Conferir compatibilidade entre produtor e consumidor, testar contratos dos módulos, formatos de eventos, campos obrigatórios e versões de interfaces",
    "validar-elegibilidade-contato": "Verifique quem pode receber a campanha agora, filtre contatos elegíveis por canal, consentimento vigente, bloqueios, descadastros e autorização para enviar mensagens comerciais.",
    "validar-instalacao-zaip-aios": "Verifique a instalação local do ZAIP-AIOS, faça checkup do setup, confirme arquivos do plugin nesta pasta, integridade dos agentes e pendências de instalação.",
    "validar-isolamento-modulo": "Comprovar que o módulo funciona sozinho, executar testes independentes, identificar dependências escondidas, verificar isolamento sem inicializar o restante do sistema",
    "validar-migracao-banco": "Testar migração de banco numa cópia isolada, comparar contagens antes e depois, conferir integridade dos registros e ensaiar reversão",
    "validar-permissoes-produto": "Conferir direitos por funcionalidade e produto, testar matriz de perfis, acesso permitido ou negado conforme plano contratado, papel e recurso",
    "validar-projeto-externo": "Verificar cópia antes de compartilhar com terceiros, conferir ausência de segredos, histórico privado, metadados e dados reais no projeto externo",
    "validar-seguranca-release": "Conferir segurança da versão candidata, avaliar riscos residuais, verificar controles antes da liberação, decidir se a release pode seguir",
    "validar-tracking-ponta-a-ponta": "rastrear evento de teste da origem ao destino, validar caminho completo do clique até conversão, descobrir onde o dado se perdeu",
}


# O verbo de revisão e o estado do documento distinguem guias com o mesmo
# objeto. Um título citado como referência por si só não solicita sua edição.
ARTIFACTS = {
    "api-http": r"api http|endpoint|rota (?:da|de) api",
    "apresentacao-executiva": r"apresentacao executiva|deck executivo",
    "brandbook": r"manual (?:da|de) marca|brandbook",
    "brief-de-produto": r"brief (?:do|de) produto|briefing (?:do|de) produto|brief",
    "calendario-editorial": r"calendario (?:editorial|de posts|de publicacoes)",
    "documento": r"arquivo (?:do |em )?word|documento|docx|termo (?:em|no) word|em word",
    "estrategia-de-growth": r"estrategia de (?:growth|crescimento)",
    "guia-de-arquitetura": r"guia (?:atual )?d[ae] arquitetura",
    "guia-de-design-system": r"(?:guia|manual|documentacao) (?:atual )?d[oe] (?:design system|sistema de design)",
    "guia-de-stack": r"guia (?:atual )?d[ae] stack|guia d[ae] tecnologias",
    "manual-de-operacoes": r"manual (?:de operacoes|operacional|de procedimentos)",
    "matriz-de-governanca": r"(?:quadro|tabela|matriz) (?:das? |de )?(?:aprovacoes|governanca|alcadas)",
    "plano-cro": r"plano (?:de )?cro",
    "plano-de-analise": r"plano de analise",
    "plano-de-marketing": r"plano de marketing",
    "plano-de-vendas": r"plano de vendas|plano comercial",
    "plano-testes-ab": r"plano de testes? a b",
    "plataforma-de-marca": r"plataforma (?:da|de) marca",
    "playbook-de-vendas": r"playbook (?:de vendas|comercial)",
    "previsao-receita": r"previsao (?:mensal |anual )?de (?:receita|faturamento|vendas)",
    "processo-receita-previsivel": r"processo de receita previsivel",
    "relatorio": r"relatorio (?:mensal|semanal|trimestral|anual|executivo|gerencial)",
    "roteiro-comercial": r"roteiro (?:comercial|de vendas)",
    "roteiro-spin-selling": r"roteiro (?:de )?spin selling",
    "skill": r"skill|metodo reutilizavel",
}


# Um resultado específico pode compartilhar palavras com uma ação acessória.
# Cada linha exige operação, objeto e, quando necessário, finalidade ou formato.
# Se houver duas entregas plausíveis, a seleção deve ser revista no chat.
DELIVERY_CUES = {
    # Ação e objeto em conjunto. A edição filtra métodos ausentes antes de ranquear.
    "criar-plugin-kommo-crm": (r"crie|criar|desenvolva|monte|construa|prepare", r"plugin", r"kommo"),
    "auditar-arquitetura-projeto": (r"arquitetura|modulos|camadas", r"limites|fronteiras|separacao|dependencias|conformidade", r"verifi\w+|confi\w+|audit\w+|respeit\w+|segue|avali\w+"),
    "auditar-sobreposicao-skills": (r"skills?|metodos?", r"redund\w+|competem|duplic\w+|sobrepo\w+|mesm[ao]s? (?:pedidos?|tarefas?|funcao|objetivo|demanda|entrega)"),
    "diagnosticar-cobranca-e-acesso": (r"pag[ao]|quitado|aprovad[ao]|cobrad[ao]|pagamento", r"travado|bloquead[ao]|sem acesso|nao (?:entra|consegue acessar|liberou)|acesso negado", r"causa|motivo|por que|investig\w+|descubr\w+|diagnosti\w+|verifi\w+"),
    "analisar-retencao-por-coorte": (r"turmas?|safras?|coortes?|grupos? de entrada", r"permanencia|retencao|volt\w+|continu\w+|ficaram|ativos", r"semanas?|mes(?:es)?|dias?|compar\w+"),
    "atualizar-copy-site": (r"ajust\w+|reescrev\w+|alter\w+|substitu\w+|atualiz\w+|revise", r"texto|copy|redacao|chamada", r"site|pagina de precos|homepage|pagina institucional"),
    "diagnosticar-performance-aplicacao": (r"lent[ao]|lentidao|demora|latencia", r"aplicativo|aplicacao|app|sistema", r"causa|meca|diagnosti\w+|gargalo|investig\w+|descubr\w+"),
    "responder-duvida-produto": (r"responda|esclareca|explique", r"lojista|cliente|consumidor", r"documentacao|manual|base de conhecimento"),
    "calcular-lucro-por-canal": (r"canais|canal", r"lucro|lucratividade|resultado liquido", r"compare|maior|melhor|mais|menos|calcule"),
    "analisar-desempenho-vendedores": (r"vendedores?|equipe comercial|time de vendas", r"converte\w*|conversao|vendeu|vendas|metas?", r"compare|quem|desempenho|melhor|ranking"),
    "calcular-roas-equilibrio": (r"roas", r"minimo|equilibrio|empatar|prejuizo|nao perder"),
    "analisar-campanha-de-influenciadores": (r"influenciador\w*|creators?", r"campanha|cupons?|links?", r"retorno|trouxe|investido|conversoes|compare"),
    "configurar-meta-ads-mcp-no-chatgpt": (r"meta ads", r"mcp", r"chatgpt|chat gpt", r"cadastre|adicione|instale|configure|configurar|registre"),
    "configurar-google-ads-mcp-no-chatgpt": (r"google ads", r"mcp", r"chatgpt|chat gpt", r"cadastre|adicione|instale|configure|configurar|registre"),
    "implementar-backend": (r"implemente|codifique|desenvolva", r"servidor|backend", r"concorrencia|simultane\w*|duplicidade|transacao|confirmacoes|bloqueio"),
    "migrar-banco": (r"crie|escreva|prepare|aplique", r"migracao|migration", r"campos?|registros?|banco|tabelas?|colunas?"),
    "criar-api-http": (r"implemente|crie|construa|desenvolva", r"servico novo|nova api|do zero|novos endpoints", r"http|rest|endpoints?"),
    "configurar-github": (r"prepare|configure|proteja|defina", r"github", r"protecao|protegid\w*|permissoes|revisao obrigatoria"),
    "otimizar-performance-web": (r"desempenho|velocidade|lentidao|web vitals", r"navegador|carregamento|pagina|site", r"meca|otimize|melhore|acelere|reduza"),
    "testar-pos-deploy": (r"apos o deploy|depois da publicacao|acabamos de publicar|pos deploy|apos a publicacao", r"teste\w*|verifique|valide|confira", r"fluxos?|jornadas?|funciona\w*|cenarios?"),
    "planejar-reversao-release": (r"retornar|voltar|voltamos|reverter|rollback|reversao", r"versao|release|deploy", r"plano|planeje|criterios|sinais|defina"),
    "avaliar-qualidade-ia": (r"modelos|agentes|prompts", r"ia|llm|inteligencia artificial", r"erros|acertos|acuracia|qualidade|precisao", r"compare|avalie|qual|melhor"),
    "analisar-dados": (r"planilha|csv|base de dados|dataset", r"relacao entre|correlacao|distribuicao|tendencia", r"mostre|analise|investigue|calcule"),
    "priorizar-melhoria-produto": (r"priorize|ordene|priorizacao", r"produto|funcionalidades?|features?", r"entre|backlog|impacto|esforco"),
    "montar-mvp-canvas": (r"canvas", r"mvp|produto minimo viavel"),
    "design-system-maker": (r"design md", r"portal|site|pagina|navegador", r"extraia|derive|gere|inspecione"),
    "criar-manual-de-operacoes": (r"manual de operac\w*|manual operacional", r"primeiro|do zero|nunca teve|crie|criar"),
    "criar-skill": (r"transforme|converta|empacote", r"numa skill|em uma skill|em skill", r"metodo|rotina|processo|procedimento"),
    "atualizar-landing-page": (r"pagina de captacao|pagina de conversao|landing page", r"existente|ja existe|em uso|atual", r"atualize|altere|substitua|troque"),
    "otimizar-conversao-lp": (r"pagina|landing page|lp", r"visitas?|trafego|visitantes?", r"conver\w*|quase ninguem|poucos leads", r"revise|otimize|melhore|ajuste"),
    "extrair-cortes-video": (r"gravacao|video|podcast", r"cortes|trechos|clipes", r"extraia|recorte|separe|selecione"),
    "revisar-apresentacao-canva": (r"canva", r"slides?|apresentacao", r"revise|correcoes|sugira|avalie"),
    "criar-plataforma-de-marca": (r"defina|crie|estruture", r"marca", r"posicionamento", r"promessa|crencas|proposito|valores"),
    "criar-kit-de-marca": (r"monte|reuna|prepare|crie", r"assinaturas visuais|logotipos?|logos?", r"fontes|tipografia", r"cores|paleta"),
    "adaptar-conteudo-multicanal": (r"adapte|transforme|desdobre", r"mesmo material|mesmo conteudo|texto original", r"instagram|linkedin|redes sociais", r"site|e mail|whatsapp|blog"),
    "sincronizar-lead-crm": (r"crm", r"sincron\w*|aliment\w*|unifi\w*|duplic\w*", r"origens|formulario|leads?|contatos?"),
    "otimizar-midia-paga": (r"campanhas?|anuncios?", r"lances|segmentacao|orcamentos?", r"ajuste|otimize|redistribua"),
    "executar-teste-ab-email": (r"dispare|execute|rode", r"teste|experimento", r"assuntos|variantes|versoes", r"email|e mail"),
    "criar-automacao-comentario-conversao": (r"coment\w*", r"automaticamente|automacao", r"privado|direct|mensagem privada|dm"),
    "criar-automacao-pos-compra": (r"compra|venda|pedido", r"confirmad\w*|aprovad\w*|finalizad\w*", r"comprador|cliente", r"automaticamente|dias depois|pos compra"),
    "atender-cliente-whatsapp": (r"whatsapp", r"atenda|responda|atender", r"escreveu|chamado|cliente|solicitacao|problema"),
    "planejar-outbound-whatsapp": (r"whatsapp", r"planeje|planejar|estruture", r"abordar|abordagem|prospeccao|cadencia"),
    "gerenciar-assinatura-cliente": (r"assinatura|mensalidade", r"pausar|suspender|reativar|retomar", r"programe|agende|ajuste|altere"),
    "confirmar-pagamento": (r"confira|consulte|verifique|confirme", r"operadora|gateway|banco|provedor", r"paga|pago|pagamento recebido|quitad\w*"),
    "criar-previsao-receita": (r"estimar|projete|preveja|previsao", r"receita|faturamento", r"primeira vez|primeira previsao|do zero"),
    "atualizar-previsao-receita": (r"rever|revise|recalcule|reestime|corrija|atualize", r"estimativa|previsao|projecao", r"receita|faturamento"),
    "estimar-folego-e-necessidade-de-capital": (r"quantas (?:semanas|quinzenas|meses)|quantos meses|quanto tempo", r"reservas?|saldo|caixa", r"pagam|sustent\w*|dur\w*|cobr\w*|aguent\w*"),
    "acompanhar-fluxo-de-caixa": (r"controle de caixa|fluxo de caixa", r"registre|lance|acompanhe", r"entradas?|entrou|saidas?|saiu"),
    "avaliar-viabilidade-promocao": (r"meia entrada|desconto|preco promocional", r"compens\w*|viavel|viabilidade|equilibrio", r"vendas|publico|clientes|volume"),
    "criar-criativo-anuncio-instagram": (r"(?:crie|criar|produza|monte|desenhe) (?:a |o |um |uma )?(?:arte|visual|imagem|criativo|peca)", r"anuncio\w*|patrocinad\w*", r"instagram|stories"),
    "criar-imagem": (r"quero|crie|gere|desenhe|produza", r"ilustracao|aquarela|gravura|desenho original"),
    "atualizar-ensaio-fotografico": (r"ensaio|sessao de fotos", r"refeita\w*|refazer|refaca|atualize|substitua", r"foto\w*|camera|iluminacao|enquadramento"),
    "aplicar-identidade-de-marca": (r"aplique|aplicar|adeque|padronize", r"identidade visual|identidade da marca|padrao da marca", r"aprovad\w*|vigente|existente|brandbook"),
    "criar-lp-com-template-padrao": (r"template padrao|modelo padrao|template do projeto", r"landing page|lp|pagina de captura", r"crie|monte|montar|use|construa|gere"),
    "criar-roteiro-video-curto": (r"roteiro|script", r"segundos|reels?|shorts?|tiktok", r"tela|cenas?|fala\w*|video|narracao"),
    "criar-copy-conteudo": (r"redija|escreva|elabore", r"artigo|materia|texto editorial", r"convite|convenca|persuasiv\w*|chamada para acao"),
    "criar-oferta-irresistivel": (r"crie|criar|estruture|monte|formule", r"oferta|proposta de valor", r"promessa|garantia|bonus", r"valor|beneficios|objecoes"),
    "otimizar-script-comercial": (r"melhore|otimize|aperfeicoe|aprimor\w*", r"roteiro|script", r"ligacao|vendedores|prospeccao|vendas"),
    "gerenciar-calendario-multicanal": (r"reorganiz\w*|reagend\w*|sincroniz\w*|redistribu\w*|ajust\w*", r"datas|agenda|calendario", r"e mail|email|newsletter|whatsapp", r"posts?|videos?|redes sociais|instagram"),
    "otimizar-conteudo-por-desempenho": (r"desempenho|metricas|engajamento", r"posts?|pautas?|conteudos publicados|formatos?", r"propor|replicar|repetir|otimize|recomende|melhorar"),
    "executar-teste-ab-anuncios": (r"execute|rode|inicie|realize", r"teste a b|experimento a b", r"anuncios?|criativos?|campanhas?"),
    "gerenciar-campanha-autonoma": (r"campanha\w*", r"autonom\w*|piloto automatico", r"limites?|tetos?|orcamento|paus\w*|parar"),
    "conectar-hotmart": (r"conect\w*|integre|vincule|autentique", r"hotmart"),
    "atualizar-automacao": (r"fluxo automatico|automacao|workflow", r"altere|troque|atualize|modifique", r"gatilho|condicao|trigger|etapa"),
    "revogar-acesso-produto": (r"retire|revogue|remova|cancele", r"licencas?|permissoes|direitos de acesso", r"produto|concedid\w*|assinatura|plano"),
    "revisar-contrato-comercial": (r"coteje|compare|confronte|revise", r"minuta|contrato", r"proposta|versao aprovada|escopo aprovado"),
    "montar-pdi-de-lideranca": (r"monte|crie|elabore|estruture|prepar\w*", r"pdi|plano (?:individual de desenvolvimento|de desenvolvimento individual)", r"lider\w*|gestor\w*|chef\w*|delegar|gerente\w*"),
    "transformar-conversas-em-melhorias": (r"conversas?|chamados?|mensagens?", r"converta|extraia|transforme|derive", r"melhorias?|acoes de melhoria", r"suporte|atendimento|clientes?"),
    "responder-interacao-canal": (r"responda|responder|retorne", r"comentarios?|mencoes?|mensagem direta"),
    "preparar-email": (r"redija|escreva|prepare|rascunhe", r"e mail|email", r"assunto|rascunho|destinatario|saudacao"),
    "gerenciar-consentimento-comunicacao": (r"registre|atualize|documente|revogue", r"consentimento|opt in|opt out", r"e mail|email|whatsapp|mensagens|marketing"),
    "validar-elegibilidade-contato": (r"separe|filtre|verifique|valide", r"autorizacao|consentimento|permissao", r"receber|contatar|escrever|enviar", r"email|e mail|whatsapp|ofertas"),
    "gerenciar-expansao-receita": (r"avalie|identifique|mapeie|priorize", r"expansao|upsell|cross sell", r"carteira|por conta|renovacao|clientes atuais"),
    "recuperar-pagamento-pendente": (r"recus\w*|falhou|falha|vencid\w*", r"pagamento|cobranca|fatura", r"regulariz\w*|recuper\w*|quitar|nova tentativa"),
    "preparar-faturamento-de-servicos": (r"prepare|apure|separe|calcule", r"faturar|faturamento", r"contrato|parcelas?|entregas?|servicos?|modulos"),
    "monitorar-custo-operacional-ia": (r"gasto\w*|cust[ao]\w*|despesa\w*|pagando", r"ia|inteligencia artificial|llm|tokens?", r"acompanhe|monitore|por (?:chamada|arquivo|requisicao|modelo|tarefa|cliente|execucao)"),
    "identificar-desvios-financeiros": (r"diferenca|desvio|variacao", r"previst\w*|orcado|plano|orcamento", r"preco|volume|quantidade", r"custos?|valor|gastos?"),
    "cruzar-vendas-competencia-e-caixa": (r"cruze|reconcilie|concilie|compare", r"contratad\w*|vendas?|competencia", r"recebid\w*|repasse\w*|caixa|pagamentos?|pago em", r"mes|periodo|data\w*|competencia"),
    "relatar-indicadores": (r"monte|redija|prepare|elabore|gere", r"relatorio de (?:indicadores|kpis)|boletim de indicadores"),
    "criar-documento": (r"crie|gere|monte|elabore", r"word|docx", r"ficha|formulario|campos preenchiveis|termo"),
}


@lru_cache(maxsize=1)
def delivery_patterns():
    return tuple((slug, tuple(re.compile(r"\b(?:" + p + r")\b") for p in cues))
                 for slug, cues in DELIVERY_CUES.items())


def requested_effect(query, options):
    """Só reconhecer o método de uma ordem explícita. Aprovação é verificada fora da busca."""
    text = normalize(query)
    if (re.search(r'["“«:\n?]', query)
            or re.search(r"\b(?:nao|sem|nunca|nem|se|caso|exemplo|hipotese|simule|explique)\b", text)):
        return None
    commands = (
        ("executar-followup-comercial", r"retome|retomar|faca", r"contato comercial|follow up", r"combinado|agendado|acordado"),
        ("executar-qa-entrega", r"teste|verifique|valide", r"criterios de aceite|criterios de aceitacao", r"pront[oa]|recebemos|entregue"),
        ("gerar-checkout-personalizado", r"crie|monte|gere", r"pagina de pagamento|checkout", r"aprovad\w*|autorizad\w*"),
        ("submeter-template-aprovacao-meta", r"encaminhe|submeta", r"modelo de whatsapp|template de whatsapp", r"meta para aprovacao"),
        ("executar-campanha-whatsapp", r"execute (?:a |uma )?campanha", r"whatsapp", r"aprovad\w*|autorizad\w*"),
        ("publicar-instagram", r"(?:coloque no ar|publique|poste)", r"instagram", r"aprovad\w*|autorizad\w*"),
        ("publicar-campanha-autorizada", r"publique", r"campanha", r"aprovad\w*|autorizad\w*"),
        ("processar-reembolso-autorizado", r"estorne|reembolse", r"valor|pagamento|lancamento", r"aprovamos|aprovad\w*|autorizad\w*"),
    )
    candidates = [slug for slug, action, subject, status in commands
                  if slug in options and re.search(r"(?:^|[.!;,]\s*)" + rf"(?:{action})\b", query.casefold())
                  and re.search(rf"\b(?:{subject})\b", text) and re.search(rf"\b(?:{status})\b", text)]
    return candidates[0] if len(candidates) == 1 else None


# Famílias de entregas sem verbo canônico. Cada grupo exige indícios distintos.
# As edições públicas oferecem diagnóstico em vez de operação comercial.
SUBJECT_CUES = {
    "desenhar-arquitetura": ("dividir|separar|desenhar|propor", "arquiteturas|arquitetura", "contratos|fronteiras|modulos"),
    "refatorar-projeto": ("codigo|implementacao", "simplifique|simplificar|refatore", "sem mudar|preservar|sem alterar|mantendo"),
    "planejar-recuperacao": ("servidor|infraestrutura|servico", "indisponivel|desastre|interrupcao", "recuperar|restaurar", "prazos|prioridades|plano"),
    "sincronizar-lead-crm": ("crm", "atualize|sincronize|mescle", "lead|interessado", "duplicar|duplicado|sem criar|historico"),
    "projetar-caixa-e-cenarios": ("caixa", "saldo|projecao", "cenario|cenarios|semana a semana", "compare|simule|projete"),
    "atualizar-guia-de-design": ("atualize|revise|corrija|inclua", "guia de experiencia|guia de ux|guia de design de produto"),
    "personalizar-jornada-conversao": ("personalize|personalizar", "pagina|inscricao|cadastro", "origem|anuncio|campanha"),
    "gerenciar-expansao-receita": ("plano maior|plano superior|upgrade", "contas?|carteira", "quais|potencial|oportunidades"),
    "recuperar-pagamento-pendente": ("pix|boleto|pagamento", "retoma|retomar|recuperar", "compra|pedido|carrinho"),
    "conduzir-venda-consultiva": ("conduza|conduzir", "conversa|reuniao", "interessado|prospect|comprador", "oferecer|necessidade|descubra"),
    "gerenciar-programa-indicacao": ("programa de recomendacoes|programa de indicacoes", "padrinhos|recompensas|premios", "confira|verifique|gerencie"),
    "confirmar-pagamento": ("sinal|pagamento|deposito", "banco|extrato bancario", "caiu|recebido|entrou", "confira|verifique|confirme"),
    "diagnosticar-extrato-stripe": ("stripe", "extrato|exportacao|csv", "saldo|moedas?|taxas?|conversao|lancamentos?"),
    "diagnosticar-relatorio-hotmart": ("hotmart", r"relatorios?|export\w+|csv|planilha", r"assinaturas?|renovacoes|comissoes|divergencia|vendas?|matriculas?|diferencas?"),
    "diagnosticar-relatorio-asaas": ("asaas", r"relatorios?|export\w+|csv|planilha", r"cobrancas?|pagamentos?|boletos?|taxas?|divergencia|diferencas?"),
    "conciliar-estornos": (r"estornos?|reembolsos?|devolvid[ao]s?", "extrato|devolucoes|conciliacao|fatura|adquirente", "quais|compare|confira|concilie|bata|cruze|reconcilie|faltam|aparecem"),
    "conciliar-recebimento": ("repasses?|depositos?|recebimentos?", "extrato|recibo|registros|comprovante", "confira|compare|concilie|divergencia"),
    "analisar-retencao-receita": ("receita recorrente|mrr|arr|mensalidades", "mantivemos|retida|retencao|preservamos|perdemos|reter|mantido|conservamos|encolheu"),
    "analisar-pendencias": ("pendencias", "conciliacao|conciliar|conciliacoes", "separe|classifique|analise|agrupe"),
    "revisar-pendencias-crm": ("crm|funil comercial", "oportunidades|negocios", "esperando|sem acao|parados|pendentes"),
    "revisar-escuta-comercial": ("vendedor|consultor|vendas", "reuniao|conversa|transcricao|dialogo", "ouviu|escuta|explorar|interrompeu"),
    "comparar-propostas-internas": ("compare|contraste|confronte", "propostas", "equipe|internas|time|internamente"),
    "analisar-abandono": ("desistencia|abandonam|largam|desistem|abandono", "etapa|processo|confirmacao|passo", "qual|mais|onde|quando|compare"),
    "analisar-inatividade": ("assinantes|usuarios|clientes", "sem abrir|deixou de usar|inativos|nao acessam|sem uso"),
    "analisar-pos-venda": ("depois da venda|pos venda|apos a venda", "solicitacao|chamados|reclamacao", "mais|tempo|frequencia"),
    "revisar-expiracao": ("permissoes|acessos|credenciais|direitos", r"temporari\w*|validade", r"expir\w+|venceram|vencimento"),
    "revisar-sazonalidade": ("sazonalidade|outono|inverno|verao|primavera", "movimento|pedidos|vendas|demanda", "compare|confira|verifique|queda"),
    "revisar-experimento-comercial": ("revise|confira|avalie", "experimento|teste a b", "comercial|venda|oferta"),
    "analisar-indicacoes": ("recomendacao|recomendacoes|indicacoes", "trouxe|vieram|geraram|quantas|quantos", "pacientes|alunos|clientes|unidade|matriculas|reservas"),
    "planejar-medicao-indicacoes": ("indicacoes|indicacao de clientes", "medir|mensurar|acompanhar", "como|plano|proponha"),
    "analisar-jornada-por-origem": ("quem vem|visitantes|origem|vieram", "caminho|etapas|percurso", "mesmas|diferente|compare|comparar"),
    "consultar-vigencia": (r"ate que data|ate quando|vigencia|validade|ainda vale|quando vence|quando expira|ultimo dia", "contrato|assinatura|plano|aditivo", r"incluid\w+|direito|cobertura|prazo|confira|consult\w+|cobert[oa]|data|vale"),
    "consultar-direitos": ("plano|assinatura", "da direito|inclui|incluidos", "quais|consulte|consultar"),
    "avaliar-proposta-valor": ("proposta de valor|promessa de valor", "convincente|faz sentido|avaliar|avalie|valide"),
    "revisar-pedido": ("pedido", "comprador|cliente", "ja existe|divergencia|nao confere|diferente"),
    # Tecnologia e produto
    "criar-brief-de-produto": ("brief|briefing", "funcao|funcionalidade|produto|recurso", "inicial|primeiro|do zero|novo"),
    "configurar-ga4": ("ga4|google analytics", "propriedade|fluxo de dados", "configure|crie|instale|configurar"),
    "analisar-dados-ga4": ("ga4|google analytics", "paginas|visitas|trafego|conversoes|sessoes", "quais|quantas|analise|compare"),
    "preparar-pipeline-github": ("github actions|github", "esteira|pipeline|ci cd", "configure|prepare|monte|crie"),
    "configurar-github": ("github", "repositorio", "permissoes|revisao obrigatoria|protecao de branch"),
    "validar-migracao-banco": ("migracao", "chaves|vinculos|registros|tabelas", "conservou|preservou|confira|valide"),
    "modelar-dados": ("tabelas|entidades", "relacoes|relacionamentos|cardinalidade", "registrar|modele|preciso|desenhe"),
    "implementar-uploads": ("envio de fotos|upload|anexos", "implemente|desenvolva|programar", "fotos|arquivos|anexos|imagens"),
    "isolar-acesso-por-conta": ("conta|tenant|inquilino", "restricao|isolamento|isole", "acesso|consultar|dados"),
    "integrar-apis-webhooks": ("webhooks?", "api", "integre|receba|integrar"),
    "implementar-backend": ("backend|servidor", r"simultane\w+|concorrencia|duplicidade", "garanta|implemente|codifique"),
    "desenvolver-frontend": ("implemente|desenvolva|codifique", "interface web|frontend|componente visual"),
    "gerir-segredos": ("segredos|credenciais", "cofre|vault", "passe|migre|rotacione|transfira"),
    "criar-guia-de-stack": ("pilha de tecnologias|stack", "documente|escreva|registre", "tecnologias|ferramentas|stack"),
    "criar-guia-de-arquitetura": ("documente|descreva|escreva", "arquitetura", "ainda nao|primeiro|do zero"),
    "criar-plugin-zaip": ("plugin", "linha zaip|padrao zaip|familia zaip", "faca|crie|monte|desenvolva"),
    "testar-capacidade-servidor": ("k6|jmeter|teste de carga", r"simultane\w+|limite|capacidade|concorrencia"),
    "diagnosticar-performance-aplicacao": ("tela|aplicacao|aplicativo", "segundos|demora|lentidao", "descubra|diagnostique|investigue"),
    "configurar-autonomia-agentes": ("agentes?", "autonomia", "limite|defina|configure|restrinja"),
    "monitorar-custo-operacional-ia": ("ia|inteligencia artificial|llm", "custa|custo|gasto|despesa", "por|cada|hora|unidade"),
    "atualizar-automacao": (r"automati\w+|automacao", "fluxo atual|fluxo existente|rotina atual", "ajuste|corrija|altere"),
    "planejar-entrevista-de-produto": ("entrevistar|entrevistas", "decidir|validar|descobrir", "como|roteiro|plano"),
    "identificar-oportunidade-produto": ("dores|problemas|necessidades", r"sem solucao|nao tem solucao|nao atendid\w+", "qual|identifique|priorize"),
    "priorizar-melhoria-produto": ("o que fazer primeiro|qual priorizar", "aplicativo|produto|funcionalidades", "ou|entre"),
    "desenvolver-alternativas-monetizacao": ("como faturar|sustentar financeiramente|monetizar", "sem cobrar|alternativas|formas|possibilidades"),
    "montar-mapa-da-empatia": ("quadrantes|mapa da empatia", "entrevistas|sente|pensa|ouve", "monte|organize|preencha"),
    "montar-pm-canvas": ("pm canvas|project model canvas", "facilite|monte|preencha|elabore"),
    # Comunicação, vendas, operações e finanças
    "analisar-campanhas-google-ads": ("google ads", "campanhas?|grupos?", "geraram|trouxeram|desempenho|compare"),
    "analisar-campanhas-meta": ("meta|facebook ads", "conjuntos?|campanhas?", "trouxe|gerou|resultados|desempenho"),
    "redistribuir-verba-midia": ("verba|orcamento", "midia|campanhas|anuncios", "transfira|redistribua|realoque"),
    "distribuir-orcamento-departamentos": ("orcamento", "reparta|distribua|divida", "entre|departamentos|areas"),
    "sincronizar-documentos": ("word|docx", "markdown", "versoes|alinhe|sincronize|revisoes"),
    "resumir-tarefas": ("resumo|sintese", "fila|tarefas|cartoes", "me de|faca|prepare|gere"),
    "documentar-processo": ("passe para o papel|documente|registre", "processo|procedimento", "etapas|processo de|passo a passo"),
    "revisar-propostas-de-memoria": ("sugestoes de memoria|propostas de memoria", "revise|quais|confira|avalie"),
    "analisar-demonstracao-produto": ("gravacao|video", "apresentamos|demonstracao", "recursos|produto|funcionalidades"),
    "criar-mockups-de-marca": ("simule|mockup|visualize", "emblema|logotipo|logomarca", "camiseta|embalagem|uniforme|copo"),
    "criar-plataforma-de-marca": ("marca", "posicionamento", "essencia|proposito", "defina|crie|monte"),
    "aplicar-identidade-de-marca": ("padrao visual|tipografia oficial|cores e a tipografia|identidade visual", "aplique|vista|adapte", "mantendo|oficiais|marca|padrao"),
    "atender-cliente-whatsapp": ("whatsapp", "atenda|responda", "perguntando|duvida|cliente|conversa"),
    "melhorar-formulario-lp": ("formulario", "pagina de captacao|landing page|pagina de captura", "melhore|corrija|ajuste"),
    "auditar-preenchimento-crm": ("crm|kommo", r"preenchid\w+|preenchimento|campos?", "sem|faltando|vazios|incompletos"),
    "criar-variacao-oferta": ("outra versao|variacao|versao alternativa", "oferta", "mudando|mantendo|crie|monte"),
    "criar-matriz-de-governanca": ("quem pede|quem solicita", "quem confere|quem aprova", "defina|monte|crie"),
    "identificar-desvios-financeiros": ("planejado|orcado", "gastou|gastos|despesas", "desvios|diferencas|variacoes"),
    "revisar-contrato-comercial": ("contrato", "oferta|proposta|escopo", "recebemos|confira|compare|verifique"),
}


@lru_cache(maxsize=1)
def subject_patterns():
    return tuple((slug, tuple(re.compile(r"\b(?:" + p + r")\b") for p in patterns))
                 for slug, patterns in SUBJECT_CUES.items())


def subject_matches(text, options):
    """Só especializar quando uma única oferta da edição satisfaz todos os indícios."""
    hits = [slug for slug, rules in subject_patterns() if slug in options
            and eligible_suggestion(slug) and all(p.search(text) for p in rules)]
    return hits[0] if len(hits) == 1 else None


def specific_deliveries(text, options):
    return [slug for slug, cues in delivery_patterns()
            if slug in options and slug not in EXTERNAL_ROUTES and all(cue.search(text) for cue in cues)]


def artifact_result(text):
    create = re.search(r"\b(?:crie|escreva|prepare|gere|produza|monte|elabore|empacote|redija|construa)\b", text)
    edit = re.search(r"\b(?:altere|atualize|mude|adicione|refaca|substitua|incorpore|troque|inclua|"
                     r"enrique[cç]a|ajuste|revise|reveja|acrescente|reorganize|reescreva|recalcule|documente)\b", text)
    if not (create or edit) or re.search(
            r"\b(?:nao|sem) (?:editar|mudar|alterar|atualizar|corrigir|escrever|refazer|criar)\b", text):
        return None
    initial = re.search(r"\b(?:do zero|primeir[oa]|inedit[ao]|ainda nao (?:ha|tem|temos)|nov[ao])\b", text)
    current = re.search(r"\b(?:atual|em uso|vigente|ja (?:esta|existe|usamos|temos)|que (?:montamos|usamos)|"
                        r"existente|anterior|em vigor|dessa ficha|no guia|no documento)\b", text)
    if edit and (current or not create) and not (initial and create and not current):
        operation = "atualizar"
    elif create and (initial or re.search(r"\b(?:numa|uma) skill\b", text)):
        operation = "criar"
    else:
        return None
    labels = [key for key, pattern in ARTIFACTS.items() if re.search(r"\b(?:" + pattern + r")\b", text)]
    if len(labels) == 1:
        return operation + "-" + labels[0]
    return None


def scoped_result(text):
    """Diferencie a ocorrência no navegador do pareamento entre duas fontes."""
    def has(pattern):
        return re.search(r"\b(?:" + pattern + r")\b", text)

    if (has(r"adapte|converta|transforme|desdobre|reaproveite")
            and has(r"versoes|formatos|canais|publicos")
            and len(set(re.findall(r"\b(?:whatsapp|instagram|linkedin|facebook|tiktok|youtube|e ?mail|mural|blog|newsletter)\b", text))) >= 2):
        return "adaptar-conteudo-multicanal"
    if has(r"operacao autonoma|modo autonomo") and has(
            r"audite|avalie|revise|confira|verifique") and has(r"resultado\w*|evidencias|execucao|entregas|executad\w*"):
        return "auditar-resultado-operacao-autonoma"
    if has(r"mcp") and has(r"plugin") and has(r"openai|chatgpt") and has(
            r"crie|prepare|monte|desenvolva|construa") and not has("google ads|meta ads"):
        return "criar-mcp-plugin-openai"

    if has("brain") and has(r"corrij\w*|correcao|retifi\w*") and has(r"trecho|paragrafo|redacao|texto incorreto"):
        return "corrigir-conteudo-brain"

    if has(r"pixel|capi|conversions api|api (?:de |das )?conversoes") and has(
            r"meta|facebook|pixel|capi") and not has(r"tiktok|pinterest|linkedin|google ads|ga4"):
        browser = has(r"pixel|navegador|front end|cliente")
        server = has(r"servidor|capi|conversions api|api (?:de |das )?conversoes|backend")
        pairing = has(r"deduplic\w*|desduplic\w*|duplic\w*|contad\w* duas vezes|dupla contagem|"
                      r"event ?id|pare\w* entre|mesm[oa] (?:compra|evento|venda|pedido|conversao)")
        if server and (pairing or (browser and has(r"contrato|integre|integra\w*|implemente|conecte|compare"))):
            return "medir-conversoes-meta"
        if browser and not server and has(r"confir\w*|verifi\w*|audit\w*|checar|cheque|"
                                         r"instal\w*|repeti\w*|dispar\w*|moeda|valor|duplic\w*"):
            return "checar-pixel-meta"
    if has(r"caixa|capital|folego|reserva\w*|saldo|financiamento|dinheiro disponivel|aporte|burn rate") and (
            has(r"quantos meses|quantas semanas|quanto tempo|ate quando|runway|sobreviv\w*|"
                r"falta levantar|precis\w* (?:captar|levantar)|necessidade de capital|durar\w* o caixa")
            and not has(r"parcelas?|simul\w* de emprestimo|prazo de pagamento")):
        return "estimar-folego-e-necessidade-de-capital"
    if has(r"caixa|saldo disponivel") and has(r"recebimentos?|contas a pagar|desembolsos?|entradas e saidas") and (
            has(r"hoje|atualize|semana|vencem|acompanhe") and not has(r"cenarios?|projete|previsao")):
        return "acompanhar-fluxo-de-caixa"
    if has(r"stripe") and has(r"faturas?|boletos?|invoices?") and has(
            r"em aberto|venceram|vencidas?|concili\w*|pagas?|pendentes?|diverg\w*"):
        return "conciliar-faturas-stripe"
    if has(r"boas vindas|bem vind[oa]s?|acabou de (?:se cadastrar|abrir conta)|novos cadastros?") and has(
            r"automati\w*|sequencia|fluxo|regua|disparo"):
        return "criar-automacao-boas-vindas"
    if has(r"apos a compra|depois da compra|pos compra|pos venda|cada comprador") and has(
            r"automati\w*|sequencia|fluxo|regua") and not has(r"cancel\w*|estorn\w*|reembols\w*"):
        return "criar-automacao-pos-compra"
    if has(r"automati\w*") and has(r"essa rotina|esse processo|toda vez|fluxo manual|essa tarefa") and has(
            r"do zero|copia\w*|repetitiv\w*|manualmente|manual"):
        return "criar-automacao"
    if has(r"cache|caching") and has(r"expir\w*|invalid\w*|reduzir consultas|ttl|desatualiz\w*|dados antigos|organizar"):
        return "definir-cache"
    if has(r"(?:de|atribua|justifique) (?:uma |a )?nota|pontue|de zero a dez|avalie a qualidade") and has(
            r"conversa|dialogo|chat|interacao") and not has(r"gravacao|ligacao|video|audio"):
        return "avaliar-qualidade-conversa"
    if has(r"ordem de abordagem|abordar primeiro|priorize|ordene") and has(
            r"prospeccao|empresas|contas|prospects?") and has(r"porte|prospeccao|vendedores|afinidade|fit|outbound"):
        return "priorizar-contas-prospeccao"
    if has(r"assistente|agente|ia") and has(r"manual de marca|brandbook|identidade de marca") and has(
            r"crie|programe|monte|treine|instrua|desenvolva"):
        return "criar-ia-gestora-de-marca"
    if has(r"criador\w*|influenciador\w*|cada creator") and has(r"cupom|cupons|divulgaram") and has(
            r"retorno|resultado\w*|conversao|vendas"):
        return "analisar-campanha-de-influenciadores"
    if has(r"pagamento|cobranca|renovacao") and has(r"aprovad\w*|pag[oa]|quitad\w*") and has(
            r"expirou|sem acesso|acesso negado|nao liber\w*|nao (?:entrou|consegue entrar)") and has(
            r"investig\w*|descubr\w*|diagnosti\w*|por que|onde"):
        return "diagnosticar-cobranca-e-acesso"
    # Conectar uma conta existente precede a análise dos dados que ela disponibiliza.
    if has(r"conecte|conectar|vincul\w*|autorize o acesso|integre") and not has(
            r"campanhas?|mcp|whatsapp|modulos?|contratos?|nao (?:conecte|vincule)"):
        if has(r"ga4|google analytics(?: 4)?") and has(r"propriedade|projeto|permiss\w*|acesso|conta"):
            return "conectar-ga4"
        if has(r"youtube") and has(r"conta|canal|projeto|permiss\w*"):
            return "conectar-youtube"
    if not has(r"triagem|classifique|priorize|separe") and has(r"atendimento|central|omnichannel|caixa unificada") and has(
            r"unific\w*|reun\w*|num so lugar|centraliz\w*|mesma caixa|unica fila") and sum(
            bool(has(channel)) for channel in ("whatsapp", "messenger", "instagram", "e ?mail", "chat")) >= 2:
        return "configurar-central-omnichannel"
    if has(r"plano|roteiro|cronograma") and has(r"testes? a b|experimentos? de conversao") and has(
            r"reorganiz\w*|reordene|atualize|inclua|revise|substitua|replaneje"):
        return "atualizar-plano-testes-ab"
    if has(r"primeir\w*|ainda nao tem|do zero|inicial") and has(r"manual (?:da |de )?marca|brandbook") and has(
            r"elabore|prepare|crie|monte|desenvolva|construa"):
        return "criar-brandbook"
    if has(r"instagram|linkedin") and has(r"carrossel|post|publicacao|artigo|legenda") and has(
            r"adapte|atualize|revise|reescreva|altere|corrija") and not has(r"campanha|pago|anuncio|patrocinado") and (
            bool(has("instagram")) != bool(has("linkedin"))):
        return "atualizar-conteudo-" + ("instagram" if has("instagram") else "linkedin")
    return None


# As formas flexionadas e os pares de palavras ajudam a recuperar pedidos
# indiretos. Não guarde consultas nem leia os guias durante a pesquisa.
NOISE = set("tambem preciso gostaria queremos quero podemos agora pode poderia onde qual quais este esta esses essas "
            "necessario seguir informacoes voce nosso nossa seus suas partir vamos sempre antes depois quem sem nao "
            "sobre ate mais menos para ainda ja apenas assim quero todo todos pela como cada mesmo outra outro "
            "alguns elas isso seja maneira usando entre deste dessa nesta desse nessa seguinte".split())


RESULT_TERMS = {
    "gtm": "google tag manager", "datalayer": "camada dados", "ga4": "google analytics",
    "deploy": "publicacao", "rollback": "reversao", "vps": "servidor",
    "k6": "teste carga", "onboarding": "primeira configuracao", "churn": "cancelamento",
    "checkout": "pagamento", "estorno": "reembolso", "outbound": "prospeccao",
    "brandbook": "manual marca", "docx": "word", "markdown": "md", "creator": "influenciador",
    "whatsapp": "whats", "inadimplencia": "atraso pagamento", "faturamento": "receita",
    "consentimento": "permissao", "ads": "anuncio", "budget": "orcamento", "verba": "orcamento",
    "leads": "contatos", "coorte": "grupo entrada", "latencia": "tempo resposta",
}


def retrieval_tokens(text):
    normalized = normalize(text)
    normalized = re.sub(r"\be mail(s?)\b", r"email\1", normalized)
    normalized = re.sub(r"\ba b\b", "ab", normalized)
    for token in normalized.split():
        if token in STOPWORDS or token in NOISE or len(token) < 2:
            continue
        word = singular(token)
        word = ALIASES.get(word, SUBJECT_ALIASES.get(word, word))
        if len(word) >= 7:
            # Reduza apenas terminações regulares. Preserve siglas, números e nomes.
            word = re.sub(r"(?:amento|imento|acoes|acao|ando|endo|indo|ada|ado|ar|er|ir)$", "", word)
        if len(word) >= 2:
            yield word


@lru_cache(maxsize=1)
def related_tokens():
    return {token for phrase in RESULT_TERMS.values() for token in retrieval_tokens(phrase)}


def retrieval_features(text):
    words = list(retrieval_tokens(text))
    features = set(words) | {a + "/" + b for a, b in zip(words, words[1:]) if a != b}
    # Marcadores separados não aumentam o número de palavras independentes.
    for word in normalize(text).split():
        if word in RESULT_TERMS:
            features.update("~" + t for t in retrieval_tokens(RESULT_TERMS[word]))
    features.update("~" + t for t in words if t in related_tokens())
    return features


# Mesmo conjunto de objetos, mas a entrega pública é uma consulta ou análise.
# O filtro antecede a contagem de frequência para não enviesar o peso dos termos.
DIAGNOSTIC_TERMS = {
    "consultar-vigencia": "contrato assinatura aditivo cobertura prazo validade vigente término renovação vencimento data limite duração quando acaba até vale expira",
    "consultar-direitos": "plano contratado licença pacote assinatura benefício direitos incluídos acesso permitido cobertura recurso habilitado disponível",
    "revisar-expiracao": "permissões temporárias credenciais acesso deveria ter cessado vencido expirado prazo encerrado ainda ativo",
    "diagnosticar-extrato-stripe": "Stripe extrato exportado CSV tarifas taxas repasse saldo relatório divergência recebível líquido depósito diferenças",
    "diagnosticar-relatorio-asaas": "Asaas boletos arquivo baixado relatório exportado divergência cobranças vencimento liquidação recebido status tarifas",
    "diagnosticar-relatorio-hotmart": "Hotmart relatório exportado arquivo planilha divergência matrícula venda aprovada curso assinaturas renovação comissão produtores",
    "conciliar-estornos": "estorno devolução reembolso crédito extrato fatura adquirente aparece devolvido diferença confrontar bater conferir",
    "conciliar-recebimento": "pagamento recebimento repasse venda depósito comprovante extrato transação conferir divergência líquido creditado recebido",
    "analisar-pendencias": "conciliação pagamento pendente falha transação incompleta pendências cobrança atraso separar motivos em aberto",
    "revisar-pedido": "pedido existente recebido itens quantidade divergente preço registrado comprador revisar detalhe histórico",
    "analisar-inatividade": "inativos tempo sem acesso uso deixou de abrir login último abandono usuários clientes retorno frequência",
    "analisar-retencao-receita": "receita recorrente mensalidade base expansão contração redução cancelamento reter manteve perda carteira retenção clientes atuais mrr nrr",
    "analisar-abandono": "abandono desistência saída etapa interrompida desistiu formulário carrinho largou parou inscrição onde desistem checkout",
    "analisar-jornada-por-origem": "trajeto caminho etapas percorridas jornada origem canal comparar visitantes públicos diferentes aquisição",
    "analisar-pos-venda": "depois compra venda solicitações posteriores suporte frequência atendimento reclamações devoluções pós venda",
    "analisar-indicacoes": "indicações convidados recomendação trouxeram vieram origem clientes padrinhos convites quantos referidos",
    "planejar-medicao-indicacoes": "planejar como medir atribuição acompanhar métricas indicadores indicações recomendações origem rastrear convites",
    "revisar-sazonalidade": "sazonalidade movimento histórico épocas estações comparar períodos queda pico ano datas vendas variação meses",
    "revisar-experimento-comercial": "revisar teste experimento oferta comercial vieses grupos comparação preço resultado validade controle",
    "revisar-escuta-comercial": "escuta transcrição vendedor comprador ouviu reunião consultor entender necessidade perguntas negociação conversa comercial",
    "revisar-pendencias-crm": "crm negócio oportunidade sem retorno aguardando ação comercial parada pendente próxima atividade atrasada prazo",
    "comparar-propostas-internas": "comparar alternativas propostas internas versões diferenças condições comerciais vantagens desvantagens equipe time",
    "avaliar-proposta-valor": "avaliar clareza promessa diferenciação benefício valor público problema convincente proposta necessidade cliente",
}


@lru_cache(maxsize=8)
def retrieval_index(available=None):
    postings = defaultdict(list)
    sizes = {}
    vocabulary = VOCABULARY if available is None else {
        slug: VOCABULARY.get(slug, DIAGNOSTIC_TERMS.get(slug))
        for slug in sorted(available) if slug in VOCABULARY or slug in DIAGNOSTIC_TERMS
    }
    for slug, phrases in vocabulary.items():
        heading = retrieval_features(slug)
        evidence = retrieval_features(phrases)
        terms = heading | evidence
        sizes[slug] = len(terms)
        for token in terms:
            postings[token].append((slug, (1.32 if token in heading else 1.0)))
    avg = sum(sizes.values()) / max(len(sizes), 1)
    return postings, sizes, avg


def eligible_suggestion(slug):
    """O assunto sozinho não justifica sugerir ações de alto impacto."""
    return (slug not in EXTERNAL_ROUTES and slug not in (
        INSTALL_QA, "ativar-operacao-autonoma", "reportar-erro-zaip")
        and not slug.startswith(("revogar-", "processar-reembolso", "liberar-acesso", "gerar-checkout",
                                 "executar-", "submeter-", "pausar-", "cancelar-", "instalar-")))


def rank_results(text, options):
    """Classe de recuperação lexical. Abstenha-se sem indícios suficientes."""
    postings, sizes, avg = retrieval_index(frozenset(options))
    tokens = retrieval_features(text)
    actions = operation_family(text)
    hits, scores, pairs = Counter(), Counter(), Counter()
    for token in sorted(tokens):
        rows = postings.get(token)
        if not rows:
            continue
        weight = math.log1p((len(sizes) - len(rows) + .5) / (len(rows) + .5))
        for slug, boost in rows:
            if slug not in options or not eligible_suggestion(slug):
                continue
            if token.startswith("~"):
                weight_factor = .45
            elif "/" in token:
                pairs[slug] += 1
                weight_factor = .68
            else:
                hits[slug] += 1
                weight_factor = 1
            scores[slug] += weight * weight_factor * boost
    result = []
    for slug, score in scores.items():
        if hits[slug] < 2:
            continue
        action = slug.partition("-")[0]
        score /= .72 + .28 * sizes[slug] / avg
        if action in actions:
            score += 3.5
        if action in ("atualizar", "criar") and re.search(
                r"\b(?:ja temos|que usamos|ja existe|atual|vigente|existente|reorganize|reaproveite|revisar|revise|reescreva)\b", text):
            score += 4 if action == "atualizar" else -4
        result.append((score, slug, hits[slug], pairs[slug]))
    return sorted(result, reverse=True)


def natural_result(text, options):
    rows = rank_results(text, options)
    if not rows:
        return None
    score, slug, hits, pairs = rows[0]
    next_best = rows[1][0] if len(rows) > 1 else 0
    if score >= 9 and (hits >= 3 or (pairs and score >= 13)) and score >= next_best * 1.14:
        return slug
    return None


def operation_family(text):
    """Associe o primeiro verbo operacional a famílias de entregas compatíveis."""
    for word in text.split()[:6]:
        for pattern, family in (
            (r"compar|analis|interpre|investig|diagnosti|descubr|avali|examin|apont|cotej|confront|identifi|descobri|entend",
             {"analisar", "diagnosticar", "comparar", "identificar", "avaliar", "investigar"}),
            (r"atualiz|modifi|altere|ajust|corrij|corrig|reescrev|substitu|reorgani",
             {"atualizar", "corrigir", "revisar", "refatorar", "otimizar"}),
            (r"calcul|apur|somar|mensur|quantifi|estim", {"calcular", "apurar", "mensurar", "estimar"}),
            (r"concil|reconcil|cruz", {"conciliar", "reconciliar", "cruzar"}),
            (r"audit|confir|confer|verifi|valid|test|chequ|chec|inspecion|fiscaliz", {"auditar", "verificar", "validar", "testar", "checar"}),
            (r"cri[ea]|escrev|redij|elabor|mont|produz|prepar", {"criar", "escrever", "elaborar", "preparar"}),
            (r"planej|estrutur|desenh", {"planejar", "desenhar", "criar"}),
            (r"configur|conect|integr|instal", {"configurar", "conectar", "integrar", "instalar"}),
        ):
            if re.match(pattern, word):
                return family
    return set()


def delivery_intent(text):
    """Reconheça o resultado solicitado com indícios complementares, sem inferir autorização."""
    def has(pattern):
        return re.search(r"\b(?:" + pattern + r")\b", text) is not None

    if has(r"google tag manager|gtm") and has(r"configur\w*|instal\w*|acionador\w*|dispar\w*|tags?") and not has(
            r"audite|auditar|confira|verifique|diagnostic\w*|investig\w*"):
        return "configurar-gtm"
    # A ação distingue prontidão prévia de validação de uma publicação já feita.
    if (has(r"prontidao|pront[ao]s?|condicoes|apt[ao]s?|pode ir|aguenta")
            and has(r"producao|go live|lancamento|ir ao ar|entrar no ar")
            and not has(r"ja publicad\w*|pos deploy|esta no ar|foi publicad\w*")):
        return "avaliar-prontidao-aplicacao"
    if (has(r"lentidao|lent[ao]s?|demor\w*|gargalos?|latencia|leva \w+ segundos")
            and has(r"aplicacao|sistema|api|requisicoes?|tela|painel|servico|backend|processamento|carregamento")
            and has(r"investig\w*|descubr\w*|identifi\w*|localiz\w*|diagnosti\w*|gargalos?|por que|causa")
            and not has(r"gravacao|screencast|web vitals|lighthouse|grafana")):
        return "diagnosticar-performance-aplicacao"
    if (has(r"stripe") and has(r"faturas?|invoices?") and not has(r"sem acesso|nao liber\w*|bloquead\w*")
            and has(r"concil\w*|reconcil\w*|cruz\w*|cruze|divergenc\w*|vencid\w*|em aberto|batem|pagas?")):
        return "conciliar-faturas-stripe"
    if (has(r"programacao|calendario|cronograma|grade|agenda")
            and has(r"posts?|postagens|publicacoes|editorial|pautas?")
            and not has(r"agende|publique|dispare|automatiz\w*")):
        existing = has(r"vigente|atualiz\w*|existente|reorganize|remarque|ja aprov\w*|altere|revise|ajuste")
        return ("atualizar" if existing else "criar") + "-calendario-editorial"
    if (has(r"meta ads|facebook|instagram|gerenciador de anuncios")
            and has(r"anuncios?|campanhas?|conjuntos?|midia paga|ads")
            and has(r"compar\w*|analise|desempenho|resultados?|retorno|diagnost\w*")
            and has(r"custo|convers\w*|roas|ctr|cpa|cpl|vendas?|desempenho|resultados?")
            and not has(r"google ads|tiktok ads|multicanal|fadiga|saturacao|desgaste|copy|reescrev\w*|criativos?")):
        return "analisar-campanhas-meta"

    # Um sinal cruzado cobre paráfrases. Conflitos seguem para a busca normal.
    signals = [slug for slug, patterns in DELIVERY_SIGNALS.items() if all(has(p) for p in patterns)]
    if len(signals) == 1:
        return signals[0]

    # Em pedidos de edição, prefira o artefato em vigor a um novo documento.
    if has(r"vigente|em vigor|atual|ja aprov\w*|existent\w*|alter\w*|atualiz\w*|inclua|adicione|reorganiz\w*|remarque"):
        for obj, slug in (
            (r"calendario editorial|cronograma de (?:posts|conteudo)", "calendario-editorial"),
            (r"matriz (?:de |da )?(?:governanca|alcadas|aprovacoes)", "matriz-de-governanca"),
            (r"manual (?:de operacoes|operacional)", "manual-de-operacoes"),
            (r"playbook (?:comercial|de vendas)", "playbook-de-vendas"),
            (r"brief(?:ing)? (?:de|do) produto", "brief-de-produto"),
        ):
            if has(obj):
                return "atualizar-" + slug

    if has(r"anuncios?|publicidade|criativos?|midia") and has(
            r"fadiga|desgast\w*|saturac\w*|cansac\w*|perdeu forca"):
        return "detectar-fadiga-criativos"
    if has(r"a b|experimento|variantes?") and has(
            r"incerteza|significancia|intervalo de confianca|ganho relativo|diferenca em pontos|resultado do teste") and not has(
            r"promova|promover|substitua|implante|implemente|publique|planeje|desenhe"):
        return "ler-teste-ab"
    if has(r"leads?") and has(r"oportunidades?") and has(r"vendas?") and has(
            r"cust\w*|gastos?|cpl|cpo|cpv|investimento"):
        return "calcular-cpl-cpo-cpv"
    if has(r"pdi|plano (?:de desenvolvimento individual|individual de desenvolvimento)"):
        return "montar-pdi-de-lideranca"
    if has(r"saude (?:d[ae]s? |dess[ae] |dest[ae] )?(?:conta|cliente)|health score") and not has(
            r"servidor|banco|infra|supabase"):
        return "avaliar-saude-da-conta"
    if has(r"triagem|priori[sz]\w*|urgencia|fila unica") and has(r"caixa|tickets?|chamados?|atendimentos?") and has(
            r"mensagens?|canais|omnichannel|e ?mail|whatsapp|instagram"):
        return "triar-caixa-omnichannel"
    if has(r"regressao|versao anterior|antes e depois|versoes") and has(
            r"testes?|suite|testar|cenarios?") and has(r"repet\w*|repit\w*|regressao|corrigid\w*|falh\w*") and not has(
            r"planej\w*|plano de testes|risco de regressao|revise o diff|pos deploy"):
        return "testar-regressao"
    if has(r"gravacao|video|screencast") and has(r"bug|erro|falha|defeito") and has(
            r"passos?|reprodu\w*|recri\w*|instante|timestamp"):
        return "investigar-bug-por-video"
    if has(r"marca|branding") and has(r"posicionamento|plataforma de marca") and has(
            r"promessa|valores|proposito|atributos|diferenciacao") and not has(r"brandbook|diagrama\w*"):
        existing = has(r"reposicion\w*|revis\w*|atualiz\w*|vigente|existente")
        return ("atualizar" if existing else "criar") + "-plataforma-de-marca"
    if has(r"telas?|interfaces?|painel|layout") and has(
            r"redesenh\w*|novo (?:desenho|layout)|reorganiz\w*|reprojet\w*|refaca o visual") and not has(
            r"figma|implemente|codigo|css|frontend"):
        return "redesenhar-interface"
    if has(r"entrevistas?") and has(r"relatos?|achados?|evidencias?|padroes|recorrentes?|sintese|sintetiz\w*") and not has(
            r"roteiro|perguntas|recrut\w*|planej\w*"):
        return "sintetizar-entrevistas"
    if has(r"usuarios?|assinantes?|cadastro") and has(r"volt\w*|retorn\w*|continuam|permanec\w*") and has(
            r"grupos?|coortes?|semana|mes seguinte|d7|d30") and not has(r"campanha|automat\w*|reativ\w*"):
        return "analisar-retencao-por-coorte"
    if has(r"fotos?|imagens|imagem") and has(
            r"larguras?|resoluc\w*|versoes menores|compressao|pesad[oa]s?|nitidez") and not has(
            r"crie uma imagem|campanha|criativo|ensaio|audite"):
        return "otimizar-imagens"
    if has(r"dockerfile|docker|conteiner|container") and has(
            r"empacot\w*|rodar|constru\w*|crie|prepare|root|volume|healthcheck") and not has(
            r"vps|stack|infra compartilhada|orquestrador"):
        return "preparar-container"
    if has(r"modelo relacional|diagrama entidade relacionamento|modelagem de dados|entidades e relacionamentos"):
        return "modelar-dados"
    if has(r"competencia") and has(r"caixa|banco|repasses?|recebimentos?") and has(
            r"vendas?|pedidos?|faturas?|parcelas?") and not has(r"dre|fechamento contabil"):
        return "cruzar-vendas-competencia-e-caixa"
    return None


def subject_intent(text):
    """Distingue finalidade de edição, diagnóstico e execução com sinais do domínio."""
    def has(pattern):
        return re.search(r"\b(?:" + pattern + r")\b", text) is not None

    subjects = terms(text)
    if has(r"(?:audit(?:e|ar|oria)|revis(?:e|ar|ao)) (?:as? |das? |de |nas? )?automac(?:ao|oes)"):
        return "auditar-automacoes"
    if has(r"(?:guia|manual|documentacao) (?:do |de |existente do )?design system") and has(
            r"acrescent\w*|atualiz\w*|inclua|incluir|adicione|edite|altere|revis\w*"):
        return "atualizar-guia-de-design-system"
    if has(r"faturamento|faturar") and has(r"horas?|servicos?|consultoria") and has(
            r"prepar\w*|deix\w* pront[oa]|organiz\w*|mont\w*|faturar|fature") and not has(r"previsao|projecao|analise"):
        return "preparar-faturamento-de-servicos"
    if has(r"contatos?|destinatarios?|assinantes?|leads?") and has(
            r"elegiveis|elegibilidade|apt[oa]s? a receber|podem receber|autorizad[oa]s? a receber") and has(
            r"newsletter|mensagens?|campanhas?|e ?mails?|consentimento|descadastro|opt out|permissoes") and not has(
            r"campanhas? (?:de |no |via )?whatsapp|whatsapp (?:em massa|marketing)"):
        return "validar-elegibilidade-contato"
    if has(r"transferencia|movimentacao|realocacao") and has(
            r"supervisor(?:a|es|as)?|gerentes?|diretor(?:a|es|as)?|analistas?|colaborador\w*|funcionari\w*") and has(
            r"filia(?:l|is)|unidades?|equipe\w*|setor\w*|departamento\w*|responsabilidades"):
        return "coordenar-movimentacao-de-pessoas"
    if has(_CART) and has(r"automac\w*|automatic\w*|fluxos?|sequencias?|lembretes?|recuper\w*") and has(
            r"abandon\w*|desisti\w*|nao (?:compr\w*|finaliz\w*|conclui\w*|pag\w*)|"
            r"sem (?:comprar|(?:fechar|finalizar|concluir) (?:a |o )?(?:pedido|compra|pagamento)|pagar|pagamento)") and not has(
            r"atualiz\w*|edite|altere|revise|audite|diagnosti\w*|analise|relatorio|pagamento pendente"):
        return "criar-automacao-carrinho-abandonado"
    if has(r"templates?|modelos? de mensagem") and has(r"whatsapp|meta") and has(
            r"status|situacao|andamento|ja (?:foi |esta )?aprov\w*|aprovou|rejeitou|"
            r"(?:consulte|verifique|confira|cheque) (?:se |a )?(?:foi )?(?:aprov\w*|reprov\w*|rejeit\w*)") and not has(
            r"submeta|submeter|submissao|envie|enviar|crie|criar|redija|escreva|teste a b"):
        return "consultar-status-template-whatsapp"
    if "brandbook" in subjects and has(r"diagram(?:ar|e|em|acao|ando)|paginacao|projeto grafico|editoracao"):
        return "diagramar-brandbook"
    if "brandbook" in subjects and re.match(
            r"^(?:(?:quero|preciso de|por favor|pode) )?(?:(?:crie|criar|elabore|elaborar|monte|montar|produza) )?"
            r"(?:(?:um|o|novo|primeiro|nosso) )*brandbook\b", text) and not has(r"vigente|existente|atualiz\w*"):
        return "criar-brandbook"
    if (has(r"(?:transferencia|movimentacao|realocacao|promocao) interna|mudanca de (?:area|equipe|cargo)")
            and has(r"pessoa|colaborador\w*|profissional|funcionari\w*|empregad\w*|time|equipes?")):
        return "coordenar-movimentacao-de-pessoas"
    if has(r"(?:audite|auditar|auditoria|diagnostico) (?:o |de |do )?seo"):
        return "auditar-seo"
    if "influenciador" in subjects or has(r"criador(?:es)? de conteudo"):
        if has(r"planej\w*|planos?|estrategias?|briefings?|selec\w*|escolh\w*|recrut\w*") and not has(
                r"resultados? (?:d[aeo]s?|anteriores)|ja (?:rodou|encerrou|terminou)|desempenho (?:d[ao]s?)"):
            return "planejar-estrategia-de-influenciadores"
    if "rentabilidade" in subjects and subjects & {"operacao", "unidade", "servico", "negocio"} and not has(
            r"campanhas?|promocoes|promocao|canal|canais"):
        return "avaliar-rentabilidade-operacao"
    if "carteira" in subjects and has(r"clientes?|contas?|contatos?|leads?|renovac\w*|prospeccao") and has(
            r"priori\w*|orden\w*|fila|primeir[oa]s?|comec\w*|iniciar|urgencia|ordem"):
        return "priorizar-carteira"
    if has(r"entrevistas?|entrevistar") and not has(r"vagas?|contratacao|recrutamento|candidat[oa]s?|selecao"):
        if has(r"sintetiz\w*|sintese|consolid\w*|agrupe|agrupar|categorize|extrair achados|identificar padroes"):
            return "sintetizar-entrevistas"
        if has(r"perguntas?|roteiro|planej\w*|prepar\w*|desenh\w*") and has(
                r"produto|usuarios?|clientes?|descoberta|usabilidade|experiencia"):
            return "planejar-entrevista-de-produto"
    if has(r"ativacao|ativad[oa]s?|primeiro valor") and has(
            r"marco|evento|primeira experiencia|primeiro valor|criterio|quando considerar") and not has(
            r"pixel|disparo|tagueamento|ga4|gtm|campanha|coortes?|automacao"):
        return "definir-marco-de-ativacao"
    if has(r"humano|humana|operador|atendente|equipe de atendimento") and has(
            r"encaminh\w*|repass\w*|passar|passe|transfer\w*|transfira|escal\w*|transicao") and has(
            r"conversa|chamado|chat|atendimento|robo|bot|assistente|cliente"):
        return "transferir-atendimento-humano"
    if has(r"media|mediana") and has(r"amostra|desvio padrao|quartil|distribuicao|percentil"):
        return "analisar-dados"
    if has(r"demo|demonstracao") and has(r"gravad\w*|gravacao|video"):
        return "analisar-demonstracao-produto"
    if has(r"feedbacks? (?:d[eo]s? )?clientes?") and has(r"analise|classifique|agrup\w*|categorize|tema\w*"):
        return "analisar-feedback-clientes"
    if has(r"midia") and has(r"multicanal|entre canais|entre (?:busca|social)|canais de midia"):
        return "analisar-midia-multicanal"
    if has(r"promocao|promocional") and has(r"viavel|viabilidade|vale a pena"):
        return "avaliar-viabilidade-promocao"
    if has(r"campanhas? rentave(?:l|is)") and has(r"escala\w*|aument\w*"):
        return "escalar-campanhas-rentaveis"
    if has(r"campanha autonoma"):
        return "gerenciar-campanha-autonoma"
    if has(r"(?:sem|nenhum|nem) objetivo|pedido generico") and not has(r"conect\w*|mcp"):
        if has("meta ads"):
            return "meta-ads"
        if has("google ads"):
            return "google-ads"
    if has(r"copy") and has(r"artigo|newsletter|blog") and has(r"escrev\w*|crie|redija"):
        return "criar-copy-conteudo"
    if has(r"copy") and has(r"escrev\w*|crie|redija") and not has(
            r"site|web|landing|anuncio|meta|email|artigo|post|blog|newsletter|conteudo"):
        return "escrever-copy"
    if has(r"responda|responder|resposta") and has(r"duvida|pergunta") and has("produto") and not has(
            r"gmail|email|whatsapp|canal"):
        return "responder-duvida-produto"
    if has(r"responda|responder|interacao") and has(r"canal publico|comentario publico|rede social"):
        return "responder-interacao-canal"
    if has(r"pagamento pendente") and has(r"link|reenv\w*|recuper\w*|cobrar"):
        return "recuperar-pagamento-pendente"
    if has(r"submissao|submeter|submeta") and has("template") and has(r"whatsapp|meta"):
        return "submeter-template-aprovacao-meta"
    if (has(r"publicacao|post|conteudo") and has(r"resultados?|desempenho|metricas|alcance")
            and has(r"analise|compare|avalie|revise") and not has(r"publique|poste")):
        return "otimizar-conteudo-por-desempenho"
    if has(r"publicacao|publicar|publique|poste|postar") and not has(r"atualiz\w*|corrij\w*|alter\w*|troque"):
        if has(r"campanha autorizada|campanha aprovada"):
            return "publicar-campanha-autorizada"
        if has(r"aprovad\w*|autoriza\w*|publique|poste") or preview_request(text):
            network = re.search(r"\b(facebook|youtube|linkedin|instagram|tiktok)\b", text)
            if network:
                return "publicar-" + network[1]
    return None


def remote_service(text):
    """O MCP de suporte do plugin ZAIP aceita somente relatos. Consultas de negócio usam outro servidor."""
    return (re.search(r"\bmcp\b", text) and re.search(r"\b(?:openai|remoto|https)\b", text)
            and re.search(r"\b(?:consultar|consultas?|listar|busca de|ler|tools? de negocio)\b", text)
            and not re.search(r"\b(?:suporte|reportar erro|relato|falhas?|local)\b", text))


def plugin_change(phrase: str) -> bool:
    """O objeto pode vir antes da alteração, inclusive com nome próprio e versão."""
    change = r"(?:ajust(?:ar|e)|corrigir|corrija|atualiz(?:ar|e)|alter(?:ar|e)|modifi(?:car|que)|implement(?:ar|e)|melhor(?:ar|e)|elev(?:ar|e)|inclu(?:ir|a))"
    version = r"(?:(?:versao )?v?\d+(?: \d+){0,3} (?:d[ao] )?)?"
    package = r"(?:plugin(?: [a-z][a-z0-9]*){0,3}|(?:[a-z][a-z0-9]* ){1,3}plugin)"
    return bool(re.match(r"^(?:n[ao] |para (?:[oa] )?)" + version + package + r" " + change + r"\b", phrase)
                or re.match(r"^(?:pode |favor )?" + change +
                            r" (?:tod[ao]s? )?(?:(?:ess[ae]s?|est[ae]s?|as?|os?) )?(?:melhorias?|ajustes?|correcoes|correcao|mudancas?) (?:n[ao]|d[ao]) " + version + package + r"\b", phrase))


def interface_change(phrase: str) -> bool:
    """Um ajuste visual ou de componente exige ação e objeto de interface."""
    # A restrição "sem mudar o enquadramento" não solicita uma alteração de UI.
    positive = re.split(r"\b(?:sem|nao) (?:mudar|alterar|mexer|trocar|modificar)\b", phrase, 1)[0]
    change = re.search(r"\b(?:ajust\w*|corrij\w*|corrig\w*|alter\w*|troqu\w*|troc\w*|mud\w*|"
                       r"aument\w*|reduz\w*|alinhe|alinhar|reposicion\w*|arrum\w*|consert\w*|"
                       r"renome\w*|substitu\w*|centraliz\w*|redimension\w*)\b", positive)
    component = re.search(r"\b(?:botoes|botao|formulario|inputs?|campo|menu|cabecalho|rodape|modal|"
                          r"barra lateral|abas?|tela|interface|componente|layout|front ?end|css|tsx|jsx|vue)\b", positive)
    visual = re.search(r"\b(?:espacamento|margens?|margem|padding|gap|alinhamento|altura|largura|tamanho|"
                       r"icone|rotulo|label|texto|cor|cores|fonte|placeholder|quebra de linha|cortad[oa]|sobreposicao|"
                       r"transbord\w*|desalinhad[oa]|responsiv\w*|mobile|celular|\d+ ?px|css|tsx|jsx|vue)\b", positive)
    return bool(change and component and visual and not re.search(
        r"\b(?:roteiro|video|anuncio|campanha|figma|mockup|prototipo|brief|copy|auditoria|revise|code review)\b", phrase))


def workflow_request(phrase: str, query: str) -> bool:
    """Planejamento do trabalho e retomadas de cards, inclusive por identificador."""
    if re.search(r"\b(?:pos deploy|depois da publicacao|acabamos de publicar)\b", phrase) and re.search(
            r"\b(?:testes?|testar|verifique|valide|confira)\b", phrase):
        return False
    if (re.search(r"\b(?:subjornadas?|jornadas? (?:de trabalho|do projeto|do brain)|jornadas? e subjornadas?)\b", phrase)
            or (re.search(r"\bjornadas?\b", phrase) and re.search(r"\b(?:tarefas?|tasks?|cards?|fila)\b", phrase))):
        return True
    if re.search(r"\b(?:prd|specs?|especificacao (?:do produto|de produto|de requisitos))\b", phrase):
        return bool(re.search(r"\b(?:cri\w*|monte|montar|escrev\w*|redij\w*|redigir|elabor\w*|prepar\w*|"
                              r"gerar|gere|transform\w*|convert\w*|desdobr\w*|detalh\w*|atualiz\w*|revis\w*)\b", phrase)
                            and not re.search(r"\b(?:openapi|swagger|spec ts|spec js)\b", phrase))
    # A situação de um contrato ou fila técnica não implica retomada de cartão.
    if (re.search(r"\b(?:modulos?|contratos?|eventos?|mensagens?|workers?)\b", phrase)
            and not re.search(r"\b[a-z][a-z0-9-]*-\d+\b", query)
            and not re.search(r"\b(?:task|tarefa|card|kanban|retome|pendencias|onde paramos)\b", phrase)):
        return False
    return bool(re.search(r"\b(?:retom\w*|continu\w*|prosseg\w*|pendencias?|pendente|status|onde paramos)\b", phrase)
                and (re.search(r"\b(?:task|tarefa|card|kanban|fila)\b", phrase)
                     or re.search(r"\b(?!dec-)[a-z][a-z0-9-]*-\d+\b", query)))


def engineering_intent(phrase: str, read_only: bool) -> str | None:
    """Distingue criação, adequação do legado e conferência sem edição."""
    read_only = read_only or bool(re.search(r"\b(?:sem|nao) (?:alterar|altere|editar|edite|modificar|modifique)\b", phrase))
    if (re.search(r"\barquitetura\b", phrase) and re.search(
            r"\b(?:desenh\w*|projet(?:e|ar)|defin\w*|proponha|modele|alternativas?|conceba)\b", phrase)
            and not re.search(r"\b(?:guias?|manuais|manual|audit\w*|revis\w*|marca|informacao)\b", phrase)):
        return "desenhar-arquitetura"
    structure = re.search(r"\b(?:pastas|diretorios|estrutura de arquivos|organizacao do codigo|(?:re)?organize os arquivos)\b", phrase)
    if structure and re.search(r"\b(?:projeto(?! de )|repositorio|codigo|backend|frontend|padrao|arquitetura|software)\b", phrase):
        if read_only or re.search(r"\b(?:audite|auditar|confira|verifique|revise)\b", phrase):
            return "auditar-arquitetura-projeto"
        if re.search(r"\b(?:re)?organ(?:ize|izar)\b", phrase):
            return "refatorar-projeto"
    if re.search(r"\b(?:ciclos|dependencias circulares)\b.*\bmodulos\b", phrase):
        return "auditar-arquitetura-projeto"
    if re.search(r"\b(?:arquivos que importam|consumidores d[eo] modulo)\b", phrase) or (
            re.search(r"\b(?:quem|quais|onde|mape\w*|localiz\w*|identifi\w*)\b", phrase)
            and re.search(r"\b(?:dependem|depende|importam|importa|consomem|consome|chamam|chama|referenciam)\b", phrase)
            and re.search(r"\b(?:codigo|modulos?|bibliotecas?|funcoes|funcao|classes?|arquivos?|componentes?)\b", phrase)):
        return "mapear-dependencias-codigo"
    if re.search(r"\b(?:atualiz\w*|moderniz\w*|suba|subir|eleve|upgrade|bump)\b", phrase) and re.search(
            r"\b(?:dependencias|bibliotecas|pacotes|libs|lockfile|package json|requirements txt)\b", phrase) and not re.search(
            r"\b(?:sem|nao) (?:atualiz\w*|subir)|dependencias (?:entre|de negocio|de produto|de tarefas)\b", phrase):
        return "atualizar-dependencias"
    if read_only:
        return None
    if re.search(r"^(?:quero |preciso )?(?:refatore|refatorar|repatorar)\b", phrase):
        return "refatorar-projeto"
    if re.search(r"^(?:quero |preciso |como )?(?:modularize|modularizar|desacople|desacoplar)\b", phrase):
        return "modularizar-funcionalidade"
    if (re.search(r"\b(?:crie|criar|implemente|implementar) (?:(?:um|o) )?(?:novo )?modulo\b", phrase)
            and not re.search(r"\b(?:aula|curso|treinamento|formacao|capacitacao)\b", phrase)):
        return "criar-modulo"
    return None


BRAIN_ROUTES = frozenset({
    "analisar-impactos-brain",
    "analisar-insights-brain",
    "comparar-fontes-brain",
    "coordenar-trabalho",
    "corrigir-conteudo-brain",
    "extrair-aprendizados-brain",
    "investigar-no-brain",
    "mensurar-impacto-brain",
    "planejar-rollback-brain",
    "revisar-decisao-brain",
})
BRAIN_CONSULTATIONS = frozenset({
    "perguntar-ao-brain", "analisar-progresso-brain",
    "analisar-decisoes-brain", "resumir-decisoes-brain",
})
BRAIN_PREFIX = re.compile(r"^\s*zaip\s+brain\s*\|\s*skill\b", re.I)
BRAIN_HEADER = re.compile(r"zaip brain \| skill: ([a-z0-9-]+)", re.I)


def delivery_route(text):
    """Interpretar o objeto da entrega antes de pontuar palavras comuns dos guias."""
    def has(pattern):
        return bool(re.search(r"\b(?:" + pattern + r")\b", text))

    create = has(r"cri[ea]r?|cadastr\w+|registr\w+|salv\w+|ger[ae]r?|adicion\w+|inclu[ia]r?|grav[ea]r?")
    refactor = has(r"refator\w+|reestrutur\w+")
    if has("skills?"):
        return "atualizar-skill" if refactor else None
    # Roteiro por resultado. A consulta de estado não deve sugerir uma mutação.
    if has("infra|infraestrutura|deploy|implantacao|hostinger|vps|terraform") and has("regra|regras|politicas?") and has(r"contexto|context|salv\w+|grav\w+|registr\w+|consulte|consultar"):
        return "registrar-regras-infra"
    if has("ambientes?|homologacao|homolog|beta|staging") and has("prod|producao|production") and has(r"separ\w+|isol\w+|segreg\w+|diferenc\w+|compar\w+"):
        return "separar-ambientes-infra"
    if has("usuarios?|users?|identidade") and has("contas?|accounts?|organizacoes") and has(r"unifi\w+|centraliz\w+|multiplos modulos|entre servicos"):
        return "unificar-usuarios-contas"
    if has("eventos?|outbox|mensageria") and has(r"contratos?|micro ?s?servicos?|modulos|entre servicos|outbox|mensageria"):
        return "definir-contrato-eventos"
    if has("micro ?s?servicos?|microservices?") and has(r"arquitetura|limites|desenh\w+|model\w+|planej\w+|divid\w+"):
        return "desenhar-microsservicos"
    if has(r"terraform|hcl"):
        if has(r"adot\w+|reconcili\w+|drift|importar|importe|importacao"):
            return "reconciliar-infra-terraform"
        if has(r"escrev\w+|edit\w+|alter\w+|atualiz\w+|cri\w+|refator\w+|modulos?|hcl"):
            return "escrever-terraform"
    if has("bull board|bullboard"):
        return "configurar-bull-board"
    if has(r"filas?|bullmq|dlq|dead letter|retrys?|retries|job travado") and not has("fila de tarefas|fila de trabalho|fila de atendimento|fila de vendas|fila do zaip|task queue|fila de aprovacao"):
        if has(r"(?:sem|nao) (?:reprocessar|reenviar|liberar|executar|repetir|reagendar)|somente leitura|apenas analisar"):
            return "analisar-filas"
        if has(r"reagend\w+|agend\w+|reprocess\w+|reenvi\w+|manua\w+|repita|repetir") and has("jobs?|retrys?|retries|tentativas?|dlq|mensagem"):
            return "reagendar-retry-manual"
        if has(r"destrav\w+|liber\w+|retom\w+|despaus\w+|desbloque\w+|corrig\w+|corrija|recuper\w+"):
            return "destravar-fila"
        if has(r"analis\w+|analise|diagnost\w+|investig\w+|confira|verifi\w+|status|quantos|backlog|atraso|travada|inspecion\w+"):
            return "analisar-filas"
        if has("dlq|dead letter"):
            return "configurar-dlq"
        if has("retrys?|retries|backoff|tentativas"):
            return "configurar-retries-filas"
        if has(r"bullmq|redis|consumidores|workers|prioridades?|concorrencia|configur\w+"):
            return "configurar-filas-bullmq"
    if has("docker|containers?|compose") and has(r"analis\w+|analise|status|diagnost\w+|verifi\w+|inspecion\w+|reiniciando|saude|investig\w+"):
        return "diagnosticar-servicos-docker"
    if has("grafana") and has("acesso|permissao|token|credencial|login"):
        return "configurar-acesso-grafana"
    if has("grafana") and has("cobertura|lacunas"):
        return "auditar-cobertura-grafana"
    if has("grafana|prometheus|promethes|infra|infraestrutura") and has(r"analis\w+|analise|consult\w+|compare|investig\w+") and has("metricas|series|dados|cpu|memoria|latencia|consumo"):
        return "consultar-metricas-grafana" if has("grafana") else "monitorar-infraestrutura"
    if has("grafana") and has(r"configur\w+|provision\w+|instal\w+|datasource|paineis|dashboard"):
        return "provisionar-grafana"
    if has("prometheus|promethes|exporters?|cadvisor|promtool") and has(r"configur\w+|provision\w+|instal\w+|coleta|scrape|alertas|targets"):
        return "configurar-prometheus"
    deploy = has(r"suba|subir|deploy|publi\w+|implan\w+|hosped\w+|migr\w+")
    frontend = has("frontend|front end|site")
    backend = has(r"backend|apis?|webhooks?|mcps?|workers?|pages functions?|ssr")
    if has("cloudflare|hostinger|pages") and frontend and backend and deploy:
        if has(r"consom\w*|chama|acessa|conectad\w+|consulta") and has("pages") and not has("workers?|ssr|functions?"):
            return "publicar-cloudflare-pages"
        return "planejar-infraestrutura"
    if has("hostinger|vps") and not has("checkup|contingencia|failover|backup|restauracao|proteger|seguranca"):
        if has("duas vps|2 vps"):
            return "instalar-stack-2-vps"
        if has("backend|apis?|servicos?|workers?|mcps?|webhooks?") and has(r"suba|subir|deploy|public\w+|implan\w+|atuali\w+|instal\w+"):
            return "implantar-backend-hostinger"
        if has("stack|infraestrutura|infra") and has(r"suba|subir|monte|montar|instal\w+"):
            return "instalar-stack-1-vps"
        if has("hostinger") and has("vps") and has(r"prepar\w+|contrat\w+|capacidade|confira|revis\w+|verifi\w+"):
            return "preparar-vps-hostinger"
    # Separe a entrega solicitada do provedor, da tela e do local de execução.
    distributed = has(r"multi ?repo\w*|entre (?:os )?(?:projetos|repositorios|repos|chats)|(?:respectivos|devidos|outros|varios|diferentes|cada|demais|dois|tres) (?:repositorios?|repos?|projetos?|chats?)")
    if has("brain") and has(r"sincroniz\w+|reconcili\w+|guard\w+|salv\w+|registr\w+|consolid\w+|espelh\w+") and (
            distributed or has("executor|executores|repositorio de origem|nos dois lados")) and has("retornos?|marcos?|progresso|memorias?|resultados?|decisoes|contexto|entregas?"):
        return "sincronizar-progresso-brain"
    if distributed and has(r"planej\w+|jornadas?|tarefas?|coordene|orquestr\w+|deleg\w+|execu\w+|distribu\w+|retom\w+|acompanhe"):
        if has(r"planej\w+|plano|sem executar|sem enviar") and not has("execute tambem|e execute"):
            return "planejar-jornada-multirrepo"
        if has(r"chats?|coordene|orquestr\w+|deleg\w+|execu\w+"):
            return "coordenar-chats-projetos"
        return "planejar-jornada-multirrepo"
    if has("infisical"):
        if has(r"inventario|inventari\w+|list\w+|mape\w+|audit\w+"):
            return "gerir-segredos"
        if has(r"cadastr\w+|guard\w+|salv\w+|grav\w+|cri[ea]r?|substitu\w+|atualiz\w+|rotacion\w+|adicion\w+") and has("segredos?|chaves?|tokens?|credenciais|variaveis|senha"):
            return "cadastrar-segredo-infisical"
        if has(r"consum\w+|injet\w+|carreg\w+|obter|obtenha|ler|leia|usar?|use|busc\w+|acessar?|acesse|integr\w+|ci|runtime"):
            return "consumir-segredo-infisical"
        return "gerir-segredos"
    if has("tela|pagina|interface|painel|central") and has("account|minha conta|conta unificada|perfil unificado"):
        return "criar-tela-account"
    if has("central de produtos|seletor de produtos|hub de produtos|portal de produtos|launcher de produtos") or (
            has("pagina|tela|menu|painel") and has("produtos|modulos") and has(r"centraliz\w+|subdominios?|unificad\w+|aplicativos|acessos")):
        return "criar-central-produtos"
    if has("login unico|salto logado|sso|single sign on|oidc|ja logado|sessao entre subdominios"):
        return "implementar-login-unico"
    # O provedor do DNS não determina onde o código roda.
    if has("cloudflare|wrangler|pages functions?"):
        if has("stack|vps") and has("subdominios|dominios da stack"):
            return "configurar-dominios-da-stack"
        if has("worker|workers") and has("url|rota|caminho|responde|atende") and has(r"qual|confer\w+|confira|verifi\w+|consult\w+|descubr\w+|identifi\w+") and not has(r"publi\w+|implante|atualize"):
            return "conferir-rota-worker-cloudflare"
        if has("dns|cname|registro a|registro aaaa|registro txt") and not has("deploy|publique|publicar"):
            return "configurar-dns-cloudflare"
        if has("workers?") and has(r"atualiz\w+|manutencao|manter|mantenha|corrig\w+|existente|legado") and not has(r"migr\w+|hostinger|novo|nova"):
            return "publicar-worker-cloudflare"
        if backend and (deploy or create or has(r"implement\w+|mont\w+|desenvolv\w+|functions?")):
            if has("frontend|front end|site") and has("backend|api|webhook|mcp|ssr"):
                return "planejar-infraestrutura"
            return "implantar-backend-hostinger" if deploy else "implementar-backend"
        if has("pages") and not backend:
            return "publicar-cloudflare-pages"
        if has("subdominio|subdominios"):
            return "configurar-dns-cloudflare"
        return "preparar-cloudflare"
    if backend and not has("plugin|local|github|npm|documentacao|contrato|google|stripe|meta|oauth"):
        if deploy and not has("frontend|site"):
            return "implantar-backend-hostinger"
        if has("webhooks?") and create:
            return "integrar-apis-webhooks"
        if has("workers?") and (create or has(r"implement\w+|desenvolv\w+")):
            return "implementar-backend"
    if refactor or has(r"mova|mover|reorganiz\w+"):
        if has("pastas?|diretorios?|imports"):
            return "refatorar-estrutura-pastas"
        if refactor and has("banco|schema|tabelas?|database"):
            return "refatorar-banco-dados"
        if refactor and has("contexto|memorias?"):
            return "migrar-estrutura-zaip-aios"
        return None
    if has("video|gravacao") and has("concorrencia|concorrentes?"):
        return "analisar-video-concorrente"
    if has("demo|demonstracao|conta de testes?|usuario de testes?") and not has(
            r"gravada|gravacao|video|analise|analisar|avaliar|avalie|pitch|roteiro|apresentacao comercial"):
        return "preparar-demonstracao-sistema"
    if has("ambiente de desenvolvimento|ambiente dev") and create:
        return "preparar-ambiente-dev"
    if has("google|gmail|ga4|oauth") and not has("mcp|plugin|api http|chatgpt"):
        if has("verificacao|justificativa|avaliacao|submissao") and has("escopos?|oauth|consentimento"):
            return "preparar-verificacao-google-oauth"
        if has("oauth") and has(r"valid\w+|teste|testar|renovacao|revogacao|diagnostiqu\w+"):
            return "validar-google-oauth"
        if has(r"apis?|oauth|sistema proprio|meu sistema|saas|clientes externos|implemente|para cada empresa"):
            for pattern, key in (
                ("drive", "google-drive"), ("gmail", "gmail"), ("calendar|agenda", "google-calendar"),
                ("meet", "google-meet"), ("docs", "google-docs"), ("sheets", "google-sheets"),
                ("slides", "google-slides"), ("people|contacts|contatos", "google-contacts"),
                ("google ads", "google-ads"), ("analytics|ga4", "google-analytics"),
            ):
                if has(pattern):
                    return f"integrar-{key}-api"
            if has("oauth|clientes externos|autenticacao|consentimento|saas"):
                return "configurar-google-oauth"
    if has(r"experimentos?|vendas|campanhas?") and has(r"aprendizados?|analise de vendas"):
        return None
    if has("analises?|insights?|aprendizados?|perguntas?|a [0-9]+"):
        if has(r"compar\w+|consolid\w+|cruz[ae]r?") and (has("analises") or len(re.findall(r"\ba [0-9]+\b", text)) > 1):
            return "consolidar-analises"
        if has("pergunta|lacuna") and has(r"respon\w+|investig\w+|solucion\w+"):
            return "investigar-pergunta"
        if has("insights?") and has(r"valid\w+|test[ea]r?|refut\w+"):
            return "validar-insight"
        if has("aprendizados?") and has(r"revis\w+|valido|validade|contradiz"):
            return "revisar-aprendizados"
        if has(r"revis\w+|reavalie") and has("analise|a [0-9]+") and not has("plano"):
            return "revisar-analise"
        if has("perguntas?|insights?|aprendizados?|resultados") and has("analise|analises") and has(
                r"list\w+|consult\w+|mostr\w+|localiz\w+"):
            return "consultar-resultados-analises"
        if create and has("insights?|aprendizados?|perguntas?") and not has("pauta|questionario|entrevista|faq|roteiro"):
            return "realizar-analise"
        if has(r"(?:crie|criar|faca|registre) (?:uma )?analise$"):
            return "realizar-analise"
    if has("atualize|atualizar") and has("contexto") and not has("regra|decisao"):
        return "atualizar-memoria-empresa"
    if has("regras?|politicas?") and has(r"gerenci\w+|cadastr\w+|registr\w+|cri[ea]r?|aplique|aplicar|alter\w+|transform\w+") and not has("privacidade|cookies|acesso|firewall|rls"):
        return "gerenciar-regras"
    if not create:
        return None
    if has("pasta|pastas|diretorio|diretorios") and not has("zaip aios|setup|instalacao"):
        return "criar-estrutura-pastas"
    if has("ata|pauta|reuniao|transcricao"):
        return None
    if has("decisao") and not has("apoio|apoiar|matriz|arvore"):
        return "registrar-decisao"
    if has("conhecimento|contexto") and not has("memoria|tarefa|jornada|documento|guia"):
        return "registrar-conhecimento"
    if has("conversa") and not has("analise|roteiro"):
        return "registrar-conversa"
    if has("subjornadas?|jornadas?") and has("tarefas?"):
        return "coordenar-trabalho"
    if has("subjornada"):
        return "criar-subjornada"
    if has("jornada") and not has("cliente|usuario|compra|onboarding"):
        return "criar-jornada"
    if has("tarefa") and not has("automacao|rotina|github"):
        return "criar-tarefa"
    return None


def route_question(slug, text):
    if slug == "reagendar-retry-manual":
        return "Qual ambiente, fila, job e horário com fuso, e o efeito anterior já foi conciliado?"
    if slug == "instalar-stack-1-vps" and not re.search(r"\b(uma|1|unica) vps\b", text):
        return "A stack vai para uma VPS, duas em contingência ou uma base já instalada?"
    if slug == "gerir-segredos" and "infisical" in text and not re.search(r"\b(invent\w+|list\w+|mape\w+|audit\w+)\b", text):
        return "Quer configurar a instância, cadastrar uma chave ou usá-la em um serviço?"
    if slug == "publicar-worker-cloudflare":
        return "O padrão é a VPS Hostinger. Qual Worker existente e ambiente têm exceção aprovada para manutenção?"
    if slug == "preparar-cloudflare" and "cloudflare" in text:
        return "Quer configurar DNS, CDN, frontend estático no Pages ou revisar a origem na Hostinger?"
    if slug == "coordenar-chats-projetos" and "brain" not in text:
        return "Quais chats e repositórios estão autorizados e qual projeto deve receber o retorno?"
    if slug == "preparar-demonstracao-sistema" and not re.search(
            r"\b(conta|usuario|ambiente|prototipo|apresentacao)\b", text):
        return "Quer uma conta no sistema existente, uma apresentação, um protótipo ou um ambiente separado?"
    if slug == "gerenciar-regras" and re.search(r"\b(aplique|aplicar)\b", text):
        return "Qual regra está vigente e quem pode autorizar a condição?"
    if slug == "criar-estrutura-pastas" and not re.search(r"\b(drive|projeto|modulo|codigo|contexto|repositorio)\b", text):
        return "Em qual projeto, diretório de código ou armazenamento privado?"
    return None


def analysis_route(text):
    """Diferencie a ata, a apuração de uma questão e as análises de domínio."""
    def has(pattern):
        return re.search(r"\b(?:" + pattern + r")\b", text)

    if has(r"skills?|criar plugin|crie um plugin|roteamento"):
        return None
    meeting = has(r"reunioes|reuniao|atas?|transcricoe?s|transcricao|google meet")
    if meeting and has(r"(?:so|apenas|somente) (?:a |uma )?(?:ata|sintese)|sem analise|nao (?:analise|analisar|faca analise)"):
        return "processar-reunioes" if has(r"transcri\w*|google meet") else "registrar-reuniao"
    analyze = has(r"analise|analisar|investigue|investigar|analisa|analises|apure|apurar")
    if analyze and has(r"reuniao comercial gravada|gravacao (?:da |de )?reuniao comercial"):
        return "analisar-ligacao-comercial"
    if analyze and has(r"concorrentes?") and not has("simultaneos|requisicoes|servidor|carga"):
        return "analisar-concorrencia"
    if meeting and (analyze or has(r"(?:extraia|extrair|gere|registre|identifique) (?:os |as )?(?:aprendizados|insights|perguntas)")):
        if has(r"analis\w* (?:a |o |os |as )?(?:campanhas?|vendas|funil|feedback|dados|indicadores|planilha|ga4|concorrencia|retencao)") and not has(r"analis\w* (?:esta |essa |a )?reuniao"):
            return None
        return "realizar-analise"
    if meeting and has(r"processe|processar") and not has("diretoria|configurar|automatizar"):
        return "processar-reunioes"
    if meeting and has(r"resuma|resumir|sintetize|sintetizar") and not has("brain|diretoria"):
        return "processar-reunioes" if has(r"transcri\w*|google meet") else "registrar-reuniao"
    if analyze and not has(r"brain|plano de analise|ga4|analytics|campanhas?|planilhas?|csv|marketing|swot|concorrencia|funil|feedback|vendas|auditoria|incidente|conversoes|retencao|crm|dados|performance|desempenho"):
        if has(r"(?:esta|essa|a|nossa) (?:conversa|hipotese|questao|situacao|evidencia|documentacao|analise)|(?:este|esse|o) (?:problema|gargalo|relato|caso|assunto|documento)|(?:essas|estas|as) (?:evidencias|fontes)|por que|analise se|o motivo|causa do|causas da|analise (?:de|do|da|sobre|com evidencias|das evidencias)|(?:registre|salve|grave|faca|quero|preciso de|realize) (?:uma |a )?analise"):
            return "realizar-analise"
    return None


def curation_route(text):
    """O alvo do pedido diferencia organização de acervo, recorte atual e resumo."""
    def has(pattern):
        return re.search(r"\b(?:" + pattern + r")\b", text)
    if (has(r"migr\w*|refator\w*|convert\w*|compatibiliz\w*|atualiz\w*|organiz\w*")
            and (has(r"(?:zaip aios|brain|projeto|memorias|tarefas) .*(?:6 1|work|nov[ao] (?:modelo|estrutura))|prds? e specs?|decisoes antigas em policies|brain e (?:o )?mundi")
                 or has("compatibiliz\\w*") and has("dashboard"))):
        return "migrar-estrutura-zaip-aios"
    if (has(r"otimiz\w*|arquiv(?:e|ar)|consolid\w*|resum\w*|diminu\w*|sumariz\w*|compact\w*")
            and has("historico|antigas|encerradas|acervo") and has("tarefas|memorias|historico|jornadas|acervo")
            and not has(r"automatic\w*|agend\w*|mensal|rotina|contexto|decisoes")):
        return "otimizar-historico"
    if has(r"configur\w*|defin\w*") and has("google drive|onedrive|icloud|armazenamento|pasta de reunioes"):
        return "configurar-armazenamento"
    if has(r"process\w*|import\w*|extrai\w*|resum\w*") and has("transcricao|transcricoes|google meet"):
        return "processar-reunioes"
    if has(r"registr\w*|salv\w*|guard\w*") and has("reuniao|reunioes|ata do meet"):
        return "registrar-reuniao"
    if has("documento|documentos|pasta|arquivo|pdf") and has("drive|onedrive|icloud|brain|link|url"):
        if has(r"localiz\w*|encontr\w*|bus(?:c|qu)\w*|procur\w*"):
            return "localizar-documento"
        if has(r"registr\w*|referenci\w*|salv\w*"):
            return "registrar-documento"
    if has(r"gerenci\w*|consolid\w*|revog\w*|revis\w*") and has("policies|politicas vigentes|politica empresarial"):
        return "gerenciar-regras"
    if has(r"reorganiz\w*|vincul\w*|desvincul\w*|reagrup\w*|mov[ae]") and has("jornadas?|subjornadas?"):
        return "reorganizar-trabalho"
    if has("pendencias|pendentes") and has("decisoes|curadoria|aprovacao|rascunhos"):
        return "revisar-pendencias"
    if has(r"process\w*|apliqu\w*|aplicar") and has("aprovacoes|respostas de curadoria"):
        return "processar-aprovacoes"


def brain_route(text):
    marker = BRAIN_HEADER.fullmatch(text.strip().partition("\n")[0].strip())
    return marker[1].lower() if marker and marker[1].lower() in BRAIN_ROUTES | BRAIN_CONSULTATIONS else None


def reformat_decisions(text):
    """Mudança de formato, preservando escolhas. Não confundir autoria de skill ou revisão de mérito."""
    if not re.search(r"\b(?:decisao|decisoes|dec \d+)\b", text):
        return False
    if re.search(r"\b(?:revog\w*|substitu\w*|revert\w*|rollback|desfaca|"
                 r"(?:cri\w*|edite|atualiz\w*) (?:uma? |a |nova )*skill)\b", text):
        return False
    if re.search(r"\b(?:refator\w*|reformat\w*|repadroniz\w*) (?:as? |os? |essas? |todas? |minhas? |nossas? |"
                 r"antigas? |fichas? |registros? |de |das? |dos? |texto |historico )*(?:decisao|decisoes|dec \d+)\b", text):
        return True
    if re.search(r"\b(?:decisao|decisoes|dec \d+)\b.*\b(?:refatorar|refatore|reformatar|reformate) (?:para |no |na )", text):
        return True
    return bool(re.search(r"\b(?:migra\w*|migre|convert\w*|converta|reescrev\w*|adapt\w*|adeq\w*|"
                          r"padroniz\w*|atualiz\w*|passar|passe|transfira|transform\w*|reconstru\w*|reorganiz\w*)\b", text)
                and re.search(r"\b(?:fichas? (?:curtas?|oficia\w*)|(?:novo|atual|oficial) (?:modelo|padrao|formato)|"
                              r"(?:modelos?|padrao|formato|fichas?) (?:da |de |para a )?(?:nov\w*|atua\w*|oficial|v?5 9)|"
                              r"legad[oa]s?|antig[oa]s?)\b", text))


def brain_consultation(text):
    """Consultas que também fazem sentido sem mencionar o nome do painel."""
    if re.search(r"\b(?:skills?|plugin|rollback|impactos?|efeitos?|por que|como decidir|"
                 r"edite|editar|altere|alterar|revogue|revogar|registre|registrar|crie|criar)\b", text):
        return None
    if re.fullmatch(r"(?:investig\w*|analis\w*|obter|obtenha) (?:os )?insights?", text):
        return "analisar-insights-brain"
    if re.fullmatch(r"(?:obter|obtenha|extraia|extrair|buscar|busque) (?:os )?aprendizados?", text):
        return "extrair-aprendizados-brain"
    if re.search(r"\b(?:tarefas?|subjornadas?|jornadas?)\b", text) and re.search(
            r"\b(?:progresso|andamento|avanco|como (?:estao|esta|andam|anda)|o que avancou|"
            r"o que (?:esta bloqueando|bloqueia)|quais (?:os )?bloqueios)\b", text):
        return "analisar-progresso-brain"
    if re.search(r"\b(?:decisoes|o que (?:foi decidido|decidimos))\b", text):
        if re.search(r"\b(?:viraram|geraram|vigentes|revogadas|substituidas|ainda valem|continuam valendo)\b", text):
            return "analisar-decisoes-brain"
        if re.search(r"\b(?:resuma|resumo|resumir|ultimas|recentes|mais novas|ontem|hoje|"
                     r"(?:esta|essa|nesta|na|da) semana|(?:este|esse|neste|no|do) mes)\b", text):
            return "resumir-decisoes-brain"
    if re.search(r"\b(?:analise|analisar|analisa|avaliar|avalie) (?:d?as? |estas? |essas? |uma )?"
                 r"(?:decisoes|decisao (?:do brain|tomada|dec \d+)|dec \d+)\b", text):
        return "analisar-decisoes-brain"


def brain_action(text):
    """Reconheça a ação e o objeto sem tratar o registro de uma decisão como uma exclusão."""
    if re.search(r"\bcatalogo (?:de |dos )?(?:produtos?|servicos?|ofertas?)\b", text) and (
        re.search(r"\b(?:brain|cerebro|contexto|product|decisao|fichas?|portfolio)\b", text)
        or re.search(r"\b(?:atualiz\w*|manter|mantenha|registr\w*|cri\w*|resum\w*)\b", text)
    ):
        return "manter-catalogo-produtos"
    if not re.search(r"\b(?:brain|cerebro|dec \d+)\b", text):
        return brain_consultation(text)
    decision = re.search(r"\b(?:decisao|decisoes|dec \d+)\b", text)
    if re.search(r"\b(?:roll ?back|reversao|revert\w*|desfaz\w*|desfaca|voltar ao estado anterior)\b", text) and (
            decision or re.search(r"\b(?:contexto|memoria|planej\w*)\b", text)):
        return "planejar-rollback-brain"
    if re.search(r"\b(?:impactos?|efeitos?|resultados?|desempenho|metricas?|indicadores?|taxas?|receita|conversao)\b", text) and (
            re.search(r"\b(?:mensur\w*|medir|meca|quantifi\w*|antes e depois|dois periodos|periodos equivalentes|"
                      r"houve melhora|efeito observado|variacao|evolucao)\b", text)
            or re.search(r"\b(?:melhorou|piorou|mudou|aumentou|caiu|subiu)\b", text)
            and re.search(r"\b(?:depois|apos|desde|antes)\b", text)):
        return "mensurar-impacto-brain"
    if decision and re.search(r"\b(?:dependem|depende|dependentes|dependencias (?:diretas|indiretas)|"
                              r"afetad[oa]s?|impactad[oa]s?|quem afeta|o que muda|alcance da mudanca|"
                              r"ficariam incoerentes|podem ficar incoerentes)\b", text):
        return "analisar-impactos-brain"
    if re.search(r"\b(?:impactos?|efeitos?|resultados?)\b", text):
        if re.search(r"\b(?:analis\w*|avalie|mape\w*|qual|quais|estime|mostre|entend\w*)\b", text):
            return "analisar-impactos-brain"
    if re.search(r"\b(?:aprendizados?|aprendizagem|aprendizagens|licao|licoes|aprendemos|aprendi|aprender)\b", text):
        return "extrair-aprendizados-brain"
    if re.search(r"\b(?:compar\w*|confront\w*|diferencas|lado a lado)\b", text) or (
            re.search(r"\b(?:fontes|documentos|registros|versoes)\b", text)
            and re.search(r"\b(?:diverg\w*|inconsistencias|contradiz\w*|contradicoes)\b", text)):
        return "comparar-fontes-brain"
    if re.search(r"\b(?:insights?|matriz|cobertura|repeticoes|tendencias|padroes|lacunas)\b", text):
        return "analisar-insights-brain"
    if consultation := brain_consultation(text):
        return consultation
    if re.search(r"\b(?:edit\w*|alter\w*|mud\w*|substitu\w*|revog\w*|revis\w*)\b", text) and decision:
        return "revisar-decisao-brain"
    if re.search(r"\b(?:corrig\w*|corrij\w*|retifi\w*|correcao|errad[oa]s?|incorret[oa]s?|erro de digitacao)\b", text) and not re.search(
            r"\b(?:links?|referencias?|dependencias?|indices?|historico|grafo|conexoes|vinculos?)\b", text):
        return "corrigir-conteudo-brain"
    if re.search(r"\b(?:investig\w*|expli\w*|entend\w*|reconstru\w*|verifi\w*)\b", text) and re.search(
            r"\b(?:o no|um no|os nos|este no|esse no|decisao|decisoes|dec \d+|contexto|memoria|jornada|implementacao)\b", text):
        return "investigar-no-brain"
    if not re.search(r"\bskills?\b", text) and re.search(
            r"\b(?:(?:pergunt\w*|consult\w*) (?:ao |o |para o |pro )?(?:brain|cerebro)|"
            r"o que (?:o )?(?:brain|cerebro) (?:sabe|diz|tem|registra)|o que sabemos|"
            r"(?:investig\w*|busc\w*|procur\w*|pesquis\w*) (?:as )?informacoes)\b", text):
        return "perguntar-ao-brain"
    return None


BRAIN_REMOVE = r"\b(?:remov[ae]r?|apag(?:ar|ue|a)|delet[ae]r?|exclu(?:ir|a)|retir[ae]r?)\b"
BRAIN_VETO = r"\b(?:nao(?: quero| pode)?|sem|nunca) " + BRAIN_REMOVE


def brain_intent(text: str) -> str | None:
    if not re.search(r"\b(?:brain|cerebro|agents (?:history|archive)|memoria da empresa)\b", text):
        return None
    if re.search(BRAIN_VETO, text) or re.search(r"\b(?:apos|depois de|ja tentei) " + BRAIN_REMOVE, text):
        return "reparar-referencias-brain"
    removal = re.search(BRAIN_REMOVE, text)
    repair = re.search(r"\b(?:repar\w*|corrij\w*|corrig\w*|ajust\w*|restaur\w*|recuper\w*|quebrad\w*)\b", text)
    if (repair and (not removal or repair.start() < removal.start())
            and re.search(r"\b(?:links?|referencias?|dependencias?|indices?|historico|grafo|conexoes|vinculos?)\b", text)):
        return "reparar-referencias-brain"
    if removal:
        return "remover-conteudo-brain"
    return None


def audit_intent(text: str) -> str | None:
    """Identifique a evidência procurada, preservando pedidos de configuração e de execução."""
    def has(pattern):
        return re.search(r"\b(?:" + pattern + r")\b", text) is not None

    audit = has(r"audit\w*|verifi\w*|confira|conferir|revise|revisar|reveja|analise|analisar|cheque|comprove")
    if has(r"skills?|metodos? (?:do catalogo|da biblioteca)") and has(
            r"sobrepo\w*|redundan\w*|duplicad[ao]s?|equivalentes?|mesm[ao]s? (?:coisa|funcao|finalidade|"
            r"proposito|objetivo|entrega|trabalho|pedido|papel)|escopos? (?:iguais|parecidos|similares)") and not has(
            r"tokens?|contextos?|decisoes|webhooks?|pagamentos?"):
        return "auditar-sobreposicao-skills"
    if audit and has(r"grafana|grafano") and has(r"cobertura|monitorad[oa]s?|monitoramento|observabilidade"):
        return "auditar-cobertura-grafana"
    if has(r"orquestracao|sub ?agentes?") and has(r"configure|configurar|mude|mudar|ative|desative"):
        return "entender-projeto"
    if audit and has(r"sub ?agentes?") and has(r"instalacao|arquivos instalados|perfis instalados") and not has(
            r"chamadas?|retornos?|acionados?"):
        return INSTALL_QA
    if (has(r"(?:sub ?)?agentes?") and has(r"qual|quais|liste|explique|mostre")
            and has(r"papel|papeis|funcoes|nomes?|atribuicoes") and not audit
            and not has(r"chat|conversa|retornos?|chamad\w*|acionad\w*|participaram|usados?|executaram")):
        return "coordenar-trabalho"
    # Pedir a participação da equipe numa revisão não transforma o contrato em auditoria do chat.
    if (has(r"contratos?|compatibil\w*|quebra\w*") and has(r"backend|frontend|api|consumidor\w*")
            and has(r"versoes|atualiz\w*|revert\w*|reversao|transicao|(?:cliente|consumidor) antigo|v[12]")
            and not has(r"audite (?:o chat|a orquestracao)|quem (?:chamou|participou)")):
        return "validar-contratos-modulos"
    if has(r"(?:sub ?)?agentes?|delegacoes|orquestracao|spawn agent|zaip agent") and (
            has(r"nomes?|apelidos?|chamad\w*|retornos?|papeis|acionad\w*|delegad\w*|participaram|task name|agent type")
            or (audit and has(r"chat|conversa|orquestracao|delegacoes|sub ?agentes?|agentes? (?:certos?|corretos?)|funcion\w*"))):
        return "auditar-orquestracao-agentes"
    if has(r"chat") and (has(r"chamadas e retornos|papeis reais|quem chamou quem|foi (?:chamad|acionad)[ao]")
                         or re.fullmatch(r"audit\w* (?:este |esse |o )?chat", text)):
        return "auditar-orquestracao-agentes"
    storage = has(r"schemas?|esquemas?|tabelas?|banco de dados")
    actors = has(r"quem (?:pode )?(?:grav\w*|escrev\w*|ler?|leem|consult\w*)")
    access = has(r"grava[mr]?|gravacao|gravando|gravou|escreve[mr]?|escritas?|alteram|atualizam|inserem|ler?|leem|leituras?|consulta[mr]?")
    cross_product = has(r"produtos?|servicos?|modulos?|sistemas?|diret[oa](?:mente)?|cruzad\w*")
    if has(r"fronteiras? (?:de |dos )?dados|quem pode gravar e quem grava|(?:leitura|escrita) (?:cruzada )?entre produtos") or (
            storage and (actors or (access and cross_product))):
        return "auditar-fronteiras-dados"
    return None


def quality_intent(text: str, original: str) -> str | None:
    """Distinga revisão, liberação e validação posterior sem autorizar efeitos."""
    def has(pattern):
        return re.search(r"\b(?:" + pattern + r")\b", text) is not None

    review = has(r"revise|revisar|revisao|review|avalie|analise|confira|verifique")
    if has(r"visao 360|linha do tempo|timeline") and has(r"contatos?|clientes?|crm|leads?") and not has("incidente"):
        return "mapear-jornada-do-cliente-no-crm"
    if has(r"ia|llms?|inteligencia artificial") and has(r"privacidade|dados pessoais|destino dos dados|"
                                                     r"dados (?:enviados|compartilhados)|para onde .*dados"):
        return "avaliar-qualidade-ia"
    if has(r"freelancers?|fornecedor|prestador|terceir\w*|entrega externa") and has(
            r"acessos?|permissoes|credenciais") and has(r"encerr\w*|revog\w*|revoc\w*|remov\w*|retir\w*|cancelamento"):
        return "integrar-entrega-externa"
    entitlement = r"acessos?|permissao|permissoes|direitos? de uso|matriculas?"
    revoke = (r"revog\w*|revoque|retir\w*|remov\w*|suspend\w*|cort(?:e|ar)|desabilit\w*|bloqueie|"
              rf"tir(?:e|ar|em) (?:[ao]s? )?(?:{entitlement})")
    if has(entitlement) and has(
            r"produtos?|assinaturas?|licencas?|plataformas?|cursos?|area de membros") and has(revoke) and not has(
            rf"(?:sem|nao|nem) (?:{revoke})|(?:retir\w*|remov\w*) (?:o |os )?bloqueios?"):
        return "revogar-acesso-produto"
    if has(r"compatibil\w*|compativ\w*|coexist\w*|convivencia") and has(r"versoes|v1") and has(
            r"transicao|sistemas?|v2|sistema legado"):
        return "validar-contratos-modulos"
    if (has(r"faturamento|receita propria|receita da plataforma") and has(r"vendas?|transacoes|gmv")
            and has(r"clientes?|terceiros|lojistas?|compradores|gmv")):
        return "validar-consumo-cobranca"
    if has(r"regress\w+|pos deploy") and has(r"planej\w* (?:a |os |uma |um )?(?:testes?|cobertura|cenarios?)"):
        return "planejar-testes"
    if has(r"testar|testes?|testad[oa]s?") and has(
            r"(?:quais|que) (?:os )?(?:cenarios?|casos?|testes?)|(?:plano|estrategia|roteiro) de testes?|"
            r"(?:liste|monte|elabore|defina|descreva) (?:os )?(?:cenarios?|casos?)") and not has(
            r"a b|ab|experimentos?|campanhas?|rode|execute|rodar|executar"):
        return "planejar-testes"
    if has(r"pipeline|github actions") and has(r"crie|criar|prepare|preparar|configure|configurar|monte"):
        return "preparar-pipeline-github"
    if review and has(r"entrega externa|fornecedor|freelancer|terceir\w*") and has(r"codigo|diff|entrega|code review"):
        return "revisar-entrega-externa"
    if review and has(r"pr|pull request|pull \d+") and not has(r"antes de (?:abrir|criar|enviar|submeter)"):
        return "revisar-pr-github"
    if review and has(r"diff|alteracoes locais|codigo local|code review") and not has(r"rode|execute|rodar|executar"):
        return "revisar-entrega"
    if has(r"incidente[s]? (?:em|de|na) (?:prod|producao)|pos incidente|post ?mortem") or (
            has(r"prod|producao") and has(r"causa raiz|linha do tempo|indisponibilidade")):
        return "analisar-incidente-producao"
    if has(r"rollback|roll back|reversao|voltar (?:para |a )?versao anterior") and has(
            r"release|deploy|producao|versao|publicacao|implantacao|plan\w*"):
        return "planejar-reversao-release"
    if has(r"migrac\w+|migrations?") and has(r"banco|sql|supabase|postgres\w*|schemas?|tabelas?"):
        if has(r"(?:crie|criar|escreva|escrever|gere|gerar|implemente) (?:uma |a )?(?:nova )?(?:migration|migracao)"):
            return "migrar-banco"
        return "validar-migracao-banco"
    if (has(r"contratos?|compatibilidade|compativel|compativeis") and has(
            r"modulos|produtores?|consumidores?|frontend e backend|versoes da api")) or (
            has("frontend") and has("backend") and has(r"compativ\w+|funciona com|contratos?")):
        return "validar-contratos-modulos"
    if has(r"cobranc\w*|faturamento|creditos?|franquias?") and has(r"consumo|medicao|por funcionalidade|uso por conta"):
        return "validar-consumo-cobranca"
    if has(r"permissoes|permissao|acesso|habilitac\w*|autorizacao") and has(
            r"funcionalidades?|produtos?|plano") and has(r"test\w*|valid\w*|confira|verifique|matriz|audit\w*"):
        return "validar-permissoes-produto"
    if (has(r"outras? (?:contas?|organizacoes|organizacao)|dados de outra|outros? tenants?|"
            r"entre (?:contas|organizacoes|tenants)|(?:conta|organizacao|tenant) .+ (?:de|da|do) outr[ao]") and has(
            r"acess\w*|leia|ler|ver|veja|abrir|abra|visualiz\w*|consult\w*|isol\w*|separ\w*|vaz\w*")):
        return "isolar-acesso-por-conta"
    if has(r"ia|llms?|prompts?|modelos? de linguagem") and has(
            r"qualidade|respostas|alucinac\w+|regress\w+|evals?|benchmark|compare.*prompts"):
        return "avaliar-qualidade-ia"
    if has(r"segur[oa] (?:para )?(?:publicar|liberar|fazer deploy)|(?:versao|release) (?:esta |e )?segura") and has(
            r"versao|release|deploy|aplicacao|software|sistema|build|artefato"):
        return "validar-seguranca-release"
    if has(r"seguranca|vulnerabilidades?") and re.search(
            r"\b(?:release|antes (?:do deploy|da publicacao|de publicar|de liberar)|pre deploy|pre publicacao)\b", original):
        return "validar-seguranca-release"
    if has(r"dependencias vulneraveis|vulnerabilidades (?:nas|em|das) dependencias"):
        return "auditar-seguranca-repositorio"
    if has(r"seguranca") and has(r"codigo|aplicacao|app|backend"):
        return "revisar-seguranca-aplicacao"
    after = has(r"pos deploy|(?:apos|depois) (?:o |do )?deploy") or (
        has(r"deploy|aplicacao|site|versao|software|login|jornadas?|fluxos?|api|checkout|e2e|testes?|smoke")
        and has(r"(?:depois|apos) (?:de publicar|publicar|a publicacao|da publicacao)"))
    if has(r"regressao|regressoes") and not after and not has(
            r"linear|logistica|estatistica|versao publicada|ja publicad[oa]|em producao|no ar"):
        return "testar-regressao"
    if (after or has(r"deploy|producao|homologacao|versao publicada")) and has(
            r"jornadas?|smoke|e2e|ponta a ponta|login|fluxos?|testes? (?:funcionais|automatizados)|regressao|"
            r"test(?:ar|es?|em) (?:pos|depois|apos)|latencia|taxa de erros"):
        return "testar-pos-deploy"
    if has(r"release|versao") and has(r"esta no ar|esta (?:no |em )?beta|esta em producao|ja foi publicad[oa]"):
        return "checar-deploy-producao"
    if after or (has(r"deploy|versao em producao|versao publicada") and has(
            r"checar|cheque|confira|conferir|verifique|verificar|checagem|verificacao|esta no ar")):
        return "checar-deploy-producao"
    if has(r"quebr\w+|deixou de funcionar") and has(r"refatoracao|mudanca|versao|funcionalidades?"):
        return "testar-regressao"
    if not has(r"extern\w+|fornecedor|freelancer|terceiro\w*") and (
            has(r"code review|revisao d[eo] codigo") or (review and has(r"codigo local|diff|alteracoes locais"))):
        return "revisar-entrega"
    return None


def method_intent(text: str) -> str | None:
    """Priorize ação e objeto juntos sobre números e termos soltos do exemplo."""
    def has(pattern):
        return re.search(r"\b(?:" + pattern + r")\b", text) is not None

    if (has(r"uploads?|downloads?|anex(?:ar|e|os?) (?:de )?arquivos?") and
            has(r"implement\w*|permit\w*|aceit\w*|adicion\w*|habilit\w*|inclu\w*|suport\w*|limites?|tamanho|maximo|progresso")):
        return "implementar-uploads"
    if has(r"instrument\w*|telemetria|observabilidade|tracing|traces?") and has(
            r"aplicacao|aplicativos?|apps?|servicos?|logs?|requisic\w*|metricas?|rastreamento|spans?") and not has(
            r"consult\w*|auditor\w*|audite|grafana"):
        return "instrumentar-aplicacao"
    if has(r"grafana|grafano") and has(r"latencia|erros?|requisicoes|disponibilidade|p\d+|throughput|tempos? de resposta|metricas?") and not has(
            r"instal\w*|configur\w*|permissoes|credenciais|cobertura|auditor\w*|painel novo"):
        return "consultar-metricas-grafana"
    if has(r"crm") and has(r"funil|pipeline|etapas de vendas?") and has(r"estrutur\w*|configur\w*|mont\w*"):
        return "estruturar-vendas-crm"
    if has(r"analis(?:e|ar) (?:as |minhas |nossas )?vendas|analise de vendas") and not has(
            r"funil|competencia|influenciadores|campanhas?|vendedores"):
        return "analisar-vendas"
    if has(r"e ?mail") and has(r"atendimento|suporte|cliente") and has(
            r"respostas?|respond\w*|atend(?:a|er)") and not has(r"campanha|automacao|sequencia"):
        return "atender-cliente-email"
    if has(r"swagger|open ?api") and (has(r"document\w*|especific\w*|descrev\w*") or (
            has(r"endpoints?|rotas?|operacoes|parametros?|campos?|respostas?|exemplos?") and
            has(r"inclu\w*|adicion\w*|registr\w*|coloc\w*|coloque|ponha|poe|gere|gerar|publique"))):
        return "documentar-api-swagger"
    if has(r"imagens|imagem|fotos?") and has(
            r"otimiz\w*|comprim\w*|redimension\w*|(?:reduz\w*|diminu\w*) (?:o )?(?:peso|tamanho)") and not has(
            r"campanha|anuncios?|seo"):
        return "otimizar-imagens"
    if has(r"webhooks?") and has(r"integrar|integre|integracao|integracoes|idempotencia|duplicidade") and not has(
            r"whatsapp|meta|stripe|asaas|hotmart"):
        return "integrar-apis-webhooks"
    return None


def business_intent(phrase: str) -> str | None:
    """Associe sinais complementares sem exigir canal, provedor ou cliente implícito."""
    def has(pattern):
        return re.search(r"\b(?:" + pattern + r")\b", phrase) is not None

    if has(r"faturamos|faturou|faturamento|receitas?|vendemos|vendas?") and has(
            r"hoje|ontem|anteontem|d[eo] (?:cada )?dia|por dia|diari[ao]s?") and has(
            r"quanto|total|estornos?|liquid[ao]|apure|apurar|fech\w*|some|somar|calcule") and not has(
            r"previsao|projecao|preve\w*|prever|caixa|competencia|concili\w*|taxa de conversao|metas?|comiss\w*"):
        return "apurar-receita-diaria"
    if has(r"contratos comerciais|contrato comercial|minuta|clausulas?|vigencia") and has(
            r"valid\w*|confer\w*|revis\w*|avali\w*|riscos?|descontos?|exclusividade"):
        return "revisar-contrato-comercial"
    if has(r"margem de contribuicao|custos? variaveis") and not has("roas|midia"):
        return "calcular-margem-contribuicao"
    if has(r"exclusividade|revendedor\w*|parceria comercial|parceiros? comerciais") and has(
            r"rede|lojas?|canal|parceria|negoci\w*|riscos?|proposta|qualifi\w*|exclusividade de"):
        return "qualificar-parceria-comercial"
    if has(r"implantac\w*|implantar") and has(r"capacidade|vagas|prazos?|filiais|agenda|lojas"):
        return "conduzir-implantacao-de-servico"
    if has(r"cobranca|pagamento|assinatura") and has(r"acesso|bloqueio|bloqueado|liberacao") and not has(
            r"autorize|liber\w*|revog\w*|conced\w*|permissoes|credenciais"):
        return "diagnosticar-cobranca-e-acesso"
    if has(r"evento\w*|webhooks?") and has(r"duplic\w*|repeti\w*|reenvio|atrasad\w*|fora de ordem") and has(
            r"cobranca|pagamentos?|versoes|integracao") and not has("pixel|ga4|meta"):
        return "integrar-apis-webhooks"
    if has(r"queixas?|chamados?|afetados?|bloqueio de login") and has(
            r"impacto|atend\w*|aviso|cliente\w*|retorno|respost\w*|comunic\w*"):
        return "conduzir-chamado-ate-resolucao"
    if has(r"ativacao|ativados|retorno|retencao") and has(r"coortes?|piloto|grupos?|retornaram|assinantes") and not has(
            r"video|gravacao|campanha|criativo|marco|automacao"):
        return "analisar-retencao-por-coorte"
    if has(r"oferta|pagina|landing page") and has(r"celular|mobile|responsiva|larguras?|checkout") and has(
            r"revis\w*|avali\w*|conversao|test\w*|valid\w*") and not has(r"deploy|teste a b|performance|velocidade"):
        return "otimizar-conversao-lp"
    if has(r"conversoes|evento de compra|purchase|atribuicao|rastreamento") and has(
            r"duplic\w*|diverg\w*|reconcil\w*|deduplic\w*|inconsisten\w*") and not has(
            r"meta|pixel|ga4|google ads|chatgpt ads"):
        return "validar-tracking-ponta-a-ponta"
    if has(r"recebimentos?|caixa|movimentacoes|liquido") and has(r"concili\w*|reconcili\w*|estornos?|taxas?") and not has(
            r"competencia|stripe|fluxo de caixa|projecao"):
        return "conciliar-movimentacoes-financeiras"
    if has(r"arquivos?|projeto|codigo|recorte") and has(r"externo|prestador|fornecedor|freelancer") and has(
            r"envio|enviar|compartilhar|entregar|liberar") and has(r"valid\w*|audit\w*|verifi\w*|confi\w*"):
        return "validar-projeto-externo"
    return None


def recording_intent(phrase: str) -> str | None:
    if re.fullmatch(r"(?:analise|avalie|revise|veja|ouca) (?:essa?|esta?|esse|este|o|a) (?:gravacao|video|audio)", phrase):
        return "perguntar"
    media = re.search(r"\b(?:videos?|gravac\w+|gravei|gravad\w+|screencast)\b", phrase)
    if re.search(r"\b(?:pop|procedimento|passo a passo|processo)\b", phrase):
        if re.search(r"\b(?:compare|audit\w*|desvios?|conformidade)\b", phrase) and (media or "execucao" in phrase):
            return "auditar-processo-gravado"
        if re.search(r"\b(?:document\w*|transform\w*|convert\w*|monte|gere|crie)\b", phrase):
            if media:
                return "documentar-processo-por-video"
            if re.search(r"\b(?:pop|procedimento)\b", phrase):
                return "documentar-processo"
    if re.search(r"\b(?:bug|bugs|defeito|falha|erro)\b", phrase):
        if media and re.search(r"\b(?:tela|reprodu\w*|bug|defeito)\b", phrase):
            return "investigar-bug-por-video"
    if (media and re.search(r"\b(?:aulas?|treinamentos?|cursos?|formacao|capacitacao)\b", phrase)
            and re.search(r"\b(?:gravac\w+|gravad\w+|gravei|assista|avali\w*|analis\w*|didatica)\b", phrase)
            and not re.search(r"\b(?:edit\w*|cortes?|clipes?|legendas?|retencao|publique|publicar)\b", phrase)):
        return "analisar-treinamento-gravado"
    return None


def installation_intent(phrase: str) -> str:
    if re.search(r"\bcheck ?up (?:d[aeo] |das? |dos? )?(?:(?:1|2|uma|duas) )?vps[12]?\b", phrase):
        return "infra"
    if re.fullmatch(r"(?:(?:rode|faca|execute) (?:o )?)?check ?up (?:de |da )?seguranca(?: (?:geral|da (?:infra|infraestrutura|vps[12]?)))?", phrase):
        return "infra"
    if re.search(r"\b(?:check ?up|checagem|auditoria|validacao) (?:d[aeo] |n[ao] )?(?:instalacao d[aeo] )?(?:infraestrutura|infra|vps)\b", phrase):
        return "infra"
    if re.search(r"\bgit checkout\b|\bcheckout (?:de |do )?(?:pagamento|compra)|auditoria financeira|qa (?:de |do )?codigo", phrase):
        return "outro"
    product = bool(re.search(r"\bzaip(?: aios)?\b", phrase))
    setup = bool(re.search(r"\b(?:instal\w*|setup)\b", phrase))
    check = bool(re.search(r"\b(?:check ?up|chec\w*|confer\w*|confira|audit\w*|test\w*|valid\w*|qa|verifi\w*|funciona\w*)\b", phrase))
    if re.search(r"\bcheckout\b", phrase):
        if product and setup:
            return "checkup"
        return "perguntar" if phrase == "checkout" or product else "outro"
    if product and check and (setup or "funciona" in phrase or re.search(r"check ?up|checagem", phrase)):
        return "checkup"
    if re.fullmatch(r"(?:(?:quero|preciso de|pode fazer|faca|faz) )?(?:(?:uma?|os|a|o) )?(?:auditoria (?:da|de) instalacao|qa (?:da |de )?pos instalacao|testes? (?:da|de) instalacao|validacao (?:do|de) setup)(?: por favor| agora)?$", phrase):
        return "checkup"
    if re.fullmatch(r"(?:(?:voce )?pode (?:fazer )?|quero |preciso de |faz(?:er)? |faca )?(?:um |uma )?(?:check ?up|checagem)(?: por favor)?", phrase):
        return "perguntar"
    return "outro"


@dataclass
class Document:
    data: bytes
    text: str | None
    digest: str
    links: tuple[tuple[int, str, str], ...] = ()


def private_artifact(name: str) -> bool:
    parts = name.casefold().split("/")
    filename = parts[-1]
    if set(parts) & {"__pycache__", "node_modules", ".runtime", ".terraform", ".venv", ".local", ".git", ".pytest_cache"}:
        return True
    if filename in {"identity", "authorized_keys", "known_hosts", "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519", "terraform.tfvars", "tfplan"}:
        return True
    return (filename.startswith(".env") or filename.endswith((".env", ".pyc", ".pyo", ".pem", ".key", ".ppk", ".p12",
            ".pfx", ".jks", ".kdbx", ".pub", ".crt", ".cer", ".der", ".tfstate", ".plan", ".tfplan", ".tfvars", ".auto.tfvars.json", ".db", ".db-wal", ".db-shm",
            ".sqlite", ".sqlite3", ".log", ".tmp", ".bak")) or ".tfstate." in filename)


def inventory_path(root: Path, name: str) -> Path:
    if not SAFE_PATH.fullmatch(name) or private_artifact(name):
        raise ValueError("Caminho inválido no inventário da distribuição.")
    path = root / name
    # O checkout mantém fontes complementares em plugin/. O ensaio empacotado é autocontido.
    plugin_root = Path(__file__).resolve().parent / "plugin"
    if root == Path(__file__).resolve().parent / "catalog" and plugin_root.is_dir():
        supplement = plugin_root / name
        if supplement.is_file():
            if path.exists():
                raise ValueError(f"Duas fontes para o mesmo recurso: {name}")
            path = supplement
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError(f"Arquivo fora da distribuição: {name}")
    return path


def document_links(name, text, names):
    """Resolve local Markdown destinations against the delivered file names."""
    links = []
    for match in LINK.finditer(text):
        href = match[1]
        if href.startswith("#") or re.match(r"^[\w+.-]+:", href):
            continue
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name), href.split("#")[0]))
        targets = [target] if target in names else []
        if href.split("#")[0].endswith("/"):
            targets = sorted(path for path in names if path.startswith(target + "/"))
        if not targets:
            raise ValueError(f"Referência fora do catálogo: {name} → {href}")
        links.extend((match.start(), href, path) for path in targets)
    return tuple(links)


def load_documents(root: Path) -> dict[str, Document]:
    root = root.absolute()
    inventory = root / "inventory.json"
    if inventory.resolve(strict=True) != inventory:
        raise ValueError("O inventário deve pertencer diretamente à distribuição.")
    hashes = json.loads(inventory.read_bytes())
    canonical = json.dumps(hashes, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode("ascii")
    if hashlib.sha256(canonical).hexdigest() != INVENTORY_SHA256:
        raise ValueError("Inventário divergente da edição distribuída.")
    documents = {}
    for name, expected in hashes.items():
        file = inventory_path(root, name)
        data = file.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Conteúdo divergente do inventário: {name}")
        text = None if file.suffix in BINARY_MIME else data.decode("utf-8")
        documents[name] = Document(data, text, expected)
    for name, doc in documents.items():
        if not name.endswith(".md"):
            continue
        doc.links = document_links(name, doc.text, documents)
    return documents


def catalog_topics(documents: dict[str, Document]) -> dict[str, str]:
    catalog = documents["skills/entender-projeto/assets/manual/CATALOGO.md"].text
    categories = {}
    topic = ""
    for line in catalog.splitlines():
        if line.startswith("## "):
            topic = line[3:].split(" · ")[0]
        elif line.startswith("- ") and (entry := METHOD_MENTION.search(line)):
            categories[entry[1]] = topic
    return categories


def shared_materials(identifier: str, own: set[str], documents: dict[str, Document]) -> set[str]:
    # These distributed helpers are described in prose, including in PARES.md,
    # the memory-area index and the squad configuration guide.
    shared = set()
    if any(path.endswith("/PARES.md") for path in own):
        shared.add("skills/sincronizar-documentos/scripts/estado_par.py")
    if any(path.endswith("/itens-brandbook.md") for path in own):
        shared.update("skills/criar-brandbook/assets/modelo-brandbook." + ext for ext in ("md", "docx"))
    if identifier in {"criar-memoria-empresa", "atualizar-memoria-empresa", "coordenar-trabalho"}:
        shared.update(path for path in documents if path.startswith("skills/entender-projeto/assets/memoria/"))
        shared.add("skills/entender-projeto/assets/empresa.md")
    if identifier == "coordenar-trabalho":
        shared.update(path for path in documents if path.startswith("skills/entender-projeto/assets/subagentes/"))
        shared.add("skills/entender-projeto/scripts/configurar_squads.py")
    return shared


def resource_map(identifier: str, own: set[str], documents: dict[str, Document]) -> dict[str, str]:
    allowed = set()
    pending = list(own | shared_materials(identifier, own, documents))
    while pending:
        name = pending.pop()
        if name not in allowed:
            allowed.add(name)
            pending.extend(target for _, _, target in documents[name].links)
    return {posixpath.relpath(name, f"skills/{identifier}"): name for name in allowed}


def pagination(page: int, pages: int) -> dict:
    return {"pagina": page, "paginas": pages, "proxima_pagina": page + 1 if page < pages else None}


def error(message: str) -> dict:
    return {"estado": "erro", "mensagem": message}


class Catalog:
    def __init__(self, root: Path | None = None):
        self.documents = load_documents(Path(root) if root is not None else Path(__file__).parent / "catalog")
        self._index()

    @classmethod
    def from_guides(cls, guides, topics, roster):
        """Busca offline pelos guias finais da edição, sem consultar o acervo do Creator."""
        catalog = cls.__new__(cls)
        catalog.documents = {f"skills/{slug}/SKILL.md": Document(b"", text, "")
                             for slug, text in guides.items()}
        catalog._index(topics, roster)
        return catalog

    def snapshot(self):
        """Só metadados e termos de busca. Nenhum corpo de guia é necessário na consulta."""
        return {slug: [self.options[slug]["titulo"], [sorted(field) for field in fields]]
                for slug, fields in self.index.items()}

    @classmethod
    def from_snapshot(cls, index, roster, preferred=(), *, priorities=None, profile=None):
        catalog = cls.from_guides({}, {}, roster)
        catalog.preferred = set(preferred)
        catalog.priorities = priorities or {}
        catalog.profile = profile
        for slug, (title, fields) in index.items():
            catalog.titles[normalize(title)] = slug
            catalog.options[slug] = {"identificador": slug, "titulo": title}
            catalog.index[slug] = tuple(set(words) for words in fields)
            catalog.frequencies.update(set.union(*catalog.index[slug]))
        return catalog

    def _index(self, topics=None, roster=None):
        own = defaultdict(set)
        for name in self.documents:
            own[name.split("/")[1]].add(name)
        local = topics is not None
        if not local:
            topics = catalog_topics(self.documents)
            roster = json.loads(self.documents["skills/entender-projeto/assets/organograma.json"].text)
        for agent in roster["agents"]:
            if "operational_tribe" in agent and agent["operational_tribe"] not in (
                    "Growth", "Produto", "Tech", "Ops", "Finance"):
                raise ValueError("Tribo operacional inválida no organograma.")
        self.aliases = {normalize(alias): agent["skill"] for agent in roster["agents"] for alias in agent["aliases"]}
        self.people = {normalize(a["name"]): a["skill"] for a in roster["agents"]}
        self.jobs = {role_title(a): a["skill"] for a in roster["agents"] if role_title(a)}
        self.squad_splits = {normalize(key) for key in ("squad-produto-cro-tracking", "squad-growth-cro-tracking", "CRO e Tracking")}
        self.aliases[normalize("squad-tecnologia-qualidade")] = "squad-operacoes-qualidade"
        self.options = {}
        self.index = {}
        self.titles = {}
        self.resources = {}
        self.materials = {}
        self.frequencies = Counter()
        self.preferred = set()
        self.priorities = {}
        self.profile = None
        for identifier, files in own.items():
            doc = self.documents[f"skills/{identifier}/SKILL.md"].text
            title = re.search(r"^# (.+)", doc, re.M)[1].strip()
            description = re.search(r"^description: (.+)", doc, re.M)[1].strip().strip('"')
            self.titles[normalize(title)] = identifier
            topic = topics[identifier]
            self.options[identifier] = {
                "identificador": identifier, "titulo": title, "descricao": description, "assunto": topic,
                "origem": PLUGIN_ID, "id_qualificado": f"{PLUGIN_ID}:{identifier}",
            }
            about = terms(description + " " + SEARCH_TERMS.get(identifier, ""))
            fields = (terms(identifier + " " + title), about, terms(topic), terms(doc))
            self.index[identifier] = fields
            self.frequencies.update(set.union(*fields))
            if local:
                continue
            resources = resource_map(identifier, files, self.documents)
            self.resources[identifier] = resources
            self.materials[identifier] = sorted(resources.keys() - {"SKILL.md"}, key=lambda k: (k.startswith("../"), k))

    def confirmar_metodo(self, method: str, query: str) -> dict:
        """Use um guia já escolhido, sem aceitar outra rota via cabeçalho ou ignorar os vetos."""
        if method not in self.options:
            raise ValueError("Método ausente nesta edição. Confira o identificador.")
        if BRAIN_PREFIX.match(query):
            if brain_route(query) != method:
                return {"estado": "sem_correspondencia", "total": 0, "opcoes": [],
                        "efeitos_proibidos": restricoes(query),
                        "mensagem": "O cabeçalho do Brain não confirma o método solicitado."}
            return self.consultar(consulta=query)
        if not 1 <= len(query.strip()) <= 512:
            raise ValueError("Informe um pedido de até 512 caracteres com os limites originais.")
        return self._search(query.strip().lower(), 1, confirmed=method)

    def _search(self, query: str, page: int, *, confirmed=None) -> dict:
        if query in ("gerenciar-politicas", PLUGIN_ID + ":gerenciar-politicas"):
            query = "gerenciar-regras"
        if ":" in query and re.fullmatch(r"[a-z0-9-]+:[a-z0-9-]+", query):
            origin, slug = query.split(":")
            if origin != PLUGIN_ID or slug not in self.options:
                return {"estado": "sem_correspondencia", "total": 0, "opcoes": []}
            query = slug
        notice = _guards["whatsapp_notice"](query)
        original = normalize(query)
        blocked = restricoes(query)
        # Vetos e avisos vêm do pedido original, nunca do texto usado na classificação.
        subject = getattr(self, "assunto", None)
        query = subject(query) if subject else positive_request(search_subject(limits(query)[0]))
        phrase = normalize(query)
        access_token = re.search(r"\b(?:tokens? (?:de |da |do )?(?:acesso|api|autenticacao|oauth)|oauth|credencia(?:l|is))\b", phrase)
        unspecified_draft = blocked and delivery_route(phrase) != "realizar-analise" and not (terms(query) - ACTIONS - {"so", "apena", "somente", "rascunho", "leitura", "modo"})
        # A classificação de uma pergunta conceitual não demanda execução.
        if not confirmed and phrase.startswith(("como ", "qual ", "explique ", "o que ")) and re.search(r"\b(?:diferenca|difere de)\b", phrase):
            return {"estado": "sem_correspondencia", "total": 0, "opcoes": [], "efeitos_proibidos": blocked}
        undefined_object = (re.search(r"\b(?:ainda nao (?:defini|disse|decidi|escolhi) (?:se|qual)|de que mesmo)\b", phrase)
                            or re.match(r"^(?:e )?qual deles\b", phrase))
        generic_artifact = re.fullmatch(r"(?:(?:quero|preciso de|monte|crie) (?:um )?)?(?:canvas|design system)", phrase)
        if not confirmed and (not phrase or unspecified_draft or undefined_object or generic_artifact):
            return {"estado": "precisa_contexto", "total": 0, "opcoes": [], "efeitos_proibidos": blocked,
                    "mensagem": "Qual objeto você quer verificar ou qual entrega quer obter?"}
        intent = installation_intent(phrase)
        if not confirmed and intent == "perguntar":
            return {"estado": "precisa_contexto", "total": 0, "opcoes": [], "efeitos_proibidos": blocked,
                    "mensagem": "Você quer conferir a instalação do ZAIP-AIOS ou outro objeto?"}
        requested_name = re.sub(r"^(?:quero trabalhar com|chame|chamar|acione|quem e) ", "", phrase).strip()
        requested_job = re.sub(r"^(?:(?:mostre|abra|consulte|exiba|quero ver) )?(?:[ao] )?"
                               r"(?:(?:ficha|perfil|papel) (?:de|do|da) )?", "", requested_name)
        # Um cargo na descrição da vaga não identifica um membro do organograma.
        if (not notice and re.search(r"\b(?:vaga|recrutamento|processo seletivo|candidat[oa]s?|contratar)\b", phrase)
                and any(requested_job.startswith(job + " ") for job in self.jobs)):
            return {"estado": "sem_correspondencia", "total": 0, "opcoes": [], "efeitos_proibidos": blocked,
                    "mensagem": "Use os requisitos da vaga e as fontes de RH. A ficha interna descreve um agente."}
        local_commit = "commit" not in blocked and re.search(r"\b(?:faca|crie|registre|prepare|quero) (?:um |o )?commit\b", phrase)
        github_review = "deploy-github" in self.options and github_with_app_veto(original, blocked)
        draft_report = ("reportar-erro-zaip" in self.options and re.search(r"\b(?:zaip|plugin)\b", phrase)
                        and re.search(r"\b(?:falha|erro|defeito)\b", phrase)
                        and re.search(r"\b(?:redija|prepare|escreva|rascunho|minuta)\b.*\b(?:relato|relatorio)\b", phrase))
        simulation = preview_request(phrase)
        head = normalize(re.split(r"[.!?;\n]", query, 1)[0])
        # O primeiro período pode simplesmente apresentar o documento existente.
        if re.search(r"\b(?:" + OPERATIONS["atualizar"] + r")\b", phrase) and not re.search(
                r"^(?:crie|escreva|monte|prepare|avalie|analise|atualize|revise|edite|altere|corrija)\b", head):
            # Um preâmbulo longo não participa da distância entre verbo e objeto.
            commands = [normalize(sentence) for sentence in re.split(r"[.!?;\n]", query)]
            head = next((s for s in commands if re.match(
                r"^(?:" + OPERATIONS["atualizar"] + r")\b", s) and explicit_method(s, self.options)), phrase)
        if confirmed and notice and confirmed != "conectar-whatsapp-cloud-api":
            return {"estado": "sem_correspondencia", "total": 0, "opcoes": [],
                    "efeitos_proibidos": blocked, "mensagem": notice}
        delivery = delivery_route(phrase) if not confirmed and not self.profile and not notice else None
        if confirmed:
            matches = [confirmed]
        elif query in self.options:
            matches = [query]
        elif notice:
            matches = ["conectar-whatsapp-cloud-api"]
        elif "refatorar-decisoes-antigas" in self.options and reformat_decisions(phrase):
            matches = ["refatorar-decisoes-antigas"]
        elif ("sintetizar-conhecimento-empresa" in self.options and re.search(r"\bbrain\b", phrase)
              and re.search(r"\b(?:sintetize|consolide) (?:as |os )?(?:atas|documentos|relatorios|fontes)\b", phrase)):
            matches = ["sintetizar-conhecimento-empresa"]
        elif delivery in self.options:
            matches = [delivery]
        elif (analysis := analysis_route(phrase)) and analysis in self.options:
            matches = [analysis]
        elif (special := brain_action(phrase)) and special in self.options:
            matches = [special]
        elif self.profile and self.profile in self.options:
            matches = [self.profile]
        elif requested_job in self.jobs and self.jobs[requested_job] in self.options:
            matches = [self.jobs[requested_job]]
        elif (teams := team_request(phrase, self.options)):
            matches = teams
        elif "atualizar-plugin" in self.options and plugin_change(phrase):
            matches = ["atualizar-plugin"]
        elif "redesenhar-interface" in self.options and re.match(
                r"^redesenh(?:ar|e) (?:[ao] |uma? )?(?:interface|tela|fluxo de telas)\b", phrase):
            matches = ["redesenhar-interface"]
        elif ("auditar-tokens-instrucoes" in self.options
              and re.search(r"\btokens?\b", phrase)
              and re.search(r"\b(?:agents md|instrucoes|contexto fixo)\b", phrase)
              and re.search(r"\b(?:audit\w+|revisao|revise|medir|meca|gasto|consumo)\b", phrase)):
            matches = ["auditar-tokens-instrucoes"]
        elif ("avaliar-prontidao-aplicacao" in self.options
              and re.search(r"\b(?:audite|auditoria|avalie|avaliar|revise)\b", phrase)
              and re.search(r"\b(?:pront[ao]s?|prontidao) (?:pra|para|em) (?:a )?producao\b", phrase)):
            matches = ["avaliar-prontidao-aplicacao"]
        elif (not simulation and not blocked and (effect := requested_effect(query, self.options))):
            matches = [effect]
        elif (curation := curation_route(phrase)) and curation in self.options:
            matches = [curation]
        elif ("resumir-tarefas" in self.options and re.search(r"\b(?:resuma|sintetize|faca um resumo)\b", phrase)
              and re.search(r"\b(?:tarefas?|fila|cartoes|backlog)\b", phrase)
              and not re.search(r"\b(?:retome|continue|abra|execute|registre|mova)\b", phrase)):
            matches = ["resumir-tarefas"]
        elif "coordenar-trabalho" in self.options and workflow_request(phrase, query):
            matches = ["coordenar-trabalho"]
        elif "desenvolver-frontend" in self.options and interface_change(phrase):
            matches = ["desenvolver-frontend"]
        elif draft_report:
            matches = ["reportar-erro-zaip"]
        elif (re.search(r"\b(?:zaip aios|plugin zaip)\b", phrase) and re.search(r"\b(?:erro|falha) critic[oa]\b", phrase)
              and re.search(r"\b(?:encaminhe|envie|reporte)\b.*\bsuporte\b", phrase)):
            matches = ["reportar-erro-zaip"]
        elif simulation and re.search(r"\bdeploy\b", phrase) and not re.search(r"\b(?:pos deploy|rollback|incidente)\b", phrase):
            matches = ["deploy-github"]
        elif re.search(r"\b(?:atualiz\w*|revis\w*) (?:os )?plugins? (?:usados?|em uso|instalados?)\b", phrase):
            matches = ["atualizar-plugins-usados"]
        elif "atualizar-plugin" in self.options and re.match(
                r"^(?:atualiz\w*|altere|edite|modifique) (?:(?:o|meu|este|esse|um) )*plugin\b", head):
            matches = ["atualizar-plugin"]
        elif re.search(r"\bprojeto (?:novo )?sem setup\b", phrase) and re.search(r"\b(?:preparar|conhecer|configurar)\b", phrase):
            matches = ["entender-projeto"]
        elif re.fullmatch(r"pre release (?:no |em )?beta", phrase):
            matches = ["deploy-github"]
        elif ("cloud api" in phrase and re.search(r"\b(?:whatsapp|baileys|wppconnect)\b", phrase)
              and re.search(r"\b(?:migr\w+|conect\w+|conexao)\b", phrase)):
            matches = ["conectar-whatsapp-cloud-api"]
        elif github_review:
            matches = ["deploy-github"]
        elif re.fullmatch(r"(?:faca|execute|realize) (?:o )?deploy(?: da versao(?: fechada| vigente)?|"
                          r"(?: d[aeo])?(?: versao| release| tag)? v?\d+(?: \d+){1,3}(?: (?:rc|beta|alpha)\d*)?)?"
                          r"(?: no github| em producao| em homologacao)?(?: com (?:analise |qualificacao )?100 100)?", phrase):
            matches = [] if {"push", "publicar"}.intersection(blocked) else ["deploy-github"]
        elif (re.search(r"\b(?:consumo|uso|utilizacao)\b", phrase)
              and re.search(r"\b(?:servidor|vps|grafana)\b", phrase)
              and (re.search(r"\b(?:resum\w*|panorama|consumo)\b", phrase)
                   or all(item in phrase for item in ("cpu", "memoria", "disco")))
              and not re.search(r"\b(?:configur\w*|instal\w*|testar|estresse)\b", phrase)):
            matches = ["resumir-consumo-servidor"]
        elif "push" in blocked and local_commit:
            matches = ["deploy-github"]
        elif (re.search(r"\bplugins?\b", phrase) and
              re.search(r"\b(?:instale|instalar|instalacao|faltam instalar|preciso instalar|conecte)\b", phrase)
              and re.search(r"\b(?:salvos?|recomendados?|equipe|projeto|repositorio)\b", phrase)
              and not re.search(r"\bzaip aios\b", phrase)):
            matches = ["instalar-plugins-do-projeto"]
        elif (re.search(r"\b(?:plugins?|conectores?)\b", phrase)
              and re.search(r"\b(?:registre|registrar|salve|salvar|documente|liste|lista|recomendado|recomendacoes|usados)\b", phrase)
              and re.search(r"\b(?:projeto|repositorio|equipe|recomendacoes|usados|salvos)\b", phrase)):
            matches = ["atualizar-plugins-usados"]
        elif re.fullmatch(r"(?:entenda|conheca|entender) (?:o |meu |este |o meu )?(?:projeto|repositorio)", phrase):
            matches = ["entender-projeto"]
        elif phrase in self.titles:
            matches = [self.titles[phrase]]
        elif remote_service(phrase) and "criar-mcp-remoto" in self.options:
            matches = ["criar-mcp-remoto"]
        elif ("deploy-github" in self.options and not {"push", "publicar", "commit"}.intersection(blocked)
              and re.search(r"\b(?:faca|execute|realize) (?:o )?deploy (?:via|pelo|no) github\b", phrase)
              and re.search(r"\b(?:branch|commit|tag|release|repositorio)\b", phrase)):
            matches = ["deploy-github"]
        elif (scoped := scoped_result(phrase)) and scoped in self.options:
            matches = [scoped]
        elif (specific := specific_deliveries(phrase, self.options)):
            matches = specific
        elif (domain := subject_matches(phrase, self.options)):
            matches = [domain]
        elif (artifact := artifact_result(phrase)) and artifact in self.options:
            matches = [artifact]
        elif (direct := explicit_method(head, self.options)):
            matches = [direct]
        elif (candidate := domain_intent(phrase, self.options)):
            matches = [candidate]
        elif (delivery := delivery_intent(phrase)) and delivery in self.options:
            matches = [delivery]
        elif (subject := subject_intent(phrase)) and subject in self.options:
            matches = [subject]
        elif (not access_token and not re.search(r"\bsem contexto\b", phrase)
              and re.search(r"\b(?:contextos?|decisoes|historico de decisao)\b", phrase)
              and re.search(r"\b(?:otimiz\w*|duplic\w*|repeti\w*|redundan\w*|compact\w*|enxug\w*|"
                            r"conflit\w*|contradi\w*|substitui\w*|revoga\w*|consolid\w*|tokens?|vigentes?|sobreposi\w*)\b", phrase)):
            matches = []
            if re.search(r"\bdecis(?:ao|oes)\b", phrase):
                matches.append("otimizar-decisoes-projeto")
            if re.search(r"\bcontextos?\b", phrase):
                matches.append("otimizar-contexto-projeto")
        elif re.search(r"\b(?:onboarding|configuracao da empresa|instal\w+ (?:o )?zaip aios)\b", phrase) and not re.search(
                r"\b(?:cliente|comprador|assinante|checkout|pos compra)\b", phrase) and intent != "checkup":
            matches = ["entender-projeto"]
        elif re.search(r"\b(?:crie|criar|monte|montar|escreva|escrever|projete|projetar) (?:(?:a|uma|minha|nova|outra) ){0,3}skill\b",phrase):
            matches = ["criar-skill"]
        elif re.search(r"\b(?:atualize|atualizar|edite|editar|revise|revisar|altere|alterar) (?:(?:a|uma|minha|esta|essa) ){0,3}skill\b",phrase):
            matches = ["atualizar-skill"]
        elif (re.search(r"\b(?:skills?|guias?|regras?|rules?|instrucoes|mensagens?|textos?)\b",phrase)
              and re.search(r"\btokens?\b",phrase) and not access_token
              and re.search(r"\b(?:audite|auditar|meca|medir|conte|contar|compare|comparar|quantos|contagem|medicao)\b",phrase)):
            matches = ["auditar-tokens-instrucoes"]
        elif (re.search(r"\b(?:instrucoes|skills?|regras?|rules?|guias?|mensagens?|textos?)\b",phrase)
              and re.search(r"\b(?:encurt\w*|simplifi\w*|enxug\w*|otimiz\w*|reduz\w*)\b",phrase)
              and re.search(r"\b(?:instrucoes|portugues|pt br|tokens?|redacao)\b",phrase)
              and not access_token):
            matches = ["otimizar-instrucoes-pt-br"]
        elif re.search(r"\b(?:painel administrativo|sala de decisoes|congelar gastos|resumo executivo da operacao|pausar a operacao autonoma|auditar governanca autonoma)\b",phrase):
            matches = ["auditar-resultado-operacao-autonoma"]
        elif re.search(r"\b(?:operacao autonoma|negocio autonomo|trabalh\w* autonomamente|operar (?:meu |o )?negocio sozinho)\b", phrase):
            matches = ["ativar-operacao-autonoma"]
        elif re.fullmatch(r"(?:configure|configurar|continue a configuracao d[ae]) (?:a |minha )?empresa(?: neste projeto)?", phrase):
            matches = ["entender-projeto"]
        elif re.search(r"\b(?:quais|listar|liste|mostre|ver|agende|instale|cadastrar)\b.*\brotinas?\b", phrase):
            matches = ["criar-automacao"]
        elif re.search(r"\bonde (?:guardar|salvar|registrar|encontrar|consultar)\b", phrase) and re.search(
                r"\b(?:contratos?|logotipos?|brandbooks?|metas?|contexto|documentos?|playbooks?)\b", phrase):
            matches = ["entender-projeto"]
        elif (channel := re.search(r"\b(meta|google|chatgpt) ads\b", phrase)) and "campanha" in phrase and not re.search(r"\bmcp\b", phrase) and re.search(r"\b(?:analise|analisar|compare|comparar|configure|crie|montar|monte)\b", phrase):
            ad_channel = channel[1]
            if re.search(r"\b(?:analise|analisar|compare|comparar)\b", phrase):
                matches = [{"meta": "analisar-campanhas-meta", "google": "analisar-campanhas-google-ads",
                            "chatgpt": "comparar-campanhas-chatgpt-ads"}[ad_channel]]
            else:
                matches = [f"criar-campanha-{ad_channel}-ads"]
        elif "whatsapp" in phrase and re.search(r"\b(?:dispare|disparar|envie|enviar)\b", phrase) and "aprovacao" not in phrase:
            matches = ["executar-campanha-whatsapp"]
        elif re.search(r"\b(?:abra|crie|registre|enfileire) (?:uma? |o |a )?(?:task|tarefa|card)\b", phrase):
            matches = ["coordenar-trabalho"]
        elif re.search(r"\b(?:tarefas?|tasks?|cards?)\b", phrase) and re.search(
                r"\b(?:resumo|resuma|quantas|quantos|contagem|conte|total|quantidade)\b", phrase):
            matches = ["resumir-tarefas"]
        elif phrase in {"por onde comeco", "por onde posso comecar", "o que tem no plugin e por onde posso comecar",
                        "quero conhecer o zaip aios", "quero usar o zaip aios"}:
            matches = ["coordenar-trabalho"]
        elif re.search(r"\b(?:coordene|orquestre)\b", phrase) and re.search(r"\b(?:areas|equipes|etapas|squads|com .+ e .+)\b", phrase):
            matches = ["coordenar-trabalho"]
        elif re.search(r"\b(?:configur\w*|usar|use|ativ\w*) (?:o )?zaip aios como padrao\b", phrase):
            matches = ["entender-projeto"]
        elif (re.fullmatch(r"(?:use|ative|selecione|configure|volte (?:ao|para o)) (?:o )?(?:(?:modo|perfil) )?"
                           r"(?:balanced|economic|uniform|equilibrado|economico|uniforme)(?: (?:neste projeto|do zaip aios))?", phrase)
              or phrase == "mantenha o modelo e o esforco deste chat"):
            matches = ["entender-projeto"]
        elif re.fullmatch(r"(?:ative|ative novamente|reative|desative|pause|consulte|mostre) (?:o |as )?"
                          r"(?:zaip aios|setup do zaip aios|delegacoes)(?: (?:neste|deste|do) projeto)?", phrase):
            matches = ["entender-projeto"]
        elif re.search(r"\b(?:entender|conhecer|compreender) (?:este|esse|o) projeto\b", phrase):
            matches = ["entender-projeto"]
        elif intent == "infra":
            matches = ["checkup-infra"]
        elif intent == "checkup":
            matches = [INSTALL_QA]
        elif requested_name in self.squad_splits:
            matches = ["squad-growth-aquisicao", "squad-produto-retencao"]
        elif requested_name in self.aliases:
            matches = [self.aliases[requested_name]]
        # A pessoa convocada ou citada como objeto não substitui o método da auditoria.
        elif (re.search(r"\b(?:audite|auditem|auditar)\b", phrase)
              and (audit := audit_intent(phrase)) and audit in self.options):
            matches = [audit]
        elif (vocative := re.match(r"^(\w+)\s*,", query)) and normalize(vocative[1]) in self.people:
            matches = [self.people[normalize(vocative[1])]]
        # Um papel citado como objeto da auditoria não é uma ordem para chamá-lo.
        elif (re.match(r"^(?:audite|verifique|confira|comprove)\b", phrase) and "zaip agent " in phrase
              and audit_intent(phrase) == "auditar-orquestracao-agentes" and "auditar-orquestracao-agentes" in self.options):
            matches = ["auditar-orquestracao-agentes"]
        elif (qualified := {target for alias, target in self.aliases.items() if " " in alias
                            and f" {alias} " in f" {phrase} "}):
            matches = sorted(qualified)
        elif (addressed := re.search(
                r"\b(?:quero [ao]|chame|acione|convoque|(?:peca|delegue) (?:a|ao|para)|trabalhar com|preciso d[ao]) (?:[ao] )?(\w+)", phrase)
                ) and addressed[1] in self.people:
            matches = [self.people[addressed[1]]]
        elif phrase in {"catalogo", "listar catalogo", "listar metodos", "listar skills", "todos os metodos", "todas as skills"}:
            matches = sorted(self.options)
        elif phrase.startswith(("coordenar trabalho ", "coordene o trabalho ", "coordenar o trabalho ")):
            matches = ["coordenar-trabalho"]
        elif ("ler-teste-ab" in self.options and re.search(r"\btestes? a b\b", phrase)
              and re.search(r"\b(?:leia|ler|analise|interpret\w*|resultados?|vencedor[ae]?s?)\b", phrase)
              and not re.search(r"\b(?:crie|planej\w*|execute|configure|rode|inicie)\b", phrase)):
            matches = ["ler-teste-ab"]
        elif (brain := brain_intent(phrase)) and brain in self.options:
            matches = [brain]
            if re.search(BRAIN_VETO, phrase):
                blocked = sorted(set(blocked) | {"remover"})
        elif (audit := audit_intent(phrase)) and audit in self.options:
            matches = [audit]
        elif (engineering := engineering_intent(phrase, "gravar" in blocked)):
            matches = [engineering]
        elif (quality := quality_intent(phrase, original)) and quality in self.options:
            matches = [quality]
        elif (method := method_intent(phrase)) and method in self.options:
            matches = [method]
        else:
            recording = recording_intent(phrase)
            if recording == "perguntar":
                return {"estado": "precisa_contexto", "total": 0, "opcoes": [], "efeitos_proibidos": blocked,
                        "mensagem": "O que você quer descobrir ou produzir com a gravação?"}
            requested = terms(query)
            subjects = requested - ACTIONS
            ranked = []
            operation_hint = operation_family(phrase)
            corpus_size = len(self.options)
            # An action alone ("criar", "atualizar") doesn't establish a
            # subject. Longer briefs may also include context and timing.
            needed = max(1, math.ceil(len(requested) / 2))
            subject_minimum = min(len(subjects), max(2, math.ceil(len(subjects) / 2)))
            for identifier, (name, about, topic, body) in self.index.items():
                # Termos incidentais do guia, como leitura e escrita, não indicam publicação.
                if identifier == "deploy-github" and not requested.intersection({
                        "git", "github", "commit", "push", "deploy", "release", "tag", "publicar", "publique"}):
                    continue
                if access_token and identifier in {"auditar-tokens-instrucoes", "otimizar-instrucoes-pt-br"}:
                    continue
                if identifier == "investigar-bug-por-video" and not requested & {"video", "gravacao", "gravei", "tela", "screencast", "gravado", "gravada"}:
                    continue
                if identifier in (INSTALL_QA, "ativar-operacao-autonoma") or (identifier == "reportar-erro-zaip" and
                        not re.search(r"\b(?:envie|enviar|encaminh\w*|report\w*|relat\w*|abrir chamado|abra chamado|suporte)\b", phrase)):
                    continue
                # Rare method terms can match the body. Recurring instructions
                # about project files and saving do not identify a topical hit.
                rare_body = {w for w in requested & body if self.frequencies[w] <= corpus_size / 4}
                hits = requested & (name | about | topic | rare_body)
                anchors = subjects & (name | about)
                strong = len(anchors) >= 2 and any(self.frequencies[w] <= corpus_size / 8 for w in anchors)
                if not strong and (len(hits) < needed or len(subjects & hits) < subject_minimum):
                    continue
                score = 0.0
                for word in hits:
                    weight = math.log1p(corpus_size / self.frequencies[word])
                    importance = 10 if word in name else 5 if word in about else 3 if word in topic else 1
                    score += weight * importance
                if phrase == normalize(self.options[identifier]["titulo"]) or phrase == normalize(identifier):
                    score += 200
                if identifier.startswith(("especialista-", "squad-")):
                    score *= 0.65
                # A afinidade só ordena opções com correspondência textual. Intenções
                # explícitas, vetos e avisos continuam independentes da biblioteca.
                affinity = self.priorities.get(identifier, 1.18 if identifier in self.preferred else 1.0)
                operation = identifier.partition("-")[0]
                # Desempate por ação e cobertura do objeto no título, com menor
                # peso para coincidências incidentais no corpo da skill.
                if operation_hint:
                    if operation in operation_hint:
                        score += 26
                    elif operation in {"criar", "atualizar", "enviar", "publicar", "configurar"}:
                        score -= 22
                label = name - ACTIONS - {operation}
                if label and subjects & label:
                    score += 18 * len(subjects & label) / len(label)
                if operation in {"criar", "atualizar"} and operation in requested:
                    score += 35
                if phrase.startswith(("atualiz", "revis")) and "existente" in requested and operation == "criar":
                    score -= 35
                # Afinidade desempata pedidos específicos, sem inverter evidência
                # lexical forte por causa do diretor ou de um agente de apoio.
                if len(subjects) <= 1:
                    score *= affinity
                ranked.append((-score, -len(hits), -affinity, identifier))
            matches = [identifier for _, _, _, identifier in sorted(ranked)]
            # Segunda leitura por ação e objeto quando o ranking lexical não
            # aponta o método específico. Só métodos disponíveis nesta edição.
            # Uma descrição aproximada não substitui o tratamento especializado
            # de acesso, pagamento ou transferência de valores.
            transactional = matches and matches[0].startswith((
                "liberar-acesso-", "revogar-acesso-", "processar-reembolso-",
                "conciliar-", "confirmar-pagamento", "gerenciar-assinatura-"))
            if not access_token and not recording and not transactional:
                suggested = natural_result(phrase, self.options)
                if suggested:
                    matches = [suggested] + [item for item in matches if item != suggested]
            retry = business_intent(phrase) if not recording else None
            if retry in self.options and matches[:1] != [retry]:
                matches = [retry] + [slug for slug in matches if slug != retry]
            if recording:
                matches = [recording] + [slug for slug in matches if slug != recording]
            # Apenas a recuperação livre usa o índice opcional. A filtragem de
            # vetos abaixo permanece comum a todas as estratégias.
            rerank = getattr(self, "semantic_rank", None)
            protected = matches and matches[0].startswith(("conectar-", "gerenciar-consentimento-",
                                                          "enviar-", "cobrar-", "ativar-"))
            if (rerank and not (access_token or recording or transactional or simulation or protected)
                    and len(subjects) >= 2 and (not matches or eligible_suggestion(matches[0]))):
                matches = rerank(query, phrase, matches)
        # A previsão meteorológica compartilha o verbo e o substantivo com o forecast comercial.
        if (not confirmed and re.search(r"\bprevis(?:ao|oes) (?:do tempo|meteorologicas?|climaticas?)\b", phrase)
                and not re.search(r"\b(?:receitas?|vendas?|faturamento|comercial|forecast)\b", phrase)):
            matches = [slug for slug in matches if slug not in ("criar-previsao-receita", "atualizar-previsao-receita")]
            if not matches:
                return {"estado": "sem_correspondencia", "total": 0, "opcoes": [], "efeitos_proibidos": blocked,
                        "indisponivel": True, "mensagem": "O catálogo não oferece previsão meteorológica."}
        # Um guia de prévia pode ser lido localmente. Preserve inclusive o veto
        # implícito de simulação para o consumidor que examina a lista de efeitos.
        preview = None
        if matches and not notice:
            first = matches[0]
            if draft_report and first == "reportar-erro-zaip":
                preview = "Prepare só a prévia local. Não envie o relato ao suporte."
            elif simulation and first == "deploy-github":
                preview = "Somente simulação local. Não faça commit, push ou publicação."
                blocked = sorted(set(blocked) | {"commit", "push", "publicar"})
            elif simulation and EXTERNAL_ROUTES.get(first) in ("publicar", "enviar"):
                preview = "Somente simulação local. Não publique nem envie conteúdo."
            if preview:
                if first != "deploy-github":
                    blocked = sorted(set(blocked) | {"enviar", "publicar"})
                matches = [first]
        if not preview:
            matches = [slug for slug in matches if EXTERNAL_ROUTES.get(slug) not in blocked
                       or (slug == "deploy-github" and local_commit)]
            if "publicar" in blocked and not (local_commit or github_review):
                matches = [slug for slug in matches if slug != "deploy-github"]
            if github_review and matches and matches[0] == "deploy-github":
                preview = "Confira o destino no GitHub. O veto de publicação continua vigente."
        if not matches:
            return {"estado": "sem_correspondencia", "efeitos_proibidos": blocked, "total": 0, "opcoes": [],
                    "mensagem": "Nenhum método encontrado. Tente outro nome ou assunto em português."}
        pages = math.ceil(len(matches) / OPTIONS_PAGE)
        if page > pages:
            return error(f"A busca tem {pages} página(s).")
        start = (page - 1) * OPTIONS_PAGE
        return {
            "estado": "resultados", "efeitos_proibidos": blocked, "total": len(matches), **pagination(page, pages),
            **({"rota_explicita": True} if delivery and matches[0] == delivery else {}),
            "mensagem": notice or preview or route_question(matches[0], phrase) or "Escolha o identificador que corresponde ao resultado desejado.",
            "opcoes": [self.options[i] for i in matches[start:start + OPTIONS_PAGE]],
        }

    def _document(self, identifier: str, resource: str, page: int) -> dict:
        resources = self.resources[identifier]
        if resource not in resources:
            return error("Recurso indisponível neste método. Consulte @materiais para as chaves válidas.")
        name = resources[resource]
        doc = self.documents[name]
        binary = doc.text is None
        size = BINARY_PAGE if binary else TEXT_PAGE
        length = len(doc.data) if binary else len(doc.text)
        pages = max(1, math.ceil(length / size))
        if page > pages:
            return error(f"O documento tem {pages} página(s).")
        start = (page - 1) * size
        end = start + size
        if binary:
            content = base64.b64encode(doc.data[start:end]).decode("ascii")
        else:
            content = doc.text[start:end]
        result = {
            "estado": "documento", "identificador": identifier, "recurso": resource,
            "conteudo": content, "codificacao": "base64" if binary else "utf-8", "sha256": doc.digest,
            "bytes": len(doc.data), **pagination(page, pages),
        }
        if binary:
            result["tipo_mime"] = BINARY_MIME[posixpath.splitext(name)[1]]
            alternate = posixpath.splitext(resource)[0] + ".md"
            if alternate in resources:
                result["equivalente_em_texto"] = alternate
        if name.endswith(".md"):
            result["referencias"] = [
                {"destino": href, "recurso": posixpath.relpath(target, f"skills/{identifier}")}
                for offset, href, target in doc.links if start <= offset < end
            ]
            # Match against the intact document so pagination cannot cut an ID.
            result["metodos_relacionados"] = sorted({
                match[1] for match in METHOD_MENTION.finditer(doc.text)
                if start <= match.start() < end and match[1] in self.options and match[1] != identifier
            })
        if resource == "SKILL.md" and page == 1:
            materials = self.materials[identifier]
            result.update(materiais=materials[:MATERIALS_PAGE], total_materiais=len(materials),
                          paginas_materiais=max(1, math.ceil(len(materials) / MATERIALS_PAGE)))
        return result

    def consultar(self, *, consulta: str | None = None, identificador: str | None = None,
                  recurso: str | None = None, pagina: int = 1) -> dict:
        if type(pagina) is not int or pagina < 1:
            return error("A página deve ser um número inteiro a partir de 1.")
        if (consulta is None) == (identificador is None):
            return error("Informe exatamente um dos campos consulta e identificador.")
        if consulta is not None:
            # A linha fixa escolhe o guia. Texto livre, trechos e IDs não são comandos.
            if recurso is None and isinstance(consulta, str) and len(consulta) <= 65536:
                route = brain_route(consulta)
                if BRAIN_PREFIX.match(consulta) and route not in self.options:
                    return {"estado": "sem_correspondencia", "total": 0, "opcoes": [],
                            "efeitos_proibidos": restricoes(consulta),
                            "mensagem": "Ação do Brain desconhecida. Confira a edição e o identificador."}
                if route and route in self.options:
                    result = self._search(route, pagina)
                    result["efeitos_proibidos"] = restricoes(consulta)
                    if notice := _guards["whatsapp_notice"](consulta):
                        result["mensagem"] = notice
                    return result
            if recurso is not None or not isinstance(consulta, str) or not 1 <= len(consulta.strip()) <= 512:
                return error("Informe uma consulta entre 1 e 512 caracteres. Use recurso apenas com identificador.")
            return self._search(consulta.strip().lower(), pagina)
        if isinstance(identificador, str):
            identificador = identificador.removeprefix(PLUGIN_ID + ":")
        if not isinstance(identificador, str) or not re.fullmatch(r"[a-z0-9-]{1,128}", identificador):
            return error("Use um identificador do catálogo ZAIP.")
        if normalize(identificador) in self.squad_splits:
            return self._search(identificador, pagina)
        if identificador == "gerenciar-politicas":
            identificador = "gerenciar-regras"
        identificador = self.aliases.get(normalize(identificador), identificador)
        if identificador not in self.options:
            return {"estado": "sem_correspondencia", "opcoes": [], "total": 0,
                    "mensagem": "Identificador ausente do catálogo. Pesquise um nome ou assunto em consulta."}
        if recurso is None:
            recurso = "SKILL.md"
        if not isinstance(recurso, str):
            return error("Informe a chave de recurso indicada no inventário.")
        if recurso == "@materiais":
            materials = self.materials[identificador]
            pages = max(1, math.ceil(len(materials) / MATERIALS_PAGE))
            if pagina > pages:
                return error(f"O inventário tem {pages} página(s).")
            start = (pagina - 1) * MATERIALS_PAGE
            return {"estado": "materiais", "identificador": identificador, **pagination(pagina, pages),
                    "materiais": materials[start:start + MATERIALS_PAGE], "total_materiais": len(materials)}
        # Never construct a filesystem path from runtime arguments.
        return self._document(identificador, recurso.removeprefix("./"), pagina)
