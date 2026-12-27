"""Prévia local de retry individual. Sem rede, escrita, envio ou autorização."""
from datetime import datetime, timezone
import json
import sys


def evaluate(data, now):
    if not isinstance(data, dict):
        return "rever_entrada"
    expected = {"estado", "efeito", "corrigido", "reservado", "autorizado",
                "mesmo_escopo", "idempotente", "restantes", "quando"}
    if set(data) != expected:
        return "rever_entrada"
    if data["mesmo_escopo"] is not True or data["autorizado"] is not True:
        return "sem_autorizacao_no_escopo"
    if data["efeito"] == "confirmado":
        return "nao_repetir"
    if data["efeito"] != "ausente":
        return "conciliar_efeito"
    if data["reservado"] is not False:
        return "conferir_agendamento_existente"
    if data["corrigido"] is not True or data["idempotente"] is not True:
        return "corrigir_e_validar"
    if type(data["restantes"]) is not int or data["restantes"] < 1:
        return "limite_manual"
    state = data["estado"]
    if state == "dlq":
        return "revisar_retorno_da_dlq"
    if state not in ("failed", "delayed"):
        return "estado_inelegivel"
    if data["quando"] == "agora":
        return "prever_retry" if state == "failed" else "conferir_agendamento_existente"
    try:
        target = datetime.fromisoformat(data["quando"])
        if not target.tzinfo or target <= now:
            return "rever_horario"
    except (ValueError, TypeError, OverflowError):
        return "rever_horario"
    return "prever_alterar_espera" if state == "delayed" else "prever_agendamento"


if __name__ == "__main__":
    try:
        print(evaluate(json.load(sys.stdin), datetime.now(timezone.utc)))
    except (ValueError, RecursionError):
        sys.exit("JSON inválido. Use apenas dados sintéticos.")
