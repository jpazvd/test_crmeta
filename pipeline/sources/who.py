"""WHO: its six regions, and who its Member States and Associate Members are.

All of it comes from WHO's reference data API (xMart REFMART): the regions
from its table of current groups, membership from its country table.

REGIONS. The groups table holds the WHO_REGION groups, one row per country,
territory or area, with its M49 code. The country table gives that area's ISO
codes and name. The table also repeats other agencies' groupings (UNSD's, the
World Bank's); those are not read here, since each is read from its own
agency.

Until 18 Dec 2026 the regions came from the Global Health Observatory (GHO)
country dimension. The two agree on every area the GHO places in a region;
the reference data places 11 more (territories and areas such as Guernsey,
Western Sahara and the Holy See).

REGION CODES. A region keeps the code it has always had in this table, AFR,
AMR, EUR, EMR, SEAR or WPR, which the reference data gives as each region's
legacy code (and the GHO uses). Its current code there is a number, 953 to
960; it is not used, so that nothing matched on AFR or WPR breaks. A region
with no legacy code is refused.

NOTHING IS GUESSED. An area whose M49 code is not in the country table has no
ISO code: it fails the checks and the source is held. An area with no M49
code is refused, and so is an area in two regions, since WHO's regions divide
the world without overlap.
"""
from __future__ import annotations

import json

from .. import http

AGENCY = "WHO"
TYPE_ID = "WHO_REG_GLOBAL"
TYPE_NAME = "WHO regions"

#: GROUP_TYPE_CODE of the WHO regions in REF_GROUPS_CURRENT.
REGION_TYPE = "WHO_REGION"


def parse_regions(groups: list[dict], countries: list[dict]) -> list[dict]:
    """One row per area and its WHO region."""
    regions = [g for g in groups if g.get("GROUP_TYPE_CODE") == REGION_TYPE]
    if not regions:
        raise ValueError(f"WHO xMart: the groups table has no {REGION_TYPE} groups")
    by_m49 = {c.get("GEO_M49_CODE"): c for c in countries}
    placed: dict[str, str] = {}
    rows = []
    for group in regions:
        code = (group.get("GROUP_LEGACY_CODE") or "").strip()
        if not code:
            raise ValueError(f"WHO xMart: region {group.get('GROUP_CODE')} "
                             f"({group.get('GROUP_NAME')}) has no legacy code")
        m49 = (group.get("GEO_CODE_M49") or "").strip()
        if not m49:
            raise ValueError(f"WHO xMart: an area in region {code} has no M49 code")
        if placed.setdefault(m49, code) != code:
            raise ValueError(f"WHO xMart: area {m49} is in two regions, {placed[m49]} and {code}")
        country = by_m49.get(m49, {})
        rows.append({
            "source_agency": AGENCY,
            "aggregate_type_id": TYPE_ID,
            "aggregate_type": TYPE_NAME,
            "native_aggregate_code": code,
            "native_aggregate_name": group.get("GROUP_NAME") or "",
            "country_iso3": country.get("CODE_ISO_3") or "",
            "country_iso2": country.get("CODE_ISO_2") or "",
            "native_country_name": country.get("NAME_SHORT_EN") or group.get("GEO_NAME_SHORT") or "",
        })
    return rows


def fetch(config: dict, get=http.get) -> list[dict]:
    return parse_regions(xmart_records(config["url"], get),
                         xmart_records(config["countries_url"], get))


# ------------------------------------- Member States and Associate Members
# WHO's reference data API lists every country, territory and area WHO
# recognises, each with its legal status in WHO as a code and a label:
# M "Member State", A "Associate Member", and other codes for territories and
# areas that are neither. Each status read here is one classification, a
# membership indicator: a country has a row if it has that status.
#
# Each group is WHO's own: its code is the status code (M, A) and its name
# the label WHO gives it ("Member State", "Associate Member"). Until 18 Dec
# 2026 the groups were coded "Member States" and "Associate Members", names
# from WHO's countries page and Health Assembly resolutions, read before this
# API was found. The label that goes with each code is checked: if WHO ever
# gives a code another meaning, the source is held and a person looks.
#
# The United States is listed as a Member State while its withdrawal notice
# is pending before WHO's governing bodies; it stays while WHO lists it.

#: WHO's status code -> (its label in the API, aggregate_type_id, aggregate_type).
STATUS = {
    "M": ("Member State", "WHO_MEMBERS", "WHO Member States"),
    "A": ("Associate Member", "WHO_ASSOCIATE_MEMBERS", "WHO Associate Members"),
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
    label, type_id, type_name = STATUS[status]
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
        "native_aggregate_code": status,
        "native_aggregate_name": label,
        "country_iso3": r.get("CODE_ISO_3") or "",
        "country_iso2": r.get("CODE_ISO_2") or "",
        "native_country_name": r.get("NAME_SHORT_EN") or "",
    } for r in records if r.get("WHO_LEGAL_STATUS") == status]


def fetch_members(config: dict, get=http.get) -> list[dict]:
    return parse_status(xmart_records(config["url"], get), "M")


def fetch_associates(config: dict, get=http.get) -> list[dict]:
    return parse_status(xmart_records(config["url"], get), "A")
