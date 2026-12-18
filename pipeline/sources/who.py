"""WHO: the six regions, and who its Member States and Associate Members are.

REGIONS come from the Global Health Observatory (GHO) country dimension.
Each country value names its parent region. A handful carry no parent at all;
they belong to no WHO region and produce no row.

MEMBERSHIP comes from WHO's reference data API (xMart REFMART), further down.
The GHO cannot give it: its 234 countries, territories and areas include 40
that are not Member States, with nothing to tell them apart.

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


# ------------------------------------- Member States and Associate Members
# WHO's reference data API lists every country, territory and area WHO
# recognises, each with its legal status in WHO as a code and a label:
# M "Member State", A "Associate Member", and other codes for territories and
# areas that are neither. Each status read here is one classification, a
# membership indicator: a country has a row if it has that status.
#
# The two classifications and their groups keep the codes and names they had
# when they were first published (from WHO's countries page and from Health
# Assembly resolutions), so the switch to this API moved no membership.
# WHO's own codes for them, M and A, are what is matched. The label that goes
# with each code is checked too: if WHO ever gives a code another meaning,
# the source is held and a person looks.
#
# The United States is listed as a Member State while its withdrawal notice
# is pending before WHO's governing bodies; it stays while WHO lists it.

#: WHO's status code -> (its label in the API, aggregate_type_id, aggregate_type, group).
STATUS = {
    "M": ("Member State", "WHO_MEMBERS", "WHO Member States", "Member States"),
    "A": ("Associate Member", "WHO_ASSOCIATE_MEMBERS", "WHO Associate Members",
          "Associate Members"),
}


def xmart_records(url: str, get=http.get) -> list[dict]:
    """Every record of an xMart table, following its next-page links."""
    records, seen = [], set()
    while url:
        if url in seen:
            raise ValueError(f"WHO xMart: the next-page links go round in a loop at {url}")
        seen.add(url)
        document = json.loads(get(url))
        values = document.get("value") if isinstance(document, dict) else None
        if not isinstance(values, list):
            raise ValueError("WHO xMart: the payload has no 'value' list")
        records += values
        url = document.get("@odata.nextLink")
    return records


def parse_status(records: list[dict], status: str) -> list[dict]:
    """The countries WHO gives one legal status, as one classification."""
    label, type_id, type_name, group = STATUS[status]
    if not any("WHO_LEGAL_STATUS" in r for r in records):
        raise ValueError("WHO xMart: the records carry no WHO_LEGAL_STATUS")
    titles = {r.get("WHO_LEGAL_STATUS_TITLE") for r in records if r.get("WHO_LEGAL_STATUS") == status}
    if titles and titles != {label}:
        raise ValueError(f"WHO xMart: status {status} is labelled {sorted(map(str, titles))}, "
                         f"not '{label}'")
    return [{
        "source_agency": AGENCY,
        "aggregate_type_id": type_id,
        "aggregate_type": type_name,
        "native_aggregate_code": group,
        "native_aggregate_name": group,
        "country_iso3": r.get("CODE_ISO_3") or "",
        "country_iso2": r.get("CODE_ISO_2") or "",
        "native_country_name": r.get("NAME_SHORT_EN") or "",
    } for r in records if r.get("WHO_LEGAL_STATUS") == status]


def fetch_members(config: dict, get=http.get) -> list[dict]:
    return parse_status(xmart_records(config["url"], get), "M")


def fetch_associates(config: dict, get=http.get) -> list[dict]:
    return parse_status(xmart_records(config["url"], get), "A")
