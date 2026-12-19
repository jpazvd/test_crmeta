"""Country names to ISO codes, for sources that publish names and no codes.

A web page says "Kingdom of Saudi Arabia" or "Korea, Republic of"; the table
needs SAU and KOR. The UN M49 list gives the standard English name of every
country, and this module adds the spellings agencies actually use.

THE RULE IS: NEVER GUESS. A name resolves only if it is

  1. a name in the M49 list, or the part of one before a bracket
     ("Iran (Islamic Republic of)" also answers to "Iran");
  2. a spelling declared in ALIASES below;
  3. one of those two behind a formal opening that is declared in FORMAL
     ("Kingdom of", "Islamic Republic of"), or in the "Egypt, Arab Republic
     of" form.

"Democratic Republic of" is deliberately NOT a formal opening: stripping it
would turn the Democratic Republic of the Congo into the Congo, which is a
different country. Those spellings are declared one by one instead.

A name that resolves to nothing returns "". The source then carries a row
with no country code, which fails the checks and holds the source, so a
person sees the new spelling and declares it.
"""
from __future__ import annotations

import json
import re
import unicodedata

#: Spellings in use that are neither an M49 name nor reachable by the rules.
ALIASES = {
    "Bolivia": "BOL",
    "Bosnia & Herzegovina": "BIH",
    "Cape Verde": "CPV",
    "Congo, DR": "COD",
    "Congo, Democratic Republic of": "COD",
    "Congo, Democratic Republic of the": "COD",
    "Congo, Republic of": "COG",
    "Congo, Republic of the": "COG",
    "Czech Republic": "CZE",
    "DR Congo": "COD",
    "Democratic Republic of Congo": "COD",
    "Gabonese Republic": "GAB",
    "Hong Kong, China": "HKG",
    "Korea": "KOR",
    "Korea, DPR": "PRK",
    "Korea, Democratic People's Republic of": "PRK",
    "Korea, Republic of": "KOR",
    "Kosovo": "XKX",
    "Kyrgyz Republic": "KGZ",
    "Lao PDR": "LAO",
    "Laos": "LAO",
    "Macao, China": "MAC",
    "Micronesia": "FSM",
    "Moldova": "MDA",
    "Naoero": "NRU",
    "Netherlands": "NLD",
    "Russia": "RUS",
    "Slovak Republic": "SVK",
    "South Korea": "KOR",
    "Syria": "SYR",
    "Tanzania": "TZA",
    "Tanzania, UR": "TZA",
    "Togolese Republic": "TGO",
    "Turkey": "TUR",
    "Turkiye": "TUR",
    "UAE": "ARE",
    "UR Tanzania": "TZA",
    "United Kingdom": "GBR",
    "United States": "USA",
    "Venezuela": "VEN",
    "Venezuela, Republica Bolivariana de": "VEN",
    "Vietnam": "VNM",
}

#: Formal openings that may be dropped: what follows is the country's name.
FORMAL = (
    "Arab Republic of", "Bolivarian Republic of", "Co-operative Republic of",
    "Commonwealth of", "Commonwealth of the", "Democratic Socialist Republic of",
    "Federal Democratic Republic of", "Federal Republic of", "Federated States of",
    "Federation of", "Federative Republic of", "Grand Duchy of", "Hashemite Kingdom of",
    "Independent State of", "Islamic Republic of", "Islamic Republic of the", "Kingdom of",
    "Kingdom of the", "Oriental Republic of", "People's Democratic Republic of",
    "People's Republic of", "Plurinational State of", "Principality of", "Republic of",
    "Republic of the", "Socialist Republic of", "State of", "State of the",
    "Sultanate of", "Union of", "Union of the",
)


def fold(name: str) -> str:
    """Letters only, unaccented, lower case: how two spellings are compared."""
    name = re.sub(r"\bSt\.", "Saint", name)
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z]", "", plain.lower())


_FORMAL = sorted((fold(opening) for opening in FORMAL), key=len, reverse=True)


def index(m49_payload: bytes) -> dict[str, str]:
    """Folded spelling -> ISO alpha-3, from the M49 list and ALIASES."""
    return index_names((entry.get("isoAlpha3"), entry.get("nameEN") or "")
                       for entry in json.loads(m49_payload))


def index_names(entries) -> dict[str, str]:
    """Folded spelling -> ISO alpha-3, from (ISO alpha-3, M49 name) pairs and ALIASES."""
    found = {}
    for iso3, name in entries:
        if not iso3 or not name:
            continue
        found[fold(name)] = iso3
        before_bracket = name.split("(")[0].strip()
        if before_bracket:
            found.setdefault(fold(before_bracket), iso3)
    for name, iso3 in ALIASES.items():
        found[fold(name)] = iso3
    return found


def resolve(name: str, known: dict[str, str]) -> str:
    """The ISO alpha-3 code for `name`, or "" if nothing declared matches."""
    name = " ".join(name.split())
    key = fold(name)
    if not key:
        return ""
    if key in known:
        return known[key]
    if key.startswith("the") and key[3:] in known:
        return known[key[3:]]
    for opening in _FORMAL:
        if key.startswith(opening) and key[len(opening):] in known:
            return known[key[len(opening):]]
    if "," in name:
        # "Egypt, Arab Republic of", "Bahamas, The": the name is before the
        # comma, and what follows must be a formal opening or an article.
        head, _, tail = name.partition(",")
        tail_key = fold(tail)
        if fold(head) in known and (tail_key in _FORMAL or tail_key in ("the", "rep", "rb")):
            return known[fold(head)]
    return ""
