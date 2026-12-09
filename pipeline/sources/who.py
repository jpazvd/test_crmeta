"""WHO: the six regions, from the Global Health Observatory country dimension.

Each country value names its parent region. A handful carry no parent at all;
they belong to no WHO region and produce no row.

The dimension also lists entities that no longer exist, under codes that are
not country codes. Those are named in FORMER and left out. The list is
declared, not inferred from the shape of the code, so a new odd code is not
dropped quietly: it fails the checks, the source is held, and a person looks.
"""
from __future__ import annotations

import html
import json
import re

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


# --------------------------------------------------------- member states
# WHO's countries page lists its Member States, each as a link to
# /countries/<ISO alpha-3>, so the code is read from the link, not resolved
# from the name. The page states how many Member States there are, and the
# list read is held to that number. Associate Members are not on the page and
# are not carried.
#
# A name may carry a footnote mark ("United States of America *": its
# withdrawal notice is pending before WHO's governing bodies). The mark is
# dropped; the country stays, because WHO still lists it.
MEMBER_LINK = re.compile(r'<a href="/countries/([a-z]{3})">(.*?)</a>', re.S)
MEMBER_COUNT = re.compile(r"\((\d+) Member States\)")


def parse_members(payload: bytes) -> list[dict]:
    page = payload.decode("utf-8", errors="replace")
    stated = MEMBER_COUNT.search(page)
    if stated is None:
        raise ValueError("WHO: the countries page no longer states how many Member States there are")
    rows = {}
    for code, label in MEMBER_LINK.findall(page):
        name = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", label)).split()).rstrip(" *")
        rows[code.upper()] = {
            "source_agency": AGENCY,
            "aggregate_type_id": "WHO_MEMBERS",
            "aggregate_type": "WHO Member States",
            "native_aggregate_code": "Member States",
            "native_aggregate_name": "Member States",
            "country_iso3": code.upper(),
            "country_iso2": "",
            "native_country_name": name,
        }
    if int(stated.group(1)) != len(rows):
        raise ValueError(f"WHO: the countries page says {stated.group(1)} Member States and "
                         f"{len(rows)} were read")
    return list(rows.values())


def fetch_members(config: dict, get=http.get) -> list[dict]:
    return parse_members(get(config["url"]))
