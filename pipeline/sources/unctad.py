"""UNCTAD: the economic, regional and membership groups of UNCTADstat.

UNCTAD publishes one file that lists, for each of its groups, every economy
in it: development status (developing, developed) and its regional splits,
LDCs, LLDCs, SIDS, and the membership of bodies it reports on, such as the
OECD, the G20, the G-77, the European Union, BRICS and MERCOSUR. It is a file
at a fixed address, not an API.

Each row pairs a group (code and label) with one member (M49 code and label).
The member's ISO codes come from the UN M49 list. A member with no ISO
alpha-3 there (a residual such as "World n.e.s.", a former state) is left
out, and the count of those is capped by `max_unmapped`.

The group "World" is the total, which every economy is in, and is not kept.
"""
from __future__ import annotations

import csv
import io
import json

from .. import http

AGENCY = "UNCTAD"
TYPE_ID = "UNCTAD_GROUP"
TYPE_NAME = "UNCTADstat economic, regional and membership groups"

#: The total. Every economy is in it.
WORLD = "0000"

NEEDED = ("Parent_Code", "Parent_Label", "Child_Code", "Child_Label")


class JoinError(ValueError):
    """Too many members have no ISO code in the M49 list."""


def decode(payload: bytes) -> str:
    """The file has been served as Windows-1252; take UTF-8 when it is."""
    try:
        return payload.decode("utf-8-sig")
    except UnicodeDecodeError:
        return payload.decode("cp1252", errors="replace")


def m49_to_country(m49_payload: bytes) -> dict[str, dict]:
    return {f"{int(e['m49']):03d}": e for e in json.loads(m49_payload)
            if str(e.get("m49", "")).isdigit() and e.get("isoAlpha3")}


def parse(payload: bytes, countries: dict[str, dict], max_unmapped: int = 60) -> list[dict]:
    records = list(csv.DictReader(io.StringIO(decode(payload))))
    if not records or any(column not in records[0] for column in NEEDED):
        raise ValueError("UNCTAD: the file does not have the expected columns")
    rows: dict[tuple, dict] = {}
    unmapped: set[str] = set()
    for r in records:
        group = r["Parent_Code"].strip()
        if group == WORLD:
            continue
        child = r["Child_Code"].strip()
        entry = countries.get(child) if child.isdigit() else None
        if entry is None:
            unmapped.add(f"{child} {r['Child_Label'].strip()}")
            continue
        rows[(group, entry["isoAlpha3"])] = {
            "source_agency": AGENCY,
            "aggregate_type_id": TYPE_ID,
            "aggregate_type": TYPE_NAME,
            "native_aggregate_code": group,
            "native_aggregate_name": r["Parent_Label"],
            "country_iso3": entry["isoAlpha3"],
            "country_iso2": entry.get("isoAlpha2") or "",
            "native_country_name": r["Child_Label"],
        }
    if len(unmapped) > max_unmapped:
        raise JoinError(
            f"UNCTAD: {len(unmapped)} members have no ISO code in the M49 list, more than the "
            f"{max_unmapped} allowed (e.g. {'; '.join(sorted(unmapped)[:5])})")
    return list(rows.values())


def fetch(config: dict, get=http.get) -> list[dict]:
    return parse(get(config["url"]), m49_to_country(get(config["m49_url"])),
                 int(config.get("max_unmapped", 60)))
