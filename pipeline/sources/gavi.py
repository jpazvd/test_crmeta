"""Gavi, the Vaccine Alliance: the countries eligible for Gavi support.

Gavi has no member countries. It supports countries by national income, and
its eligibility policy page lists the countries eligible in the current year
under the phase each is in: initial self-financing, preparatory transition,
accelerated transition. The page states how many countries are eligible, and
the list read is held to that number.

Each phase is a group, named as Gavi names it; Gavi gives them no code, so
the name is the code. A country in none of them is not eligible: it is
either fully self-financing (formerly eligible) or never was. Countries in
Gavi's "catalytic phase" are defined by criteria, not listed, and are not
carried.

Names are resolved by pipeline/names.py, which never guesses.
"""
from __future__ import annotations

import html
import re

from .. import http, names

#: The phases, as headings on the page.
PHASES = ("Initial self-financing", "Preparatory transition phase",
          "Accelerated transition phase")
SECTION = re.compile(r"<h4>\s*(.*?)\s*</h4>\s*<ul>(.*?)</ul>", re.S | re.I)
ITEM = re.compile(r"<li>(.*?)</li>", re.S | re.I)
STATED = re.compile(r"(\d+) countries are eligible")


def text(fragment: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def parse(payload: bytes, known: dict[str, str]) -> list[dict]:
    page = payload.decode("utf-8", errors="replace")
    rows, seen = [], set()
    for heading, block in SECTION.findall(page):
        phase = text(heading)
        if phase not in PHASES:
            continue
        seen.add(phase)
        for item in ITEM.findall(block):
            name = text(item)
            rows.append({
                "source_agency": "GAVI",
                "aggregate_type_id": "GAVI_ELIGIBILITY",
                "aggregate_type": "Gavi eligibility and transition phase",
                "native_aggregate_code": phase,
                "native_aggregate_name": phase,
                "country_iso3": names.resolve(name, known),
                "country_iso2": "",
                "native_country_name": name,
            })
    missing = [p for p in PHASES if p not in seen]
    if missing:
        raise ValueError(f"Gavi: no list under the heading(s) {missing}")
    stated = STATED.search(text(page))
    if stated is None:
        raise ValueError("Gavi: the page no longer states how many countries are eligible")
    if int(stated.group(1)) != len(rows):
        raise ValueError(f"Gavi: the page says {stated.group(1)} countries are eligible and "
                         f"{len(rows)} were read")
    return rows


def fetch(config: dict, get=http.get) -> list[dict]:
    return parse(get(config["url"]), names.index(get(config["m49_url"])))


# ------------------------------------------------------ partner countries
#: A block of cards on the partner-countries page, one block per region.
REGION_BLOCK = re.compile(r'<div class="content-feed" data-categories="\d+" '
                          r'data-categories-name="([^"]+)">(.*?)</section>', re.S)
#: One card: a link to the country's page, with the country's name.
CARD = re.compile(r'<a href="/partner-countries/[^"]+">\s*<div class="feed__text[^"]*">\s*'
                  r'<p>(.*?)</p>', re.S)


def parse_partners(payload: bytes, known: dict[str, str]) -> list[dict]:
    """The partner-countries page: a block of country cards per region.

    Partner countries are those Gavi supports now or has supported: they
    include countries that have moved off Gavi support. Regions are Gavi's,
    named as the page names them. The page also embeds a table of every
    country in the world, which is not read: only the cards are.
    """
    page = payload.decode("utf-8", errors="replace")
    rows = []
    for region, block in REGION_BLOCK.findall(page):
        region = text(region)
        for card in CARD.findall(block):
            name = text(card)
            rows.append({
                "source_agency": "GAVI",
                "aggregate_type_id": "GAVI_PARTNER_COUNTRIES",
                "aggregate_type": "Gavi partner countries, by region",
                "native_aggregate_code": region,
                "native_aggregate_name": region,
                "country_iso3": names.resolve(name, known),
                "country_iso2": "",
                "native_country_name": name,
            })
    if not rows:
        raise ValueError("Gavi: no partner-country cards found on the page")
    return rows


def fetch_partners(config: dict, get=http.get) -> list[dict]:
    return parse_partners(get(config["url"]), names.index(get(config["m49_url"])))
