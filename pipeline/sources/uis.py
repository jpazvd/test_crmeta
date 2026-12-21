"""UNESCO Institute for Statistics: UIS regions and UNESCO's SIDS list.

UIS publishes its data as zip files in one folder per release, named by year
and month: .../bdds/202611/SCN-SDG.zip. The smallest of those files carries
the full region-to-country table, the same one the large files carry.

FINDING THE FOLDER. A folder exists only for a release month, and UIS has
gone nine months between releases. So the fetcher tries a list of months,
newest first: the months named by the UIS versions endpoint, then this month
and the twenty-four before it. Only "not found" moves on to an older month.
A timeout or a server error is not "no release here"; it raises, so an
outage can never be mistaken for an older release being current.

A WHOLE ZIP. The file is asked for with http.is_zip: an answer that is not a
whole zip, such as a web page or a cut-off file, is tried again like a server
error, as the malaria report's annex is. A missing folder is not affected: it
answers 404 (a short "WebContentNotFound" page, checked 21 December 2026),
which raises NotFound before the body is looked at, so the walk moves on at
once. A folder that never sends a whole zip is not "no release here" either:
it raises after the last try, so an older release is never read in its place.

WHICH GROUPS. The table also restates other agencies' groupings (World Bank,
UNICEF, SDG and more). Those belong to their own agencies. Only UNESCO's own
are kept, by a declared allow-list.
"""
from __future__ import annotations

import csv
import datetime
import io
import json
import zipfile

from .. import http

AGENCY = "UNESCO_UIS"

#: prefix of REGION_ID -> (aggregate_type_id, aggregate_type)
ALLOWED = {
    "UIS": ("unesco_uis_region", "UIS"),
    "UNESCO": ("unesco_uis_sids", "UNESCO"),
}

MONTHS_BACK = 24


def candidate_months(versions_payload: bytes | None, today: datetime.date) -> list[str]:
    """Release folders to try, newest first, without repeats."""
    months = set()
    if versions_payload:
        try:
            for item in json.loads(versions_payload):
                stamp = str(item.get("version", ""))[:6]
                if len(stamp) == 6 and stamp.isdigit():
                    months.add(stamp)
        except (ValueError, AttributeError, TypeError):
            pass                      # the walk back below still covers it
    year, month = today.year, today.month
    for _ in range(MONTHS_BACK + 1):
        months.add(f"{year}{month:02d}")
        month -= 1
        if month == 0:
            year, month = year - 1, 12
    ceiling = f"{today.year}{today.month:02d}"
    return sorted((m for m in months if m <= ceiling), reverse=True)


def parse(payload: bytes) -> list[dict]:
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        names = [n for n in archive.namelist() if n.upper().endswith("_REGION.CSV")]
        if len(names) != 1:
            raise ValueError(f"UIS: expected one *_REGION.csv in the zip, found {len(names)}")
        text = archive.read(names[0]).decode("utf-8-sig")
    records = list(csv.DictReader(io.StringIO(text)))
    needed = ("REGION_ID", "COUNTRY_ID", "COUNTRY_NAME_EN")
    if not records or any(column not in records[0] for column in needed):
        raise ValueError("UIS: the region table does not have the expected columns")
    rows = []
    for r in records:
        prefix, separator, group = r["REGION_ID"].partition(":")
        spec = ALLOWED.get(prefix.strip())
        if not separator or spec is None:
            continue
        group = group.strip()
        rows.append({
            "source_agency": AGENCY,
            "aggregate_type_id": spec[0],
            "aggregate_type": spec[1],
            # UIS gives these groups a name and no code, so the name is both.
            "native_aggregate_code": group,
            "native_aggregate_name": group,
            "country_iso3": r["COUNTRY_ID"],
            "country_iso2": "",
            "native_country_name": r["COUNTRY_NAME_EN"],
        })
    return rows


def fetch(config: dict, get=http.get, today: datetime.date | None = None) -> list[dict]:
    today = today or datetime.datetime.now(datetime.timezone.utc).date()
    try:
        versions = get(config["versions_url"])
    except http.FetchError:
        versions = None               # the folder walk does not depend on it
    for month in candidate_months(versions, today):
        try:
            return parse(get(config["url"].format(month=month), valid=http.is_zip))
        except http.NotFound:
            continue
    raise http.FetchError("UIS: no release folder found in the months tried")
