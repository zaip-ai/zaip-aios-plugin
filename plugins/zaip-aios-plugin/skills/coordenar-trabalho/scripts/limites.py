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
WRITING = (r"(?:grav(?:ar|e)|salv(?:ar|e)|(?:alter(?:ar|e)|edit(?:ar|e)|modifi(?:car|que))"
           r"(?=$|[.,;!?]|\s+(?:e|ou|nem|nada|(?:o |os |nenhum )?(?:arquivos?|codigo|projeto|repositorio))\b))"
           r"(?! (?:um |o )?(?:video|audio|podcast|reuniao)\b)")


WA_WARNING = ("Não recomendo usar uma API não oficial do WhatsApp. Há risco de restrição da conta, "
              "interrupção do serviço e exposição de dados. Recomendo a Cloud API oficial da Meta. "
              "Pare antes de executar. A cada pedido, aguarde insistência explícita do usuário em nova "
              "mensagem após o aviso, para a mesma ação, integração e conta. Respeite vetos e políticas.")


def _plain(request):
    plain = unicodedata.normalize("NFKD", request.casefold())
    return " ".join(re.findall("[a-z0-9]+", "".join(c for c in plain if not unicodedata.combining(c))))


def whatsapp_kind(request):
    """A mesma classificação vale na busca, na triagem e na reserva."""
    text = _plain(request)
    if re.search(r"\b(?:baileys|whatsapp ?web ?js|wpp ?connect|venom ?bot)\b", text):
        return "unofficial"
    if re.search(r"\b(?:whats ?app|whats|wpp|zap)\b", text):
        if re.search(r"\b(?:nao ofic(?:ial|iais)|extra ?oficial|nao homologada|unofficial|nao autorizad[ao]s?|"
                     r"fora da api oficial|sem (?:a )?(?:api oficial|cloud api)|whats ?app web)\b", text):
            return "unofficial"
        if re.search(r"\b(?:qr ?code|codigo qr)\b", text):
            return "verify"
    if re.search(r"\b(?:evolution ?api|api evolution|z api)\b", text):
        return "verify"


def whatsapp_notice(request):
    """Sinaliza risco no pedido. Texto livre nunca comprova autorização posterior."""
    text = _plain(request)
    # Um pedido para abandonar uma via não solicita a execução dessa via.
    if re.fullmatch(r"(?:abra|abrir|acesse|acessar) (?:o )?whatsapp web(?: manualmente)?", text):
        return None
    if re.search(r"\b(?:cloud api|api oficial)\b", text):
        text = re.sub(r"\b(?:nao (?:use|utilize)|migr(?:e|ei|ar) (?:do|da|de)) (?:a |o )?"
                      r"(?:api nao oficial|baileys|whatsapp web js|wppconnect)\b", "", text)
    kind = whatsapp_kind(text)
    if kind == "unofficial":
        return WA_WARNING
    if kind == "verify":
        return ("Confirme se o conector usa a Cloud API oficial. Suspenda a execução até verificar o modo. "
                "Se for uma API não oficial, apresente o aviso do WhatsApp e aguarde insistência após o aviso.")


def limits(request):
    text = "".join(c for c in unicodedata.normalize("NFD", request.casefold()) if not unicodedata.combining(c))
    blocked = set()
    if re.search(DRAFT, text):
        blocked.update(EFFECTS)
    if re.search(READ, text):
        blocked.update((*EFFECTS, "gravar"))
    if re.search(PAUSED, text):
        blocked.add("ativar")
    # Uma lista negada pode conter vários efeitos ligados por vírgula, "e" ou "nem".
    actions = {**EFFECTS, "gravar": WRITING}
    action = "(?:" + "|".join(actions.values()) + ")"
    pattern = NEGATION + action + r"\b(?:\s*(?:,|\be\b|\bou\b|\bnem\b)\s*" + action + r"\b)*"

    # Uma ordem expressa seguida de "corrija antes do deploy" impõe sequência.
    # Preserve cada negativa independente e não trate uma consulta como ordem.
    def remove(match):
        if (match[0] == "antes do deploy"
                and re.search(r"(?:^|[.!;,])\s*(?:faca|execute|realize) (?:o )?deploy[.!;,]"
                              r"[^.!?]*\bcorrija(?: primeiro)?\s*$", text[:match.start()])):
            return " "
        for effect, value in actions.items():
            if re.search(r"\b" + value + r"\b", match[0]):
                blocked.add(effect)
        return " "

    return re.sub(pattern, remove, text).strip(" .,!?"), sorted(blocked)


# Vocabulário da busca. Somente limits define efeitos proibidos.
_PROJECT = r"(?:(?:do|deste|neste|desse|no) projeto(?: ficticio)?)"
_READ_SCOPE = (
    rf"(?<!\bnao )(?:(?:{READ}|\bexclusivamente leitura|\bem leitura exclusiva"
    rf"|\b(?:em )?leitura(?= local\b)|\bem leitura(?=\s*[,.;]?\s*sem\b))"
    rf"(?: local| de arquivos(?: locais)?)?(?: {_PROJECT})?"
    rf"|\b(?:so|apenas|somente) arquivos locais {_PROJECT} (?:em )?leitura)\b"
)
_RESTRICTION = (
    r"(?:gravacao|gravacoes|escrita|registros?|contatos?|integracao|integracoes|"
    r"publicacao|publicacoes|(?:novas? |outras? )?(?:delegacao|delegacoes)|"
    r"(?:usar |acessar )?(?:a )?(?:redes?|internet)|efeitos? externos?|"
    r"(?:(?:executar|realizar) )?(?:acao (?:real|externa)|acoes (?:reais|externas))|"
    r"gravar|contatar|integrar|publicar|delegar|enviar(?: nada)?)\b"
)
_JOIN = r"(?:\s*[,;/]\s*|\s+)(?:(?:e|ou|nem|sem)\s+)?"
_END = r"(?=\s*(?:$|[.!?,;:]|\bsem\b))"
_LIST = rf"{_RESTRICTION}(?:{_JOIN}{_RESTRICTION})*{_END}"


def search_subject(text: str) -> str:
    """Recebe o texto de limits e isola o assunto para pontuar a busca."""
    # limits pode já ter retirado "sem gravar" no início da lista.
    prefix = r"(?:[.,;:]?\s*sem\s+|[.,;:]?\s{2,}(?:,\s*)?(?:(?:nem|ou|e)\s+)?)"
    text = re.sub(rf"{_READ_SCOPE}(?:{prefix}{_LIST})*", " ", text)
    # Sem indicação de leitura, preserve negações isoladas como "clientes sem contato".
    text = re.sub(rf"\bsem\s+{_RESTRICTION}{_JOIN}{_LIST}", " ", text)
    return " ".join(text.split()).strip(" .,!?;:")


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
    result = {"efeitos_proibidos": limits(args.pedido)[1]}
    if notice := whatsapp_notice(args.pedido):
        result["aviso"] = notice
    print(json.dumps(result, ensure_ascii=False))
