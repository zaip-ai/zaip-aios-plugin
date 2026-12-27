"""Consulta local dos guias finais da edição. Não executa as ações sugeridas."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import sys
import unicodedata

from busca_motor import (Catalog, SKILL_COUNT, PLUGIN_ID, limits, normalize, positive_request,
                         role_title, search_subject, terms, operation_family, ACTIONS,
                         specific_deliveries, compiled_cues, rank_results, eligible_suggestion, subject_matches,
                         BRAIN_PREFIX, retrieval_features, retrieval_tokens, retrieval_index, singular,
                         _DENY, _VETOES, _LIST_ITEM, _LIST_JOIN, regular_commands, brain_action,
                         explicit_method, domain_intent, EXTERNAL_ROUTES, VOCABULARY, DIAGNOSTIC_TERMS)

KEYWORDS = {
    "Tech": r"back ?end|front ?end|deploy|apis?|codigo|banco de dados|supabase|infraestrutura|repositorio|refator\w*|modulos?|github|servidor|grafana|cloudflare|segredos|webhooks?|regressao|software",
    "Growth": r"crm|marketing|vendas?|anuncios?|ads|growth|campanhas?|trafego|leads?|instagram|seo|funil|prospeccao|comercial|conversao|ga4|linkedin|remarketing|midia paga",
    "Finance": r"financ\w*|tesouraria|fiscal|pagamentos?|receita|gmv|cobrancas?|faturas?|contabil\w*|stripe|tribut\w*|orcamento|dre|caixa|margem|lucro|inadimplencia|reembols\w*|estorn\w*",
    "Ops": r"operac\w*|rh|pessoas|suporte|atendimento|implantacao|chamados?|equipe|documentos?|admissao|desligamento|colaboradores?|contratacao|fornecedores?|treinamento|ouvidoria",
    "Produto": r"produto|ux|interface|design|figma|usabilidade|prototipo|retencao|ativacao|branding|brandbook|identidade visual|logotipo|roadmap|backlog|coortes?",
    "Geral": r"contexto|decisao|decisoes|dec \d+|memoria|skills?|agentes?|orquestracao|zaip aios|brain",
}

# A mesma gramática reconhece as proibições e remove seu peso na classificação.
# O motor calcula os efeitos e avisos no original, antes de chamar esta função.
_NEGATIVE = re.compile(rf"\b{_DENY} (?:{'|'.join(_VETOES.values())})\b")
_NEGATIVE_LIST = re.compile(rf"\b{_DENY} ")


def _assunto(text):
    # Uma lista como "sem deploy, Fast e hooks" precisa ser separada por
    # inteiro antes que limits consuma somente a primeira proibição.
    text = "".join(c for c in unicodedata.normalize("NFD", text.casefold()) if not unicodedata.combining(c))
    def strip_list(match):
        pos = match.end()
        end = pos
        while item := _LIST_ITEM.match(text, pos):
            end = item.end()
            join = _LIST_JOIN.match(text, end)
            if not join:
                break
            pos = join.end()
        return end

    spans = []
    for match in _NEGATIVE_LIST.finditer(text):
        end = strip_list(match)
        if end > match.end():
            spans.append((match.start(), end))
    for start, end in reversed(spans):
        text = text[:start] + " " * (end - start) + text[end:]
    text = positive_request(search_subject(limits(text)[0]))
    return " ".join(_NEGATIVE.sub(" ", text).split()).strip(" ,.;!?")


def assunto_positivo(query):
    return normalize(_assunto(query))


# No índice lexical, formas próximas têm peso menor que a palavra literal.
# Nenhum sinônimo define o guia, o setor ou a autorização de uma ação.
_SYNONYMS = (
    "despesa custo gasto", "latencia demora lentidao", "precisao acerto qualidade",
    "senha credencial segredo chave", "ilustracao foto imagem", "compactar comprimir reduzir",
    "parceiro fornecedor terceiro externo", "sistema software aplicacao", "codigo implementacao",
    "isolar desacoplar separar modularizar", "publicado publicacao deploy", "testar exercitar validar",
    "repartir distribuir ratear", "recurso verba orcamento", "setor departamento area",
    "indicacao indicar recomendar", "recompensa premio bonus beneficio", "programa clube",
    "admissao contratacao entrada", "queixa reclamacao feedback", "elogio comentario relato",
    "jornada caminho percurso", "distinto personalizado segmentado", "gravar gravacao video",
    "consentimento autorizacao permissao", "retirada recusa revogacao descadastro",
    "independente isolado", "padronizar unificar consolidar", "extra complementar adicional",
    "inativo parado reativacao", "reativar reengajar recuperar", "volta retorno reativacao",
    "depois apos pos", "sequencia regua fluxo", "disparo envio automacao", "automatico automacao",
    "abertura introducao", "redigir escrever produzir", "texto copy", "artigo conteudo editorial",
    "promocao cupom desconto", "sustentavel viavel viabilidade", "autonomo autonomia",
    "vigente atual existente", "reescrever reformular atualizar", "revisao revisar conferir",
    "desenvolvimento desenvolver", "iniciar comecar", "armazenar guardar", "requisito elegibilidade elegivel",
    "promocional comercial", "adapte atualize", "implementar desenvolvimento", "conferir confira verificar",
    "anotar registrar", "megabyte peso tamanho", "automatico automatica", "autonomo autonoma",
    "rodando ativo andamento", "periodo turno rotina", "adquirido comprado externo",
    "externo externa terceiro fornecedor parceiro", "implementar implementacao codigo",
    "conferir confira revisar", "padronizar padrao organizar", "compactar comprimir otimizar",
    "promocional promocao campanha", "compensa viabilidade margem", "segmentar personalizar distinto",
    "reprocessamento retentativa retry redelivery fila", "ack consumidor worker fila",
    "duplicidade duplicado idempotencia", "instalar instalacao provisionar provisionamento",
    "recebimento recebivel liquidacao pagamento", "conciliar conciliacao reconciliar",
    "resumir sintese resumo", "canais multicanal plataformas", "adaptar reaproveitar desdobrar",
    "pendencia inadimplencia atraso regularizar", "estorno reembolso devolucao",
    "pedido demanda solicitacao tarefa", "cartao card tarefa", "atualizar ajustar alterar editar",
)


def _lemma(word):
    word = singular(word)
    for suffix, ending in (("arem", "ar"), ("ando", "ar"), ("endo", "er"),
                           ("indo", "ir"), ("ize", "izar"), ("ique", "icar")):
        if len(word) >= len(suffix) + 4 and word.endswith(suffix):
            return word[:-len(suffix)] + ending
    return word


@lru_cache(maxsize=1)
def _variants():
    aliases = {}
    for group in _SYNONYMS:
        tokens = set(retrieval_tokens(group))
        for word in group.split():
            forms = {word, *regular_commands(word)}
            if word.endswith(("ar", "er", "ir")):
                forms.update({word[:-2] + "a", word[:-2] + "e"})
            if word.endswith("o"):
                forms.add(word[:-1] + "a")
            for form in forms:
                aliases.setdefault(form, set()).update(tokens)
    return aliases


def ranking_textual(phrase, index, *, lexical=None):
    """Combine sinais por palavra distinta. Não leia o corpo dos guias nem armazene os pedidos."""
    if lexical is None:
        lexical = rank_results(phrase, index)
    rows = {slug: (score, hits, pairs) for score, slug, hits, pairs in lexical}
    postings, sizes, avg = retrieval_index(frozenset(index))
    features = retrieval_features(phrase)
    bonus, hits = Counter(), Counter()
    used = set(features)
    for word in dict.fromkeys(phrase.split()):
        lemma = _lemma(word)
        related = _variants().get(lemma, set()) | set(retrieval_tokens(lemma))
        additions = related - used
        used.update(additions)
        scores = Counter()
        for token in sorted(additions):
            targets = postings.get(token, ())
            weight = math.log((len(sizes) + 1) / (len(targets) + .5))
            for slug, boost in targets:
                if not eligible_suggestion(slug):
                    continue
                scores[slug] = max(scores[slug], .68 * weight * boost)
        for slug, score in scores.items():
            bonus[slug] += score
            hits[slug] += 1
    # Um termo literal isolado não passa no piso do BM25. Recupere-o apenas
    # se outro conceito também coincidir após a expansão.
    for token in sorted(features):
        if "/" in token or token.startswith("~"):
            continue
        targets = postings.get(token, ())
        for slug, boost in targets:
            if slug not in rows and slug in bonus:
                weight = math.log((len(sizes) + 1) / (len(targets) + .5))
                rows[slug] = (weight * boost / (.72 + .28 * sizes[slug] / avg), 1, 0)
    update = re.search(r"\b(?:reescrev\w*|reformul\w*|adapte|revisar|revise|atualiz\w*|existente|vigente|ja temos|que usamos)\b", phrase)
    create = re.search(r"\b(?:do zero|pela primeira vez|primeir[ao]|inicial|novo|nova)\b", phrase)
    words = set(phrase.split())
    objects = terms(phrase) - ACTIONS
    results = []
    for slug in rows.keys() | bonus.keys():
        score, count, pairs = rows.get(slug, (0, 0, 0))
        evidence = count + hits[slug]
        if evidence < 2:
            continue
        score += bonus[slug]
        verb = slug.partition("-")[0]
        if verb not in {"criar", "atualizar"} and words.intersection(regular_commands(verb)):
            score += 3
        if isinstance(index, dict) and objects.intersection(index[slug][1][0]):
            score += 1.5
        if verb == "gerenciar" and words.intersection({"ativo", "ativa", "andamento", "rodando"}):
            score += 3
        if slug.startswith(("criar-", "atualizar-")) and bool(update) != bool(create):
            score += 3 if slug.startswith("atualizar-") == bool(update) else -3
        results.append((score, slug, evidence, pairs))
    return sorted(results, reverse=True)


# Vocabulário de descoberta. O resultado só compõe o catálogo a consultar.
# Não altera a aprovação de efeitos, o ID confirmado nem a rota de execução.
_DISCOVERY = (
    "plugin complemento extensao", "instalar carregar habilitar configuracao",
    "autonomo autonomia sozinho", "processo procedimento rotina operacao",
    "concorrente concorrencia competidor rival",
    "gravacao gravado captura filmagem sessao video", "corte trecho recorte extrair",
    "abordagem variante variacao alternativa comparacao teste",
    "hospedar hospedagem infraestrutura servidor vps", "atendimento recepcao atendente",
    "autorizacao permissao consentimento elegibilidade", "abrir acesso habilite liberar",
    "recebimento recebido pagamento liquidacao pagou", "dinheiro saldo caixa financeiro",
    "cobranca faturamento fatura", "reconciliar conciliar conciliacao reconciliacao",
    "venda vender vendido faturado", "competencia reconhecimento apropriacao",
    "relacionar cruzar comparar", "recebimento recebivel pagamento pago pagou liquidacao",
    "duplicado duplicidade repetido igual redundante", "simplificar otimizar consolidar",
    "arquivo documento word docx", "substituir modificar trocar atualizar",
    "investigacao diagnostico causa problema", "problema anomalia inconsistencia",
    "dado dados planilha tabela numeros analise", "objetivo meta resultado",
    "ferramenta sistema plataforma aplicativo", "documento word docx formulario",
    "abertura inicio boas vindas onboarding", "simular simule testar validar",
    "erro problema defeito investigacao causa", "investigar diagnosticar descobrir",
    "publicar publicacao veicular postar subir soltar", "garantir proteger seguranca",
    "atualizar substituir alterar ajustar incorporar existente vigente",
    "disparo enviar envio mensagem dispare campanha", "reuniao encontro rito semanal",
    "executar fazer rodar conduzir", "fazer criar montar preparar elaborar",
    "rastreamento tracking tag evento", "marca branding identidade",
    "mvp prototipo piloto", "monetizacao receita rentabilizar", "remoto online",
    "comprador cliente consumidor", "atendimento troca devolucao reclamacao",
    "fraco fraqueza forte forca ameaca oportunidade swot", "governanca regra politica",
    "insight padrao sintese sintetizar", "linear fila demanda tarefa cartao",
    "entrevistar entrevista conversa participante", "integracao conectar conexao",
    "prospect lead contato interessado", "falhou falha falhar caiu indisponivel disponibilidade",
)


# Indícios independentes de ação e objeto. Nunca carregue um guia por esta tabela.
# Uma regra pode propor uma alternativa, mas não confirma a seleção do usuário.
_FACETS = {
    "corrigir-codificacao-texto": (
        r"arquivo|texto|csv|planilha|caracteres|acentos|acentuacao",
        r"codificacao|mojibake|utf 8|latin 1|ilegivel|grafia|caracteres (?:estranhos|quebrados|trocados)|acentos (?:quebrados|errados)",
        r"recuper\w+|corrij\w*|consert\w+|restaur\w+|normaliz\w+|repar\w+"),
    "confirmar-pagamento": (
        r"pix|transferencia|deposito|comprovante|pagamento",
        r"creditad[oa]|entrou|caiu|recebid[oa]|liquidad[oa]|transacao|extrato",
        r"confir\w+|verifi\w+|chec\w+|valid\w+|certifi\w+"),
    "executar-followup-comercial": (
        r"comercial|venda[s]?|prospect[s]?|cliente[s]?|proposta[s]?|lead[s]?",
        r"resposta|retorno|sem responder|sem resposta|follow up|followup",
        r"cobre|cobrar|retome|retomar|envie|escreva|acompanhe|contate|insista"),
    "criar-copy-conteudo": (
        r"materia|artigo|texto|conteudo|coluna|editorial",
        r"convencer|persuadir|chamada para acao|persuasiv[ao]|conscientizar|incentivar",
        r"escreva|escrever|redija|redigir|crie|criar|produza|elabore"),
    "revisar-pedido": (
        r"pedido[s]?|encomenda[s]?|ordem de compra",
        r"fornecedor|contratad[oa]|itens|quantidades|especificacoes|entrega|mercadoria",
        r"confir\w+|revis\w+|verifi\w+|chec\w+|compar\w+"),
    "validar-permissoes-produto": (
        r"permissoes|permissao|papel|papeis|perfis|usuarios|usuario|acesso|rbac",
        r"so (?:o|a|quem)|apenas (?:o|a|quem)|pode[m]? (?:ver|editar|alterar|atualizar|acessar)|restrit[oa]|privilegios|negad[oa]|proibid[oa]",
        r"confir\w+|valid\w+|test\w+|verifi\w+|garant\w+"),
    "analisar-inatividade": (
        r"contas|base|clientes|usuarios|assinantes|sessoes|aplicativo",
        r"inativ\w+|nao (?:faz|us\w+|acess\w+|entr\w+)|sem (?:uso|acesso|atividade|login)|deixaram de usar|pararam de",
        r"dias|semanas|mes|meses|desde|ultimo acesso|nunca|ultimo login"),
    "sincronizar-lead-crm": (
        r"crm|kommo|hubspot|pipedrive",
        r"contato[s]?|lead[s]?|prospect[s]?|conversa[s]?|interac\w+",
        r"sincroniz\w+|atualizar|duplic\w+|unific\w+|integr\w+|cadastrar de novo|import\w+|cheguem|chegarem"),
    "analisar-abandono": (
        r"abandono[s]?|desistencia[s]?|desist\w+|larg\w+|interromp\w+",
        r"etapa[s]?|fase[s]?|passo[s]?|jornada|formulario|fluxo",
        r"quant\w+|medir|meca|identifi\w+|onde|maior|taxa|percentual"),
}
_FACET_RULES = tuple((slug, tuple(re.compile(r"\b(?:" + term + r")\b") for term in patterns))
                      for slug, patterns in _FACETS.items())


def _facet(phrase, index):
    """Abstenha-se diante de vários objetivos ou enunciados sobre outras ações."""
    if re.search(r"\b(?:skill|plugin|exemplo|simule|suponha|hipotese|tutorial|traduza|explique)\b", phrase):
        return None
    candidates = [slug for slug, rules in _FACET_RULES
                  if slug in index and all(rule.search(phrase) for rule in rules)]
    return candidates[0] if len(candidates) == 1 else None


def _radical(word):
    return word[:5] if len(word) >= 6 else word


@lru_cache(maxsize=3)
def _discovery_index(documents):
    """Índice transitório de palavras da edição. Nenhum texto de pedido ou memória."""
    postings = defaultdict(dict)
    synonyms = defaultdict(set)
    for line in (*_SYNONYMS, *_DISCOVERY):
        words = set(retrieval_tokens(line))
        for word in words:
            synonyms[word].update(words - {word})
        for verb in line.split():
            if verb.endswith(("ar","er","ir")):
                for form in (*regular_commands(verb), verb[:-2]+"emos", verb[:-2]+"amos",
                             verb[:-2]+"e", verb[:-2]+"a"):
                    for word in retrieval_tokens(form):
                        synonyms[word].update(words - {word})
    for slug, title, head, summary, tags in documents:
        vocab = VOCABULARY.get(slug, DIAGNOSTIC_TERMS.get(slug, ""))
        for text, boost in ((slug+" "+title+" "+head, 2.0), (summary, 1.35), (vocab, 1.15), (tags, .7)):
            words = list(retrieval_tokens(text))
            for token in words:
                postings[token].setdefault(slug,boost)
                if len(token)>=5:
                    postings["*"+_radical(token)].setdefault(slug,boost)
            for left,right in zip(words,words[1:]):
                if left!=right:
                    postings[left+"/"+right].setdefault(slug,boost)
    return postings, synonyms


def descoberta(phrase, index, labels, blocked):
    """Recuperação independente do ranking de execução, inclusive títulos sem verbo literal."""
    docs = tuple((s, labels[s], *(" ".join(section) for section in index[s][1][:3]))
                 for s in sorted(labels) if len(index[s][1]) >= 3)
    if not docs:
        return []
    postings, synonyms = _discovery_index(docs)
    # Colocações que, lidas palavra a palavra, perdem o objeto da demanda.
    concepts = (
        (r"\b(?:outra marca|outro fabricante|empresa rival)\b", "concorrente"),
        (r"\b(?:apos|depois d[ao]) (?:a |o )?(?:entrega|venda|compra)\b", "pos venda"),
        (r"\b(?:folha de calculo|arquivo xlsx)\b", "planilha"),
        (r"\b(?:word|docx)\b", "documento"),
        (r"\b(?:reconcilie|concilie|reconciliar|conciliar)\b", "conciliacao"),
        (r"\b(?:entrada de dinheiro|valor creditado|deposito recebido)\b", "recebimento"),
        (r"\b(?:servidor virtual|maquina virtual)\b", "vps"),
        (r"\b(?:saiu do ar|fora do ar|nao responde)\b", "indisponibilidade"),
        (r"\b(?:prova de conceito|produto minimo viavel)\b", "mvp"),
    )
    tokens = list(retrieval_tokens(phrase))
    for pattern,term in concepts:
        if re.search(pattern,phrase):
            tokens.extend(retrieval_tokens(term))
    points, hits = Counter(), Counter()
    for token in dict.fromkeys(tokens):
        evidence = {}
        variants = [(token,1.0)]
        if len(token)>=5:
            variants.append(("*"+_radical(token),.55))
        variants.extend((t,.33) for t in sorted(synonyms.get(token, ())))
        for word,factor in variants:
            matches = postings.get(word)
            if not matches:
                continue
            idf = math.log((len(docs)+1)/(len(matches)+.5))
            for slug, boost in matches.items():
                evidence[slug] = max(evidence.get(slug,0),idf*boost*factor)
        for slug, score in evidence.items():
            points[slug] += score
            hits[slug] += 1
    for left,right in sorted(set(zip(tokens,tokens[1:]))):
        for slug,boost in postings.get(left+"/"+right,{}).items():
            points[slug] += 3*boost
    # A continuação e os vetos continuam sob controle do chamador.
    facet = _facet(phrase, labels)
    if facet:
        points[facet] += 24
    options=[]
    for slug,score in points.items():
        if (EXTERNAL_ROUTES.get(slug) in blocked
                or (not eligible_suggestion(slug) and set(blocked).intersection(
                    {"executar","implementar","gravar","remover","ativar","cobrar","enviar","push","publicar"}))):
            continue
        if score >= 2.8:
            options.append((round(score,5),slug,hits[slug],0))
    return sorted(options,key=lambda row:(-row[0],row[1]))


def _suggest_readonly(data, phrase, result):
    """Recupere uma consulta sem correspondência, com revisão obrigatória."""
    if (result.get("opcoes") or result.get("indisponivel") or result.get("efeitos_proibidos")
            or result.get("estado")!="sem_correspondencia"
            or result.get("mensagem")!="Nenhum método encontrado. Tente outro nome ou assunto em português."
            or re.search(r"\b(?:nao|sem|nunca|nem|exemplo|suponha|simule)\b",phrase)
            or brain_action(phrase) or len(terms(phrase))<3):
        return None
    labels = {slug:data["indice"][slug][0] for person in data["equipe"]["agents"]
              for slug in person.get("primary_methods", ()) if slug in data["indice"]}
    ranked = descoberta(phrase,data["indice"],labels,())
    if not ranked:
        return None
    score, slug, hits, _ = ranked[0]
    if (eligible_suggestion(slug) and score >= 11 and hits>=2
            and (len(ranked)==1 or score >= 1.35*ranked[1][0])
            and slug.startswith(("analisar-","investigar-","identificar-","calcular-","avaliar-",
                                 "comparar-","resumir-","planejar-","sintetizar-","qualificar-",
                                 "diagnosticar-","auditar-","estimar-","revisar-"))):
        return slug
    return None


def alternativas_indice(phrase, index):
    """Resgate só de títulos. Valorize termos raros na descrição já indexada."""
    words = terms(phrase) - ACTIONS
    if not isinstance(index, dict) or len(words) < 2:
        return []
    candidates = {}
    counts = Counter()
    for slug, (_, sections) in index.items():
        if not eligible_suggestion(slug):
            continue
        weights = {}
        for part, weight in zip(sections, (2.0, 1.55, 1.0, .52)):
            for word in words.intersection(part):
                weights.setdefault(word, weight)
        counts.update(weights.keys())
        if len(weights) >= 2:
            candidates[slug] = weights
    strong = {w: math.log((1+len(index))/(df+1)) for w,df in counts.items()
              if df <= len(index)*.15}
    ranked = []
    for slug, weights in candidates.items():
        matches = strong.keys() & weights.keys()
        score = sum(strong[w]*weights[w] for w in sorted(matches))
        if len(matches) >= 2 and score >= 7 and max(weights[w] for w in matches) >= 1:
            ranked.append((score,slug,len(matches),0))
    return sorted(ranked, key=lambda r:(-r[0],r[1]))[:5]


def _consulta_decisao(phrase):
    """Localizar uma decisão existente não equivale a modificá-la ou a escolher uma opção."""
    return (re.search(r"\b(?:decisoes|decisao|dec \d+|decidimos|(?:foi|ficou) decidido)\b", phrase)
            and re.search(r"\b(?:busque|localize|procure|consulte|recupere|resgate|mostre|leia|"
                          r"encontre|relembre|resuma|explique|qual|quais|o que|quem aprovou|por que)\b", phrase)
            and not re.search(r"\b(?:alternativas|escolher|tomar|decidir|registre|crie|migre|refatore|"
                              r"reescreva|revogue|substitua|mude|edite|altere|revise)\b", phrase)
            and brain_action(phrase) in (None, "investigar-no-brain"))


def _setup_request(phrase):
    """O link indica a origem. A ação e o produto identificam o instalador."""
    return bool(re.match(
        r"^(?:(?:por favor|me|pode|poderia|quero que|preciso que) )*"
        r"(?:instale|instalar|atualize|atualizar|reinstale|reinstalar) "
        r"(?:o |a )?(?:(?:ultima|mais recente|nova) versao (?:de |do )?|versao mais recente (?:de |do )?)?"
        r"(?:plugin )?zaip aios(?: plugin)?\b", phrase)
        and re.search(r"\b(?:projeto|repositorio|pasta|codex)\b", phrase)
        and not re.search(r"\b(?:nao|nunca|simule|exemplo|traduzir|explique|exceto|apenas analise)\b", phrase))


def _refinar(phrase, result, index, signal, lexical):
    """Reordene somente sugestões locais. Conserve as recusas e os avisos do motor."""
    options = result["opcoes"]
    best = options[0]["skill"] if options else None
    if (signal == "confirmada" or result.get("indisponivel") or result.get("embeddings") == "e5-local"
            or result.get("estado") not in ("resultados", "sem_correspondencia")
            or result.get("mensagem") not in ("Escolha o identificador que corresponde ao resultado desejado.",
                                              "Nenhum método encontrado. Tente outro nome ou assunto em português.")
            or (best and (not eligible_suggestion(best) or best.startswith(("conectar-", "ativar-", "enviar-", "cobrar-"))))):
        return None
    # Só reordene métodos locais sujeitos a revisão. Não promova contatos,
    # cobranças ou mutações com base em uma inferência de assunto.
    facet = _facet(phrase, index)
    if (facet and eligible_suggestion(facet) and not result.get("efeitos_proibidos")
            and not re.search(r"\b(?:nunca|nao (?:quero|faca|use|execute|confirme|altere|sincronize))\b", phrase)):
        return facet
    # Em um pedido de construção, o propósito é conteúdo da skill.
    # O pedido de uso de uma skill existente não passa por esta regra.
    creation = re.match(
        r"^(?:por favor |me |pode |poderia |quero que |preciso que )*"
        r"(?:crie|criar|faca|fazer|monte|montar|desenvolva|construa|quero|preciso de|gostaria de) "
        r"(?:(?:uma|nova|outra) ){0,2}skill (?:para|que|capaz de)\b", phrase)
    if creation and "criar-skill" in index and best != "atualizar-skill":
        return "criar-skill"
    # Na criação de uma skill, o objeto da oração subordinada explica
    # o método a construir. Não execute a futura tarefa da skill.
    if (best in {"criar-skill", "atualizar-skill", "criar-plugin", "atualizar-plugin"}
            and re.search(r"\b(?:skill|plugin) (?:para|que|capaz de)\b", phrase)):
        return None
    if ("revisar-contrato-comercial" in index
            and re.fullmatch(r"(?:revise|revisar|confira|verifique|avalie|analise) "
                             r"(?:(?:o|um|este|esse) )?contrato(?: comercial| de venda)?", phrase)):
        return "revisar-contrato-comercial"
    # Um formato novo para registros existentes não é revisão de marca.
    if (best == "refatorar-decisoes-antigas" or
            ("refatorar-decisoes-antigas" in index
             and re.search(r"\b(?:decisoes|decisao|dec \d+)\b", phrase)
             and re.search(r"\b(?:passe|migre|converta|adapte|padronize|reescreva|refatore)\b", phrase)
             and re.search(r"\b(?:modelo|formato|padrao|ficha)\b", phrase))):
        return None if best == "refatorar-decisoes-antigas" else "refatorar-decisoes-antigas"
    if "investigar-no-brain" in index and _consulta_decisao(phrase):
        return "investigar-no-brain"
    # Corrigir o processamento é compatível com o veto de enviar. O veto
    # continua no plano, mesmo quando o catálogo não sugeriu um título.
    if (not best and set(result.get("efeitos_proibidos", ())) == {"enviar"}
            and "processar-filas" in index and re.search(r"\b(?:ack|redelivery|dlq)\b", phrase)
            and re.search(r"\b(?:corrija|corrigir|ajuste)\b", phrase)
            and re.search(r"\b(?:reprocessamento|idempotencia|duplicidade)\b", phrase)):
        return "processar-filas"
    if (brain_action(phrase) or (best and best.endswith("-brain")) or len(terms(phrase) - ACTIONS) < 2
            or (not best and result.get("efeitos_proibidos"))
            or (best and best.startswith(("planejar-", "coordenar-", "consultar-", "auditar-"))
                and len(options) == 1)
            or re.search(r"\b(?:nunca|nem|simule|exemplo|hipotese|sem \w+(?:ar|er|ir))\b|^(?:nao|sem) ", phrase)
            or (best and explicit_method(phrase, index) == best)):
        return None
    # A quantidade de servidores distingue topologias. A intenção diferencia
    # provisionamento de proteção de uma infraestrutura já em operação.
    if (re.search(r"\bvps\b", phrase)
            and re.search(r"\b(?:provisione|provisionar|instalacao|instale|instalar|monte|montar|implante)\b", phrase)
            and not re.search(r"\b(?:nao|protecao|proteger|proteja|seguranca|hardening|restaure|audite|migre)\b", phrase)):
        counts = {"1" if n in ("uma", "1") else "2"
                  for n in re.findall(r"\b(uma|duas|1|2) vps\b", phrase)}
        if len(counts) == 1:
            install = "instalar-stack-" + counts.pop() + "-vps"
            if install in index:
                return install
    if ("processar-filas" in index and re.search(r"\b(?:ack|redelivery|dead letter|dlq|bullmq)\b", phrase)
            and re.search(r"\b(?:consumidor|worker|fila|reprocessamento|retentativa|idempotencia)\b", phrase)
            and not re.search(r"\b(?:nao|painel|dashboard|instalacao|audite|monitore)\b", phrase)):
        return "processar-filas"
    ranked = ranking_textual(phrase, index, lexical=lexical)
    if not ranked:
        return None
    score, slug, hits, pairs = ranked[0]
    if best == slug or slug.startswith(("conectar-", "ativar-", "enviar-", "cobrar-", "confirmar-pagamento")):
        return None
    if best and best.startswith("atualizar-") and slug.startswith("criar-"):
        return None
    if (best and best.partition("-")[0] == slug.partition("-")[0]
            and (terms(phrase) - ACTIONS).intersection(index[best][1][0]).difference(index[slug][1][0])):
        # O verbo coincide, mas o objeto citado distingue a primeira opção.
        return None
    second = ranked[1][0] if len(ranked) > 1 else 0
    if len(options) == 1 and hits < 3:
        return None
    if (best and score < 25 and domain_intent(phrase, index) == best
            and not (hits >= 3 and score > 1.5 * second and
                     set(phrase.split()).intersection(regular_commands(slug.partition("-")[0])))):
        return None
    if signal == "provavel":
        # Conflito entre sinais fortes independentes. A divergência exige revisão.
        return slug if hits >= 4 and score >= 20 and score >= 1.6 * second else None
    if (score >= 11 and hits >= 3 and (score >= second * 1.08 or hits >= 5)
            or hits >= 2 and score >= 12 and (score >= 1.2 * second or pairs)
            or score >= 12 and set(phrase.split()).intersection(regular_commands(slug.partition("-")[0]))
            and (terms(phrase) - ACTIONS).intersection(index[slug][1][0])
            or not best and hits >= 2 and score >= 9):
        return slug
    return None


def setor(text):
    aliases = {"tecnologia": "Tech", "operacoes": "Ops", "financas": "Finance", "financeiro": "Finance",
               "crescimento": "Growth", "marketing": "Growth", "transversal": "Geral"}
    aliases.update({normalize(team): team for team in KEYWORDS})
    if normalize(text) not in aliases:
        raise argparse.ArgumentTypeError("Use " + ", ".join(KEYWORDS))
    return aliases[normalize(text)]


def carregar():
    raw = Path(__file__).with_name("busca.json").read_bytes()
    if sha256(raw).hexdigest() != "36f894e96a4e7793d93170fc13a6b1590b4294cf83f6140b9f9cb31446d7ec91":
        raise ValueError("Índice alterado. Confira a instalação antes de usar a busca.")
    data = json.loads(raw)
    guides = data["guias"]
    if (data["plugin"] != PLUGIN_ID or len(guides) != SKILL_COUNT or set(guides) != set(data["indice"])
            or set(data["setores"]) != set(KEYWORDS)):
        raise ValueError("Edição ou quantidade divergente. Reaplique o setup do pacote.")
    return data


def ler(data, slug):
    offset, length, expected = data["guias"][slug]
    path = Path(__file__).with_name("guias.jsonl")
    if path.resolve() != path.absolute():
        raise ValueError("Acervo redirecionado.")
    with path.open("rb") as stream:
        stream.seek(offset)
        raw = stream.read(length)
    if sha256(raw).hexdigest() != expected:
        raise ValueError("Guia alterado. Atualize o projeto.")
    return json.loads(raw)


def equipe(data):
    aliases, owners, fallback = {}, {}, {}
    squad_roles = {s["id"]: s["owner_role"] for s in data["equipe"].get("squads", ()) if "owner_role" in s}
    for agent in data["equipe"]["agents"]:
        for key in (*agent.get("aliases", ()), agent["name"], agent["skill"], agent.get("role"),
                    agent.get("task_name"), role_title(agent)):
            if key:
                aliases[normalize(key)] = agent
        owners[agent["skill"]] = agent["name"]
        if agent.get("role") and squad_roles.get(agent.get("squad")) == agent["role"]:
            owners[agent["squad"]] = agent["name"]
        for slug in agent.get("primary_methods", ()):
            owners[slug] = agent["name"]
        if "primary_methods" not in agent:
            for slug in agent.get("methods", ()):
                fallback.setdefault(slug, set()).add(agent["name"])
    # Edições anteriores não informam quem lidera um método de apoio compartilhado.
    for slug, names in fallback.items():
        if len(names) == 1:
            owners.setdefault(slug, next(iter(names)))
    return aliases, owners


def identificar(aliases, nome):
    if nome is None:
        return None
    person = aliases.get(normalize(nome))
    if not person:
        raise ValueError("Agente desconhecido. Confira o nome ou papel da equipe.")
    return person


FICHA = (r"(?:(?:me )?(?:mostre|abra|consulte|ver|quero ver|exiba|qual e|qual|quais sao|quais) )?"
         r"(?:(?:os|as|o|a) )?(?:(?:seus?|suas?) )?(?:perfil|ficha|papel|metodos|skills)")
CHAMADA = re.compile(
    r"^\s*(?:por favor[,\s]+)?(?:(?:chame|chamar|acione|convide|convoque|quero trabalhar com|quero que)|"
    r"(?:(?:pe[çc]a|pedir|solicite|delegue|delegar|encaminhe|passe)\s+(?:[aà]|ao|para|pra|pro)))"
    r"\s+(?:[ao]\s+)?@?", re.I)


def chamada_indireta(aliases, pedido):
    """Separe destinatário e tarefa, preservando pontuação, IDs e negativas no texto original."""
    command = CHAMADA.match(pedido)
    if not command:
        return None
    rest = pedido[command.end():]
    # Procure o apelido mais longo para não cortar um nome técnico no primeiro hífen.
    ends = [word.end() for word in re.finditer(r"[^\W_]+", rest[:160])]
    for end in reversed(ends):
        person = aliases.get(normalize(rest[:end]))
        if not person:
            continue
        tail = rest[end:]
        if tail and tail[0] not in " \t\r\n,:;.?!—–":
            continue
        body = re.sub(r"^[\s,:;.?!—–]+(?:(?:para|pra|que)\s+)?(?:que\s+)?", "", tail, flags=re.I)
        subject = normalize(search_subject(limits(body)[0]))
        if not subject or re.fullmatch(FICHA, subject):
            return person, pedido, True
        return person, body, False
    return None


def intencao(aliases, pedido):
    """Retire só o vocativo. A consulta preserva as condições do pedido original."""
    clean, _ = limits(pedido)
    phrase = normalize(clean)
    if phrase in aliases:
        return aliases[phrase], pedido, True
    if called := chamada_indireta(aliases, pedido):
        return called
    command = re.match(
        r"^" + FICHA + r" (?:de |d[ao] )?|^quem e (?:[ao] )?", phrase)
    if command:
        rest = phrase[command.end():]
        # A função por si só identifica a ficha. Uma continuação pode descrever
        # uma vaga ou outro objeto, sem chamar o perfil interno.
        matches = [alias for alias, person in aliases.items()
                   if rest == alias or (alias != role_title(person) and rest.startswith(alias + " "))]
        if matches:
            return aliases[max(matches, key=len)], pedido, True
    # Uma menção no meio de uma auditoria ou no objeto da frase não é vocativo.
    addressed = re.match(r"^\s*(?:(?:olá|ola|oi|ei)[, ]+\s*)?@?([^,:\n!?—–]{1,120}?)\s*[,:\n!?—–]+\s*(.+)$",
                         pedido, re.I | re.S)
    if not addressed or normalize(addressed[1]) not in aliases:
        addressed = re.match(r"^\s*@?([\w-]+)\s+(?:-\s+)?(.+)$", pedido, re.S)
    if addressed and (person := aliases.get(normalize(addressed[1]))):
        body = addressed[2].strip()
        if re.fullmatch(FICHA, normalize(limits(body)[0])):
            return person, pedido, True
        return person, body, False
    return None, pedido, False


def afinidades(data, person, teams):
    levels = {slug: "setor" for team in teams for slug in data["setores"][team]}
    weights = {}
    if person:
        for agent in data["equipe"]["agents"]:
            if person.get("squad") and agent.get("squad") == person["squad"]:
                for slug in agent.get("methods", ()):
                    levels[slug] = "squad"
                    weights[slug] = 1.25
        for slug in person.get("methods", ()):
            levels[slug] = "agente"
            weights[slug] = 1.35
        for slug in person.get("primary_methods", ()):
            levels[slug] = "agente"
            weights[slug] = 1.4
        levels[person["skill"]] = "agente"
    return levels, weights


def opcao(data, slug, owners, levels=None):
    item = dict(skill=slug, titulo=data["indice"][slug][0])
    if slug in owners:
        item["agente"] = owners[slug]
    if levels is not None:
        item["nivel"] = levels.get(slug, "catalogo")
    return item


_PROVIDERS = frozenset("stripe asaas hotmart kommo brevo grafana kuma supabase cloudflare figma github".split())


def certainty(phrase, options, index, confirmed, *, lexical=None):
    """Sinal qualitativo, sem tratar proximidade lexical como autorização."""
    if not options:
        return "insuficiente"
    best = options[0]["skill"]
    if confirmed or phrase in (normalize(best), normalize(options[0]["titulo"])):
        return "confirmada"
    if (not eligible_suggestion(best)
            or best.startswith(("executar-", "processar-", "revogar-", "publicar-", "deploy-", "confirmar-pagamento"))):
        return "revisar"
    # O efeito ou o sintoma isolado não identifica o fornecedor. Duas
    # alternativas próximas também precisam de revisão, inclusive quando
    # uma regra de intenção só apresentou um dos candidatos.
    if _PROVIDERS.intersection(best.split("-")).difference(phrase.split()):
        return "revisar"
    ranked = rank_results(phrase, index) if lexical is None else lexical
    if ranked and ranked[0][0] >= 12:
        if ranked[0][1] != best or len(ranked) > 1 and ranked[0][0] < 1.1 * ranked[1][0]:
            return "revisar"
    # Segunda análise só entre alternativas já filtradas por limites e edição.
    objects = terms(phrase) - ACTIONS
    family = operation_family(phrase)

    def evidence(item):
        slug = item["skill"]
        title, description = index[slug][1][:2]
        action = slug.partition("-")[0]
        return (2 * len(objects.intersection(title)) + len(objects.intersection(description))
                + 2 * (action in family))

    # Compare com o índice inteiro mesmo quando uma regra encerrou a busca cedo.
    # Duas palavras do objeto no título ou evidência lexical independente.
    if eligible_suggestion(best):
        title = index[best][1][0]
        anchors = objects.intersection(title) - {best.partition("-")[0]}
        if len(anchors) >= 2 and best.partition("-")[0] in family and len(options) == 1:
            return "provavel"
        if ranked and ranked[0][1] == best:
            score, _, hits, pairs = ranked[0]
            second = ranked[1][0] if len(ranked) > 1 else 0
            if (hits >= 3 and score >= 14 and score >= 1.45 * second
                    and (pairs or anchors) and (not family or best.partition("-")[0] in family or hits >= 4)):
                return "provavel"
    if len(options) == 1:
        # Uma única saída pode ser apenas o primeiro ramo de uma heurística.
        # Exija uma ação compatível e dois indícios do objeto, ou uma intenção
        # específica. Descrições extensas não substituem um indício no título.
        title, description = index[best][1][:2]
        relevant = objects.intersection(title) - {best.partition("-")[0]}
        evidence_terms = relevant | objects.intersection(description)
        # Reaproveite apenas a regra do candidato. Não execute outra busca.
        rules = next((group for slug, group in compiled_cues() if slug == best), ())
        def supported(rule):
            if len(rule) < 3:
                return False
            matches = [pattern.search(phrase) for pattern in rule]
            return all(matches) and len({m.start() for m in matches}) >= 3

        if (best.partition("-")[0] in family and relevant and len(evidence_terms) >= 2
                or specific_deliveries(phrase, index) == [best]
                or subject_matches(phrase, index) == best
                or relevant and any(supported(rule) for rule in rules)):
            return "provavel"
        return "revisar"
    scores = [evidence(item) for item in options]
    strong = (best.partition("-")[0] in family and scores[0] >= 6
              and scores[0] >= max(scores[1:]) + 3)
    return "provavel" if strong else "ambigua"


def semantic_module():
    if __package__:
        from . import semantica
    else:
        import semantica
    return semantica


def unavailable_action(phrase, index):
    """Nas edições de diagnóstico, não substitua ordens transacionais por guias sem relação."""
    commands = (
        ("processar-reembolso-autorizado", r"estorne|reembolse|devolva o valor|processe (?:o |um )?reembolso"),
        ("liberar-acesso-produto", r"(?:libere|conceda|habilite) (?:o )?acesso (?:ao|a) (?:curso|produto|assinatura|plano)"),
        ("revogar-acesso-produto", r"(?:revogue|corte|encerre|retire) (?:o )?acesso (?:ao|a) (?:curso|produto|assinatura|plano)"),
        ("gerar-checkout-personalizado", r"(?:crie|gere|monte) (?:o |um |uma )?(?:checkout|link de pagamento|pagina de pagamento)"),
        ("gerenciar-assinatura-cliente", r"(?:cancele|altere|suspenda|renove) (?:a )?assinatura"),
    )
    return any(slug not in index and re.match(r"^(?:por favor )?(?:" + pattern + r")\b", phrase)
               for slug, pattern in commands)


def consultar(data, pedido, setores=(), agente=None, *, metodo=None):
    aliases, owners = equipe(data)
    called, query, profile = intencao(aliases, pedido)
    person = identificar(aliases, agente) or called
    profile_owner = called if profile else None
    if person and re.fullmatch(FICHA, normalize(limits(query)[0])):
        profile_owner = person
    phrase = assunto_positivo(query)
    teams = list(dict.fromkeys(setores))
    if not teams and person:
        team = person.get("operational_tribe", person.get("tribe"))
        if team in data["setores"]:
            teams = [team]
    if not teams:
        teams = [name for name, pattern in KEYWORDS.items() if re.search(r"\b(?:" + pattern + r")\b", phrase)]
    levels, weights = afinidades(data, person, teams)
    index = data["indice"]
    if metodo == "gerenciar-politicas":
        metodo = "gerenciar-regras"
    if metodo is not None:
        if metodo not in index:
            raise ValueError("Método ausente nesta edição. Confira o identificador.")
        # O ID vem da chamada local. O texto da fonte jamais o define.
        index = {metodo: index[metodo]}
    catalog = Catalog.from_snapshot(index, data["equipe"], levels, priorities=weights,
                                    profile=profile_owner["skill"] if profile_owner else None)
    catalog.assunto = _assunto
    status = {}
    if metodo is None and os.environ.get("ZAIP_EMBEDDINGS_DIR"):
        def rerank(text, normalized, matches):
            try:
                ranked = semantic_module().rank(data, text, normalized, matches, catalog.options)
            except (ImportError, OSError, ValueError, RuntimeError) as exc:
                status["embeddings"] = "indisponível/" + type(exc).__name__
                return matches
            status["embeddings"] = "e5-local"
            return ranked
        catalog.semantic_rank = rerank
    result = catalog.consultar(consulta=query) if metodo is None else catalog.confirmar_metodo(metodo, query)
    result.update(status)
    result["versao"] = data["versao"]
    result["setores"] = teams
    result["acervo"] = len(data["guias"])
    if person:
        result["agente"] = person["name"]
    result["opcoes"] = [opcao(data, item["identificador"], owners, levels if person else None)
                        for item in result.get("opcoes", [])[:3]]
    if (metodo is None and not profile_owner and "criar-promocao-comercial" not in index and
            re.match(r"^(?:por favor )?(?:crie|criar|monte|elabore|prepare) (?:uma |a )?promocao comercial\b", phrase)):
        # Preserve a intenção sem sugerir outra ação, nem habilitar um método retirado do portal.
        result.update(estado="sem_correspondencia", total=0, opcoes=[], indisponivel=True,
                      intencao="criar-promocao-comercial",
                      mensagem="Esta edição permite somente diagnóstico e planejamento interno. Quer analisar a sazonalidade da oferta sem criar a promoção?")
        return result
    if (metodo is None and not profile_owner and unavailable_action(phrase, index)):
        result.update(estado="sem_correspondencia", total=0, opcoes=[], indisponivel=True,
                      mensagem="A edição oferece apenas análise local para essa operação.")
    named = query.strip().lower().removeprefix(PLUGIN_ID + ":")
    confirmed = metodo is not None or named in index
    lexical = [] if confirmed or not result["opcoes"] else rank_results(phrase, index)
    signal = certainty(phrase, result["opcoes"], index, confirmed, lexical=lexical)
    if not confirmed and not profile_owner and not result.get("rota_explicita") and not BRAIN_PREFIX.match(query):
        if ("entender-projeto" in index and result.get("estado") in ("resultados", "sem_correspondencia")
                and not result.get("indisponivel") and not result.get("efeitos_proibidos")
                and _setup_request(phrase)):
            result.update(estado="resultados", total=1, opcoes=[opcao(data, "entender-projeto", owners, levels if person else None)],
                          mensagem="Confira a prévia da instalação na pasta solicitada.")
            signal = "provavel"
            candidate = None
        else:
            candidate = _refinar(phrase, result, index, signal, lexical if result["opcoes"] else None)
        if not candidate and not result["opcoes"] and not result.get("embeddings"):
            candidate = _suggest_readonly(data, phrase, result)
        if candidate and (not result["opcoes"] or result["opcoes"][0]["skill"] != candidate):
            before = result["opcoes"]
            others = [item for item in before if item["skill"] != candidate]
            result["opcoes"] = [opcao(data, candidate, owners, levels if person else None), *others[:2]]
            result.update(estado="resultados", total=max(len(result["opcoes"]), result["total"]),
                          mensagem="Confira se o guia sugerido atende ao objetivo antes de prosseguir.")
            signal = "ambigua" if others else "revisar"
    result["confianca_selecao"] = signal
    result["revisar_selecao"] = signal not in {"confirmada", "provavel"}
    if result["revisar_selecao"]:
        # O vocativo fixa a rota, nunca o domínio da entrega.
        subjects = [name for name, pattern in KEYWORDS.items()
                    if re.search(r"\b(?:" + pattern + r")\b", phrase)]
        if len(subjects) == 1:
            result["setor_sugerido"] = subjects[0]
        elif result["opcoes"]:
            best = result["opcoes"][0]["skill"]
            related = [name for name, slugs in data["setores"].items()
                       if best in slugs and (not subjects or name in subjects)]
            if len(related) == 1:
                result["setor_sugerido"] = related[0]
    return result


def listar(data, setores, agente, pagina):
    aliases, owners = equipe(data)
    person = identificar(aliases, agente)
    if pagina < 1 or not (person or setores):
        raise ValueError("Informe o pedido ou liste com --agente ou --setor e uma página positiva.")
    selected = {s for name in setores for s in data["setores"][name]}
    if person:
        methods = set(person.get("methods", ())) | set(person.get("primary_methods", ()))
        methods.intersection_update(data["indice"])
        if setores:
            methods.intersection_update(selected)
        main = set(person.get("primary_methods", ()))
        slugs = sorted(methods, key=lambda s: (s not in main, s))
    else:
        slugs = sorted(selected)
    start = 8 * (pagina - 1)
    if start >= len(slugs):
        raise ValueError("Página fora da seleção ou biblioteca indisponível nesta edição.")
    result = dict(setores=list(setores), total=len(slugs), pagina=pagina,
                  proxima=pagina + 1 if start + 8 < len(slugs) else None,
                  opcoes=[opcao(data, s, owners) for s in slugs[start:start+8]])
    if person:
        result["agente"] = person["name"]
    return result


def main(load=carregar, read=ler, prefix="Guia do pacote · "):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("pedido", nargs="?", help="Pedido resumido, sem credenciais ou dados privados. Use - para stdin.")
    parser.add_argument("--setor", type=setor, action="append", default=[], help="Priorize um setor. Pode repetir.")
    parser.add_argument("--agente", help="Priorize os métodos deste agente ou liste sua biblioteca.")
    parser.add_argument("--metodo", help="Use o ID já confirmado nesta edição. Inclua o pedido com seus vetos.")
    parser.add_argument("--pagina", type=int, default=1, help="Liste oito títulos por página.")
    parser.add_argument("--ler", action="store_true", help="Abrir também o primeiro guia encontrado.")
    parser.add_argument("--indexar-embeddings", action="store_true",
                        help="Gere o índice offline com o E5 em ZAIP_EMBEDDINGS_DIR.")
    parser.add_argument("--trecho", type=int, help="Ler uma parte numerada do guia selecionado, a partir de 1.")
    import context_gate
    context_gate.options(parser)
    args = parser.parse_args()
    if args.trecho is not None and (not args.ler or args.trecho < 1):
        parser.error("Use --trecho com --ler e um número positivo.")
    try:
        data = load()
        if args.indexar_embeddings:
            if args.pedido is not None or args.ler or args.metodo or args.agente or args.setor or args.pagina != 1:
                parser.error("Use --indexar-embeddings isoladamente.")
            try:
                print(json.dumps(semantic_module().build(data), ensure_ascii=False))
            except (ImportError, RuntimeError) as exc:
                parser.exit(1, f"Confira as dependências locais do E5 ({type(exc).__name__}).\n")
            return
        if args.pedido is None:
            if args.ler or args.metodo is not None:
                parser.error("Informe o pedido para abrir um guia ou confirmar um método.")
            print(json.dumps(listar(data, args.setor, args.agente, args.pagina), ensure_ascii=False))
            return
        if args.pagina != 1:
            parser.error("Use --pagina apenas ao listar uma biblioteca.")
        result = consultar(data, sys.stdin.read() if args.pedido == "-" else args.pedido,
                           args.setor, args.agente, metodo=args.metodo)
        guide = read(data, result["opcoes"][0]["skill"]) if args.ler and result["opcoes"] else None
        if guide is not None:
            slug = result["opcoes"][0]["skill"]
            size = 1200
            total = max(1, (len(guide) + size - 1) // size)
            if args.trecho is not None:
                if args.trecho > total:
                    parser.error("Trecho fora do guia selecionado.")
                start = (args.trecho - 1) * size
                guide = guide[start:start + size]
            result["leitura"] = {"skill": slug, "trecho": args.trecho, "total_trechos": total}
        if result["opcoes"] and (args.ler or args.metodo):
            context_gate.attach(result, data["context_profiles"], result["opcoes"][0]["skill"], args)
        print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
        if guide is not None:
            print(f"{prefix}skills/{slug}/SKILL.md")
            print(guide)
            marker = f"trecho {args.trecho}/{total}" if args.trecho else "guia completo"
            print(f"Fim da leitura · {slug} · {marker}")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"Busca local interrompida — {exc}\n")


if __name__ == "__main__":
    main()
