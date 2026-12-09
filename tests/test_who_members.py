"""Offline tests for the WHO Member States source.

Run from the repository root:  python -m unittest discover -s tests
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline import validate  # noqa: E402
from pipeline.schema import sort_rows  # noqa: E402
from pipeline.sources import who  # noqa: E402


def page(stated, members):
    links = "".join(f'<li><a href="/countries/{code}">{name}</a></li>' for code, name in members)
    return (f"<p>Members of WHO are grouped according to regional distribution "
            f"({stated} Member States).</p><a href=\"#letter-0\">A</a><ul>{links}</ul>").encode()


MEMBERS = [("afg", "Afghanistan"), ("civ", "C&ocirc;te d&rsquo;Ivoire"),
           ("usa", "United States of America *")]


class WhoMembers(unittest.TestCase):
    def test_codes_come_from_the_links_and_footnote_marks_are_dropped(self):
        rows = who.parse_members(page(3, MEMBERS))
        self.assertEqual([(r["country_iso3"], r["native_country_name"]) for r in rows],
                         [("AFG", "Afghanistan"), ("CIV", "Côte d’Ivoire"),
                          ("USA", "United States of America")])
        self.assertEqual({r["aggregate_type_id"] for r in rows}, {"WHO_MEMBERS"})
        self.assertEqual(validate.structural(sort_rows(rows)), [])

    def test_the_list_is_held_to_the_number_the_page_states(self):
        with self.assertRaises(ValueError):
            who.parse_members(page(4, MEMBERS))

    def test_a_page_that_states_no_count_is_refused(self):
        with self.assertRaises(ValueError):
            who.parse_members(b'<a href="/countries/afg">Afghanistan</a>')

    def test_letter_anchors_and_other_links_are_not_members(self):
        rows = who.parse_members(page(1, [("afg", "Afghanistan")]) +
                                 b'<a href="/countries/afg/news">News</a><a href="/countries">All</a>')
        self.assertEqual([r["country_iso3"] for r in rows], ["AFG"])


if __name__ == "__main__":
    unittest.main()
