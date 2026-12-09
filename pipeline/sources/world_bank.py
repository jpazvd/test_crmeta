"""World Bank: region, income level, lending type and administrative region.

One public endpoint lists every economy with all four classifications
attached. The same list also carries the Bank's own aggregates ("World",
"Low income"), marked by a region of "Aggregates"; those are not countries
and are left out.
"""
from __future__ import annotations

import json

from .. import http

AGENCY = "WORLD_BANK"

#: field in the payload -> (aggregate_type_id, aggregate_type)
CLASSIFICATIONS = {
    "region": ("WB_REG_GLOBAL", "Region"),
    "incomeLevel": ("WB_INCOME", "Income Level"),
    "lendingType": ("WB_LENDING", "Lending Type"),
    "adminregion": ("WB_ADMIN_REGION", "Administrative Region"),
}


def parse(payload: bytes) -> list[dict]:
    document = json.loads(payload)
    if not isinstance(document, list) or len(document) < 2 or not isinstance(document[1], list):
        raise ValueError("World Bank: the payload is not [metadata, records]")
    meta, records = document[0], document[1]
    if int(meta.get("pages", 1)) > 1:
        raise ValueError(f"World Bank: {meta.get('pages')} pages returned, only the first was read")
    rows = []
    for record in records:
        if (record.get("region") or {}).get("value", "").strip() == "Aggregates":
            continue
        for field, (type_id, type_name) in CLASSIFICATIONS.items():
            group = record.get(field) or {}
            code = (group.get("id") or "").strip()
            if not code:
                # High-income economies have no administrative region.
                continue
            rows.append({
                "source_agency": AGENCY,
                "aggregate_type_id": type_id,
                "aggregate_type": type_name,
                "native_aggregate_code": code,
                "native_aggregate_name": group.get("value", ""),
                "country_iso3": record.get("id", ""),
                "country_iso2": record.get("iso2Code", ""),
                "native_country_name": record.get("name", ""),
            })
    return rows


def fetch(config: dict, get=http.get) -> list[dict]:
    return parse(get(config["url"]))
