"""Offline tests for WHO's regions, Member States and Associate Members (xMart REFMART).

Run from the repository root:  python -m unittest discover -s tests
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline import validate  # noqa: E402
from pipeline.schema import sort_rows  # noqa: E402
from pipeline.sources import who  # noqa: E402


def record(iso3, iso2, name, status, title):
    return {"CODE_ISO_3": iso3, "CODE_ISO_2": iso2, "NAME_SHORT_EN": name,
            "WHO_LEGAL_STATUS": status, "WHO_LEGAL_STATUS_TITLE": title}


RECORDS = [
    record("AFG", "AF", "Afghanistan", "M", "Member State"),
    record("CIV", "CI", "Côte d’Ivoire", "M", "Member State"),
    record("USA", "US", "United States of America", "M", "Member State"),
    record("PRI", "PR", "Puerto Rico", "A", "Associate Member"),
    record("TKL", "TK", "Tokelau", "A", "Associate Member"),
    record("ABW", "AW", "Aruba", "T", "Territory or Area"),
    record("LIE", "LI", "Liechtenstein", "N", "Not a Member State of WHO"),
]


def api(pages):
    """A stand-in for the API: url -> one OData page."""
    return lambda url: json.dumps(pages[url]).encode()


def group(m49, name, legacy, number, kind="WHO_REGION"):
    return {"GEO_CODE_M49": m49, "GROUP_TYPE_CODE": kind, "GROUP_NAME": name,
            "GROUP_LEGACY_CODE": legacy, "GROUP_CODE": number}


def country(m49, iso3, iso2, name):
    return {"GEO_M49_CODE": m49, "CODE_ISO_3": iso3, "CODE_ISO_2": iso2, "NAME_SHORT_EN": name}


GROUPS = [
    group("004", "Eastern Mediterranean", "EMR", "955"),
    group("360", "Western Pacific", "WPR", "960"),
    group("336", "Europe", "EUR", "956"),
    group("004", "Low income", "LIC", "911", kind="WB_INCOME"),
    group("004", "Southern Asia", "034", "34", kind="M49_SUBREGION"),
]
COUNTRIES = [
    country("004", "AFG", "AF", "Afghanistan"),
    country("360", "IDN", "ID", "Indonesia"),
    country("336", "VAT", "VA", "Holy See"),
]


class WhoRegions(unittest.TestCase):
    def test_each_area_gets_its_region_under_the_legacy_code(self):
        rows = who.parse_regions(GROUPS, COUNTRIES)
        self.assertEqual([(r["country_iso3"], r["country_iso2"], r["native_country_name"],
                           r["native_aggregate_code"], r["native_aggregate_name"]) for r in rows],
                         [("AFG", "AF", "Afghanistan", "EMR", "Eastern Mediterranean"),
                          ("IDN", "ID", "Indonesia", "WPR", "Western Pacific"),
                          ("VAT", "VA", "Holy See", "EUR", "Europe")])
        self.assertEqual({(r["aggregate_type_id"], r["aggregate_type"]) for r in rows},
                         {("WHO_REG_GLOBAL", "WHO regions")})
        self.assertEqual(validate.structural(sort_rows(rows)), [])

    def test_other_agencies_groupings_in_the_table_are_not_read(self):
        codes = {r["native_aggregate_code"] for r in who.parse_regions(GROUPS, COUNTRIES)}
        self.assertEqual(codes, {"EMR", "WPR", "EUR"})

    def test_a_table_with_no_regions_is_refused(self):
        with self.assertRaisesRegex(ValueError, "no WHO_REGION groups"):
            who.parse_regions([g for g in GROUPS if g["GROUP_TYPE_CODE"] != "WHO_REGION"], COUNTRIES)

    def test_a_region_with_no_legacy_code_is_refused(self):
        with self.assertRaisesRegex(ValueError, "region 960 .Western Pacific. has no legacy code"):
            who.parse_regions([dict(g, GROUP_LEGACY_CODE=None) if g["GROUP_CODE"] == "960" else g
                               for g in GROUPS], COUNTRIES)

    def test_an_area_with_no_m49_code_is_refused(self):
        with self.assertRaisesRegex(ValueError, "an area in region EUR has no M49 code"):
            who.parse_regions([dict(g, GEO_CODE_M49="") if g["GROUP_CODE"] == "956" else g
                               for g in GROUPS], COUNTRIES)

    def test_an_area_in_two_regions_is_refused(self):
        with self.assertRaisesRegex(ValueError, "area 360 is in two regions, WPR and SEAR"):
            who.parse_regions(GROUPS + [group("360", "South-East Asia", "SEAR", "959")], COUNTRIES)

    def test_an_area_missing_from_the_country_table_fails_the_checks(self):
        rows = who.parse_regions(GROUPS + [group("999", "Africa", "AFR", "953")], COUNTRIES)
        new = [r for r in rows if r["native_aggregate_code"] == "AFR"]
        self.assertEqual([(r["country_iso3"], r["native_country_name"]) for r in new], [("", "")])
        self.assertTrue(any("country_iso3" in p for p in validate.structural(sort_rows(rows))))

    def test_the_groups_table_names_an_area_the_country_table_leaves_unnamed(self):
        groups = [dict(g, GEO_NAME_SHORT="Holy See (the)") for g in GROUPS]
        unnamed = [dict(c, NAME_SHORT_EN="") if c["CODE_ISO_3"] == "VAT" else c for c in COUNTRIES]
        rows = who.parse_regions(groups, unnamed)
        self.assertEqual({r["native_country_name"] for r in rows if r["country_iso3"] == "VAT"},
                         {"Holy See (the)"})

    def test_both_tables_are_read_page_by_page(self):
        pages = {"x://groups": {"value": GROUPS[:2], "@odata.nextLink": "x://groups?page=2"},
                 "x://groups?page=2": {"value": GROUPS[2:]},
                 "x://countries": {"value": COUNTRIES}}
        rows = who.fetch({"url": "x://groups", "countries_url": "x://countries"}, get=api(pages))
        self.assertEqual([r["country_iso3"] for r in rows], ["AFG", "IDN", "VAT"])


class WhoMembership(unittest.TestCase):
    def test_member_states_are_status_m_with_their_codes_and_names(self):
        rows = who.parse_status(RECORDS, "M")
        self.assertEqual([(r["country_iso3"], r["country_iso2"], r["native_country_name"]) for r in rows],
                         [("AFG", "AF", "Afghanistan"), ("CIV", "CI", "Côte d’Ivoire"),
                          ("USA", "US", "United States of America")])
        self.assertEqual({(r["aggregate_type_id"], r["aggregate_type"], r["native_aggregate_code"],
                           r["native_aggregate_name"]) for r in rows},
                         {("WHO_MEMBERS", "WHO Member States", "M", "Member State")})
        self.assertEqual(validate.structural(sort_rows(rows)), [])

    def test_associate_members_are_status_a_under_whos_own_code_and_label(self):
        rows = who.parse_status(RECORDS, "A")
        self.assertEqual([r["country_iso3"] for r in rows], ["PRI", "TKL"])
        self.assertEqual({(r["aggregate_type_id"], r["aggregate_type"], r["native_aggregate_code"],
                           r["native_aggregate_name"]) for r in rows},
                         {("WHO_ASSOCIATE_MEMBERS", "WHO Associate Members", "A", "Associate Member")})

    def test_territories_and_non_members_are_in_neither(self):
        codes = {r["country_iso3"] for s in ("M", "A") for r in who.parse_status(RECORDS, s)}
        self.assertNotIn("ABW", codes)
        self.assertNotIn("LIE", codes)

    def test_a_code_with_another_label_is_refused(self):
        relabelled = RECORDS + [record("XXK", "XK", "Somewhere", "M", "Member (provisional)")]
        with self.assertRaisesRegex(ValueError, "status M is labelled"):
            who.parse_status(relabelled, "M")

    def test_records_without_a_legal_status_are_refused(self):
        with self.assertRaisesRegex(ValueError, "no WHO_LEGAL_STATUS"):
            who.parse_status([{"CODE_ISO_3": "AFG"}], "M")

    def test_a_status_nobody_has_gives_no_rows_for_the_checks_to_hold(self):
        rows = who.parse_status([r for r in RECORDS if r["WHO_LEGAL_STATUS"] != "A"], "A")
        self.assertEqual(rows, [])
        self.assertEqual(validate.structural(rows), ["the source returned no rows"])

    def test_every_page_of_the_table_is_read(self):
        pages = {"x://t": {"value": RECORDS[:4], "@odata.nextLink": "x://t?page=2"},
                 "x://t?page=2": {"value": RECORDS[4:]}}
        self.assertEqual(who.xmart_records("x://t", api(pages)), RECORDS)
        rows = who.fetch_associates({"url": "x://t"}, get=api(pages))
        self.assertEqual([r["country_iso3"] for r in rows], ["PRI", "TKL"])

    def test_next_page_links_that_loop_are_refused(self):
        pages = {"x://t": {"value": RECORDS[:1], "@odata.nextLink": "x://t"}}
        with self.assertRaisesRegex(ValueError, "loop"):
            who.xmart_records("x://t", api(pages))

    def test_a_payload_of_the_wrong_shape_is_refused(self):
        with self.assertRaisesRegex(ValueError, "no 'value' list"):
            who.xmart_records("x://t", api({"x://t": {"error": "down"}}))


if __name__ == "__main__":
    unittest.main()
