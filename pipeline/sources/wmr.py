"""WHO World malaria report: the malaria-endemic countries and areas.

Each edition of the report publishes, as Annex 3A, the countries and areas it
counts as malaria-endemic ("at least one indigenous case since" a stated
year). The annex is a small spreadsheet at a fixed address that carries the
edition's year, so the fetcher tries this year's edition first and then last
year's: a report comes out in December, and until then last year's is
current.

The annex lists names under WHO-region headings. It is one membership
indicator: a row means the country is endemic in that edition. The WHO region
is not carried, since the WHO source already gives it.

The spreadsheet is read with the standard library: an .xlsx file is a zip of
XML parts. An answer that is not a whole zip file is tried again like a
server error (http.is_zip): the file's host has more than once answered with
something else, and served the file soon after.
"""
from __future__ import annotations

import datetime
import io
import re
import zipfile
from xml.etree import ElementTree

from .. import http, names

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
TITLE = "Malaria endemic countries and areas"
REGION = re.compile(r"^WHO .*REGION")
#: The first line below the list: the annex's abbreviations and footnotes.
END = re.compile(r"^(WHO:|\d+\s)")
#: A footnote mark glued to a name: "South Sudan2", "Indonesia3".
MARK = re.compile(r"\d+$")


def cells(payload: bytes) -> list[str]:
    """The first column's text, row by row, from the first worksheet."""
    book = zipfile.ZipFile(io.BytesIO(payload))
    shared = []
    if "xl/sharedStrings.xml" in book.namelist():
        root = ElementTree.fromstring(book.read("xl/sharedStrings.xml"))
        shared = ["".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t"))
                  for si in root.findall("m:si", NS)]
    sheet = ElementTree.fromstring(book.read("xl/worksheets/sheet1.xml"))
    out = []
    for row in sheet.iter(f"{{{NS['m']}}}row"):
        for cell in row.findall("m:c", NS):
            value = cell.find("m:v", NS)
            if cell.get("t") == "s" and value is not None:
                text = shared[int(value.text)]
            elif cell.get("t") == "inlineStr":
                text = "".join(t.text or "" for t in cell.iter(f"{{{NS['m']}}}t"))
            else:
                text = value.text if value is not None else ""
            if text and text.strip():
                out.append(" ".join(text.split()))
                break                      # the first filled cell of the row
    return out


def parse(payload: bytes, known: dict[str, str], edition: int) -> list[dict]:
    lines = cells(payload)
    if not lines or TITLE.lower() not in lines[0].lower():
        raise ValueError(f"World malaria report: Annex 3A does not open with '{TITLE}'")
    rows, in_region = [], False
    for line in lines[1:]:
        if END.match(line):
            break
        if REGION.match(line):
            in_region = True
            continue
        if not in_region:
            raise ValueError(f"World malaria report: '{line}' sits above the first region heading")
        name = MARK.sub("", line).strip()
        rows.append({
            "source_agency": "WHO",
            "aggregate_type_id": "WMR_ENDEMIC",
            "aggregate_type": "World malaria report: malaria-endemic countries and areas",
            "native_aggregate_code": "ENDEMIC",
            "native_aggregate_name": TITLE,
            "country_iso3": names.resolve(name.replace("’", "'"), known),
            "country_iso2": "",
            "native_country_name": name,
        })
    if not rows:
        raise ValueError(f"World malaria report {edition}: Annex 3A lists no countries")
    return rows


def fetch(config: dict, get=http.get, today: datetime.date | None = None) -> list[dict]:
    today = today or datetime.date.today()
    known = names.index(get(config["m49_url"]))
    for edition in (today.year, today.year - 1):
        try:
            payload = get(config["url"].format(edition=edition), valid=http.is_zip)
        except http.NotFound:
            continue
        return parse(payload, known, edition)
    raise http.FetchError("World malaria report: no Annex 3A found for this year or last")
