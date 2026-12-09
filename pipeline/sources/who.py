"""WHO: the six regions, from the Global Health Observatory country dimension.

Each country value names its parent region. A handful carry no parent at all;
they belong to no WHO region and produce no row.

The dimension also lists entities that no longer exist, under codes that are
not country codes. Those are named in FORMER and left out. The list is
declared, not inferred from the shape of the code, so a new odd code is not
dropped quietly: it fails the checks, the source is held, and a person looks.
"""
from __future__ import annotations

import json

from .. import http

AGENCY = "WHO"
TYPE_ID = "WHO_REG_GLOBAL"
TYPE_NAME = "WHO regions"

#: Entities WHO still lists that are not current countries.
FORMER = {
    "SDN736": "Sudan (former), the country before South Sudan's independence",
}


def parse(payload: bytes) -> list[dict]:
    document = json.loads(payload)
    values = document.get("value") if isinstance(document, dict) else None
    if not isinstance(values, list):
        raise ValueError("WHO: the payload has no 'value' list")
    rows = []
    for item in values:
        if item.get("ParentDimension") != "REGION" or not item.get("ParentCode"):
            continue
        if item.get("Code") in FORMER:
            continue
        rows.append({
            "source_agency": AGENCY,
            "aggregate_type_id": TYPE_ID,
            "aggregate_type": TYPE_NAME,
            "native_aggregate_code": item["ParentCode"],
            "native_aggregate_name": item.get("ParentTitle", ""),
            "country_iso3": item.get("Code", ""),
            "country_iso2": "",
            "native_country_name": item.get("Title", ""),
        })
    return rows


def fetch(config: dict, get=http.get) -> list[dict]:
    return parse(get(config["url"]))
