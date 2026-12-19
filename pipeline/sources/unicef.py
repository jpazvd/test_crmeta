"""UNICEF: reporting regions, programme regions and two Strategic Plan groups.

Queried directly from UNICEF's data warehouse. One public SDMX dataflow,
UNICEF_REGIONS_CLASSIFICATION, lists every membership as a row: the
classification, the group, the country. It gives codes only, so names
come from a second query, the warehouse's own country codelist, which also
names the groups. The country names are optional, but the group names are
not: a group name is a required column, so if that query fails every row
lacks one and the source is held (unlike the OECD, which falls back to its
own name for the group).
"""
from __future__ import annotations

import csv
import io

from .. import http, sdmx

AGENCY = "UNICEF"

#: Classification id as the dataflow writes it -> a name for people.
TYPE_NAMES = {
    "UNICEF_REP_REG_GLOBAL": "Reporting Region",
    "UNICEF_PROG_REG_GLOBAL": "Programme Region",
    "UNICEF_SP_HIGHBURDEN": "UNICEF SP High burden",
    "UNICEF_SP_HUMANITARIAN": "UNICEF SP Humanitarian",
}

NEEDED = ("CLASSIFICATION_TYPE", "CODE_PARENT", "CODE_CHILD", "TIME_PERIOD", "OBS_VALUE")


def parse(payload: bytes, names: dict[str, str] | None = None) -> list[dict]:
    names = names or {}
    records = list(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))))
    if not records or any(column not in records[0] for column in NEEDED):
        raise ValueError("UNICEF: the payload is not the regions classification table")
    # A membership is an observation of 1. If the dataflow ever carries more
    # than one reference year for a classification, the latest one is current.
    latest: dict[str, str] = {}
    for r in records:
        kind = r["CLASSIFICATION_TYPE"]
        latest[kind] = max(latest.get(kind, ""), r["TIME_PERIOD"])
    rows = []
    for r in records:
        kind = r["CLASSIFICATION_TYPE"]
        if r["OBS_VALUE"].strip() != "1" or r["TIME_PERIOD"] != latest[kind]:
            continue
        rows.append({
            "source_agency": AGENCY,
            "aggregate_type_id": kind,
            # A classification nobody has named here keeps its id as its
            # name, so a new one shows up instead of being dropped.
            "aggregate_type": TYPE_NAMES.get(kind, kind),
            "native_aggregate_code": r["CODE_PARENT"],
            "native_aggregate_name": names.get(r["CODE_PARENT"], ""),
            "country_iso3": r["CODE_CHILD"],
            "country_iso2": "",
            "native_country_name": names.get(r["CODE_CHILD"], ""),
        })
    return rows


def fetch(config: dict, get=http.get) -> list[dict]:
    names = {}
    if config.get("names_url"):
        try:
            names = sdmx.names(get(config["names_url"]))
        except Exception:
            # Without the codelist the group names are empty too, so the
            # checks fail and the source is held: see the module docstring.
            names = {}
    return parse(get(config["url"]), names)
