"""Every published country name, checked against the master country list.

The master list is the UN M49 list (reference/m49.csv) with the spellings
declared in names.py. Each distinct pair of country code and country name in
a source is put in one of four bins:

  - "M49 name": the name is the M49 name for that code, compared as
    names.fold compares (ignoring case, spaces, accents and punctuation);
  - "other spelling": another name the rules in names.py give that code
    ("Republic of Albania", "Lao PDR");
  - "another country's name": a name the rules give a DIFFERENT code. The row
    says one country and its name another, so one of them is wrong;
  - "not matched": a name the master list does not know, an orphan. That is
    not wrong in itself: a source that publishes codes never needs its names
    to match. Declaring the spelling in names.py matches it from then on.

Across all sources it also lists any name that is given two different codes.

It is a report. It never holds a source, and it does not change the run's
exit code.
"""
from __future__ import annotations

import difflib
from dataclasses import dataclass, field

from . import names

M49_NAME = "M49 name"
OTHER_SPELLING = "other spelling"
ANOTHER_COUNTRY = "another country's name"
NOT_MATCHED = "not matched"
BINS = (M49_NAME, OTHER_SPELLING, ANOTHER_COUNTRY, NOT_MATCHED)

#: How alike a name must be to an M49 name for that name to be offered,
#: beside an orphan, as a suggestion. Nothing is matched by it.
SUGGEST_CUTOFF = 0.75


@dataclass
class NameCheck:
    #: source -> {bin: distinct (code, name) pairs}
    counts: dict[str, dict[str, int]] = field(default_factory=dict)
    #: {source, country_iso3, name, closest}: names the master list does not know.
    not_matched: list[dict] = field(default_factory=list)
    #: {source, country_iso3, name, name_is}: a name that is another country's.
    another_country: list[dict] = field(default_factory=list)
    #: {name, codes: {code: [sources]}}: one name given different codes.
    one_name_two_codes: list[dict] = field(default_factory=list)

    def total(self) -> dict[str, int]:
        return {b: sum(c[b] for c in self.counts.values()) for b in BINS}


def check(by_source: dict[str, list[dict]], reference: dict[str, dict]) -> NameCheck:
    """`by_source`: the published rows of each source; `reference`: the M49 list."""
    official = {iso3: entry.get("name_en", "") for iso3, entry in reference.items()}
    known = names.index_names(official.items())
    folded_official = {names.fold(name): iso3 for iso3, name in official.items() if name}
    result = NameCheck()
    codes_by_name: dict[str, dict[str, set[str]]] = {}
    spelling: dict[str, str] = {}
    for source, rows in sorted(by_source.items()):
        counts = dict.fromkeys(BINS, 0)
        pairs = {((r.get("country_iso3") or "").strip(),
                  " ".join((r.get("native_country_name") or "").split())) for r in rows}
        for code, name in sorted(pairs):
            if not code or not name:
                continue                       # a blank shows in "missing fields"
            key = names.fold(name)
            if key:                            # a name in another script folds to nothing
                codes_by_name.setdefault(key, {}).setdefault(code, set()).add(source)
                spelling.setdefault(key, name)
            if key and code in official and key == names.fold(official[code]):
                counts[M49_NAME] += 1
                continue
            resolved = names.resolve(name, known)
            if resolved == code:
                counts[OTHER_SPELLING] += 1
            elif resolved:
                counts[ANOTHER_COUNTRY] += 1
                result.another_country.append(
                    {"source": source, "country_iso3": code, "name": name, "name_is": resolved})
            else:
                counts[NOT_MATCHED] += 1
                result.not_matched.append({"source": source, "country_iso3": code, "name": name,
                                           "closest": _closest(key, folded_official, official)})
        result.counts[source] = counts
    result.one_name_two_codes = [
        {"name": spelling[key], "codes": {code: sorted(sources) for code, sources in sorted(codes.items())}}
        for key, codes in sorted(codes_by_name.items()) if len(codes) > 1]
    return result


def _closest(key: str, folded_official: dict[str, str], official: dict[str, str]) -> str:
    """The M49 name most like an orphan, with its code: a hint for a person.

    First the one M49 name that the orphan begins ("Brunei": Brunei
    Darussalam), or that begins the orphan with at most three letters left
    over ("Puerto Rico (US)"); then the most alike by difflib. Letter
    similarity alone would offer Burundi for Brunei.
    """
    if len(key) < 4:
        return ""
    starts = [k for k in folded_official
              if k.startswith(key) or (key.startswith(k) and len(key) - len(k) <= 3)]
    match = starts if len(starts) == 1 else difflib.get_close_matches(
        key, list(folded_official), n=1, cutoff=SUGGEST_CUTOFF)
    if not match:
        return ""
    iso3 = folded_official[match[0]]
    return f"{official[iso3]} ({iso3})"
