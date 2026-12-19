"""The catalogue on the data branch: every source, for programs that reuse the table.

One entry per table in sources.toml: who the agency is, what the grouping is,
the agency's own page for it, its licence, terms of use, update cycle and
citation (the `about` record), how it is contacted and from which addresses,
what it identifies a country by, and what is published for it now: rows, the
date they last changed, and each classification with its groups and
countries. A client can show a grouping's licence and citation, or list what
a source carries, without reading the Markdown.

THREE FILES, ONE CONTENT, so that R, Stata and Python all read it with what
they have built in:

- catalogue.json: the whole record, with every address and classification.
  Python reads it with `json`, R with `jsonlite`.
- catalogue.csv: one row per source, every value text, no line break inside
  a value. Stata reads it with `import delimited`, R with `read.csv`.
- catalogue_classifications.csv: one row per source and classification.

THE CONTRACT. Clients read these files, never sources.toml or the Markdown.
Their columns and keys are fixed (CSV_COLUMNS, CLASSIFICATION_COLUMNS, and
the keys of entry()); a field may be added, never renamed or removed, and
SCHEMA_VERSION goes up when one is added. A test pins them.

The run writes the files each time, from sources.toml and the published
files, so they change only when one of those does, and a change is committed
like any other file under data/. They hold no date of their own.

THE ABOUT RECORD. Each source's table in sources.toml has an `about` table
with the fields of ABOUT. The offline tests fail when one is missing. A field
that has not been checked against the agency says NOT_CHECKED.
"""
from __future__ import annotations

import datetime

from . import store
from .run import M49, REFERENCE_DIR, SOURCES_DIR, contact

#: The fields of a source's `about` table, with what each says.
ABOUT = {
    "name": "the agency's official name",
    "title": "what the grouping is, in a few words",
    "groupings": "the classifications and groups the table carries, in a sentence",
    "page": "the agency's own page for the list, for people (not what the run reads)",
    "licence": "the licence or terms the agency states for reuse, as it names them",
    "terms": "the address of the agency's terms of use",
    "update_cycle": "how often the agency revises the list, as it says",
    "citation": "a citation of the agency's list",
    "checked": "the date these fields were last checked against the agency",
}
#: What a field says when it has not been checked against the agency.
NOT_CHECKED = "not yet checked"

#: The catalogue's files, under data/.
CATALOGUE_JSON = "catalogue.json"
CATALOGUE_CSV = "catalogue.csv"
CLASSIFICATIONS_CSV = "catalogue_classifications.csv"

#: Raised when a field is added to the catalogue.
SCHEMA_VERSION = 1

#: The columns of catalogue.csv and of catalogue_classifications.csv.
CSV_COLUMNS = ("source", "source_agency", *ABOUT, "read_daily", "contacted_by", "format", "url",
               "other_addresses", "hand_kept_file", "country_id", "fact_sheet",
               "published_file", "rows", "last_changed", "classifications")
CLASSIFICATION_COLUMNS = ("source", "aggregate_type_id", "aggregate_type", "groups", "countries")


def about(settings: dict) -> dict[str, str]:
    """A source's `about` record, every field as text; a missing field is empty."""
    record = settings.get("about", {})
    return {key: (record[key].isoformat() if isinstance(record.get(key), datetime.date)
                  else str(record.get(key, ""))) for key in ABOUT}


def problems(config: dict) -> list[str]:
    """What is missing or malformed in the `about` records of sources.toml."""
    found = []
    for source, settings in sorted(config.items()):
        record = settings.get("about")
        if not isinstance(record, dict):
            found.append(f"{source}: has no `about` table")
            continue
        for key in ABOUT:
            if not str(record.get(key, "")).strip():
                found.append(f"{source}: about.{key} is missing")
        for key in sorted(set(record) - set(ABOUT)):
            found.append(f"{source}: about.{key} is not a field of the about record")
        if record.get("page") and not str(record["page"]).startswith("https://"):
            found.append(f"{source}: about.page is not an https address")
        if record.get("terms") and record["terms"] != NOT_CHECKED \
                and not str(record["terms"]).startswith("https://"):
            found.append(f"{source}: about.terms is neither an https address nor "
                         f"\"{NOT_CHECKED}\"")
        if "checked" in record and not isinstance(record["checked"], datetime.date):
            found.append(f"{source}: about.checked is not a date (write it as 2026-12-19)")
    return found


def _classifications(rows: list[dict]) -> list[dict]:
    by_type: dict[str, list[dict]] = {}
    for row in rows:
        by_type.setdefault(row["aggregate_type_id"], []).append(row)
    return [{"aggregate_type_id": type_id, "aggregate_type": members[0]["aggregate_type"],
             "groups": len({r["native_aggregate_code"] for r in members}),
             "countries": len({r["country_iso3"] for r in members})}
            for type_id, members in sorted(by_type.items())]


def entry(source: str, settings: dict, rows: list[dict], provenance: dict) -> dict:
    """One source in the catalogue."""
    c = contact(settings)
    published = f"{REFERENCE_DIR if source == M49 else SOURCES_DIR}/{source}.csv"
    return {
        "source": source,
        "source_agency": settings.get("agency", ""),
        **about(settings),
        "read_daily": bool(settings.get("enabled")),
        "contacted_by": c.by,
        "format": c.format,
        "addresses": c.addresses,
        "hand_kept_file": c.file,
        "country_id": settings.get("country_id", ""),
        "fact_sheet": f"docs/sources/{source}.md",
        "published_file": published,
        "rows": len(rows),
        "last_changed": provenance.get(source, {}).get("last_changed", ""),
        "classifications": [] if source == M49 else _classifications(rows),
    }


def catalogue(config: dict, published: dict[str, list[dict]], provenance: dict) -> dict:
    """The whole catalogue: what its fields mean, and every source."""
    return {
        "schema_version": SCHEMA_VERSION,
        "description": "Every source of country_groupings.csv: what it is, how it is read, and "
                       "what is published for it. Paths are from the root of the repository "
                       "(fact_sheet, on its main branch) or of the data branch "
                       "(published_file). The about fields are: "
                       + "; ".join(f"{key}, {what}" for key, what in ABOUT.items()) + ".",
        "sources": [entry(source, settings, published.get(source, []), provenance)
                    for source, settings in sorted(config.items())],
    }


def _flat(value) -> str:
    """A value as one line of text, for a CSV every tool reads the same way."""
    return " ".join(str(value).split())


def _row(e: dict) -> dict[str, str]:
    others = "; ".join(f"{k}: {v}" for k, v in e["addresses"].items() if k != "url")
    row = {**{k: e[k] for k in CSV_COLUMNS if k in e and k not in ("read_daily", "rows")},
           "read_daily": "yes" if e["read_daily"] else "no", "rows": e["rows"],
           "url": e["addresses"].get("url", ""), "other_addresses": others,
           "classifications": len(e["classifications"])}
    return {k: _flat(row[k]) for k in CSV_COLUMNS}


def files(config: dict, published: dict[str, list[dict]], provenance: dict) -> dict[str, bytes]:
    """The catalogue's three files, by name under data/, as the bytes to write."""
    whole = catalogue(config, published, provenance)
    rows = [_row(e) for e in whole["sources"]]
    kinds = [{"source": e["source"], **{k: _flat(v) for k, v in c.items()}}
             for e in whole["sources"] for c in e["classifications"]]
    return {CATALOGUE_JSON: store.dumps_json(whole),
            CATALOGUE_CSV: store.dumps_table(rows, CSV_COLUMNS),
            CLASSIFICATIONS_CSV: store.dumps_table(kinds, CLASSIFICATION_COLUMNS)}
