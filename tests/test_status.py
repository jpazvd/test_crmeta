"""Offline tests for the status card at the top of the README.

Run from the repository root:  python -m unittest discover -s tests
"""
import contextlib
import datetime
import io
import json
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline import cli, status, store  # noqa: E402

SVG_NS = "{http://www.w3.org/2000/svg}"
CHECKED = datetime.datetime(2026, 12, 21, 5, 24, 31, tzinfo=datetime.timezone.utc)


def row(agency, type_id, code, iso3):
    return {"source_agency": agency, "aggregate_type_id": type_id, "aggregate_type": type_id,
            "native_aggregate_code": code, "native_aggregate_name": code, "country_iso3": iso3,
            "country_iso2": "", "country_m49": "", "native_country_name": iso3}


ROWS = [row("WHO", "WHO_REGION", "AFR", "AGO"), row("WHO", "WHO_REGION", "AFR", "BEN"),
        row("WHO", "WHO_REGION", "EUR", "ALB"), row("WHO", "WHO_MEMBERS", "M", "AGO"),
        row("UNSD", "SDG_REGION", "SSA", "AGO"), row("UNSD", "SDG_REGION", "SSA", ""),
        row("UNSD", "LDC", "LDC", "BEN"),
        row("UNSD", "UNSD_REGION", "SSA", "AGO"),     # a code another classification uses too
        row("UNSD", "UNSD_REGION", "SEU", "ALB")]
CATALOGUE = {"sources": [
    {"source": "m49", "source_agency": "UNSD", "contacted_by": "API"},
    {"source": "who", "source_agency": "WHO", "contacted_by": "API"},
    {"source": "who_members", "source_agency": "WHO", "contacted_by": "API"},
    {"source": "unsd", "source_agency": "UNSD", "contacted_by": "other"},
    {"source": "unfpa", "source_agency": "UNFPA", "contacted_by": "static"},
]}


def data_dir(root: Path, alerts=None) -> Path:
    (root / "country_groupings.csv").write_bytes(store.dumps(ROWS))
    (root / "catalogue.json").write_bytes(store.dumps_json(CATALOGUE))
    # Not through store.dumps_json, which sorts: the card must not lean on the file's order.
    (root / "alerts.json").write_text(json.dumps(alerts or {}), encoding="utf-8")
    return root


def card(**changes) -> dict:
    base = {"schema_version": 1, "checked_at": "2026-12-21T05:24Z", "latest_release": "data-2026-12-20",
            "institutions": 25, "sources": 31, "sources_held": 0, "held": [], "classifications": 76,
            "groups": 336, "countries": 252, "rows": 10786,
            "contacted_by": {"API": 8, "HTML": 10, "static": 9, "other": 4}}
    return {**base, **changes}


def texts(svg_text: str) -> list[str]:
    """Every line of text on the card, as a reader sees it."""
    root = ET.fromstring(svg_text)
    return ["".join(t.itertext()) for t in root.iter(SVG_NS + "text")]


class Counts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_what_is_tracked_is_counted_from_the_published_files(self):
        s = status.status(data_dir(self.root), CHECKED, "data-2026-12-20")
        self.assertEqual(s, {
            "schema_version": 1, "checked_at": "2026-12-21T05:24Z", "latest_release": "data-2026-12-20",
            "institutions": 3,          # WHO, UNSD, UNFPA: the M49 list is a reference, not a source
            "sources": 4, "sources_held": 0, "held": [],
            "classifications": 5, "groups": 7,       # SSA twice: a group is its classification and code
            "countries": 3,             # an empty code is not a country
            "rows": 9,
            "contacted_by": {"API": 2, "static": 1, "other": 1}})

    def test_the_ways_of_contact_keep_the_order_the_summary_uses(self):
        s = status.status(data_dir(self.root), CHECKED)
        self.assertEqual(list(s["contacted_by"]), ["API", "static", "other"])

    def test_a_held_part_holds_its_source_once(self):
        alerts = {"who": {"since": "2026-12-20"}, "unsd:LDC": {"since": "2026-12-19"},
                  "unsd:SDG_REGION": {"since": "2026-12-18"}}
        s = status.status(data_dir(self.root, alerts), CHECKED)
        self.assertEqual(s["sources_held"], 2)
        self.assertEqual(s["held"], [{"part": "unsd:LDC", "since": "2026-12-19"},
                                     {"part": "unsd:SDG_REGION", "since": "2026-12-18"},
                                     {"part": "who", "since": "2026-12-20"}])

    def test_the_time_is_in_utc_to_the_minute(self):
        cet = datetime.timezone(datetime.timedelta(hours=1))
        s = status.status(data_dir(self.root), datetime.datetime(2026, 12, 21, 6, 24, 59, tzinfo=cet))
        self.assertEqual(s["checked_at"], "2026-12-21T05:24Z")

    def test_no_release_is_said_so(self):
        s = status.status(data_dir(self.root), CHECKED)
        self.assertEqual(s["latest_release"], "")
        self.assertIn("Latest check 21 Dec 2026, 05:24 UTCLatest release none yet", texts(status.svg(s)))


class Words(unittest.TestCase):
    def test_dates_have_fixed_month_names(self):
        self.assertEqual(status.day("2026-12-20"), "20 Dec 2026")
        self.assertEqual(status.day("2027-01-05"), "5 Jan 2027")
        self.assertEqual(status.day("soon"), "soon")
        self.assertEqual(status.when("2026-12-21T05:24Z"), "21 Dec 2026, 05:24 UTC")
        self.assertEqual(len(status.MONTHS), 12)

    def test_nothing_held(self):
        self.assertEqual(status.verdict(card()), "All 31 sources current")

    def test_one_hold_says_since_when(self):
        s = card(sources_held=1, held=[{"part": "wmr", "since": "2026-12-20"}])
        self.assertEqual(status.verdict(s), "1 of 31 sources held: wmr, since 20 Dec 2026")
        s = card(sources_held=1, held=[{"part": "wmr", "since": ""}])
        self.assertEqual(status.verdict(s), "1 of 31 sources held: wmr")

    def test_several_holds_name_three_and_count_the_rest(self):
        held = [{"part": p, "since": "2026-12-19"} for p in ("a", "b", "c")]
        self.assertEqual(status.verdict(card(sources_held=3, held=held)),
                         "3 of 31 sources held: a, b, c")
        held += [{"part": p, "since": "2026-12-19"} for p in ("d:X", "d:Y")]
        self.assertEqual(status.verdict(card(sources_held=4, held=held)),
                         "4 of 31 sources held: a, b, c and 2 more")


class Card(unittest.TestCase):
    def test_the_card_shows_every_figure(self):
        lines = texts(status.svg(card()))
        self.assertEqual(lines, [
            "Country groupings · daily refresh", status.SCHEDULE, "All 31 sources current",
            "Latest check 21 Dec 2026, 05:24 UTCLatest release data-2026-12-20",
            "25", "Institutions", "31", "Sources", "76", "Classifications", "336", "Groups",
            "252", "Countries and territories",
            "Contacted by API 8 · HTML 10 · static 9 · other 4", "10,786 rows in the table"])

    def test_the_card_drawn_from_status_json_is_the_same(self):
        s = card(contacted_by={"other": 4, "static": 9, "HTML": 10, "API": 8})     # as JSON sorts them
        self.assertEqual(status.svg(s), status.svg(card()))
        self.assertEqual(status.svg(json.loads(store.dumps_json(card()))), status.svg(card()))

    def test_big_figures_have_thousands_separators(self):
        self.assertIn("1,234", texts(status.svg(card(groups=1234))))

    def test_the_status_colour_comes_with_an_icon_and_its_words(self):
        good = ET.fromstring(status.svg(card()))
        held = ET.fromstring(status.svg(card(sources_held=1, held=[{"part": "wmr", "since": ""}])))
        self.assertEqual([c.get("fill") for c in good.iter(SVG_NS + "circle")], [status.GOOD])
        self.assertEqual(len(list(good.iter(SVG_NS + "path"))), 1)           # the tick
        self.assertEqual([c.get("fill") for c in held.iter(SVG_NS + "circle")], [status.WARNING])
        self.assertEqual(len(list(held.iter(SVG_NS + "path"))), 0)
        self.assertIn("!", texts(status.svg(card(sources_held=1, held=[{"part": "wmr", "since": ""}]))))

    def test_the_card_is_described_for_a_screen_reader(self):
        root = ET.fromstring(status.svg(card()))
        self.assertEqual(root.get("role"), "img")
        desc = root.find(SVG_NS + "desc").text
        for words in ("All 31 sources current", "21 Dec 2026, 05:24 UTC", "data-2026-12-20",
                      "Groups 336", "API 8", "10,786 rows"):
            self.assertIn(words, desc)

    def test_text_from_the_data_cannot_break_the_file(self):
        s = card(latest_release='a&b<c>"d', sources_held=1, held=[{"part": "x<y>&z", "since": ""}])
        lines = texts(status.svg(s))      # parses
        self.assertIn('Latest check 21 Dec 2026, 05:24 UTCLatest release a&b<c>"d', lines)
        self.assertIn("1 of 31 sources held: x<y>&z", lines)

    def test_the_same_status_gives_the_same_bytes(self):
        self.assertEqual(status.svg(card()), status.svg(card()))
        self.assertTrue(status.svg(card()).endswith("</svg>\n"))
        root = ET.fromstring(status.svg(card()))
        self.assertEqual((root.get("width"), root.get("height")), (str(status.WIDTH), str(status.HEIGHT)))


class Command(unittest.TestCase):
    def test_the_command_writes_both_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            data, out = data_dir(Path(tmp)), Path(tmp) / "build" / "status"
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                code = cli.main(["--data", str(data), "status", "--out", str(out),
                                 "--release", "data-2026-12-20"])
            self.assertIn("All 4 sources current", printed.getvalue())
            self.assertEqual(code, 0)
            written = json.loads((out / status.JSON).read_text(encoding="utf-8"))
            self.assertEqual(written["latest_release"], "data-2026-12-20")
            self.assertEqual(written["rows"], 9)
            self.assertEqual((out / status.SVG).read_bytes(), status.svg(written).encode("utf-8"))


class Workflow(unittest.TestCase):
    """The card's claims about the workflow hold in the workflow file."""

    def setUp(self):
        self.yml = (ROOT / ".github" / "workflows" / "daily.yml").read_text(encoding="utf-8")

    def test_the_card_states_the_schedule(self):
        minute, hour = re.search(r'cron: "(\d+) (\d+) \* \* \*"', self.yml).groups()
        self.assertEqual(status.SCHEDULE, f"Runs daily at {int(hour):02d}:{int(minute):02d} UTC")

    def test_the_card_is_published_after_the_alerts_and_before_the_red_step(self):
        steps = re.findall(r"- name: (.+)", self.yml)
        publish = steps.index("Publish the status card to the status branch")
        self.assertEqual(steps[publish - 1], "Open or close source alerts")
        self.assertEqual(steps[publish + 1], "Red on the day a hold starts")

    def test_only_a_full_run_replaces_the_status_branch(self):
        step = self.yml.split("- name: Publish the status card to the status branch")[1]
        step = step.split("- name:")[0]
        self.assertIn("if: ${{ !inputs.only }}", step)
        self.assertIn("python -m pipeline status --out build/status", step)
        self.assertIn('git push --force origin "$commit:refs/heads/status"', step)
        self.assertNotIn("-p ", step)                                    # one commit, no parent

    def test_the_readme_shows_the_badge_and_the_card(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("actions/workflows/daily.yml/badge.svg", readme)
        self.assertIn("raw.githubusercontent.com/jpazvd/test_crmeta/status/" + status.SVG, readme)


if __name__ == "__main__":
    unittest.main()
