"""Roteamento de decisões e conferência do mandato declarado no projeto."""
from datetime import date, datetime, timezone
from hashlib import sha256
import json
import re


DOMINIOS = {
    "CFO": ("finance", "governance", "legal", "compliance", "accounting"),
    "CGO": ("growth", "marketing", "sales", "channels", "data", "crm", "tracking"),
    "COO": ("operations", "administration", "people", "customer-success", "support", "implementation"),
    "CPO": ("product", "design", "branding", "retention", "experience"),
    "CTO": ("development", "architecture", "technology", "security", "integrations", "infrastructure", "data-engineering"),
}
SITUACOES = ("local", "conflito", "excecao", "estrategia", "reservada")


def destino(area, situacao):
    if situacao == "reservada":
        return "humano"
    if situacao == "local":
        for cargo, areas in DOMINIOS.items():
            if area in areas:
                return cargo
    return "CEO"


def assinatura(card, revisao):
    modelo = {k: card[k] for k in ("area", "escopo", "criterios", "depende", "spec")}
    if "partitions" in card:
        modelo["partitions"] = card["partitions"]
    if "checks" in card:
        modelo["checks"] = card["checks"]
    if "mudanca_regra" in card:
        modelo["mudanca_regra"] = card["mudanca_regra"]
    modelo["revisao_spec"] = revisao
    return sha256(json.dumps(modelo, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def conferir(path, decisao, card, revisao):
    cargo = destino(card["area"], decisao["situacao"])
    if cargo == "humano" or cargo != decisao["por"]:
        raise ValueError(f"Decisão encaminhada a {cargo}.")
    if not path.exists():
        raise ValueError(f"Mandato ausente: {path}")
    blocos = re.findall(r"^```json\n(.*?)\n```$", path.read_text("utf-8-sig"), re.M | re.S)
    if len(blocos) != 1:
        raise ValueError(f"Confira o bloco JSON único de {path}.")
    regras = json.loads(blocos[0])
    if not isinstance(regras, list) or not all(isinstance(r, dict) for r in regras):
        raise ValueError("Mandato inválido.")
    encontradas = [r for r in regras if r.get("id") == decisao["regra"]]
    if len(encontradas) != 1:
        raise ValueError("Regra do mandato ausente ou ambígua. Encaminhe ao responsável humano.")
    regra = encontradas[0]
    if (regra.get("por") != cargo or regra.get("situacao") != decisao["situacao"]
            or regra.get("modelo_sha256") != assinatura(card, revisao)):
        raise ValueError("O mandato não cobre este decisor, situação ou escopo.")
    for chave in ("aprovacao_humana", "limites", "ate"):
        if not isinstance(regra.get(chave), str) or not regra[chave].strip():
            raise ValueError(f"Mandato sem {chave}.")
    if date.fromisoformat(regra["ate"]) < datetime.now(timezone.utc).date():
        raise ValueError("Mandato vencido.")
    return sha256(json.dumps(regra, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
