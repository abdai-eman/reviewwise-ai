"""Conservative German and Luxembourgish rules for complete evidence units."""

import re
from unicodedata import normalize

from reviewwise.evidence import evidence_units


# Match entire short clauses. A word such as "kal" on its own is ambiguous.
RULES = {
    "slow_service": (
        r"(?:de service war )?(?:e bësse(?:n)? )?lues",
        r"(?:mir hunn? )?laang gewaart",
        r"(?:leider )?mussten wir lange auf (?:unsere|die) bestellung warten",
    ),
    "cold_coffee": (
        r"(?:de kaffi|mäi kaffi) war (?:ze )?kal",
        r"(?:der kaffee|mein kaffee) war (?:zu )?(?:kalt|lauwarm)",
    ),
    "high_prices": (
        r"ze deier(?: fir (?:e|de) kaffi)?",
        r"d'präisser sinn (?:e bësse(?:n)? |ze )?héich",
        r"die preise (?:sind etwas |sind zu |zu )hoch",
    ),
    "unfriendly_staff": (
        r"d'serveuse war net frëndlech",
        r"die bedienung war unfreundlich",
    ),
    "other": (
        r"et war (?:leider )?(?:zimlech |ze )haart am café",
        r"de (?:waarme )?schockela war (?:mir )?ze séiss",
        r"(?:mein|der) cappuccino hatte zu wenig milchschaum",
    ),
}

# Leave explicit expectations, quoted speech, and ambiguous phrasing to the model.
AMBIGUOUS = re.compile(
    r'["“”„«»]|\b(?:erwaart|erwartet|geduecht|gedacht|anscheinend|angeblich|'
    r'villäicht|vielleicht|net|nëmmen|nicht|kein\w*)\b'
)


def normalized(text):
    return normalize("NFC", text).casefold().replace("’", "'")


def keyword_evidence(text):
    """Return original units with unambiguous complaint phrases."""
    context = normalized(text)
    # "net frëndlech" is itself the explicit complaint, so don't treat it as a guard.
    if "?" in context or AMBIGUOUS.search(context.replace("net frëndlech", "")):
        return {}
    matches = {}
    for unit in evidence_units(text):
        phrase = " ".join(normalized(unit).rstrip(".!;").split())
        for category, patterns in RULES.items():
            if any(re.fullmatch(pattern, phrase) for pattern in patterns):
                matches[unit] = category
                break
    return matches
