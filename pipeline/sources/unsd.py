"""UN Statistics Division: SDG regions, M49 regions, LDC, LLDC and SIDS.

Two public endpoints. The SDG geographic-area tree gives the groupings, with
areas identified by their M49 number. The M49 list gives the ISO alpha-3 and
alpha-2 code for each number.

Six trees are read, each as its own classification. In the three regional
trees (SDG, continental, and the older MDG regions) a country belongs to
every region above it, so it gets one row per level below the world total.
In the three list trees (LDC, LLDC, SIDS) it gets one row for the list
itself and one for the sub-group of the list it sits in.

The seventh tree, "Custom groupings of data providers", is not read: the API
lists its groups (DAC members, WTO members, ILO regions and so on) by name
only, with no member countries under any of them.

The trees also hold areas that are not in the M49 country list: former
states, parts of countries, "other non-specified" areas. An area with no ISO
alpha-3 in the M49 list is left out, and the count of those is capped by
`max_unmapped` in sources.toml, so a break in the join between the two
endpoints holds the source instead of quietly emptying it.
"""
from __future__ import annotations

import json

from .. import http

AGENCY = "UNSD"

#: root name in the tree -> (aggregate_type_id, aggregate_type, is the root a
#: group?). The classification is named as the UN names its tree. The root of
#: a regional tree is the world total, which every country is in, so it is not
#: a group; the root of a list tree is the list.
TREES = {
    "World (total) by SDG regions": (
        "UNSD_SDG_REGION", "World (total) by SDG regions", False),
    "World (total) by continental regions": (
        "UNSD_M49_REGION", "World (total) by continental regions", False),
    "World (total) by MDG regions": (
        "UNSD_MDG_REGION", "World (total) by MDG regions", False),
    "Least Developed Countries (LDC)": ("UNSD_LDC", "Least Developed Countries (LDC)", True),
    "Land Locked Developing Countries (LLDC)": (
        "UNSD_LLDC", "Land Locked Developing Countries (LLDC)", True),
    "Small Island Developing States (SIDS)": (
        "UNSD_SIDS", "Small Island Developing States (SIDS)", True),
}


class JoinError(ValueError):
    """Too many tree areas have no ISO code in the M49 list."""


def m49(code) -> str:
    """An M49 number as the three-digit code the standard writes."""
    return f"{int(code):03d}"


def parse_m49(payload: bytes) -> dict[str, dict]:
    """M49 code -> the list entry, for entries that carry an ISO alpha-3."""
    entries = json.loads(payload)
    if not isinstance(entries, list):
        raise ValueError("UNSD: the M49 payload is not a list")
    return {m49(e["m49"]): e for e in entries
            if str(e.get("m49", "")).isdigit() and e.get("isoAlpha3")}


def parse(payload: bytes, countries: dict[str, dict], max_unmapped: int = 40) -> list[dict]:
    tree = json.loads(payload)
    if not isinstance(tree, list):
        raise ValueError("UNSD: the tree payload is not a list of roots")
    found = {root.get("geoAreaName") for root in tree}
    missing = sorted(set(TREES) - found)
    if missing:
        raise ValueError(f"UNSD: tree(s) not in the payload: {', '.join(missing)}")

    rows: dict[tuple, dict] = {}
    unmapped: set[str] = set()

    def walk(node: dict, above: list[dict], spec: tuple, root: dict) -> None:
        type_id, type_name, root_is_group = spec
        if node.get("type") == "Country":
            entry = countries.get(m49(node["geoAreaCode"]))
            if entry is None:
                unmapped.add(f"{m49(node['geoAreaCode'])} {node.get('geoAreaName', '')}".strip())
                return
            groups = ([root] if root_is_group else []) + above
            for group in groups:
                code = m49(group["geoAreaCode"])
                rows[(type_id, code, entry["isoAlpha3"])] = {
                    "source_agency": AGENCY,
                    "aggregate_type_id": type_id,
                    "aggregate_type": type_name,
                    "native_aggregate_code": code,
                    "native_aggregate_name": group.get("geoAreaName", ""),
                    "country_iso3": entry["isoAlpha3"],
                    "country_iso2": entry.get("isoAlpha2") or "",
                    "native_country_name": entry.get("nameEN") or node.get("geoAreaName", ""),
                }
            return
        for child in node.get("children") or []:
            # `above` holds the regions between the root and the country. The
            # root itself is the world total, which every country is in.
            walk(child, above + ([node] if node is not root else []), spec, root)

    for root in tree:
        spec = TREES.get(root.get("geoAreaName"))
        if spec:
            walk(root, [], spec, root)

    if len(unmapped) > max_unmapped:
        shown = "; ".join(sorted(unmapped)[:5])
        raise JoinError(
            f"UNSD: {len(unmapped)} tree areas have no ISO code in the M49 list, more than the "
            f"{max_unmapped} allowed (e.g. {shown})")
    return list(rows.values())


def fetch(config: dict, get=http.get) -> list[dict]:
    countries = parse_m49(get(config["m49_url"]))
    return parse(get(config["url"]), countries, int(config.get("max_unmapped", 40)))
