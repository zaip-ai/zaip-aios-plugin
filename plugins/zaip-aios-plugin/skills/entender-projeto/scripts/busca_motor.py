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
SKILL_COUNT = 516
INVENTORY_SHA256 = "c742efd1476f09437cafd3198802080ee00a53747696eae9ed9fe63f4b9e89fd"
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


def terms(value: str) -> set[str]:
    normalized = normalize(value)
    # Portuguese labels used in briefs for the same digital marketing asset.
    normalized = re.sub(r"\bpaginas? de (?:captura|captacao|destino|campanha)\b", "landing page", normalized)
    normalized = re.sub(r"\b(?:manual|guia) (?:da|de) (?:marca|identidade visual)\b", "brandbook", normalized)
    words = set()
    for word in normalized.split():
        if word in STOPWORDS:
            continue
        if len(word) >= 5 and word.endswith("oes"):
            word = word[:-3] + "ao"
        elif len(word) >= 5 and word.endswith("s"):
            word = word[:-1]
        words.add(ALIASES.get(word, word))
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
    return re.sub(
        r"\b(?:nao|sem|nem) (?:quero |deve |precisa )?(?:cri(?:e|ar)|conect(?:e|ar)|instal(?:e|ar))\b"
        r"[^,;.!?\n]*?(?=[,;.!?\n]|$|\b(?:apenas|somente|so|mas|em vez disso|e analise|e avalie)\b)",
        " ", text).strip(" ,;.!?\n")


def preview_request(text):
    """Reconheça a simulação como ação pedida, não como conteúdo para publicar."""
    if re.match(r"^(?:por favor )?(?:publique|poste|envie|dispare) (?:[ao] |uma? )?"
                r"(?:simulacao|previa|rascunho)\b", text):
        return False
    return re.search(
        r"\b(?:simule|simular|simulacao (?:de|da|do)|(?:previa|rascunho) (?:de|da|do)|"
        r"(?:so|apenas|somente) (?:uma? )?(?:previa|rascunho|simulacao)|"
        r"(?:deploy|envio|publicacao) simulad[oa])\b", text)


def ordered_subject(text):
    """Preserve a ordem e o qualificador ZAIP, que a busca por termos normalmente ignora."""
    for word in re.sub(r"\bempresariais\b", "empresarial", text).split():
        if word == "zaip":
            yield word
        else:
            yield from terms(word)


@lru_cache(maxsize=1024)
def object_label(slug):
    return tuple(ordered_subject(slug.partition("-")[2].replace("-", " ")))


OPERATIONS = {
    "criar": r"crie|criar|monte|montar|elabore|produza|escreva|conceba|projete|redija|prepare|desenhe",
    "atualizar": r"atualiz\w*|revise|rever|altere|alteracao|mude|troque|corrija|substitua|edite|ajuste",
    "conectar": r"conect\w*|conexao", "instalar": r"instal\w*",
    "analisar": r"analis\w*|compare", "avaliar": r"avali\w*",
    "planejar": r"planej\w*", "preparar": r"prepar\w*", "gerar": r"gerar|gere",
    "otimizar": r"otimiz\w*", "gerenciar": r"gerenci\w*", "investigar": r"investig\w*",
    "segmentar": r"segment\w*", "relatar": r"relat\w*", "definir": r"defin\w*",
    "revisar": r"revis\w*", "aplicar": r"apliqu\w*|aplicar",
}


def explicit_method(phrase, options):
    """Prefira o objeto encomendado a termos incidentais das perguntas seguintes."""
    phrase = re.sub(r"\ba b\b", "ab", phrase)
    phrase = re.sub(r"\b(?:post|publicacao)\b", "conteudo", phrase)
    phrase = re.sub(r"\b(?:texto|copy) (?:do |de |para |da )?(?:artigo|newsletter|blog)\b", "copy conteudo", phrase)
    phrase = re.sub(r"\bscript de vendas\b", "script comercial", phrase)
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
    if existing and "criar" not in verbs and re.search(r"\b(?:renome\w*|falta|adicione|inclua|substitu\w*)\b", phrase):
        verbs.add("atualizar")
    if not verbs:
        return None
    candidates = []
    for slug in options:
        op = slug.partition("-")[0]
        if op not in verbs:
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
            if len(label) == 1 and (start > 2 or (op != "conectar" and slug.split("-", 1)[1] not in {
                    "imagem", "documento", "relatorio", "effectuation", "indicadores", "empresa", "site",
                    "campanha", "automacao"})):
                continue
            if slug == "criar-automacao" and re.search(r"\b(?:comentario\w*|carrinho|boas vindas|pos compra)\b", phrase):
                continue
            if slug == "planejar-campanha" and re.search(r"\b(?:ads|whatsapp|email|influenciadores)\b", phrase):
                continue
            if slug == "otimizar-site" and re.search(r"\b(?:lcp|cls|inp|ttfb|core web vitals)\b", phrase):
                continue
            candidates.append((len(label), -start, int(op == "atualizar" and bool(existing)), slug))
    if candidates:
        return max(candidates)[-1]
    return None


def subject_intent(text):
    """Distingue finalidade de edição, diagnóstico e execução com sinais do domínio."""
    def has(pattern):
        return re.search(r"\b(?:" + pattern + r")\b", text) is not None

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


def engineering_intent(phrase: str, read_only: bool) -> str | None:
    """Distingue criação, adequação do legado e conferência sem edição."""
    read_only = read_only or bool(re.search(r"\b(?:sem|nao) (?:alterar|altere|editar|edite|modificar|modifique)\b", phrase))
    structure = re.search(r"\b(?:pastas|diretorios|estrutura de arquivos|organizacao do codigo|(?:re)?organize os arquivos)\b", phrase)
    if structure and re.search(r"\b(?:projeto(?! de )|repositorio|codigo|backend|frontend|padrao|arquitetura|software)\b", phrase):
        if read_only or re.search(r"\b(?:audite|auditar|confira|verifique|revise)\b", phrase):
            return "auditar-arquitetura-projeto"
        if re.search(r"\b(?:re)?organ(?:ize|izar)\b", phrase):
            return "refatorar-projeto"
    if re.search(r"\b(?:ciclos|dependencias circulares)\b.*\bmodulos\b", phrase):
        return "auditar-arquitetura-projeto"
    if re.search(r"\b(?:arquivos que importam|consumidores d[eo] modulo)\b", phrase):
        return "mapear-dependencias-codigo"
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
BRAIN_HEADER = re.compile(r"zaip brain \| skill: ([a-z0-9-]+)", re.I)


def brain_route(text):
    marker = BRAIN_HEADER.fullmatch(text.strip().partition("\n")[0].strip())
    return marker[1].lower() if marker and marker[1].lower() in BRAIN_ROUTES else None


def brain_action(text):
    """Reconheça a ação e o objeto sem tratar o registro de uma decisão como uma exclusão."""
    if re.search(r"\bcatalogo (?:de |dos )?(?:produtos?|servicos?|ofertas?)\b", text) and (
        re.search(r"\b(?:brain|cerebro|contexto|product|decisao|fichas?|portfolio)\b", text)
        or re.search(r"\b(?:atualiz\w*|manter|mantenha|registr\w*|cri\w*|resum\w*)\b", text)
    ):
        return "manter-catalogo-produtos"
    if not re.search(r"\b(?:brain|cerebro|dec \d+)\b", text):
        return None
    if re.search(r"\b(?:rollback|reversao|reverter)\b", text) and re.search(r"\b(?:decisao|contexto|memoria|no|planej\w*)\b", text):
        return "planejar-rollback-brain"
    if re.search(r"\b(?:impactos?|efeitos?|resultados?)\b", text):
        if re.search(r"\b(?:mensur\w*|medir|meca|quantifi\w*|antes e depois)\b", text):
            return "mensurar-impacto-brain"
        if re.search(r"\b(?:analis\w*|avalie|mape\w*|qual|quais|estime|mostre|entend\w*)\b", text):
            return "analisar-impactos-brain"
    if re.search(r"\b(?:aprendizados?|aprendizagens?|licoes|aprendemos)\b", text):
        return "extrair-aprendizados-brain"
    if re.search(r"\b(?:compar\w*|confronte|diferencas)\b", text):
        return "comparar-fontes-brain"
    if re.search(r"\b(?:insights?|matriz|cobertura|repeticoes|tendencias)\b", text):
        return "analisar-insights-brain"
    if re.search(r"\b(?:edit\w*|alter\w*|mud\w*|substitu\w*|revog\w*|revis\w*|revise)\b", text) and re.search(r"\b(?:decisao|decisoes|dec \d+)\b", text):
        return "revisar-decisao-brain"
    if re.search(r"\b(?:corrig\w*|corrij\w*|retifi\w*)\b", text) and not re.search(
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
    if has(r"compatibil\w*|compativ\w*|coexist\w*|convivencia") and has(r"versoes|v1") and has(
            r"transicao|sistemas?|v2|sistema legado"):
        return "validar-contratos-modulos"
    if (has(r"faturamento|receita propria|receita da plataforma") and has(r"vendas?|transacoes|gmv")
            and has(r"clientes?|terceiros|lojistas?|compradores|gmv")):
        return "validar-consumo-cobranca"
    if has(r"regress\w+|pos deploy") and has(r"planej\w* (?:a |os |uma |um )?(?:testes?|cobertura|cenarios?)"):
        return "planejar-testes"
    if has(r"pipeline|github actions") and has(r"crie|criar|prepare|preparar|configure|configurar|monte"):
        return "preparar-pipeline-github"
    if review and has(r"entrega externa|fornecedor|freelancer|terceir\w*") and has(r"codigo|diff|entrega|code review"):
        return "revisar-entrega-externa"
    if review and has(r"pr|pull request|pull \d+") and not has(r"antes de (?:abrir|criar|enviar|submeter)"):
        return "revisar-pr-github"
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
    if has(r"outra conta|outra organizacao|dados de outra|outro tenant") and has(r"acess\w*|leia|ler|ver|veja"):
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

    if has(r"crm") and has(r"funil|pipeline|etapas de vendas?") and has(r"estrutur\w*|configur\w*|mont\w*"):
        return "estruturar-vendas-crm"
    if has(r"analis(?:e|ar) (?:as |minhas |nossas )?vendas|analise de vendas") and not has(
            r"funil|competencia|influenciadores|campanhas?|vendedores"):
        return "analisar-vendas"
    if has(r"e ?mail") and has(r"atendimento|suporte|cliente") and has(
            r"respostas?|respond\w*|atend(?:a|er)") and not has(r"campanha|automacao|sequencia"):
        return "atender-cliente-email"
    if has(r"swagger|open ?api") and has(r"document\w*|especific\w*|descrev\w*"):
        return "documentar-api-swagger"
    if has(r"imagens|imagem") and has(r"otimiz\w*|comprim\w*|redimension\w*") and not has(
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

    def _search(self, query: str, page: int) -> dict:
        if ":" in query and re.fullmatch(r"[a-z0-9-]+:[a-z0-9-]+", query):
            origin, slug = query.split(":")
            if origin != PLUGIN_ID or slug not in self.options:
                return {"estado": "sem_correspondencia", "total": 0, "opcoes": []}
            query = slug
        notice = _guards["whatsapp_notice"](query)
        original = normalize(query)
        query, blocked = limits(query)
        # Vetos e avisos vêm do pedido original, nunca do texto usado na classificação.
        query = positive_request(search_subject(query))
        phrase = normalize(query)
        access_token = re.search(r"\b(?:tokens? (?:de |da |do )?(?:acesso|api|autenticacao|oauth)|oauth|credencia(?:l|is))\b", phrase)
        unspecified_draft = blocked and not (terms(query) - ACTIONS - {"so", "apena", "somente", "rascunho", "leitura", "modo"})
        # A classificação de uma pergunta conceitual não demanda execução.
        if phrase.startswith(("como ", "qual ", "explique ", "o que ")) and re.search(r"\b(?:diferenca|difere de)\b", phrase):
            return {"estado": "sem_correspondencia", "total": 0, "opcoes": [], "efeitos_proibidos": blocked}
        undefined_object = re.search(r"\b(?:ainda nao (?:defini|disse|decidi|escolhi) (?:se|qual)|de que mesmo|qual deles)\b", phrase)
        generic_artifact = re.fullmatch(r"(?:(?:quero|preciso de|monte|crie) (?:um )?)?(?:canvas|design system)", phrase)
        if not phrase or unspecified_draft or undefined_object or generic_artifact:
            return {"estado": "precisa_contexto", "total": 0, "opcoes": [], "efeitos_proibidos": blocked,
                    "mensagem": "Qual objeto você quer verificar ou qual entrega quer obter?"}
        intent = installation_intent(phrase)
        if intent == "perguntar":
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
            head = phrase
        if query in self.options:
            matches = [query]
        elif notice:
            matches = ["conectar-whatsapp-cloud-api"]
        elif (special := brain_action(phrase)) and special in self.options:
            matches = [special]
        elif self.profile and self.profile in self.options:
            matches = [self.profile]
        elif requested_job in self.jobs and self.jobs[requested_job] in self.options:
            matches = [self.jobs[requested_job]]
        elif (teams := team_request(phrase, self.options)):
            matches = teams
        elif draft_report:
            matches = ["reportar-erro-zaip"]
        elif simulation and re.search(r"\bdeploy\b", phrase) and not re.search(r"\b(?:pos deploy|rollback|incidente)\b", phrase):
            matches = ["deploy-github"]
        elif re.search(r"\b(?:atualiz\w*|revis\w*) (?:os )?plugins? (?:usados?|em uso|instalados?)\b", phrase):
            matches = ["atualizar-plugins-usados"]
        elif re.search(r"\bprojeto (?:novo )?sem setup\b", phrase) and re.search(r"\b(?:preparar|conhecer|configurar)\b", phrase):
            matches = ["entender-projeto"]
        elif re.fullmatch(r"pre release (?:no |em )?beta", phrase):
            matches = ["deploy-github"]
        elif ("cloud api" in phrase and re.search(r"\b(?:whatsapp|baileys|wppconnect)\b", phrase)
              and re.search(r"\b(?:migr\w+|conect\w+|conexao)\b", phrase)):
            matches = ["conectar-whatsapp-cloud-api"]
        elif re.fullmatch(r"(?:faca|execute|realize) (?:o )?deploy(?: da versao(?: fechada| vigente)?)?"
                          r"(?: no github)?(?: com (?:analise |qualificacao )?100 100)?", phrase):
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
        elif (vocative := re.match(r"^(\w+)\s*,", query)) and normalize(vocative[1]) in self.people:
            matches = [self.people[normalize(vocative[1])]]
        elif (auditor := re.match(r"^(?:chame|acione|convoque) (?:a |o )?(\w+) para auditar\b", phrase)
              ) and auditor[1] in self.people:
            matches = [self.people[auditor[1]]]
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
                score *= self.priorities.get(identifier, 1.18 if identifier in self.preferred else 1.0)
                operation = identifier.partition("-")[0]
                if operation in {"criar", "atualizar"} and operation in requested:
                    score += 35
                if phrase.startswith(("atualiz", "revis")) and "existente" in requested and operation == "criar":
                    score -= 35
                ranked.append((-score, -len(hits), identifier))
            matches = [identifier for _, _, identifier in sorted(ranked)]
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
                if consulta.lstrip().lower().startswith("zaip brain | skill:") and route not in self.options:
                    return {"estado": "sem_correspondencia", "total": 0, "opcoes": [],
                            "efeitos_proibidos": limits("somente leitura")[1],
                            "mensagem": "Ação do Brain desconhecida. Confira a edição e o identificador."}
                if route and route in self.options:
                    result = self._search(route, pagina)
                    _, blocked = limits(consulta)
                    result["efeitos_proibidos"] = sorted(set(blocked) | set(limits("somente leitura")[1]) | {"gravar"})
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
