"""OECD: the fragile contexts list, from the DAC recipients hierarchy.

The hierarchy is an SDMX hierarchical codelist. One node, FSCAC, is the list
of fragile contexts; its direct children are the members. Names come from a
second codelist and are optional: without them the rows still stand.
"""
from __future__ import annotations

import xml.etree.ElementTree as ET

from .. import http

AGENCY = "OECD"
TYPE_ID = "OECD_FRAGILEANY"
TYPE_NAME = "OECD Fragile Contexts"
NODE = "FSCAC"
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def parse_names(payload: bytes) -> dict[str, str]:
    """Code -> English name, from the area codelist."""
    names = {}
    for element in ET.fromstring(payload).iter():
        if _local(element.tag) != "Code":
            continue
        for child in element:
            if _local(child.tag) == "Name" and child.attrib.get(XML_LANG, "en") == "en":
                names[element.attrib.get("id", "")] = (child.text or "").strip()
                break
    return names


def parse(payload: bytes, names: dict[str, str] | None = None) -> list[dict]:
    names = names or {}
    node = None
    for element in ET.fromstring(payload).iter():
        if _local(element.tag) == "HierarchicalCode" and element.attrib.get("id") == NODE:
            node = element
            break
    if node is None:
        raise ValueError(f"OECD: the hierarchy has no {NODE} node")
    rows = []
    for child in node:
        if _local(child.tag) != "HierarchicalCode":
            continue
        code = child.attrib.get("id", "")
        rows.append({
            "source_agency": AGENCY,
            "aggregate_type_id": TYPE_ID,
            "aggregate_type": TYPE_NAME,
            "native_aggregate_code": NODE,
            "native_aggregate_name": names.get(NODE, TYPE_NAME),
            "country_iso3": code,
            "country_iso2": "",
            "native_country_name": names.get(code, ""),
        })
    return rows


def fetch(config: dict, get=http.get) -> list[dict]:
    names = {}
    if config.get("names_url"):
        try:
            names = parse_names(get(config["names_url"]))
        except Exception:
            # Names are a courtesy. Losing them must not hold the memberships;
            # the change shows as a diff in the name columns.
            names = {}
    return parse(get(config["url"]), names)
