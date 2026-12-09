"""UNICEF: reporting regions, programme regions and two Strategic Plan groups.

One public SDMX dataflow lists every membership as a row: the classification,
the group, the country. The dataflow gives codes only, so the two name
columns stay empty for groups and countries; the classification names are
declared here.
"""
from __future__ import annotations

import csv
import io

from .. import http

AGENCY = "UNICEF"

#: Classification id as the dataflow writes it -> a name for people.
TYPE_NAMES = {
    "UNICEF_REP_REG_GLOBAL": "Reporting Region",
    "UNICEF_PROG_REG_GLOBAL": "Programme Region",
    "UNICEF_SP_HIGHBURDEN": "UNICEF SP High burden",
    "UNICEF_SP_HUMANITARIAN": "UNICEF SP Humanitarian",
}

NEEDED = ("CLASSIFICATION_TYPE", "CODE_PARENT", "CODE_CHILD", "TIME_PERIOD", "OBS_VALUE")


def parse(payload: bytes) -> list[dict]:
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
            "native_aggregate_name": "",
            "country_iso3": r["CODE_CHILD"],
            "country_iso2": "",
            "native_country_name": "",
        })
    return rows


def fetch(config: dict, get=http.get) -> list[dict]:
    return parse(get(config["url"]))
