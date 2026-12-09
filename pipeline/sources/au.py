"""African Union: its five regions, read from the member states web page.

There is no API. The page lists the member states in five tables, one per
region, each under the region's name. A table row gives the state's formal
name and a short name; the short name is matched to an ISO code through the
table declared below.

A NAME THAT IS NOT IN THE TABLE IS NOT GUESSED. It produces a row with no
country code, which fails the checks and holds the source, so a new member
or a respelling is seen by a person.

One judgement call, stated: the Sahrawi Republic is a member of the African
Union. ISO 3166 has no entry under that name; its code ESH is the entry for
Western Sahara, and that is the code used here.
"""
from __future__ import annotations

import html
import re
import unicodedata

from .. import http

AGENCY = "AU"
TYPE_ID = "AU_AFRICA"
TYPE_NAME = "African Union Regions"

REGIONS = ("Central Africa", "Eastern Africa", "Northern Africa", "Southern Africa",
           "Western Africa")

#: Short name on the page -> ISO alpha-3.
MEMBERS = {
    "Algeria": "DZA", "Angola": "AGO", "Benin": "BEN", "Botswana": "BWA",
    "Burkina Faso": "BFA", "Burundi": "BDI", "Cabo Verde": "CPV", "Cameroon": "CMR",
    "Central African Republic": "CAF", "Chad": "TCD", "Comoros": "COM",
    "Congo Republic": "COG", "Cote d'Ivoire": "CIV", "DR Congo": "COD", "Djibouti": "DJI",
    "Egypt": "EGY", "Equatorial Guinea": "GNQ", "Eritrea": "ERI", "Eswatini": "SWZ",
    "Ethiopia": "ETH", "Gabon": "GAB", "Gambia": "GMB", "Ghana": "GHA", "Guinea": "GIN",
    "Guinea-Bissau": "GNB", "Kenya": "KEN", "Lesotho": "LSO", "Liberia": "LBR",
    "Libya": "LBY", "Madagascar": "MDG", "Malawi": "MWI", "Mali": "MLI",
    "Mauritania": "MRT", "Mauritius": "MUS", "Morocco": "MAR", "Mozambique": "MOZ",
    "Namibia": "NAM", "Niger": "NER", "Nigeria": "NGA", "Rwanda": "RWA",
    "Sahrawi Republic": "ESH", "Sao Tome and Principe": "STP", "Senegal": "SEN",
    "Seychelles": "SYC", "Sierra Leone": "SLE", "Somalia": "SOM", "South Africa": "ZAF",
    "South Sudan": "SSD", "Sudan": "SDN", "Tanzania": "TZA", "Togo": "TGO",
    "Tunisia": "TUN", "Uganda": "UGA", "Zambia": "ZMB", "Zimbabwe": "ZWE",
}

TAG = re.compile(r"<[^>]+>")
TABLE = re.compile(r"<table.*?</table>", re.S | re.I)
ROW = re.compile(r"<tr.*?</tr>", re.S | re.I)
CELL = re.compile(r"<t[dh].*?</t[dh]>", re.S | re.I)


def fold(name: str) -> str:
    """Letters only, unaccented, lower case: how two spellings are compared."""
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z]", "", plain.lower())


_BY_FOLDED = {fold(name): code for name, code in MEMBERS.items()}


def text(fragment: str) -> str:
    return " ".join(html.unescape(TAG.sub(" ", fragment)).split())


def decode(payload: bytes) -> str:
    """The page says UTF-8 and has been served as Windows-1252; take either."""
    try:
        return payload.decode("utf-8")
    except UnicodeDecodeError:
        return payload.decode("cp1252", errors="replace")


def parse(payload: bytes) -> list[dict]:
    page = decode(payload)
    rows = []
    for table in TABLE.finditer(page):
        # The region is the last of the five names written before the table.
        before = text(page[max(0, table.start() - 600):table.start()])
        found = [(before.rfind(region), region) for region in REGIONS if region in before]
        if not found:
            continue
        region = max(found)[1]
        for row in ROW.findall(table.group(0))[1:]:
            cells = [text(cell) for cell in CELL.findall(row)]
            if len(cells) < 2 or not cells[1]:
                continue
            rows.append({
                "source_agency": AGENCY,
                "aggregate_type_id": TYPE_ID,
                "aggregate_type": TYPE_NAME,
                # The AU gives its regions a name and no code.
                "native_aggregate_code": region,
                "native_aggregate_name": region,
                "country_iso3": _BY_FOLDED.get(fold(cells[1]), ""),
                "country_iso2": "",
                "native_country_name": cells[0],
            })
    if not rows:
        raise ValueError("African Union: no member tables found on the page")
    return rows


def fetch(config: dict, get=http.get) -> list[dict]:
    return parse(get(config["url"]))
