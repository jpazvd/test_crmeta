"""The one piece of SDMX-ML two sources share: names out of a codelist."""
from __future__ import annotations

import xml.etree.ElementTree as ET

XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"


def local(tag: str) -> str:
    """An element's tag without its namespace."""
    return tag.rsplit("}", 1)[-1]


def names(payload: bytes) -> dict[str, str]:
    """Code -> English name, from a codelist document."""
    found = {}
    for element in ET.fromstring(payload).iter():
        if local(element.tag) != "Code":
            continue
        for child in element:
            if local(child.tag) == "Name" and child.attrib.get(XML_LANG, "en") == "en":
                found[element.attrib.get("id", "")] = " ".join((child.text or "").split())
                break
    return found
