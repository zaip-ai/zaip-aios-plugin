"""Consulta de metadados locais com cobertura explícita. Uma área nunca abre outro projeto."""
import re
import unicodedata

from task_queue import ROUTES, identifier, local, query_area
from knowledge import AREAS
from work_layout import document

RELATIONS = ("sources", "related", "depends_on", "supersedes", "amends", "complements",
             "derived_from", "work_refs")
DEFAULT = {"topics": {"aquisicao": ["aquisição", "acquisition"], "receita": ["revenue"]},
           "entities": {}, "version": 1}


def normalize(text):
    return " ".join(re.findall(r"\w+", "".join(c for c in unicodedata.normalize("NFKD", text.casefold())
                                                  if not unicodedata.combining(c))))


def area_id(value):
    if not isinstance(value, str):
        raise ValueError("Indique uma das seis áreas")
    name = ROUTES.get(query_area(value), "").split("/")[0]
    if name not in AREAS:
        raise ValueError("Indique uma das seis áreas")
    return name


def taxonomy(root):
    path = local(root / ".agents/context/taxonomy.json")
    data = document(path) if path.exists() else DEFAULT
    if type(data.get("version")) is not int or data["version"] != 1:
        raise ValueError("Versão de taxonomia inválida")
    index = {}
    for field in ("topics", "entities", "activities"):
        index[field] = aliases = {}
        for key, terms in data.get(field, {}).items():
            identifier(key)
            if not isinstance(terms, list):
                raise ValueError("Lista de sinônimos inválida")
            for term in (key, *terms):
                word = normalize(term)
                if not word or aliases.setdefault(word, key) != key:
                    raise ValueError("Sinônimo ambíguo")
    # Uma grafia conhecida não pode ser redefinida para contornar uma regra.
    # Apenas grafias do mesmo ambiente. Nunca inferir que beta é homologação.
    index["environments"] = {
        term: group[0]
        for group in (("prod", "producao", "production"), ("homolog", "homologacao"))
        for term in group
    }
    acts = index["activities"]
    for group in (("venda", "vendas", "vender"), ("compra", "compras", "comprar"),
                  ("publicar", "publicacao", "publicacoes", "publicar agora", "publique agora", "publique"),
                  ("deploy", "implantar", "fazer deploy", "faca deploy", "deploy agora"),
                  ("configurar", "configure", "configuracao"), ("enviar", "envie", "envio"),
                  ("excluir", "exclusao", "exclua"), ("reembolso", "reembolsos", "reembolsar")):
        keys = {acts[s] for s in group if s in acts}
        if len(keys) > 1:
            raise ValueError("Atividade ambígua")
        for term in group:
            acts[term] = next(iter(keys), group[0])
    return index


def tags(row, vocab):
    result = {}
    for key in ("topics", "entities"):
        lookup = vocab[key]
        result[key] = sorted({lookup.get(normalize(x), normalize(x)) for x in row.get(key, [])})
    return result


def terms(text, vocab):
    """Sinônimos de frases e termos, sem aproximar nomes de equipes."""
    phrase = normalize(text)
    result = set(phrase.split())
    for aliases in vocab.values():
        result.update(normalize(aliases[t]) for t in tuple(result) if t in aliases)
        for alias, canonical in aliases.items():
            if " " in alias and " " + alias + " " in " " + phrase + " ":
                result.add(normalize(canonical))
    return result


def relationships(rows):
    """Gere referências diretas e inversas sem abrir o alvo, mesmo quando for uma URL."""
    result = {}
    for row in rows:
        key = row["kind"] + "/" + row["id"]
        for field in RELATIONS:
            for ref in row.get(field, []):
                for left, right, relation in ((key, ref, field), (ref, key, "inverse_" + field)):
                    values = result.setdefault(left, {}).setdefault(relation, [])
                    if right not in values:
                        values.append(right)
    return result
