"""Cálculos e triagens locais sobre JSON de entrada. Não faz envios ou alterações."""
import json
import re
import runpy
from pathlib import Path
from math import sqrt
import sys

_guard = Path(__file__).resolve().parents[2] / "coordenar-trabalho/scripts/limites.py"
whatsapp_kind = runpy.run_path(str(_guard))["whatsapp_kind"]


def integer(n):
    if type(n) is not int or n < 0:
        raise ValueError("Use inteiros não negativos, dinheiro em unidades mínimas.")
    return n


def ratio(n, d):
    return round(n / d, 6) if d > 0 else None


def finance(d):
    gross, deductions, costs, ads, ai, fixed, new, target = (
        integer(d[k]) for k in ("gross", "deductions", "variable", "ads", "ai", "fixed", "new", "target"))
    net = gross - deductions
    before = net - costs - ai
    contribution = before - ads
    return dict(net=net, before_ads=before, contribution=contribution, margin_on_net=ratio(contribution, net),
                result=contribution - fixed, cac=ratio(ads, new), max_cac=ratio(before - target, new)
                if before >= target else None, break_even_roas=ratio(gross, before))


def goals(d):
    target, actual, ticket, days, bps = (integer(d[k]) for k in
                                         ("target", "actual", "ticket", "days", "conversion_bps"))
    if not ticket or not days or not 0 < bps <= 10000:
        raise ValueError("Confira ticket, dias e conversão em pontos base.")
    gap = max(0, target - actual)
    sales = (gap + ticket - 1) // ticket
    return dict(gap=gap, sales=sales, per_day=(gap + days - 1) // days, visits=(sales * 10000 + bps - 1) // bps)


OUTBOUND = frozenset("""
executar-campanha-whatsapp executar-followup-comercial recuperar-pagamento-pendente
gerenciar-expansao-receita criar-automacao-carrinho-abandonado criar-automacao-reativacao
criar-campanha-email-marketing criar-sequencia-nutricao criar-automacao-comentario-conversao
executar-teste-ab-template-whatsapp executar-teste-ab-email
""".split())
PROMOTE = "promover-variante-vencedora"


def guarded(skill):
    return skill in OUTBOUND or skill == PROMOTE


def whatsapp_hold(rule, data):
    """Uma rotina sem interação não pode obter nem presumir a insistência do usuário."""
    form = data.get("marketing")
    sources = (rule, data, form if isinstance(form, dict) else {})
    labels = " ".join(str(src.get(key, "")).casefold() for src in sources for key in
                      ("action", "skill", "channel", "destination", "provider", "connector"))
    modes = [src["whatsapp_api"] for src in sources if "whatsapp_api" in src]
    kind = whatsapp_kind(("whatsapp " if modes else "") + labels)
    if not (kind or modes or re.search(r"whats[ _-]?app|\b(?:wpp|zap)\b", labels)):
        return None
    if kind == "unofficial" or not modes or any(mode != "cloud-api" for mode in modes):
        return ("WhatsApp suspenso. Confirme a Cloud API oficial da Meta. Desaconselho API não oficial "
                "pelo risco de restrição da conta, interrupção e exposição de dados. Avise o usuário. "
                "Uma exceção exige insistência explícita após o aviso no chat e respeito às demais regras.")


def screen(rule, data):
    if whatsapp_hold(rule, data):
        return "blocked"
    action = data.get("action")
    if action in OUTBOUND or rule.get("requires_marketing") is True or "marketing" in data:
        form = data.get("marketing")
        if not form or not marketing(form)["candidate"]:
            return "blocked"
        if action=="gerenciar-expansao-receita" and "offered_product" not in form:
            return "blocked"
    if action == PROMOTE or "experiment" in data:
        trial = data.get("experiment")
        if not trial or experiment(trial)["decision"]!="review-variant":
            return "keep-control"
        if action == PROMOTE and not (data.get("experiment_id") and data.get("proof")):
            return "keep-control"


def marketing(d):
    # Parâmetros internos conservadores. Sempre reconsultar o provedor.
    missing = [k for k in ("opt_in", "purpose", "template_approved", "quality_ok", "history_complete",
                           "business_hours", "owner_approved") if d.get(k) is not True]
    if notice := whatsapp_hold({}, d):
        return {"candidate": False, "blocks": missing + ["whatsapp_api"], "aviso": notice}
    if "purchased_products" in d or "offered_product" in d:
        products = d.get("purchased_products")
        product = d.get("offered_product")
        if (not isinstance(products, list) or not isinstance(product, str) or not product.strip()
                or not all(isinstance(i, str) and i.strip() for i in products)
                or product in products or d.get("purchased", False) is not False
                or (products and (d.get("cross_sell_authorized") is not True or d.get("compatible") is not True))):
            missing.append("product")
    elif d.get("purchased") is not False:
        missing.append("purchased")
    missing += [k for k in ("opt_out", "human_active", "conflicting_journey", "pending_send")
                if d.get(k) is not False]
    if integer(d["promos_last_7d"]) >= 1 or integer(d["hours_since_contact"]) < 48:
        missing.append("frequency")
    return {"candidate": not missing, "blocks": missing}


def access(d):
    keys = ("provider", "account", "order", "product", "customer", "currency", "environment", "amount")
    source, expected = d["current"], d["expected"]
    if not integer(expected["amount"]) or not integer(source["amount"]):
        raise ValueError("Confira o valor pago.")
    if (d.get("verified") is not True or source.get("status") != "paid"
            or source.get("disputed") is not False or source.get("reversed") is not False
            or any(not expected[k] or expected[k] != source[k] for k in keys)):
        return {"next": "review"}
    if type(d.get("entitled")) is not bool:
        return {"next": "review"}
    return {"next": "already-active" if d["entitled"] else "check-grant-authority"}


def experiment(d):
    # Intervalo conservador da diferença a partir de dois intervalos de Wilson simultâneos.
    def interval(k):
        n, events = map(integer, d[k])
        if not n or events > n:
            raise ValueError("Amostra inválida.")
        p = events / n
        z = 2.242
        center = (p + z*z/(2*n)) / (1 + z*z/n)
        half = z * sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
        return n, p, center - half, center + half
    n, a, lo_a, hi_a = interval("control")
    m, b, lo_b, hi_b = interval("variant")
    minimum = integer(d["min_per_arm"])
    practical = integer(d["min_effect_bps"]) / 10000
    eligible = (minimum > 0 and min(m,n) >= minimum and all(d.get(k) is True for k in
                ("fixed_window_closed", "allocation_ok", "guardrails_ok")))
    low, high = lo_b - hi_a, hi_b - lo_a
    decision = "inconclusive"
    if eligible and low > practical:
        decision = "review-variant"
    elif eligible and high < -practical:
        decision = "retain-control"
    return dict(absolute=b-a, relative=ratio(b-a, a), interval=[low, high], decision=decision)


if __name__ == "__main__":
    tools = {"finance": finance, "goals": goals, "marketing": marketing, "access": access, "experiment": experiment}
    try:
        print(json.dumps(tools[sys.argv[1]](json.load(sys.stdin)), allow_nan=False))
    except (ValueError, IndexError, KeyError, TypeError, OverflowError) as exc:
        sys.exit(f"Dados insuficientes ou inválidos: {exc}")
