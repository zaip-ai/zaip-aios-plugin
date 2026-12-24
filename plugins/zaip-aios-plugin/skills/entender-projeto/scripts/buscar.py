"""Consulta local dos guias finais da edição. Não executa as ações sugeridas."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys

from busca_motor import (Catalog, SKILL_COUNT, PLUGIN_ID, limits, normalize, positive_request,
                         role_title, search_subject, terms, operation_family, ACTIONS,
                         specific_deliveries, compiled_cues, rank_results, eligible_suggestion, subject_matches)

KEYWORDS = {
    "Tech": r"backend|frontend|deploy|api|codigo|banco de dados|supabase|infraestrutura|repositorio|refator\w*|modulos?",
    "Growth": r"crm|marketing|vendas?|anuncios?|ads|growth|campanhas?|trafego|leads?|instagram|seo",
    "Finance": r"financ\w*|tesouraria|fiscal|pagamentos?|receita|gmv|cobrancas?|faturas?|contabil\w*|stripe",
    "Ops": r"operac\w*|rh|pessoas|suporte|atendimento|implantacao|chamado|equipe|documentos?",
    "Produto": r"produto|ux|interface|design|figma|usabilidade|prototipo|retencao|ativacao",
    "Geral": r"contexto|decisoes|memoria|skills?|agentes?|orquestracao|zaip aios",
}


def setor(text):
    aliases = {"tecnologia": "Tech", "operacoes": "Ops", "financas": "Finance", "financeiro": "Finance",
               "crescimento": "Growth", "marketing": "Growth", "transversal": "Geral"}
    aliases.update({normalize(team): team for team in KEYWORDS})
    if normalize(text) not in aliases:
        raise argparse.ArgumentTypeError("Use " + ", ".join(KEYWORDS))
    return aliases[normalize(text)]


def carregar():
    raw = Path(__file__).with_name("busca.json").read_bytes()
    if sha256(raw).hexdigest() != "8991c87e7932f95afddbd33268ced448bf242ec3199b5187884b776505402074":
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


def certainty(phrase, options, index, confirmed):
    """Sinal qualitativo, sem tratar proximidade lexical como autorização."""
    if not options:
        return "insuficiente"
    best = options[0]["skill"]
    if confirmed or phrase in (normalize(best), normalize(options[0]["titulo"])):
        return "confirmada"
    if (not eligible_suggestion(best)
            or best.startswith(("executar-", "processar-", "revogar-", "publicar-", "deploy-", "confirmar-pagamento"))):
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
        ranked = rank_results(phrase, index)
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
    phrase = normalize(positive_request(search_subject(limits(query)[0])))
    teams = list(dict.fromkeys(setores))
    if not teams and person:
        team = person.get("operational_tribe", person.get("tribe"))
        if team in data["setores"]:
            teams = [team]
    if not teams:
        teams = [name for name, pattern in KEYWORDS.items() if re.search(r"\b(?:" + pattern + r")\b", phrase)]
    levels, weights = afinidades(data, person, teams)
    index = data["indice"]
    if metodo is not None:
        if metodo not in index:
            raise ValueError("Método ausente nesta edição. Confira o identificador.")
        # O ID vem da chamada local. O texto da fonte jamais o define.
        index = {metodo: index[metodo]}
    catalog = Catalog.from_snapshot(index, data["equipe"], levels, priorities=weights,
                                    profile=profile_owner["skill"] if profile_owner else None)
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
    if (metodo is None and not profile_owner and unavailable_action(phrase, index)):
        result.update(estado="sem_correspondencia", total=0, opcoes=[], indisponivel=True,
                      mensagem="A edição oferece apenas análise local para essa operação.")
    signal = certainty(phrase, result["opcoes"], index, metodo is not None)
    result["confianca_selecao"] = signal
    result["revisar_selecao"] = signal not in {"confirmada", "provavel"}
    if result["revisar_selecao"]:
        # O vocativo fixa a rota, nunca o domínio da entrega.
        subjects = [name for name, pattern in KEYWORDS.items()
                    if re.search(r"\b(?:" + pattern + r")\b", phrase)]
        if len(subjects) == 1:
            result["setor_sugerido"] = subjects[0]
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
        print(json.dumps(result, ensure_ascii=False))
        if guide is not None:
            print(f"{prefix}skills/{slug}/SKILL.md")
            print(guide)
            marker = f"trecho {args.trecho}/{total}" if args.trecho else "guia completo"
            print(f"Fim da leitura · {slug} · {marker}")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"Busca local interrompida — {exc}\n")


if __name__ == "__main__":
    main()
