"""Extrai limites explícitos do pedido. Nenhuma operação externa é executada."""
import argparse
import json
import re
import unicodedata


EFFECTS = {
    "push": r"(?:git\s+)?push(?:es)?",
    "commit": r"commit(?:ar|s)?",
    "abrir-pr": r"(?:(?:abrir|abra)\s+(?:um\s+)?)?(?:pull request|pr)",
    "enviar": r"(?:envi(?:ar|e|o|os)|mand(?:ar|e)|encaminh(?:ar|e)|submet(?:er|a)|submissao)",
    "publicar": r"(?:publi(?:car|que|cacao)|post(?:ar|e)|deploy)",
    "ativar": r"(?:ativ(?:ar|e|acao)|habilit(?:ar|e))",
    "cobrar": r"(?:cobr(?:ar|e|ancas?))",
}
NEGATION = r"\b(?:sem|nao|nem|antes (?:de|do|da))\s+(?:(?:quero|pode|deve|fazer|faca|dar|realizar|efetuar|o|a|um|uma|novo|nova)\s+)*"
DRAFT = r"\b(?:(?:so|somente|apenas)\s+(?:(?:quero|preciso|prepare|faca|de|um|o|em|como)\s+)*rascunho|rascunho\s+(?:apenas|somente))\b"
READ = r"\b(?:(?:so|somente|apenas)(?:\s+(?:em|para|de))?\s+leitura|modo\s+(?:de\s+)?leitura)\b"
PAUSED = r"\b(?:deix\w*|mant\w*|preserv\w*)[\s-]+(?:(?:a|o|em|estado|rotina|agendamento|automacao)\s+)*pausad[oa]\b"


def limits(request):
    text = "".join(c for c in unicodedata.normalize("NFD", request.casefold()) if not unicodedata.combining(c))
    blocked = set()
    if re.search(DRAFT, text):
        blocked.update(EFFECTS)
    if re.search(READ, text):
        blocked.update((*EFFECTS, "gravar"))
    if re.search(NEGATION + r"(?:grav(?:ar|e)|salv(?:ar|e)|(?:alterar|altere|editar|edite) (?:os |nenhum )?arquivos?)\b(?! (?:um |o )?(?:video|audio|podcast|reuniao)\b)", text):
        blocked.add("gravar")
    if re.search(PAUSED, text):
        blocked.add("ativar")
    # Uma lista negada pode conter vários efeitos ligados por vírgula, "e" ou "nem".
    action = "(?:" + "|".join(EFFECTS.values()) + ")"
    pattern = NEGATION + action + r"\b(?:\s*(?:,|\be\b|\bou\b|\bnem\b)\s*" + action + r"\b)*"

    def remove(match):
        for effect, value in EFFECTS.items():
            if re.search(r"\b" + value + r"\b", match[0]):
                blocked.add(effect)
        return " "

    return re.sub(pattern, remove, text).strip(" .,!?"), sorted(blocked)


def check_effect(request, effect):
    if effect not in {*EFFECTS, "gravar"}:
        raise ValueError("Efeito desconhecido")
    if effect in limits(request)[1]:
        raise PermissionError(f"O pedido proíbe o efeito {effect}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pedido")
    parser.add_argument("--efeito", choices=[*EFFECTS, "gravar"])
    args = parser.parse_args()
    if args.efeito:
        try:
            check_effect(args.pedido, args.efeito)
        except PermissionError as exc:
            parser.exit(2, str(exc) + "\n")
    print(json.dumps({"efeitos_proibidos": limits(args.pedido)[1]}, ensure_ascii=False))
