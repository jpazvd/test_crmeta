"""A list kept by hand, for groupings a program cannot read from the agency:
a table in a report, a page that answers a program with a browser check.

Such a list lives in this repository as static/<name>.csv, in the same
columns every source uses, beside a static/<name>.md that says where it came
from and when it was last checked against its origin. It changes only when a
person changes it, through a pull request, where the diff can be read.

The country code is written in the file by the person who keeps it; nothing
is resolved from the name.

The source's table in sources.toml may state how many rows the list has
(`rows = 69`). A file with any other number is refused, so a line dropped or
doubled by accident in an edit holds the source instead of being published.
Whoever changes the list changes that number in the same pull request.

It still goes through every check a queried source does, and it is stamped
with M49 codes like the rest.
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

NEEDED = ("source_agency", "aggregate_type_id", "aggregate_type", "native_aggregate_code",
          "native_aggregate_name", "country_iso3", "native_country_name")


def parse(text: str, stated: int | None = None) -> list[dict]:
    records = list(csv.DictReader(text.splitlines()))
    if not records or any(column not in records[0] for column in NEEDED):
        raise ValueError("static list: the file does not have the expected columns")
    if stated is not None and len(records) != stated:
        raise ValueError(f"static list: sources.toml states {stated} rows and the file has "
                         f"{len(records)}")
    return [dict(r) for r in records]


def fetch(config: dict) -> list[dict]:
    path = ROOT / config["file"]
    stated = config.get("rows")
    return parse(path.read_text(encoding="utf-8"), None if stated is None else int(stated))
