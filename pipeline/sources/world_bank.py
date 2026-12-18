"""World Bank: region, income level, lending type and administrative region.

One public endpoint lists every economy with all four classifications
attached. The same list also carries the Bank's own aggregates ("World",
"Low income"), marked by a region of "Aggregates"; those are not countries
and are left out.

ANALYTICAL GROUPS. The API also keeps groups that are not one of those four
classifications, such as FCV, "Fragility, Conflict, and Violence (FCV)
situations", HPC, "Heavily indebted poor countries (HIPC)", and OED, "OECD
members". Each is asked for by its code and answers with its member
economies. Which ones are read is declared in sources.toml (`groups`).

EACH GROUP IS A MEMBERSHIP INDICATOR. It becomes its own classification,
WB_<code>, holding one group: an economy has a row if it is a member and no
row if it is not. Nothing else is implied by the row.

A group the API has no label for is refused, and so is one that answers with
no members: every classification here has a code, a label and at least one
member, or the source is held.

LENDING STATUS is one of the four classifications above, WB_LENDING: IBRD,
Blend, IDA or Not classified, for every economy.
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


def parse_group_labels(payload: bytes) -> dict[str, str]:
    """Group code -> the API's label for it, from the region list."""
    document = json.loads(payload)
    if not isinstance(document, list) or len(document) < 2 or not isinstance(document[1], list):
        raise ValueError("World Bank: the group list is not [metadata, records]")
    return {(r.get("code") or "").strip(): " ".join((r.get("name") or "").split())
            for r in document[1]}


def parse_group(payload: bytes, code: str, label: str) -> list[dict]:
    """The members of one analytical group."""
    if not label:
        raise ValueError(f"World Bank: the API has no label for group {code}")
    document = json.loads(payload)
    if not isinstance(document, list) or len(document) < 2 or not isinstance(document[1], list):
        raise ValueError(f"World Bank: group {code} did not answer with [metadata, records]")
    if int(document[0].get("pages", 1)) > 1:
        raise ValueError(f"World Bank: group {code} came back in several pages")
    if not document[1]:
        raise ValueError(f"World Bank: group {code} answered with no members")
    return [{
        "source_agency": AGENCY,
        "aggregate_type_id": f"WB_{code}",
        "aggregate_type": label,
        "native_aggregate_code": code,
        "native_aggregate_name": label,
        "country_iso3": record.get("id", ""),
        "country_iso2": record.get("iso2Code", ""),
        "native_country_name": record.get("name", ""),
    } for record in document[1]]


#: Groups asked for at once. The API answers most group queries in a second,
#: but on 18 Dec 2026 some took a minute or more, and EMU answered only on
#: its third attempt, after 152 seconds. Asked one after another that day,
#: the groups had not finished after four minutes. Asked six at a time, the
#: source takes about as long as its slowest group.
WORKERS = 6


def fetch(config: dict, get=http.get) -> list[dict]:
    rows = parse(get(config["url"]))
    groups = config.get("groups") or []
    if groups:
        labels = parse_group_labels(get(config["groups_list_url"]))
        payloads = http.get_all([config["groups_url"].format(code=code) for code in groups],
                                get=get, workers=WORKERS)
        for code, payload in zip(groups, payloads):
            rows += parse_group(payload, code, labels.get(code, ""))
    return rows
