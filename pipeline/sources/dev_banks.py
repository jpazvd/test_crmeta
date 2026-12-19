"""Development banks: who their members are, read from each bank's own site.

No bank offers its member list through an API. Each one here publishes it on
a public page that answers an ordinary request, and each is its own source,
so one bank's page changing shape holds that bank and no other.

Every bank is one classification. Where a bank sorts its members into kinds
(borrowing and non-borrowing, regional and non-regional), each kind is a
group, named as the bank names it. Where it does not, there is one group and
the row is a plain membership indicator. Banks give these groups a name and
no code, so the name is the code too.

Pages give country names, not codes. Names are resolved by pipeline/names.py,
which never guesses: an unknown spelling leaves the country code empty, the
checks fail, and the source is held.

A few shareholders are not countries (the European Union, the European
Investment Bank). They are declared in NOT_COUNTRIES and left out.

NOT HERE: the Asian Development Bank and the African Development Bank. Their
sites answer a program with a browser check instead of the page. Getting past
that would mean pretending to be a browser, which this pipeline does not do.
Their member lists are kept by hand instead, in static/adb.csv and
static/afdb.csv, each with a note of where it was read.
"""
from __future__ import annotations

import html
import re

from .. import http, names

#: Shareholders that are institutions, by the name the bank's page uses.
NOT_COUNTRIES = ("European Union", "European Investment Bank", "European Community")

TAG = re.compile(r"<[^>]+>")
SCRIPT = re.compile(r"<script.*?</script>|<style.*?</style>", re.S | re.I)


def text(fragment: str) -> str:
    return " ".join(html.unescape(TAG.sub(" ", fragment)).split())


def page(payload: bytes) -> str:
    return SCRIPT.sub(" ", payload.decode("utf-8", errors="replace"))


def rows_for(agency: str, type_id: str, type_name: str, group: str, members: list[str],
             known: dict[str, str]) -> list[dict]:
    """One row per member name, under one group of one bank."""
    out = []
    for name in members:
        name = " ".join(name.split())
        if not name or name in NOT_COUNTRIES:
            continue
        out.append({
            "source_agency": agency,
            "aggregate_type_id": type_id,
            "aggregate_type": type_name,
            "native_aggregate_code": group,
            "native_aggregate_name": group,
            "country_iso3": names.resolve(name, known),
            "country_iso2": "",
            "native_country_name": name,
        })
    return out


# ------------------------------------------------------------------- EBRD
EBRD_ITEM = re.compile(r'accordion-v2/item","dc:title":"(.*?)"')


def parse_ebrd(payload: bytes, known: dict[str, str]) -> list[dict]:
    """Shareholders, one expandable entry each on the shareholders page."""
    found = EBRD_ITEM.findall(html.unescape(payload.decode("utf-8", errors="replace")))
    members = list(dict.fromkeys(found))
    if not members:
        raise ValueError("EBRD: no shareholder entries found on the page")
    return rows_for("EBRD", "EBRD_MEMBERS", "EBRD shareholders", "Shareholders", members, known)


def fetch_ebrd(config: dict, get=http.get) -> list[dict]:
    return parse_ebrd(get(config["url"]), names.index(get(config["m49_url"])))


# -------------------------------------------------------------------- IDB
def names_in(sentence: str, known: dict[str, str]) -> list[str]:
    """The country names written in a sentence, in order.

    The IDB lists its members in running text. Each stretch between commas is
    tried whole; a stretch that begins with "and" or "the" is tried without
    it. "Trinidad and Tobago" is one stretch and stays whole.
    """
    found = []
    for piece in re.split(r"[,:;]", sentence):
        piece = piece.strip(" .")
        for candidate in (piece, re.sub(r"^(and|the|and the)\s+", "", piece, flags=re.I)):
            if candidate and names.resolve(candidate, known):
                found.append(candidate)
                break
    return found


def parse_idb(payload: bytes, group: str, marker: str, known: dict[str, str]) -> list[dict]:
    body = text(page(payload))
    start = body.find(marker)
    if start < 0:
        raise ValueError(f"IDB: the sentence beginning '{marker}' is not on the page")
    sentence = body[start + len(marker):].split(". ")[0]
    members = names_in(sentence, known)
    if not members:
        raise ValueError(f"IDB: no country names read after '{marker}'")
    return rows_for("IDB", "IDB_MEMBERS", "IDB member countries", group, members, known)


def fetch_idb(config: dict, get=http.get) -> list[dict]:
    known = names.index(get(config["m49_url"]))
    return (parse_idb(get(config["url"]), "Borrowing Member Countries",
                      "These countries include", known)
            + parse_idb(get(config["non_borrowing_url"]), "Non-Borrowing Member Countries",
                        "non-borrowing members include", known))


# -------------------------------------------------------------------- CDB
CDB_NAME = re.compile(r'field--taxonomy-term--name">(.*?)</div>', re.S)


def parse_cdb(payload: bytes, group: str, known: dict[str, str]) -> list[dict]:
    members = [text(m) for m in CDB_NAME.findall(page(payload))]
    if not members:
        raise ValueError(f"CDB: no members found on the {group} page")
    return rows_for("CDB", "CDB_MEMBERS", "Caribbean Development Bank members", group,
                    members, known)


def fetch_cdb(config: dict, get=http.get) -> list[dict]:
    known = names.index(get(config["m49_url"]))
    return (parse_cdb(get(config["url"]), "Borrowing Members", known)
            + parse_cdb(get(config["non_borrowing_url"]), "Non-Borrowing Members", known))


# ------------------------------------------------------------------- IsDB
TABLE = re.compile(r"<table.*?</table>", re.S | re.I)
ROW = re.compile(r"<tr.*?</tr>", re.S | re.I)
CELL = re.compile(r"<t[dh].*?</t[dh]>", re.S | re.I)


def parse_isdb(payload: bytes, known: dict[str, str]) -> list[dict]:
    """The member table: a Name column, then the capital subscribed."""
    for table in TABLE.findall(page(payload)):
        lines = [[text(c) for c in CELL.findall(r)] for r in ROW.findall(table)]
        if lines and "Name" in lines[0]:
            column = lines[0].index("Name")
            members = [line[column] for line in lines[1:] if len(line) > column]
            return rows_for("ISDB", "ISDB_MEMBERS", "Islamic Development Bank member countries",
                            "Member Countries", members, known)
    raise ValueError("IsDB: no member table with a Name column found on the page")


def fetch_isdb(config: dict, get=http.get) -> list[dict]:
    return parse_isdb(get(config["url"]), names.index(get(config["m49_url"])))


# -------------------------------------------------------------------- NDB
NDB_NAME = re.compile(r'country-simple-title[^"]*">(.*?)</div>', re.S)
HEADING = re.compile(r"<h[1-4][^>]*>(.*?)</h[1-4]>", re.S | re.I)

#: The sections of the members page. A prospective member has been admitted by
#: the Board and has not yet joined; it is kept apart, under the bank's own
#: heading, and is not a member.
NDB_SECTIONS = ("Founding Member Countries", "New Members", "Prospective Members")


def parse_ndb(payload: bytes, known: dict[str, str]) -> list[dict]:
    body = page(payload)
    headings = [(m.start(), text(m.group(1))) for m in HEADING.finditer(body)]
    out = []
    for card in NDB_NAME.finditer(body):
        above = [title for at, title in headings if at < card.start() and title]
        section = above[-1] if above else ""
        if section not in NDB_SECTIONS:
            raise ValueError(f"NDB: a member card sits under an unknown heading: '{section}'")
        out += rows_for("NDB", "NDB_MEMBERS", "New Development Bank members", section,
                        [text(card.group(1))], known)
    if not out:
        raise ValueError("NDB: no member cards found on the page")
    return out


def fetch_ndb(config: dict, get=http.get) -> list[dict]:
    return parse_ndb(get(config["url"]), names.index(get(config["m49_url"])))


# ------------------------------------------------------------------- AIIB
AIIB_LIST = re.compile(r"var\s+(\w+)\s*=\s*\[(.*?)\]", re.S)
AIIB_ENTRY = re.compile(r'"([^"]*)"')

#: The variable in AIIB's data file -> the kind of member, as AIIB names it.
AIIB_KINDS = {
    "regional_members": "Regional Members",
    "non_regional_members": "Non-Regional Members",
    "nonregional_members": "Non-Regional Members",
    "prospective_members": "Prospective Members",
}

#: Lines of the two tables that are sums, not members.
AIIB_TOTALS = ("Total Regional", "Total Non-Regional", "Grand Total")


def _aiib_names(kind: str, entry: str) -> list[str]:
    """The names in one entry of a list.

    In the two members lists an entry is one member, its name first and then
    its date, subscriptions and voting power. In the prospective list an
    entry is one row of the page's two-column table, "Regional" and
    "Non-regional", so every field is a name and either may be empty:
    "Lebanon|Bolivia", then "|Colombia".
    """
    fields = entry.split("|")
    return fields if kind == "Prospective Members" else fields[:1]


def parse_aiib(payload: bytes, known: dict[str, str]) -> list[dict]:
    """The lists behind the members page: members by kind, and prospective members."""
    script = payload.decode("utf-8", errors="replace")
    out, seen = [], set()
    for variable, block in AIIB_LIST.findall(script):
        kind = AIIB_KINDS.get(variable.lower())
        if kind is None:
            continue                  # not a list of members
        seen.add(kind)
        members = [name.strip() for entry in AIIB_ENTRY.findall(block)
                   for name in _aiib_names(kind, entry)]
        members = [m for m in members if m and m not in AIIB_TOTALS]
        out += rows_for("AIIB", "AIIB_MEMBERS", "Asian Infrastructure Investment Bank members",
                        kind, members, known)
    if not {"Regional Members", "Non-Regional Members"} <= seen:
        raise ValueError("AIIB: the regional and non-regional lists were not both found")
    return out


def fetch_aiib(config: dict, get=http.get) -> list[dict]:
    return parse_aiib(get(config["url"]), names.index(get(config["m49_url"])))


# ------------------------------------------------------- World Bank Group
#: Heading on the members page -> the institution's short name, used as code.
WBG_INSTITUTIONS = {
    "International Bank for Reconstruction and Development": "IBRD",
    "International Development Association (IDA)": "IDA",
    "International Finance Corporation (IFC)": "IFC",
    "Multilateral Investment Guarantee Agency (MIGA)": "MIGA",
    "International Centre for Settlement of Investment Disputes (ICSID)": "ICSID",
}
WBG_CELL = re.compile(r"<td.*?</td>", re.S | re.I)
WBG_HEADER = "Country / Date of Membership"
#: The date a cell ends with. The page writes it loosely: "Jul 14, 1955",
#: "Sept 23, 2011", "May 21,2022", "May 14 2016".
WBG_DATE = re.compile(r"[\s,]*[A-Za-z]{3,9}\.?\s+\d{1,2}\s*,?\s*\d{2,4}\s*$")
WBG_STATED = re.compile(r"(\d+)\s+countries")


def parse_wbg(payload: bytes, known: dict[str, str]) -> list[dict]:
    """Five tables, one per institution; each cell is "Country , date joined".

    The country is the cell without the date it ends with. Above each table
    the page states how many countries it lists, and the table is held to
    that number. A cell whose date is not recognised keeps its whole text as
    the name, which then resolves to no country and holds the source.
    """
    body = page(payload)
    out = []
    for heading, code in WBG_INSTITUTIONS.items():
        at = body.find(heading)
        table = TABLE.search(body, at) if at >= 0 else None
        if table is None:
            raise ValueError(f"World Bank Group: no member table found for {code}")
        members = []
        for cell in WBG_CELL.findall(table.group(0)):
            entry = text(cell)
            if entry and entry != WBG_HEADER:
                members.append(WBG_DATE.sub("", entry).strip(" ,"))
        if not members:
            raise ValueError(f"World Bank Group: the {code} table has no members")
        stated = WBG_STATED.search(text(body[at:table.start()]))
        if stated and int(stated.group(1)) != len(members):
            raise ValueError(f"World Bank Group: the page says {stated.group(1)} countries for "
                             f"{code} and {len(members)} were read")
        for row in rows_for("WORLD_BANK", "WBG_MEMBERS", "World Bank Group member countries",
                            code, members, known):
            row["native_aggregate_name"] = heading
            out.append(row)
    return out


def fetch_wbg(config: dict, get=http.get) -> list[dict]:
    return parse_wbg(get(config["url"]), names.index(get(config["m49_url"])))
