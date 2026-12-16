"""Agrega obrigações de preenchimento previamente conferidas, sem acessar o CRM."""
from collections import Counter, defaultdict
import json
import sys


CAUSAS = {"erro_sincronizacao": "integracao", "campo_indisponivel": "configuracao",
          "omissao_confirmada": "manual", "inconclusiva": "indeterminada"}


def auditar(linhas):
    if not isinstance(linhas, list):
        raise ValueError("Informe uma lista de obrigações.")
    grupos = defaultdict(Counter)
    vistos = set()
    excluidos = 0
    for item in linhas:
        if not isinstance(item, dict) or not all(
            isinstance(item.get(k), str) and item[k].strip()
            for k in ("passagem", "campo", "etapa", "responsavel")
        ):
            raise ValueError("Identifique passagem, campo, etapa e responsável.")
        chave = (item["passagem"], item["campo"])
        if chave in vistos:
            raise ValueError("Obrigação repetida. Verifique a passagem e o campo.")
        vistos.add(chave)
        if any(type(item.get(k)) is not bool for k in ("aplicavel", "vencido")):
            raise ValueError("Confira aplicabilidade e vencimento.")
        if not item["aplicavel"] or not item["vencido"]:
            excluidos += 1
            continue
        presente, valido, pontual = item["preenchido"], item["valido"], item["pontual"]
        if (type(presente) is not bool or type(valido) is not bool
                or (pontual is not None and type(pontual) is not bool)
                or (not presente and (valido or pontual is not False))):
            raise ValueError("Estado de preenchimento inconsistente.")
        grupo = grupos[item["etapa"], item["responsavel"]]
        grupo["obrigacoes"] += 1
        grupo["preenchidos"] += presente
        grupo["validos"] += valido
        grupo["tempo_conhecido"] += pontual is not None
        grupo["pontuais"] += pontual is True
        if not valido or pontual is False:
            grupo[CAUSAS[item["evidencia"]]] += 1
    return {"excluidos": excluidos, "grupos": [
        {"etapa": etapa, "responsavel": dono,
         "completude": [g["preenchidos"], g["obrigacoes"]],
         "validade": [g["validos"], g["preenchidos"]],
         "pontualidade": [g["pontuais"], g["tempo_conhecido"]],
         "falhas": {causa: g[causa] for causa in CAUSAS.values()}}
        for (etapa, dono), g in sorted(grupos.items())]}


if __name__ == "__main__":
    try:
        print(json.dumps(auditar(json.load(sys.stdin))))
    except (KeyError, TypeError, ValueError):
        sys.exit("Dados inconsistentes. Confira o formato e as obrigações repetidas.")
