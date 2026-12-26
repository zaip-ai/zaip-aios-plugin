"""Consulta de metadados locais com cobertura explícita. Uma área nunca abre outro projeto."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata

from task_queue import ROUTES, atomic, identifier, local, query_area
from knowledge import AREAS, MEMORY, target, verify
from work_layout import detect, document, journey_path, task_paths

RELATIONS = ("sources", "related", "depends_on", "supersedes")
DEFAULT = {"topics": {"aquisicao": ["aquisição", "acquisition"], "receita": ["revenue"]},
           "entities": {}, "version": 1}


def normalize(text):
    return " ".join(re.findall(r"\w+", "".join(c for c in unicodedata.normalize("NFKD", text.casefold())
                                                  if not unicodedata.combining(c))))


def area_id(value):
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
    for field in ("topics", "entities"):
        index[field] = aliases = {}
        for key, terms in data[field].items():
            identifier(key)
            if not isinstance(terms, list):
                raise ValueError("Lista de sinônimos inválida")
            for term in (key, *terms):
                word = normalize(term)
                if not word or aliases.setdefault(word, key) != key:
                    raise ValueError("Sinônimo ambíguo")
    return index


def tags(row, vocab):
    result = {}
    for key, lookup in vocab.items():
        result[key] = sorted({lookup.get(normalize(x), normalize(x)) for x in row.get(key, [])})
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
