"""The codebook on the data branch: a code that serves, and the labels, for every group.

WHY. The table is long: one row per classification, group and country. A
wide table, one row per country and a column per classification, needs a
name for every column and a value for every cell that R, Stata and Python
all accept. The agencies' own codes do not always serve. Many agencies give
a group no code, so its name is its code ("Non-Regional Members"), and a
column named after a classification and a long code can pass Stata's limit
of 32 characters. The codebook gives every published group a code that
serves, and says which column of a wide table it goes in. The labels are
the agencies' own: the classification's name and the group's name, as the
long table gives them.

THE RULE. A group's code is its native code made safe by code(): accents
dropped, every run of characters other than letters and digits made one
"_", and capitals. "LIC" and "002" stay as they are; "Non-Regional Members"
becomes "NON_REGIONAL_MEMBERS". Where the rule's code does not serve, a
person declares one in sources.toml, and the codebook says it was declared.

TWO SHAPES. Most classifications put each country in one group. In a wide
table such a classification is one column, named by its aggregate_type_id,
and the cell holds the group's code. Some put a country in several groups at
once: a hierarchy (M49's region, sub-region and intermediate region) or lists
that overlap (UNCTAD's groups). These are declared in sources.toml as
`several_groups`, and each of their groups is a column of its own,
`<aggregate_type_id>_<code>`, whose cell is 1 for a member.

DECLARED IN sources.toml, in a source's table:

  several_groups = [ids]   the classifications that may put a country in
                           several groups
  [<source>.codes.<id>]    a group's native code = the code to use instead
  [<source>.columns]       a classification's id = the start of its column
                           names instead, where the id makes them too long

CHECKED, AND HELD. A source whose rows the codebook cannot serve is held
like any other failure (check()): a group with no code by the rule, two
groups with one code, a code that R or pandas reads as missing, a column
name over 32 characters or not a valid name, or a country in two groups of
a classification not declared in several_groups. Its published rows stay,
and a person declares what is needed in sources.toml.

THE CONTRACT. Clients read codebook.csv, never sources.toml. Its columns
(COLUMNS) are fixed: a column may be added, never renamed or removed. A test
pins them. The run writes the file each time, from sources.toml and the
published files, so it changes only when one of those does.
"""
from __future__ import annotations

import re
import unicodedata
from collections import defaultdict

from . import store

#: The codebook's file, under data/.
CODEBOOK = "codebook.csv"

#: The longest column name Stata accepts; R and Python accept longer.
MAX_NAME = 32
#: A column name every one of R, Stata and Python accepts as it is.
NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]*")
#: A code: capitals, digits and "_", as the rule makes them.
CODE = re.compile(r"[A-Z0-9][A-Z0-9_]*")
#: Codes that R's read.csv or pandas' read_csv reads as missing by default.
READ_AS_MISSING = ("NA", "NULL")

#: groups_per_country: a classification that puts each country in one group,
#: or one declared in several_groups.
ONE, SEVERAL = "one", "several"
#: code_from: the code made by the rule, or declared in sources.toml.
BY_RULE, DECLARED = "rule", "sources.toml"
#: The value of a column of a classification declared in several_groups, for a member.
MEMBER = "1"

#: The columns of codebook.csv, one row per published group.
COLUMNS = ("column", "value", "source", "source_agency", "aggregate_type_id", "aggregate_type",
           "groups_per_country", "native_aggregate_code", "native_aggregate_name", "code",
           "code_from", "countries")


def code(native: str) -> str:
    """A group's native code made safe: accents dropped, runs of other characters one "_", capitals."""
    plain = "".join(c for c in unicodedata.normalize("NFKD", native) if not unicodedata.combining(c))
    return re.sub(r"[^A-Za-z0-9]+", "_", plain).strip("_").upper()


def _declared(settings: dict) -> tuple[set[str], dict[str, dict], dict[str, str]]:
    """What a source declares for the codebook; anything malformed counts as not declared."""
    several = settings.get("several_groups", [])
    codes = settings.get("codes", {})
    columns = settings.get("columns", {})
    return ({t for t in several if isinstance(t, str)} if isinstance(several, list) else set(),
            {t: v for t, v in codes.items() if isinstance(v, dict)} if isinstance(codes, dict) else {},
            {t: v for t, v in columns.items() if isinstance(v, str)} if isinstance(columns, dict) else {})


def entries(source: str, settings: dict, rows: list[dict]) -> tuple[list[dict], list[str]]:
    """One codebook entry per group in a source's rows, and what the codebook cannot serve.

    An entry with a problem keeps its labels and codes but has no column and
    no value: a wide table leaves it out.
    """
    several, declared_codes, starts = _declared(settings)
    by_type: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_type[row["aggregate_type_id"]].append(row)
    out, problems = [], []
    for type_id, members in sorted(by_type.items()):
        shape = SEVERAL if type_id in several else ONE
        start = starts.get(type_id, type_id)
        declared = declared_codes.get(type_id, {})
        names: dict[str, str] = {}
        countries: dict[str, set[str]] = defaultdict(set)
        groups_of: dict[str, set[str]] = defaultdict(set)
        for row in members:
            names.setdefault(row["native_aggregate_code"], row["native_aggregate_name"])
            countries[row["native_aggregate_code"]].add(row["country_iso3"])
            groups_of[row["country_iso3"]].add(row["native_aggregate_code"])

        whole = []            # problems of the classification: none of its groups has a column
        if not NAME.fullmatch(start):
            whole.append(f"the column name {start!r} is not a valid name (a letter, then letters, "
                         "digits and _)")
        elif shape == ONE and len(start) > MAX_NAME:
            whole.append(f"the column name {start} has {len(start)} characters, more than "
                         f"{MAX_NAME}; declare a shorter start under [{source}.columns]")
        if shape == ONE:
            twice = sorted(iso3 for iso3, groups in groups_of.items() if len(groups) > 1)
            if twice:
                whole.append(f"{len(twice)} countr{'y is' if len(twice) == 1 else 'ies are'} in "
                             f"more than one group, e.g. {twice[0]} in "
                             f"{', '.join(sorted(groups_of[twice[0]]))}; if the agency means it, "
                             f"add {type_id} to several_groups")
        problems += [f"{type_id}: {p}" for p in whole]

        made = {}
        for native in sorted(names):
            given = declared.get(native)
            made[native] = (given, DECLARED) if isinstance(given, str) else (code(native), BY_RULE)
        users: dict[str, list[str]] = defaultdict(list)
        for native, (c, _) in made.items():
            users[c].append(native)
        clashes = {c for c, natives in users.items() if len(natives) > 1 and CODE.fullmatch(c)}
        for c in sorted(clashes):
            problems.append(f"{type_id}: groups {' and '.join(repr(n) for n in users[c])} have "
                            f"one code, {c}; declare another for one under "
                            f"[{source}.codes.{type_id}]")

        for native, (c, origin) in made.items():
            column = start if shape == ONE else f"{start}_{c}"
            wrong = []
            if not CODE.fullmatch(c):
                wrong.append(f"group {native!r} has no code by the rule; declare one under "
                             f"[{source}.codes.{type_id}]" if origin == BY_RULE else
                             f"group {native!r}: the declared code {c!r} is not capitals, digits and _")
            elif c in READ_AS_MISSING:
                wrong.append(f"group {native!r} has the code {c}, which R and pandas read as "
                             f"missing; declare another under [{source}.codes.{type_id}]")
            elif not whole and c not in clashes and shape == SEVERAL and len(column) > MAX_NAME:
                wrong.append(f"the column name {column} has {len(column)} characters, more "
                             f"than {MAX_NAME}; declare a shorter code under "
                             f"[{source}.codes.{type_id}] or a shorter start under "
                             f"[{source}.columns]")
            problems += [f"{type_id}: {p}" for p in wrong]
            serves = not whole and not wrong and c not in clashes
            out.append({
                "column": column if serves else "",
                "value": (c if shape == ONE else MEMBER) if serves else "",
                "source": source,
                "source_agency": members[0]["source_agency"],
                "aggregate_type_id": type_id,
                "aggregate_type": members[0]["aggregate_type"],
                "groups_per_country": shape,
                "native_aggregate_code": native,
                "native_aggregate_name": names[native],
                "code": c,
                "code_from": origin,
                "countries": str(len(countries[native])),
            })
    return out, problems


def check(source: str, settings: dict, rows: list[dict]) -> list[str]:
    """Why the codebook cannot serve a source's rows, as reasons to hold it. Empty if it can."""
    return [f"codebook: {p}" for p in entries(source, settings, rows)[1]]


def codebook(config: dict, published: dict[str, list[dict]]) -> tuple[list[dict], list[str]]:
    """Every published group's entry, and what the codebook cannot serve, for every source.

    Two classifications whose columns share a name lose both: a wide table
    cannot hold them.
    """
    out, problems = [], []
    for source, rows in sorted(published.items()):
        found, wrong = entries(source, config.get(source, {}), rows)
        out += found
        problems += [f"{source}: {p}" for p in wrong]
    owners: dict[str, set[tuple[str, str]]] = defaultdict(set)
    for e in out:
        if e["column"]:
            owners[e["column"]].add((e["source"], e["aggregate_type_id"]))
    shared = {column for column, who in owners.items() if len(who) > 1}
    for column in sorted(shared):
        who = ", ".join(f"{s} {t}" for s, t in sorted(owners[column]))
        problems.append(f"the column {column} would hold two classifications: {who}")
    for e in out:
        if e["column"] in shared:
            e["column"] = e["value"] = ""
    return out, problems


def dumps(config: dict, published: dict[str, list[dict]]) -> tuple[bytes, list[str]]:
    """codebook.csv as the bytes to write, and what the codebook cannot serve."""
    found, problems = codebook(config, published)
    return store.dumps_table(found, COLUMNS), problems


def problems(config: dict) -> list[str]:
    """What is malformed in the codebook's declarations in sources.toml."""
    found = []
    for source, settings in sorted(config.items()):
        several = settings.get("several_groups", [])
        if not isinstance(several, list) or not all(isinstance(t, str) for t in several):
            found.append(f"{source}: several_groups is not a list of classification ids")
        codes = settings.get("codes", {})
        if not isinstance(codes, dict) or not all(isinstance(t, dict) for t in codes.values()):
            found.append(f"{source}: codes is not a table per classification "
                         f"([{source}.codes.<aggregate_type_id>])")
        else:
            for type_id, table in sorted(codes.items()):
                for native, c in sorted(table.items()):
                    if not isinstance(c, str) or not CODE.fullmatch(c):
                        found.append(f"{source}: codes.{type_id}: the code for {native!r} is "
                                     "not capitals, digits and _")
                    elif c in READ_AS_MISSING:
                        found.append(f"{source}: codes.{type_id}: the code for {native!r} is "
                                     f"{c}, which R and pandas read as missing")
        columns = settings.get("columns", {})
        if not isinstance(columns, dict):
            found.append(f"{source}: columns is not a table ([{source}.columns])")
        else:
            for type_id, start in sorted(columns.items()):
                if not isinstance(start, str) or not NAME.fullmatch(start) or len(start) > MAX_NAME:
                    found.append(f"{source}: columns.{type_id} is not a valid column name of at "
                                 f"most {MAX_NAME} characters")
    return found
