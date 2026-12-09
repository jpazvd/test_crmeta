"""FAO: Low-Income Food-Deficit Countries, read from FAO's public list page.

FAO's statistics API does not answer an ordinary program, so this reads the
page FAO publishes for people instead. The page groups the countries under a
heading per continent; each country is a link.

Most links carry the country's ISO code in their address. A few point to a
country page without one, and for those the name is matched against the UN
M49 list. A NAME THAT MATCHES NOTHING IS NOT GUESSED: it produces a row with
no country code, which fails the checks and holds the source.
"""
from __future__ import annotations

import html
import json
import re

from .. import http
from .au import fold, text

AGENCY = "FAO"
TYPE_ID = "FAO_LIFDC"
TYPE_NAME = "Low Income Food Deficit Countries (LIFDCs)"
GROUP_CODE = "LIFDC"

CONTINENTS = ("Africa", "Americas", "Asia", "Europe", "Oceania")
BLOCK = re.compile(r"<h4[^>]*>\s*(%s)\s*</h4>(.*?)</div>" % "|".join(CONTINENTS), re.S | re.I)
LINK = re.compile(r"<a\b([^>]*)>(.*?)</a>", re.S | re.I)
ISO_IN_LINK = re.compile(r"[?&]iso3=([A-Za-z]{3})\b")


def names_to_iso3(m49_payload: bytes | None) -> dict[str, str]:
    """Folded English name -> ISO alpha-3, from the UN M49 list."""
    if not m49_payload:
        return {}
    return {fold(e.get("nameEN") or ""): e["isoAlpha3"]
            for e in json.loads(m49_payload) if e.get("isoAlpha3")}


def parse(payload: bytes, by_name: dict[str, str] | None = None) -> list[dict]:
    by_name = by_name or {}
    page = payload.decode("utf-8", errors="replace")
    rows = []
    for block in BLOCK.finditer(page):
        for attributes, label in LINK.findall(block.group(2)):
            name = text(label)
            if not name:
                continue
            in_link = ISO_IN_LINK.search(html.unescape(attributes))
            iso3 = in_link.group(1).upper() if in_link else by_name.get(fold(name), "")
            rows.append({
                "source_agency": AGENCY,
                "aggregate_type_id": TYPE_ID,
                "aggregate_type": TYPE_NAME,
                "native_aggregate_code": GROUP_CODE,
                "native_aggregate_name": TYPE_NAME,
                "country_iso3": iso3,
                "country_iso2": "",
                "native_country_name": name,
            })
    if not rows:
        raise ValueError("FAO: no country list found on the page")
    return rows


def fetch(config: dict, get=http.get) -> list[dict]:
    return parse(get(config["url"]), names_to_iso3(get(config["m49_url"])))
