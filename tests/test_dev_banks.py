"""Offline tests for country-name resolution and the development-bank pages.

Run from the repository root:  python -m unittest discover -s tests
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline import names, validate  # noqa: E402
from pipeline.schema import sort_rows  # noqa: E402
from pipeline.sources import dev_banks  # noqa: E402

M49 = json.dumps([
    {"isoAlpha3": iso3, "nameEN": name} for iso3, name in [
        ("AFG", "Afghanistan"), ("BHS", "Bahamas"), ("BOL", "Bolivia (Plurinational State of)"),
        ("BRA", "Brazil"), ("CHN", "China"), ("COD", "Democratic Republic of the Congo"),
        ("COG", "Congo"), ("CIV", "Côte d’Ivoire"), ("DMA", "Dominica"),
        ("DOM", "Dominican Republic"), ("EGY", "Egypt"), ("GIN", "Guinea"),
        ("GNB", "Guinea-Bissau"), ("IRN", "Iran (Islamic Republic of)"), ("JPN", "Japan"),
        ("KOR", "Republic of Korea"), ("LCA", "Saint Lucia"), ("NER", "Niger"),
        ("NGA", "Nigeria"), ("PRK", "Democratic People's Republic of Korea"),
        ("SAU", "Saudi Arabia"), ("TTO", "Trinidad and Tobago"), ("TUR", "Türkiye"),
        ("USA", "United States of America"),
        ("GBR", "United Kingdom of Great Britain and Northern Ireland"),
    ]]).encode()
KNOWN = names.index(M49)


def iso(name):
    return names.resolve(name, KNOWN)


class Names(unittest.TestCase):
    def test_standard_names_and_the_part_before_a_bracket(self):
        self.assertEqual([iso("Brazil"), iso("Iran"), iso("Bolivia (Plurinational State of)")],
                         ["BRA", "IRN", "BOL"])

    def test_a_declared_formal_opening_is_dropped(self):
        self.assertEqual([iso("Kingdom of Saudi Arabia"), iso("Islamic Republic of Iran"),
                          iso("People's Republic of China"), iso("Arab Republic of Egypt"),
                          iso("Republic of the Niger")],
                         ["SAU", "IRN", "CHN", "EGY", "NER"])

    def test_the_two_congos_are_never_confused(self):
        self.assertEqual(iso("Democratic Republic of the Congo"), "COD")
        self.assertEqual(iso("Democratic Republic of Congo"), "COD")
        self.assertEqual(iso("Congo, Democratic Republic of"), "COD")
        self.assertEqual(iso("Republic of Congo"), "COG")
        self.assertEqual(iso("Congo, Republic of"), "COG")
        self.assertEqual(iso("Congo"), "COG")

    def test_the_two_koreas_are_never_confused(self):
        self.assertEqual(iso("Republic of Korea"), "KOR")
        self.assertEqual(iso("Korea, Republic of"), "KOR")
        self.assertEqual(iso("the Republic of Korea"), "KOR")
        self.assertEqual(iso("Democratic People's Republic of Korea"), "PRK")
        self.assertEqual(iso("Korea, Democratic People's Republic of"), "PRK")

    def test_a_longer_name_never_resolves_to_a_shorter_one(self):
        self.assertEqual([iso("Dominica"), iso("Dominican Republic")], ["DMA", "DOM"])
        self.assertEqual([iso("Guinea"), iso("Guinea-Bissau")], ["GIN", "GNB"])
        self.assertEqual([iso("Niger"), iso("Nigeria")], ["NER", "NGA"])

    def test_the_comma_form_needs_a_formal_tail(self):
        self.assertEqual([iso("Egypt, Arab Republic of"), iso("Bahamas, The")], ["EGY", "BHS"])
        self.assertEqual(iso("Egypt, Lower"), "")

    def test_spellings_agencies_use(self):
        self.assertEqual([iso("St. Lucia"), iso("Côte d'Ivoire"), iso("Turkey"),
                          iso("United States"), iso("the United Kingdom"), iso("Kosovo")],
                         ["LCA", "CIV", "TUR", "USA", "GBR", "XKX"])

    def test_an_unknown_name_resolves_to_nothing(self):
        self.assertEqual([iso("Atlantis"), iso("Republic of Atlantis"), iso(""), iso("Grand Total")],
                         ["", "", "", ""])


class Banks(unittest.TestCase):
    def pairs(self, rows):
        return sorted((r["native_aggregate_code"], r["country_iso3"]) for r in rows)

    def test_ebrd_reads_shareholders_and_leaves_out_institutions(self):
        page = ('x accordion-v2/item&quot;,&quot;dc:title&quot;:&quot;Japan&quot;} '
                'y accordion-v2/item&quot;,&quot;dc:title&quot;:&quot;European Union&quot;} '
                'z accordion-v2/item&quot;,&quot;dc:title&quot;:&quot;Japan&quot;} '
                'w accordion-v2/item&quot;,&quot;dc:title&quot;:&quot;United States of America&quot;}'
                ).encode()
        rows = dev_banks.parse_ebrd(page, KNOWN)
        self.assertEqual(self.pairs(rows), [("Shareholders", "JPN"), ("Shareholders", "USA")])
        self.assertEqual({r["native_aggregate_name"] for r in rows}, {"Shareholders"})

    def test_idb_reads_names_out_of_a_sentence(self):
        page = (b"<p>Intro. These countries include: Brazil, the Bahamas, Trinidad and Tobago, "
                b"the Dominican Republic, and Bolivia. Learn more about capital.</p>")
        rows = dev_banks.parse_idb(page, "Borrowing Member Countries", "These countries include", KNOWN)
        self.assertEqual(sorted(r["country_iso3"] for r in rows), ["BHS", "BOL", "BRA", "DOM", "TTO"])
        with self.assertRaises(ValueError):
            dev_banks.parse_idb(b"<p>Nothing here.</p>", "x", "These countries include", KNOWN)

    def test_cdb_reads_the_member_cards(self):
        page = (b'<div class="field--wrap field--taxonomy-term field--taxonomy-term--dropdown '
                b'field--taxonomy-term--name">Brazil</div>'
                b'<div class="x field--taxonomy-term--name">China</div>')
        self.assertEqual(self.pairs(dev_banks.parse_cdb(page, "Non-Borrowing Members", KNOWN)),
                         [("Non-Borrowing Members", "BRA"), ("Non-Borrowing Members", "CHN")])

    def test_isdb_reads_the_name_column_of_formal_names(self):
        page = (b"<table><tr><th></th><th>Name</th><th>Capital</th></tr>"
                b"<tr><td></td><td>Kingdom of Saudi Arabia</td><td>15bn</td></tr>"
                b"<tr><td></td><td>Islamic Republic of Iran</td><td>5bn</td></tr></table>")
        self.assertEqual(sorted(r["country_iso3"] for r in dev_banks.parse_isdb(page, KNOWN)),
                         ["IRN", "SAU"])

    def test_ndb_keeps_prospective_members_apart_and_refuses_an_unknown_section(self):
        card = '<div class="country-simple-title text-large-bold">%s</div>'
        page = ("<h2>Founding Member Countries</h2>" + card % "Brazil" + card % "China"
                + "<h2>Prospective Members</h2>" + card % "Egypt").encode()
        self.assertEqual(self.pairs(dev_banks.parse_ndb(page, KNOWN)),
                         [("Founding Member Countries", "BRA"), ("Founding Member Countries", "CHN"),
                          ("Prospective Members", "EGY")])
        with self.assertRaises(ValueError):
            dev_banks.parse_ndb(("<h2>Something Else</h2>" + card % "Brazil").encode(), KNOWN)

    def test_aiib_reads_both_lists_and_drops_the_totals(self):
        script = ('var regional_members = ["Afghanistan| Oct 13, 2017| 86.6", "China| Dec 25, 2015| 1",'
                  ' "Total Regional| | 99"]; '
                  'var nonregional_members = ["Brazil| Nov 2, 2020| 5", "Total Non-Regional| | 5",'
                  ' "Grand Total| | 104"]; var update_date = ["x"];').encode()
        self.assertEqual(self.pairs(dev_banks.parse_aiib(script, KNOWN)),
                         [("Non-Regional Members", "BRA"), ("Regional Members", "AFG"),
                          ("Regional Members", "CHN")])
        with self.assertRaises(ValueError):
            dev_banks.parse_aiib(b'var regional_members = ["China| x| 1"];', KNOWN)

    def test_aiib_reads_both_columns_of_the_prospective_table(self):
        # AIIB's file: one row per line of a two-column table, regional then non-regional,
        # with the regional cell empty once its column runs out.
        script = ('var regional_members = ["China| Dec 25, 2015| 1"]; '
                  'var nonregional_members = ["Brazil| Nov 2, 2020| 5"]; '
                  'var prospective_members = ["Egypt|Bolivia", "|Nigeria", "|Dominica", ];').encode()
        self.assertEqual(self.pairs(dev_banks.parse_aiib(script, KNOWN)),
                         [("Non-Regional Members", "BRA"), ("Prospective Members", "BOL"),
                          ("Prospective Members", "DMA"), ("Prospective Members", "EGY"),
                          ("Prospective Members", "NGA"), ("Regional Members", "CHN")])

    def wbg_page(self, ida_stated):
        def table(cells):
            return "<table><tr><td>Country / Date of Membership</td></tr>" + "".join(
                f"<tr><td>{c}</td></tr>" for c in cells) + "</table>"
        parts = []
        for heading in dev_banks.WBG_INSTITUTIONS:
            if "IDA" in heading:
                parts.append(f"<h3>{heading}</h3><p>{ida_stated} countries</p>" + table(
                    ["Korea, Republic of, Mar 16, 1964", "Congo, Democratic Republic of , Sep 28, 1963",
                     "Japan , Sept 23, 2011", "Brazil , May 21,2022"]))
            else:
                parts.append(f"<h3>{heading}</h3><p>1 countries</p>" + table(["Japan , Aug 13, 1952"]))
        return "".join(parts).encode()

    def test_wbg_reads_five_tables_and_strips_dates_written_loosely(self):
        rows = dev_banks.parse_wbg(self.wbg_page(4), KNOWN)
        ida = sorted(r["country_iso3"] for r in rows if r["native_aggregate_code"] == "IDA")
        self.assertEqual(ida, ["BRA", "COD", "JPN", "KOR"])
        self.assertEqual({r["native_aggregate_code"] for r in rows},
                         {"IBRD", "IDA", "IFC", "MIGA", "ICSID"})
        self.assertEqual({r["native_aggregate_name"] for r in rows if r["native_aggregate_code"] == "IDA"},
                         {"International Development Association (IDA)"})

    def test_wbg_is_held_to_the_count_the_page_states(self):
        with self.assertRaises(ValueError):
            dev_banks.parse_wbg(self.wbg_page(5), KNOWN)

    def test_an_unknown_name_on_a_bank_page_fails_the_checks(self):
        page = b'<div class="x field--taxonomy-term--name">Atlantis</div>'
        rows = sort_rows(dev_banks.parse_cdb(page, "Borrowing Members", KNOWN))
        self.assertTrue(any("empty country_iso3" in p for p in validate.structural(rows)))


if __name__ == "__main__":
    unittest.main()
