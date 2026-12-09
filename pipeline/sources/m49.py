"""UN M49: the standard country list, used to stamp every row with codes.

This is a reference, not a grouping. One query per run returns every country
and area in the UN's "Standard Country or Area Codes for Statistical Use"
with its M49 number and ISO codes. The run keeps it at reference/m49.csv and
uses it to fill country_m49 on every source's rows, and country_iso2 where an
agency gives none.
"""
from __future__ import annotations

import json

from .. import http


def parse(payload: bytes) -> list[dict]:
    entries = json.loads(payload)
    if not isinstance(entries, list):
        raise ValueError("M49: the payload is not a list")
    rows = []
    for entry in entries:
        iso3 = (entry.get("isoAlpha3") or "").strip()
        code = str(entry.get("m49") or "").strip()
        if not iso3 or not code.isdigit():
            continue                  # a region, or an area with no ISO code
        rows.append({
            "country_iso3": iso3,
            "country_iso2": (entry.get("isoAlpha2") or "").strip(),
            "country_m49": f"{int(code):03d}",
            "name_en": " ".join((entry.get("nameEN") or "").split()),
        })
    return rows


def fetch(config: dict, get=http.get) -> list[dict]:
    return parse(get(config["url"]))
