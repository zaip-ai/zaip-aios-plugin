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


# A composição usa os nomes da edição. No Creator, consulte o organograma só para uma aprovação por agente.
NOMES_IA = ('Lucia', 'Sol', 'Enzo', 'Iris', 'Dani', 'Aaron', 'Theo', 'Gabi', 'Ana', 'Marina', 'Caio', 'Clara', 'Lia', 'Maia', 'Nina', 'Gui', 'Paula', 'Manu', 'Bia', 'Robert', 'Lara', 'Elisa', 'Ravi', 'Hugo', 'Mel', 'Rafa', 'Nanda', 'Doug', 'Jonny', 'Leo', 'Tati', 'Dan', 'Luiz', 'Danilo', 'Will', 'John', 'Dave', 'Ivo', 'Cora', 'Helena', 'Renata', 'Vera')
DIRETORIA = {"CEO": "Dave", "CFO": "John", "CTO": "Rafa", "COO": "Clara", "CGO": "Ana", "CPO": "Manu"}


def nome_decisor(value, tipo="humano"):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Confirme o nome de quem decidiu.")
    nome = " ".join(value.split())
    genericos = {"ia", "ai", "chatgpt", "agente de ia", "agente", "codex", "assistente", "humano", "humana",
                 "pessoa", "pessoa usuária", "usuário", "usuario", "usuária", "user", "equipe", "admin",
                 "direção", "diretoria", "coordenação", "responsável", "desconhecido", "não informado",
                 "aprovação humana", "cliente", "titular", "sistema", *(k.casefold() for k in DIRETORIA)}
    if (nome.casefold() in genericos or not any(c.isalpha() for c in nome) or len(nome.encode()) > 100
            or any(c in nome for c in "·|:@<>") or any(ord(c) < 32 for c in nome)):
        raise ValueError("Use o nome confirmado do decisor, sem cargo genérico, e-mail ou identificador técnico.")
    if tipo == "humano":
        return nome
    if tipo != "agente":
        raise ValueError("Tipo de aprovador inválido.")
    nomes = NOMES_IA
    if not nomes:
        from pathlib import Path
        roster = Path(__file__).resolve().parent.parent / "assets/organograma.json"
        nomes = [row["name"] for row in json.loads(roster.read_bytes())["agents"]]
    for real in nomes:
        if real.casefold() == nome.casefold():
            return real
    raise ValueError("Agente de IA ausente do organograma. Confira quem decidiu.")


def aprovador(nome, tipo="humano", delegacao=None, situacao="local"):
    """Atribuição declarada para a memória. Não concede poderes nem substitui conferir() na fila."""
    pessoa = nome_decisor(nome, tipo)
    if situacao not in SITUACOES:
        raise ValueError("Confira a situação de aprovação.")
    if tipo == "humano":
        if delegacao is not None:
            raise ValueError("Informe delegação apenas para um agente.")
        return "Humano: " + pessoa
    if situacao == "reservada":
        raise ValueError("Decisão reservada exige aprovação humana.")
    if not isinstance(delegacao, str) or not delegacao.strip():
        raise ValueError("Indique a referência à delegação que autoriza este agente.")
    ref = " ".join(delegacao.split())
    if len(ref.encode()) > 100 or "·" in ref or "|" in ref:
        raise ValueError("Use uma referência de delegação curta e sem separadores.")
    return "Agente de IA: " + pessoa + " | " + ref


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
    if "validacao" in card:
        modelo["validacao"] = card["validacao"]
    if "mudanca_regra" in card:
        modelo["mudanca_regra"] = card["mudanca_regra"]
    modelo["revisao_spec"] = revisao
    return sha256(json.dumps(modelo, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def regra_unica(path, chave_regra):
    if not path.exists():
        raise ValueError(f"Mandato ausente: {path}")
    blocos = re.findall(r"^```json\n(.*?)\n```$", path.read_text("utf-8-sig"), re.M | re.S)
    if len(blocos) != 1:
        raise ValueError(f"Confira o bloco JSON único de {path}.")
    regras = json.loads(blocos[0])
    if not isinstance(regras, list) or not all(isinstance(r, dict) for r in regras):
        raise ValueError("Mandato inválido.")
    encontradas = [r for r in regras if r.get("id") == chave_regra]
    if len(encontradas) != 1:
        raise ValueError("Regra do mandato ausente ou ambígua. Encaminhe ao responsável humano.")
    return encontradas[0]


def conferir_memoria(path, pedido):
    """Verifica escopo exato de uma decisão. Uma regra de cartão nunca dá essa alçada."""
    regra = regra_unica(path, pedido["id"])
    if any(regra.get(key) != value for key, value in pedido.items()):
        raise ValueError("Confira agente, área, situação e conteúdo autorizados no mandato.")
    return validar_prazo(regra)


def conferir(path, decisao, card, revisao):
    cargo = destino(card["area"], decisao["situacao"])
    if cargo == "humano" or cargo != decisao["por"]:
        raise ValueError(f"Decisão encaminhada a {cargo}.")
    regra = regra_unica(path, decisao["regra"])
    if (regra.get("por") != cargo or regra.get("situacao") != decisao["situacao"]
            or regra.get("modelo_sha256") != assinatura(card, revisao)):
        raise ValueError("O mandato não cobre este decisor, situação ou escopo.")
    return validar_prazo(regra)


def validar_prazo(regra):
    for chave in ("aprovacao_humana", "limites", "ate"):
        if not isinstance(regra.get(chave), str) or not regra[chave].strip():
            raise ValueError(f"Mandato sem {chave}.")
    if date.fromisoformat(regra["ate"]) < datetime.now(timezone.utc).date():
        raise ValueError("Mandato vencido.")
    return sha256(json.dumps(regra, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
