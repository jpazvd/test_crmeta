"""The wide table on the data branch: one row per country, a column per classification or group.

WHY. The long table, country_groupings.csv, has one row per classification,
group and country. Many analyses want the other shape: one row per country,
with its groupings beside it, ready to merge onto country data by its ISO
code. country_groupings_wide.csv is that table.

BUILT FROM THE CODEBOOK. Its column names and its values are codebook.csv's:
it makes none of its own. A classification that puts each country in one
group is one column, and a member's cell holds its group's code. One that
puts some country in more than one group has a column per group, and a
member's cell holds 1. A cell is empty where the long table has no row: the
country is in no group of that classification, or not in that group. The
table is made from the published rows, the codebook and the M49 list alone,
so the same rows always give the same bytes.

THE ROWS. One per country: every country in the M49 list, and every other
country code a source publishes (Kosovo's XKX, for one), in the order of
country_iso3. Its own columns (codebook.IDENTIFIERS):
  - country_iso3;
  - country_iso2, country_m49 and country_name: the M49 list's, for a
    country in it. For one that is not, the value the published rows give
    most often, the first in alphabetical order on a tie, or empty if none
    gives one.

THE COLUMNS. The country's own, then every column of the codebook, in the
codebook's order: by source, classification and group. The codebook keeps
their names off the country's own columns and apart from one another.

THE CONTRACT. The country's own columns are fixed and come first. The others
are the codebook's: they come and go with the groupings, so a client finds a
column, and its labels, by looking it up in codebook.csv. A test pins the two
tables together: every row of the long table is a filled cell of the wide
one, and every filled cell is a row.
"""
from __future__ import annotations

from collections import Counter, defaultdict

from . import codebook, store

#: The wide table's file, under data/.
WIDE = "country_groupings_wide.csv"

#: Each of the country's own columns after country_iso3, and the column of
#: the long table that gives it for a country the M49 list does not have.
_GIVEN_BY = (("country_iso2", "country_iso2"), ("country_m49", "country_m49"),
             ("country_name", "native_country_name"))


def most_given(values) -> str:
    """The value given most often, the first in alphabetical order on a tie; "" if none is given."""
    counts = Counter(v for v in values if v)
    return min(counts, key=lambda v: (-counts[v], v)) if counts else ""


def table(published: dict[str, list[dict]], entries: list[dict],
          m49: list[dict]) -> tuple[tuple[str, ...], list[dict[str, str]]]:
    """The wide table's columns and rows.

    published is each source's rows, entries the codebook made from them,
    and m49 the rows of the M49 list (none when there is no list). Raises
    ValueError if the codebook does not fit the rows: a published group it
    does not have, two values for one cell, or two columns of one name.
    Built by codebook.codebook() from the same rows, it always fits.
    """
    where = {(e["source"], e["aggregate_type_id"], e["native_aggregate_code"]):
             (e["column"], e["value"]) for e in entries}
    columns = codebook.IDENTIFIERS + tuple(dict.fromkeys(e["column"] for e in entries))
    owners: dict[str, set] = defaultdict(set)
    for e in entries:
        owners[e["column"].lower()].add(codebook._owner(e))
    if any(len(o) > 1 for o in owners.values()) or any(c in owners for c in codebook.IDENTIFIERS):
        raise ValueError("the codebook gives two classifications or groups one column, or one "
                         "of the wide table's own")
    cells: dict[str, dict[str, str]] = defaultdict(dict)
    given: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for source, rows in sorted(published.items()):
        for row in rows:
            country = row["country_iso3"]
            group = (source, row["aggregate_type_id"], row["native_aggregate_code"])
            if group not in where:
                raise ValueError(f"the codebook does not have the published group {group}")
            column, value = where[group]
            if cells[country].setdefault(column, value) != value:
                raise ValueError(f"{country} has two values for the column {column}")
            for name, field in _GIVEN_BY:
                given[country][name].append(row[field])
    listed = {r["country_iso3"]: {"country_iso2": r["country_iso2"],
                                  "country_m49": r["country_m49"], "country_name": r["name_en"]}
              for r in m49}
    out = []
    for country in sorted(set(listed) | set(cells)):
        own = listed.get(country) or {name: most_given(given[country][name])
                                      for name, _ in _GIVEN_BY}
        out.append({**dict.fromkeys(columns, ""), **cells.get(country, {}),
                    "country_iso3": country, **own})
    return columns, out


def dumps(published: dict[str, list[dict]], entries: list[dict], m49: list[dict]) -> bytes:
    """country_groupings_wide.csv as the bytes to write."""
    columns, rows = table(published, entries, m49)
    return store.dumps_table(rows, columns)
