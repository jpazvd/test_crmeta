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

BUILT BY FIXED RULES, SO NOTHING IS HELD. The codebook is made from the
published rows and sources.toml alone, by the rules below, so the same rows
always give the same codebook, in whatever order they come. Every group gets
a code and a column. Where the plain rule does not give one that serves, a
fixed fallback does, and the run summary notes it. No source is held for the
codebook.

THE SHAPE COMES FROM THE DATA. A classification whose published rows put
each country in one group is one column in a wide table, named by its
aggregate_type_id, and the cell holds the group's code. One whose rows put
some country in more than one group (a hierarchy, such as M49's region,
sub-region and intermediate region, or lists that overlap, such as UNCTAD's)
has a column per group, `<aggregate_type_id>_<code>`, and the cell is 1 for
a member. The run summary notes a classification whose shape has changed
since the codebook was last written (changes()).

THE CODE. A group's native code made safe by code(): accents dropped, every
run of characters other than letters and digits one "_", and capitals. "LIC"
and "002" stay as they are; "Non-Regional Members" becomes
"NON_REGIONAL_MEMBERS". The fallbacks:
  - no letter or digit is left: the code is X and the group's fingerprint;
  - the code is NA or NULL, which R and pandas read as missing: "_" and the
    group's fingerprint are added;
  - two groups of a classification have one code: each gets "_" and its own
    fingerprint.
A group's fingerprint is that of its native code.

THE COLUMN. The aggregate_type_id, or for a classification with a column per
group the id, "_" and the code. The fallbacks:
  - an id that is not a valid name is made one by valid_name(): other
    characters "_", and an X in front unless it starts with a letter, as R's
    make.names does;
  - a name over 32 characters keeps its first characters and ends with "_"
    and the fingerprint of the whole name, 32 in all (fit());
  - two classifications, or two groups, whose columns would have one name,
    in the same capitals or not, each get "_" and their own fingerprint:
    that of the source, the classification and, for a column per group, the
    group. Capitals are ignored because Stata's import delimited makes names
    lower case unless told not to, and SQLite ignores them;
  - a name that R or Stata reserves (RESERVED: if, in, NA, TRUE, byte, str1
    and the like), or that is one of the wide table's own columns
    (IDENTIFIERS), whatever its capitals, gets "_" and its fingerprint the
    same way (reserved()).

THE FINGERPRINT (tag()). The first 4 hexadecimal digits of the text's
SHA-256, in capitals. If two names are still the same, theirs grow by 4
digits at a time until they differ (_apart()); two different texts have
different SHA-256 digests, so they do.

DECLARED IN sources.toml, if wanted, for a name easier to read than the
rule's:

  [<source>.codes.<id>]    a group's native code = the code to use instead
  [<source>.columns]       a classification's id = the start of its column
                           names instead

A declaration is used only if it serves: a code of capitals, digits and _
that is not NA or NULL, or a start that is a valid name of at most 32
characters. Otherwise the rule's is used, the run summary notes it, and
`python -m pipeline sources-doc --check` names it (problems()).

THE CONTRACT. Clients read codebook.csv, never sources.toml. Its columns
(COLUMNS) are fixed: a column may be added, never renamed or removed. A test
pins them. The run writes the file each time, from sources.toml and the
published files, so it changes only when one of those does.
"""
from __future__ import annotations

import hashlib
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
#: The hexadecimal digits of a fingerprint at first, and how many more each time.
TAG = 4

#: groups_per_country: each country in one group of the classification, or
#: some country in more than one.
ONE, SEVERAL = "one", "several"
#: code_from: the code made by the rule, or declared in sources.toml.
BY_RULE, DECLARED = "rule", "sources.toml"
#: The value of a column of a classification with a column per group, for a member.
MEMBER = "1"
#: The wide table's own columns, before the groups': no group's column may be one.
IDENTIFIERS = ("country_iso3", "country_iso2", "country_m49", "country_name")
#: Words that R or Stata reserves, in lower case. Neither accepts one as a column
#: name. Stata also reserves str1, str2 and so on (reserved()). Its reserved names
#: that start with "_" are left out: every column starts with a letter.
RESERVED = frozenset((
    # R: ?Reserved
    "if", "else", "repeat", "while", "function", "for", "in", "next", "break", "true",
    "false", "null", "inf", "nan", "na", "na_integer_", "na_real_", "na_character_",
    "na_complex_",
    # Stata: [U] 11.3 Naming conventions
    "byte", "double", "float", "int", "long", "strl", "using", "with",
))

#: The columns of codebook.csv, one row per published group.
COLUMNS = ("column", "value", "source", "source_agency", "aggregate_type_id", "aggregate_type",
           "groups_per_country", "native_aggregate_code", "native_aggregate_name", "code",
           "code_from", "countries")


def _plain(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def code(native: str) -> str:
    """A group's native code made safe: accents dropped, runs of other characters one "_", capitals."""
    return re.sub(r"[^A-Za-z0-9]+", "_", _plain(native)).strip("_").upper()


def valid_name(text: str) -> str:
    """A text made a name R, Stata and Python accept: accents dropped, runs of other
    characters one "_", and an X in front unless it starts with a letter."""
    made = re.sub(r"[^A-Za-z0-9_]+", "_", _plain(text))
    return made if made[:1].isalpha() else f"X{made}"


def tag(text: str, length: int = TAG) -> str:
    """A text's fingerprint: the first hexadecimal digits of its SHA-256, in capitals."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:length].upper()


def marked(name: str, key: str, length: int = TAG) -> str:
    """A name with "_" and the fingerprint of key at the end, cut first to keep within 32."""
    length = min(length, MAX_NAME - 2)
    return f"{name[:MAX_NAME - 1 - length].rstrip('_')}_{tag(key, length)}"


def fit(name: str) -> str:
    """A name as it is if it has at most 32 characters, else cut and marked with its own fingerprint."""
    return name if len(name) <= MAX_NAME else marked(name, name)


def reserved(name: str) -> bool:
    """Whether R or Stata reserves the name, or the wide table has it, whatever its capitals."""
    folded = name.lower()
    return folded in RESERVED or folded in IDENTIFIERS or bool(re.fullmatch(r"str[0-9]+", folded))


def _apart(base: dict, remake, taken=lambda name: False) -> dict:
    """Each key's name, made different from every other key's, capitals ignored.

    Every key whose name another key shares, in the same capitals or not, or
    whose name is taken(name), is given remake(key, length), with a
    fingerprint 4 digits longer each round, until no name is shared or
    taken. All the keys that share a name are treated alike, so the names do
    not depend on the keys' order.
    """
    length = dict.fromkeys(base, 0)
    made = dict(base)
    while True:
        users: dict[str, list] = defaultdict(list)
        for key, name in made.items():
            users[name.lower()].append(key)
        shared = [key for keys in users.values() if len(keys) > 1 or taken(made[keys[0]])
                  for key in keys]
        if not shared:
            return made
        for key in shared:
            length[key] += TAG
        remade = {**made, **{key: remake(key, length[key]) for key in shared}}
        if remade == made:      # only if two different texts had one SHA-256
            raise ValueError(f"names that cannot be made different: {sorted(shared)}")
        made = remade


def _declared(settings: dict) -> tuple[dict[str, dict], dict[str, str]]:
    """What a source declares for the codebook; anything malformed counts as not declared."""
    codes = settings.get("codes", {})
    columns = settings.get("columns", {})
    return ({t: v for t, v in codes.items() if isinstance(v, dict)} if isinstance(codes, dict) else {},
            {t: v for t, v in columns.items() if isinstance(v, str)} if isinstance(columns, dict) else {})


def _serves(declared_code) -> bool:
    return (isinstance(declared_code, str) and bool(CODE.fullmatch(declared_code))
            and declared_code not in READ_AS_MISSING)


def _start(type_id: str, given: str | None) -> tuple[str, list[str]]:
    """The start of a classification's column names, and notes on how it was made."""
    notes = []
    if given is not None:
        if NAME.fullmatch(given) and len(given) <= MAX_NAME:
            return given, []
        notes.append(f"the declared column start {given!r} is not a valid name of at most "
                     f"{MAX_NAME} characters; the rule's is used")
    start = valid_name(type_id)
    if start != type_id:
        notes.append(f"the id is not a valid column name; its columns start {start}")
    return start, notes


def _codes(declared: dict, natives) -> tuple[dict[str, str], dict[str, str], list[str]]:
    """Each group's code and where it came from, and notes on the fallbacks used."""
    base, origin, notes = {}, {}, []
    for native in sorted(natives):
        given = declared.get(native)
        if _serves(given):
            base[native], origin[native] = given, DECLARED
            continue
        if given is not None:
            notes.append(f"group {native!r}: the declared code {given!r} is not capitals, "
                         "digits and _ other than NA and NULL; the rule's is used")
        made = code(native)
        if not made:
            made = f"X{tag(native)}"
            notes.append(f"group {native!r} has no letter or digit for a code; its code is {made}")
        elif made in READ_AS_MISSING:
            notes.append(f"group {native!r}: R and pandas read the code {made} as missing; its "
                         f"code is {made}_{tag(native)}")
            made = f"{made}_{tag(native)}"
        base[native], origin[native] = made, BY_RULE
    apart = _apart(base, lambda native, length: f"{base[native]}_{tag(native, length)}")
    notes += [f"group {native!r}: another group has the code {base[native]}; its code is "
              f"{apart[native]}" for native in sorted(apart) if apart[native] != base[native]]
    return apart, origin, notes


def entries(source: str, settings: dict, rows: list[dict]) -> tuple[list[dict], list[str]]:
    """One codebook entry per group in a source's rows, and notes on the fallbacks used.

    Every entry has a column and a value. Two classifications whose columns
    have one name are told apart by codebook(), which sees every source.
    """
    declared_codes, starts = _declared(settings)
    by_type: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_type[row["aggregate_type_id"]].append(row)
    out, notes = [], []
    for type_id, members in sorted(by_type.items()):
        names: dict[str, str] = {}
        countries: dict[str, set[str]] = defaultdict(set)
        groups_of: dict[str, set[str]] = defaultdict(set)
        for row in members:
            names.setdefault(row["native_aggregate_code"], row["native_aggregate_name"])
            countries[row["native_aggregate_code"]].add(row["country_iso3"])
            groups_of[row["country_iso3"]].add(row["native_aggregate_code"])
        shape = SEVERAL if any(len(groups) > 1 for groups in groups_of.values()) else ONE

        start, said = _start(type_id, starts.get(type_id))
        codes, origin, more = _codes(declared_codes.get(type_id, {}), names)
        said += more
        cut = set()
        for native in sorted(names):
            whole = start if shape == ONE else f"{start}_{codes[native]}"
            column = fit(whole)
            if column != whole and whole not in cut:      # one note for a classification's column
                cut.add(whole)
                said.append(f"the column {whole} has {len(whole)} characters, more than "
                            f"{MAX_NAME}; it is {column}")
            out.append({
                "column": column,
                "value": codes[native] if shape == ONE else MEMBER,
                "source": source,
                "source_agency": members[0]["source_agency"],
                "aggregate_type_id": type_id,
                "aggregate_type": members[0]["aggregate_type"],
                "groups_per_country": shape,
                "native_aggregate_code": native,
                "native_aggregate_name": names[native],
                "code": codes[native],
                "code_from": origin[native],
                "countries": str(len(countries[native])),
            })
        notes += [f"{type_id}: {s}" for s in said]
    return out, notes


def _owner(entry: dict) -> tuple[str, ...]:
    """Whose column an entry's is: its classification's, or with a column per group its own."""
    whose = (entry["source"], entry["aggregate_type_id"])
    return whose + (entry["native_aggregate_code"],) if entry["groups_per_country"] == SEVERAL else whose


def codebook(config: dict, published: dict[str, list[dict]]) -> tuple[list[dict], list[str]]:
    """Every published group's entry, and notes on the fallbacks used, for every source.

    Two classifications, or groups, whose columns would have one name, in
    the same capitals or not, each get "_" and their own fingerprint; so
    does a column whose name R or Stata reserves, or the wide table has.
    """
    out, notes = [], []
    for source, rows in sorted(published.items()):
        found, said = entries(source, config.get(source, {}), rows)
        out += found
        notes += [f"{source}: {s}" for s in said]
    base = {_owner(e): e["column"] for e in out}
    apart = _apart(base, lambda owner, length: marked(base[owner], "\t".join(owner), length),
                   reserved)
    notes += [": ".join(owner[:2]) + "".join(f": group {g!r}" for g in owner[2:])
              + f": {_why(owner, base)}; its column is {apart[owner]}"
              for owner in sorted(apart) if apart[owner] != base[owner]]
    for e in out:
        e["column"] = apart[_owner(e)]
    return out, notes


def _why(owner: tuple, base: dict) -> str:
    """Why an owner's column was given a fingerprint, for the note."""
    name = base[owner]
    if reserved(name):
        return f"the column {name} is a name R or Stata reserves, or one of the wide table's own"
    others = [base[o] for o in base if o != owner]
    if name not in others and any(o.lower() == name.lower() for o in others):
        return f"another classification or group has the column {name} in other capitals"
    return f"another classification or group has the column {name}"


def changes(previous: list[dict], now: list[dict]) -> list[str]:
    """The classifications whose shape is not what it was in the codebook last written."""
    was = {(e["source"], e["aggregate_type_id"]): e["groups_per_country"] for e in previous}
    is_now = {(e["source"], e["aggregate_type_id"]): e["groups_per_country"] for e in now}
    found = []
    for (source, type_id), shape in sorted(is_now.items()):
        if was.get((source, type_id), shape) != shape:
            found.append(f"{source}: {type_id}: " + (
                "some country is now in more than one group, so its one column is now a "
                "column per group" if shape == SEVERAL else
                "each country is now in one group, so its columns per group are now one column"))
    return found


def dumps(config: dict, published: dict[str, list[dict]],
          previous: list[dict] | None = None) -> tuple[bytes, list[str]]:
    """codebook.csv as the bytes to write, and the notes for the run summary.

    previous is the codebook last written, for the classifications whose
    shape has changed since.
    """
    found, notes = codebook(config, published)
    return store.dumps_table(found, COLUMNS), notes + changes(previous or [], found)


def problems(config: dict) -> list[str]:
    """What is malformed in the codebook's declarations in sources.toml."""
    found = []
    for source, settings in sorted(config.items()):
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
