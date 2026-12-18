"""Offline tests for WHO's Member States and Associate Members (xMart REFMART).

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
