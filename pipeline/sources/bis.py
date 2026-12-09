"""BIS: the country groups of its international banking statistics.

The Bank for International Settlements publishes the groups as an SDMX
hierarchy: "Advanced economies", "Emerging market and developing economies",
offshore centres, and the regions beneath them. A country belongs to every
group above it, so it gets one row per level.

Two nodes are totals, not groups, and are declared in TOTALS: every country
sits under them.

The hierarchy identifies countries by ISO alpha-2 and gives groups a code and
no name. Group names come from the BIS codelist; ISO alpha-3 codes come from
the UN M49 list. The hierarchy also holds entries that are not countries
(international organisations, residual areas, former states). An entry with
no ISO alpha-3 in the M49 list is left out, and the count of those is capped
by `max_unmapped`, so a break in the join holds the source.

A GROUP WITH NO NAME IN THE CODELIST IS NOT INVENTED A NAME. Its rows carry an
empty label, which fails the checks and holds the source.
"""
from __future__ import annotations

import json
import re

from .. import http

AGENCY = "BIS"
TYPE_ID = "BIS_COUNTRY_GROUP"
TYPE_NAME = "BIS country groups (international banking statistics)"

#: Nodes every country sits under: "All countries", "Non-residents/Cross-border".
TOTALS = ("5J", "5Z")

CODE_IN_URN = re.compile(r"\)\.([A-Za-z0-9_]+)$")


class JoinError(ValueError):
    """Too many entries have no ISO code in the M49 list."""


def code_of(node: dict) -> str:
    found = CODE_IN_URN.search(node.get("code") or "")
    return found.group(1) if found else (node.get("id") or "")


def parse_labels(payload: bytes) -> dict[str, str]:
    """BIS code -> its English name, from the reference-area codelist."""
    document = json.loads(payload)
    labels = {}
    for codelist in document.get("data", {}).get("codelists", []):
        for code in codelist.get("codes", []):
            name = code.get("name")
            if not isinstance(name, str):
                name = (code.get("names") or {}).get("en", "")
            labels[code.get("id", "")] = " ".join((name or "").split())
    return labels


def iso2_to_country(m49_payload: bytes) -> dict[str, dict]:
    return {e["isoAlpha2"]: e for e in json.loads(m49_payload)
            if e.get("isoAlpha2") and e.get("isoAlpha3")}


def parse(payload: bytes, labels: dict[str, str], countries: dict[str, dict],
          max_unmapped: int = 60) -> list[dict]:
    document = json.loads(payload)
    lists = document.get("data", {}).get("hierarchicalCodelists") or []
    if not lists or not lists[0].get("hierarchies"):
        raise ValueError("BIS: the payload has no hierarchy")
    rows: dict[tuple, dict] = {}
    unmapped: set[str] = set()

    def walk(node: dict, above: list[str]) -> None:
        code = code_of(node)
        children = node.get("hierarchicalCodes") or []
        if children:
            for child in children:
                walk(child, above + ([code] if code not in TOTALS else []))
            return
        entry = countries.get(code)
        if entry is None:
            unmapped.add(code)
            return
        for group in above:
            rows[(group, entry["isoAlpha3"])] = {
                "source_agency": AGENCY,
                "aggregate_type_id": TYPE_ID,
                "aggregate_type": TYPE_NAME,
                "native_aggregate_code": group,
                "native_aggregate_name": labels.get(group, ""),
                "country_iso3": entry["isoAlpha3"],
                "country_iso2": code,
                "native_country_name": labels.get(code, ""),
            }

    for hierarchy in lists[0]["hierarchies"]:
        for top in hierarchy.get("hierarchicalCodes") or []:
            walk(top, [])
    if len(unmapped) > max_unmapped:
        raise JoinError(
            f"BIS: {len(unmapped)} entries have no ISO code in the M49 list, more than the "
            f"{max_unmapped} allowed (e.g. {', '.join(sorted(unmapped)[:8])})")
    return list(rows.values())


def fetch(config: dict, get=http.get) -> list[dict]:
    headers = {"Accept": "application/vnd.sdmx.structure+json;version=1.0.0"}
    labels = parse_labels(get(config["labels_url"], headers=headers))
    countries = iso2_to_country(get(config["m49_url"]))
    return parse(get(config["url"], headers=headers), labels, countries,
                 int(config.get("max_unmapped", 60)))
