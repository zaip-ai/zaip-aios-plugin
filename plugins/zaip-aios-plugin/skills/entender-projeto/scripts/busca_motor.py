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
SKILL_COUNT = 517
INVENTORY_SHA256 = "3011813832d8cb5199cba9533440a0a5b4b9fab8e71c4f15f4ff471772fe3bc0"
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
_VETOES = {
    "hooks": r"(?:(?:usar|ativar|instalar|criar) )?hooks?",
    "gravar": (r"escrita|gravacoes|gravacao|edicao|alteracoes|mudancas|"
               r"(?:mud(?:ar|e)|mex(?:er|a)|tocar|toque|alter(?:ar|e)|edit(?:ar|e)|modifi(?:car|que)) "
               r"(?:(?:em|no|nos|os|o|nenhum|qualquer|meus|meu) ){0,3}(?:nada|arquivos?|codigo|repositorio|projeto|fontes?)"),
    "executar": r"execut(?:ar|e)(?! (?:o )?deploy\b)|execucao|aplicar|aplique|rodar|rode|acoes reais|acao real",
    "implementar": r"implementar|implemente|implementacao|codificar|codifique",
    "abrir-tarefa": (r"(?:abrir|abra|criar|crie|registrar|registre|enfileirar|enfileire) "
                     r"(?:uma? |a |as |novas? )*(?:tasks?|tarefas?|cards?|fila)"),
    "delegar": r"delegar|delegue|delegacao|delegacoes|(?:usar |chamar |acionar )?(?:outros? )?subagentes?",
    "rede": r"(?:usar |acessar )?(?:a )?(?:rede|internet)",
    "producao": _SCOPE + r"(?:prod|producao)",
    "homologacao": _SCOPE + _STAGING,
    "backend": _SCOPE + r"back ?end",
    "frontend": _SCOPE + r"front ?end",
    "api": _SCOPE + r"api(?! oficial)",
}


def restricoes(pedido: str) -> list[str]:
    """Restrições do pedido integral para busca e planejamento. Nunca concedem autorização."""
    blocked = set(limits(pedido)[1])
    text = normalize(pedido)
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


def delivery_intent(text):
    """Reconheça o resultado solicitado com indícios complementares, sem inferir autorização."""
    def has(pattern):
        return re.search(r"\b(?:" + pattern + r")\b", text) is not None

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
                          r"barra lateral|abas?|tela|interface|componente|layout|front ?end|css|tsx|jsx|vue)\b", phrase)
    visual = re.search(r"\b(?:espacamento|margens?|margem|padding|gap|alinhamento|altura|largura|tamanho|"
                       r"icone|rotulo|label|texto|cor|cores|fonte|placeholder|quebra de linha|cortad[oa]|sobreposicao|"
                       r"transbord\w*|desalinhad[oa]|responsiv\w*|mobile|celular|\d+ ?px|css|tsx|jsx|vue)\b", phrase)
    return bool(change and component and visual and not re.search(
        r"\b(?:roteiro|video|anuncio|campanha|figma|mockup|prototipo|brief|copy|auditoria|revise|code review)\b", phrase))


def workflow_request(phrase: str, query: str) -> bool:
    """Planejamento do trabalho e retomadas de cards, inclusive por identificador."""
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
BRAIN_PREFIX = re.compile(r"^\s*zaip\s+brain\s*\|\s*skill\b", re.I)
BRAIN_HEADER = re.compile(r"zaip brain \| skill: ([a-z0-9-]+)", re.I)


def brain_route(text):
    marker = BRAIN_HEADER.fullmatch(text.strip().partition("\n")[0].strip())
    return marker[1].lower() if marker and marker[1].lower() in BRAIN_ROUTES else None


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


def brain_action(text):
    """Reconheça a ação e o objeto sem tratar o registro de uma decisão como uma exclusão."""
    if re.search(r"\bcatalogo (?:de |dos )?(?:produtos?|servicos?|ofertas?)\b", text) and (
        re.search(r"\b(?:brain|cerebro|contexto|product|decisao|fichas?|portfolio)\b", text)
        or re.search(r"\b(?:atualiz\w*|manter|mantenha|registr\w*|cri\w*|resum\w*)\b", text)
    ):
        return "manter-catalogo-produtos"
    if not re.search(r"\b(?:brain|cerebro|dec \d+)\b", text):
        return None
    decision = re.search(r"\b(?:decisao|decisoes|dec \d+)\b", text)
    if re.search(r"\b(?:roll ?back|reversao|revert\w*|desfaz\w*|desfaca|voltar ao estado anterior)\b", text) and (
            decision or re.search(r"\b(?:contexto|memoria|planej\w*)\b", text)):
        return "planejar-rollback-brain"
    if re.search(r"\b(?:impactos?|efeitos?|resultados?|desempenho|metricas?|indicadores?|taxas?|receita|conversao)\b", text) and (
            re.search(r"\b(?:mensur\w*|medir|meca|quantifi\w*|antes e depois|dois periodos|variacao|evolucao)\b", text)
            or re.search(r"\b(?:melhorou|piorou|mudou|aumentou|caiu|subiu)\b", text)
            and re.search(r"\b(?:depois|apos|desde|antes)\b", text)):
        return "mensurar-impacto-brain"
    if decision and re.search(r"\b(?:dependem|depende|dependentes|dependencias (?:diretas|indiretas)|"
                              r"afetad[oa]s?|impactad[oa]s?|quem afeta|o que muda)\b", text):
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
    if re.search(r"\b(?:edit\w*|alter\w*|mud\w*|substitu\w*|revog\w*|revis\w*)\b", text) and decision:
        return "revisar-decisao-brain"
    if re.search(r"\b(?:corrig\w*|corrij\w*|retifi\w*|correcao|errad[oa]s?|incorret[oa]s?|erro de digitacao)\b", text) and not re.search(
            r"\b(?:links?|referencias?|dependencias?|indices?|historico|grafo|conexoes|vinculos?)\b", text):
        return "corrigir-conteudo-brain"
    if re.search(r"\b(?:investig\w*|expli\w*|entend\w*|reconstru\w*|verifi\w*)\b", text) and re.search(
            r"\b(?:o no|um no|os nos|este no|esse no|decisao|decisoes|dec \d+|contexto|memoria|jornada|implementacao)\b", text):
        return "investigar-no-brain"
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
        if ":" in query and re.fullmatch(r"[a-z0-9-]+:[a-z0-9-]+", query):
            origin, slug = query.split(":")
            if origin != PLUGIN_ID or slug not in self.options:
                return {"estado": "sem_correspondencia", "total": 0, "opcoes": []}
            query = slug
        notice = _guards["whatsapp_notice"](query)
        original = normalize(query)
        blocked = restricoes(query)
        query, _ = limits(query)
        # Vetos e avisos vêm do pedido original, nunca do texto usado na classificação.
        query = positive_request(search_subject(query))
        phrase = normalize(query)
        access_token = re.search(r"\b(?:tokens? (?:de |da |do )?(?:acesso|api|autenticacao|oauth)|oauth|credencia(?:l|is))\b", phrase)
        unspecified_draft = blocked and not (terms(query) - ACTIONS - {"so", "apena", "somente", "rascunho", "leitura", "modo"})
        # A classificação de uma pergunta conceitual não demanda execução.
        if not confirmed and phrase.startswith(("como ", "qual ", "explique ", "o que ")) and re.search(r"\b(?:diferenca|difere de)\b", phrase):
            return {"estado": "sem_correspondencia", "total": 0, "opcoes": [], "efeitos_proibidos": blocked}
        undefined_object = re.search(r"\b(?:ainda nao (?:defini|disse|decidi|escolhi) (?:se|qual)|de que mesmo|qual deles)\b", phrase)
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
        if confirmed:
            matches = [confirmed]
        elif query in self.options:
            matches = [query]
        elif notice:
            matches = ["conectar-whatsapp-cloud-api"]
        elif "refatorar-decisoes-antigas" in self.options and reformat_decisions(phrase):
            matches = ["refatorar-decisoes-antigas"]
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
        elif "coordenar-trabalho" in self.options and workflow_request(phrase, query):
            matches = ["coordenar-trabalho"]
        elif "desenvolver-frontend" in self.options and interface_change(phrase):
            matches = ["desenvolver-frontend"]
        elif draft_report:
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
        elif (direct := explicit_method(head, self.options)):
            matches = [direct]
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
            retry = business_intent(phrase) if not recording else None
            if retry in self.options and matches[:1] != [retry]:
                matches = [retry] + [slug for slug in matches if slug != retry]
            if recording:
                matches = [recording] + [slug for slug in matches if slug != recording]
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
            if "publicar" in blocked and not local_commit:
                matches = [slug for slug in matches if slug != "deploy-github"]
        if not matches:
            return {"estado": "sem_correspondencia", "efeitos_proibidos": blocked, "total": 0, "opcoes": [],
                    "mensagem": "Nenhum método encontrado. Tente outro nome ou assunto em português."}
        pages = math.ceil(len(matches) / OPTIONS_PAGE)
        if page > pages:
            return error(f"A busca tem {pages} página(s).")
        start = (page - 1) * OPTIONS_PAGE
        return {
            "estado": "resultados", "efeitos_proibidos": blocked, "total": len(matches), **pagination(page, pages),
            "mensagem": notice or preview or "Escolha o identificador que corresponde ao resultado desejado.",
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
