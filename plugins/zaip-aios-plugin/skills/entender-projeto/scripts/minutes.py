"""Converte a síntese preparada pelo agente em memória revisável e limitada."""
from datetime import date
import re
from storage import short, SENSITIVE
from meeting_sources import MODES
from retrieval import area_id, normalize
from knowledge import verify
from task_queue import now, no_analysis_fields, analysis_field

FIELDS=("topics","entities","participants","arguments","commitments","evidence",
        "scope_entities","applies_to","environments")


def classify(text):
    """Uma pista de curadoria nunca autoriza promoção ou execução."""
    value = normalize(short(text))
    if ("?" in text or re.search(r"\b(nao|talvez|parece|se|poderiamos|sugiro|proponho|seria|avaliar|acho|pendente|hipotese|que tal|a confirmar|vamos ver|a decidir)\b", value)):
        kind = "suggestion"
    elif re.search(r"\b(so hoje|somente desta vez|uma vez|desta vez|pontual|excepcional|neste caso|neste pedido|nesta tela)\b", value):
        kind = "delivery"
    elif re.search(r"\b(doravante|sempre|toda vez|de agora em diante|a partir de|obrigatorio|todos devem|a cada|por padrao)\b", value):
        kind = "instruction"
    elif re.search(r"\b(decidimos|aprovamos|ficou decidido|foi aprovado|confirmamos|aprovei)\b", value):
        kind = "choice"
    elif re.search(r"\b(medimos|verificamos|constatamos|registramos|evidencia|observamos|relatorio mostra|conferimos)\b", value):
        kind = "evidence"
    else:
        kind = "unconfirmed"
    return dict(classification=kind, authorized=False, requires_review=True)


def brief(mode):
    if mode not in MODES:
        raise ValueError("Modo inválido")
    return dict(mode=mode,max_characters=MODES[mode],focus={
        "economic":"Sintetize resultado, ações e pendências essenciais.",
        "balanced":"Resuma argumentos, compromissos, dúvidas e trechos localizáveis.",
        "complete":"Inclua também alternativas, riscos e referências temporais. Derivados exigem uma análise separada."}[mode])


def minutes(source, mode, *, title, day, area, summary, areas=None, **metadata):
    no_analysis_fields(metadata)
    metadata={k:v for k,v in metadata.items() if not analysis_field(k)}
    limit=brief(mode)["max_characters"]
    if (not isinstance(summary,str) or not summary.strip() or SENSITIVE.search(summary)
            or len(summary)>limit or set(metadata)-set(FIELDS)):
        raise ValueError("Informe só a síntese curada, dentro do orçamento e sem dados brutos")
    data={}
    for name in FIELDS:
        values=metadata.get(name,[])
        if not isinstance(values,list) or len(values)>30:
            raise ValueError("Use listas curtas de metadados")
        data[name]=list(dict.fromkeys(short(v) for v in values))
    if len(summary)+sum(len(v) for name in FIELDS[3:] for v in data[name])>limit:
        raise ValueError("Reduza o resumo e seus destaques")
    if areas is not None and not isinstance(areas,list):
        raise ValueError("Áreas inválidas")
    return verify(dict(version=1,kind="meetings",title=short(title),day=date.fromisoformat(day).isoformat(),
                       area=area_id(area),areas=[area_id(a) for a in areas or []],summary=summary.strip(),
                       sources=[source["url"]],updated_at=now(),mode=mode,
                       **{k:source[k] for k in ("id","provider","revision")},**data))
