"""Adaptador sem rede. Entrega uma cópia exata de um material aprovado na caixa local."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path

BASE = Path(__file__).resolve().parent


def material(order):
    ref = order["object"]
    if (order["verb"] != "deliver" or order["channel"]!="local" or order["amount"] != 0
            or order["event"] != ref or order["destination"]!="outbox" or len(ref)!=64):
        raise ValueError("Somente entrega local aprovada")
    body=(BASE/"approved"/ref).read_bytes()
    if sha256(body).hexdigest()!=ref:
        raise ValueError("Material divergente")
    return body, BASE/"outbox"/ref


def quote(order):
    _, dest = material(order)
    return dict(eligible=not dest.exists(),hard_cap=True,worst=0,margin_bps=10000,
                discount_bps=0,refund=0,currency=order["currency"],id=order["object"],
                expires=(datetime.now(timezone.utc)+timedelta(seconds=60)).isoformat(),event=order["event"])


def apply(order):
    body,dest=material(order)
    dest.parent.mkdir(exist_ok=True)
    with dest.open("xb") as f:
        f.write(body)


def lookup(order):
    body,dest=material(order)
    if dest.is_file() and dest.read_bytes()==body:
        return dict(state="confirmed",account=order["account"],event=order["event"],
                    actual_cost=0,receipt=sha256(body).hexdigest())


def contain(scope,grants):
    return dict(confirmed=True,receipt="local-no-background-work")
