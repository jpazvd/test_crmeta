"""Offline tests for the Gavi eligibility source.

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
from pipeline.sources import gavi  # noqa: E402

KNOWN = names.index(json.dumps([
    {"isoAlpha3": "AFG", "nameEN": "Afghanistan"}, {"isoAlpha3": "TZA", "nameEN": "United Republic of Tanzania"},
    {"isoAlpha3": "GHA", "nameEN": "Ghana"},
]).encode())


def page(stated=3, phases=gavi.PHASES, members=(("Afghanistan",), ("UR Tanzania",), ("Ghana",))):
    sections = "".join(f"<h4>{p}</h4><ul>{''.join(f'<li>{m}</li>' for m in ms)}</ul>"
                       for p, ms in zip(phases, members))
    return (f"<p>In 2026, {stated} countries are eligible to apply for new vaccine support from "
            f"Gavi:</p>{sections}<h4>Other</h4><ul><li>Not a phase</li></ul>").encode()


class Gavi(unittest.TestCase):
    def test_each_phase_is_a_group(self):
        rows = gavi.parse(page(), KNOWN)
        self.assertEqual([(r["native_aggregate_code"], r["country_iso3"]) for r in rows],
                         [("Initial self-financing", "AFG"), ("Preparatory transition phase", "TZA"),
                          ("Accelerated transition phase", "GHA")])
        self.assertEqual(validate.structural(sort_rows(rows)), [])

    def test_the_list_is_held_to_the_number_the_page_states(self):
        with self.assertRaises(ValueError):
            gavi.parse(page(stated=4), KNOWN)

    def test_a_missing_phase_heading_is_refused(self):
        with self.assertRaises(ValueError):
            gavi.parse(page(stated=2, phases=gavi.PHASES[:2]), KNOWN)

    def test_an_unknown_name_holds_the_source(self):
        rows = gavi.parse(page(members=(("Atlantis",), ("UR Tanzania",), ("Ghana",))), KNOWN)
        self.assertTrue(any("empty country_iso3" in p for p in validate.structural(sort_rows(rows))))


def partners_page(regions):
    blocks = []
    for n, (region, countries) in enumerate(regions.items()):
        cards = "".join(f'<div class="feed"><a href="/partner-countries/x/{c.lower()}">'
                        f'<div class="feed__text js-feed__text"><p>{c}</p></div></a></div>'
                        for c in countries)
        blocks.append(f'<section><div class="content-feed" data-categories="{n}" '
                      f'data-categories-name="{region}">{cards}</div></section>')
    table = '{"name":"Algeria","alpha3":"DZA"},{"name":"Angola","alpha3":"AGO"}'
    return (f"<script>var countries=[{table}];</script>{''.join(blocks)}").encode()


class GaviPartners(unittest.TestCase):
    def test_cards_become_rows_under_their_region(self):
        rows = gavi.parse_partners(partners_page({"Africa": ["Ghana", "Tanzania, UR"],
                                                  "Eastern Mediterranean": ["Afghanistan"]}), KNOWN)
        self.assertEqual([(r["native_aggregate_code"], r["country_iso3"]) for r in rows],
                         [("Africa", "GHA"), ("Africa", "TZA"), ("Eastern Mediterranean", "AFG")])
        self.assertEqual(validate.structural(sort_rows(rows)), [])

    def test_the_embedded_table_of_all_countries_is_not_read(self):
        rows = gavi.parse_partners(partners_page({"Africa": ["Ghana"]}), KNOWN)
        self.assertEqual([r["native_country_name"] for r in rows], ["Ghana"])

    def test_a_page_with_no_cards_is_refused(self):
        with self.assertRaises(ValueError):
            gavi.parse_partners(partners_page({}), KNOWN)

    def test_the_two_congos_stay_apart(self):
        known = names.index(json.dumps([
            {"isoAlpha3": "COG", "nameEN": "Congo"},
            {"isoAlpha3": "COD", "nameEN": "Democratic Republic of the Congo"}]).encode())
        self.assertEqual([names.resolve("Congo", known), names.resolve("Congo, DR", known)],
                         ["COG", "COD"])


if __name__ == "__main__":
    unittest.main()
