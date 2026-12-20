"""Offline tests for the World malaria report source.

Run from the repository root:  python -m unittest discover -s tests
"""
import datetime
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path
from unittest import mock
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline import http, names, validate  # noqa: E402
from pipeline.schema import sort_rows  # noqa: E402
from pipeline.sources import wmr  # noqa: E402

KNOWN = names.index(json.dumps([
    {"isoAlpha3": "AGO", "nameEN": "Angola"}, {"isoAlpha3": "SSD", "nameEN": "South Sudan"},
    {"isoAlpha3": "IDN", "nameEN": "Indonesia"},
    {"isoAlpha3": "LAO", "nameEN": "Lao People's Democratic Republic"},
]).encode())

MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"


def workbook(lines, shared=True):
    """A one-sheet .xlsx with one line of text per row, as the annex is laid out."""
    rows, strings = [], []
    for n, line in enumerate(lines, start=1):
        if shared:
            strings.append(line)
            cell = f'<c r="A{n}" t="s"><v>{len(strings) - 1}</v></c>'
        else:
            cell = f'<c r="A{n}" t="inlineStr"><is><t>{escape(line)}</t></is></c>'
        rows.append(f'<row r="{n}">{cell}</row>')
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as book:
        book.writestr("xl/worksheets/sheet1.xml",
                      f'<worksheet xmlns="{MAIN}"><sheetData>{"".join(rows)}</sheetData></worksheet>')
        if shared:
            items = "".join(f"<si><t>{escape(s)}</t></si>" for s in strings)
            book.writestr("xl/sharedStrings.xml", f'<sst xmlns="{MAIN}">{items}</sst>')
    return buffer.getvalue()


ANNEX = [
    "Annex 3 – A. Malaria endemic countries and areas1",
    "WHO AFRICAN REGION", "Angola", "South Sudan2",
    "WHO WESTERN PACIFIC REGION", "Indonesia3", "Lao People’s Democratic Republic ",
    "WHO: World Health Organization.",
    "1 In the World malaria report 2026, a country or area is considered endemic when ...",
]


class WorldMalariaReport(unittest.TestCase):
    def test_names_under_region_headings_become_one_membership_group(self):
        for shared in (True, False):
            rows = wmr.parse(workbook(ANNEX, shared), KNOWN, 2026)
            self.assertEqual([(r["native_country_name"], r["country_iso3"]) for r in rows],
                             [("Angola", "AGO"), ("South Sudan", "SSD"), ("Indonesia", "IDN"),
                              ("Lao People’s Democratic Republic", "LAO")])
            self.assertEqual({(r["native_aggregate_code"], r["native_aggregate_name"]) for r in rows},
                             {("ENDEMIC", "Malaria endemic countries and areas")})
            self.assertEqual(validate.structural(sort_rows(rows)), [])

    def test_a_sheet_that_is_not_the_annex_is_refused(self):
        with self.assertRaises(ValueError):
            wmr.parse(workbook(["Annex 3 – B. Certified malaria-free", "WHO AFRICAN REGION",
                                "Algeria"]), KNOWN, 2026)
        with self.assertRaises(ValueError):           # a name above any region heading
            wmr.parse(workbook([ANNEX[0], "Angola", "WHO AFRICAN REGION"]), KNOWN, 2026)

    def test_an_unknown_name_holds_the_source(self):
        rows = wmr.parse(workbook([ANNEX[0], "WHO AFRICAN REGION", "Atlantis"]), KNOWN, 2026)
        self.assertTrue(any("empty country_iso3" in p for p in validate.structural(sort_rows(rows))))

    def test_this_years_edition_first_then_last_years(self):
        asked, checks = [], []

        def get(url, valid=None):
            asked.append(url)
            checks.append(valid)
            if url == "m49://":
                return json.dumps([{"isoAlpha3": "AGO", "nameEN": "Angola"}]).encode()
            if "2027" in url:
                raise http.NotFound(f"{url} failed (HTTP 404)")
            return workbook([ANNEX[0], "WHO AFRICAN REGION", "Angola"])

        config = {"url": "wmr://wmr{edition}_annex_3a.xlsx", "m49_url": "m49://"}
        rows = wmr.fetch(config, get, datetime.date(2027, 1, 15))
        self.assertEqual([r["country_iso3"] for r in rows], ["AGO"])
        self.assertEqual(asked[1:], ["wmr://wmr2027_annex_3a.xlsx", "wmr://wmr2026_annex_3a.xlsx"])
        self.assertEqual(checks, [None, http.is_zip, http.is_zip])    # the annex must be a zip

        def nothing(url, valid=None):
            if url == "m49://":
                return b"[]"
            raise http.NotFound(url)
        with self.assertRaises(http.FetchError):
            wmr.fetch(config, nothing, datetime.date(2027, 1, 15))


    def test_a_page_in_place_of_the_annex_is_tried_again(self):
        """The real http.get: a web page first, then the workbook, as the host has answered."""
        answers = [json.dumps([{"isoAlpha3": "AGO", "nameEN": "Angola"}]).encode(),
                   b"<!DOCTYPE html><html><body>Please wait</body></html>",
                   workbook([ANNEX[0], "WHO AFRICAN REGION", "Angola"])]
        pauses = []

        def urlopen(request, timeout):
            return io.BytesIO(answers.pop(0))

        config = {"url": "https://wmr.example/wmr{edition}_annex_3a.xlsx",
                  "m49_url": "https://m49.example/"}
        with mock.patch.object(http.urllib.request, "urlopen", urlopen), \
                mock.patch.object(http.time, "sleep", pauses.append):
            rows = wmr.fetch(config, http.get, datetime.date(2026, 12, 20))
        self.assertEqual(([r["country_iso3"] for r in rows], pauses, answers), (["AGO"], [15], []))


if __name__ == "__main__":
    unittest.main()
