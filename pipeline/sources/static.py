"""A list kept by hand, for groupings no agency publishes in a form a program
can read: a table in a report, a list on a page that changes shape.

Such a list lives in this repository as static/<name>.csv, in the same
columns every source uses, beside a static/<name>.md that says where it came
from and when it was last checked against its origin. It changes only when a
person changes it, through a pull request, where the diff can be read.

It still goes through every check a queried source does, and it is stamped
with M49 codes like the rest.
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

NEEDED = ("source_agency", "aggregate_type_id", "aggregate_type", "native_aggregate_code",
          "native_aggregate_name", "country_iso3", "native_country_name")


def parse(text: str) -> list[dict]:
    records = list(csv.DictReader(text.splitlines()))
    if not records or any(column not in records[0] for column in NEEDED):
        raise ValueError("static list: the file does not have the expected columns")
    return [dict(r) for r in records]


def fetch(config: dict) -> list[dict]:
    path = ROOT / config["file"]
    return parse(path.read_text(encoding="utf-8"))
