"""Offline tests for the wide table: one row per country, its columns and values the codebook's.

Run from the repository root:  python -m unittest discover -s tests
"""
import csv
import io
import random
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline import codebook, run as run_module, store, wide  # noqa: E402


def row(type_id, code, iso3, name=None, country=None, iso2="", m49=""):
    return {"source_agency": "X", "aggregate_type_id": type_id, "aggregate_type": "The groups",
            "native_aggregate_code": code, "native_aggregate_name": name or code,
            "country_iso3": iso3, "country_iso2": iso2, "country_m49": m49,
            "native_country_name": country or iso3}


def m49_row(iso3, iso2, m49, name):
    return {"country_iso3": iso3, "country_iso2": iso2, "country_m49": m49, "name_en": name}


def build(published, m49=()):
    entries, _ = codebook.codebook({}, published)
    return wide.table(published, entries, list(m49))


def by_country(rows):
    return {r["country_iso3"]: r for r in rows}


def filled(rows, columns):
    """Every filled cell of the groups' columns, as (country, column, value)."""
    own = len(codebook.IDENTIFIERS)
    return sorted((r["country_iso3"], c, r[c]) for r in rows for c in columns[own:] if r[c])


class Table(unittest.TestCase):
    def test_one_column_holds_the_code_and_a_column_per_group_holds_1(self):
        columns, rows = build({"x": [row("INCOME", "Low income", "AFG"),
                                     row("INCOME", "High income", "CHE"),
                                     row("REGION", "Asia", "AFG"), row("REGION", "Asia", "CHE"),
                                     row("REGION", "Europe", "CHE")]})
        self.assertEqual(columns, codebook.IDENTIFIERS + ("INCOME", "REGION_ASIA", "REGION_EUROPE"))
        self.assertEqual(filled(rows, columns), [
            ("AFG", "INCOME", "LOW_INCOME"), ("AFG", "REGION_ASIA", "1"),
            ("CHE", "INCOME", "HIGH_INCOME"), ("CHE", "REGION_ASIA", "1"),
            ("CHE", "REGION_EUROPE", "1")])
        self.assertEqual(by_country(rows)["AFG"]["REGION_EUROPE"], "")     # not in the group

    def test_every_m49_country_has_a_row_and_so_has_every_other_published_code(self):
        columns, rows = build({"x": [row("T", "A", "XKX", country="Kosovo"),
                                     row("T", "A", "NER")]},
                              [m49_row("NER", "NE", "562", "Niger"),
                               m49_row("ABW", "AW", "533", "Aruba")])
        self.assertEqual([r["country_iso3"] for r in rows], ["ABW", "NER", "XKX"])
        self.assertEqual(by_country(rows)["ABW"]["T"], "")            # in no group: still a row
        self.assertEqual(filled(rows, columns), [("NER", "T", "A"), ("XKX", "T", "A")])

    def test_the_m49_list_gives_a_listed_countrys_own_columns(self):
        _, rows = build({"x": [row("T", "A", "NAM", country="Namibia, Republic of", iso2="")]},
                        [m49_row("NAM", "NA", "516", "Namibia")])
        self.assertEqual({c: rows[0][c] for c in codebook.IDENTIFIERS},
                         {"country_iso3": "NAM", "country_iso2": "NA", "country_m49": "516",
                          "country_name": "Namibia"})

    def test_a_code_the_m49_list_lacks_takes_what_the_rows_give_most(self):
        published = {"a": [row("T", "A", "XKX", country="Kosovo", iso2="XK"),
                           row("U", "B", "XKX", country="Kosovo (UNSCR 1244)")],
                     "b": [row("T", "A", "XKX", country="Kosovo"),
                           row("T", "A", "TWN", country="Taipei,China"),
                           row("U", "B", "TWN", country="Chinese Taipei")]}
        _, rows = build(published, [m49_row("NER", "NE", "562", "Niger")])
        own = {r["country_iso3"]: tuple(r[c] for c in codebook.IDENTIFIERS[1:]) for r in rows}
        self.assertEqual(own["XKX"], ("XK", "", "Kosovo"))           # 2 against 1; empty skipped
        self.assertEqual(own["TWN"], ("", "", "Chinese Taipei"))     # a tie: the first in order

    def test_most_given(self):
        self.assertEqual(wide.most_given(["b", "a", "b", ""]), "b")
        self.assertEqual(wide.most_given(["b", "a"]), "a")
        self.assertEqual(wide.most_given(["", ""]), "")
        self.assertEqual(wide.most_given([]), "")

    def test_without_an_m49_list_the_rows_are_the_published_codes(self):
        _, rows = build({"x": [row("T", "A", "NER", country="Niger", iso2="NE", m49="562")]})
        self.assertEqual([tuple(r[c] for c in codebook.IDENTIFIERS) for r in rows],
                         [("NER", "NE", "562", "Niger")])

    def test_the_columns_are_the_countrys_own_then_the_codebooks_in_its_order(self):
        published = {"b": [row("A", "X", "NER")],
                     "a": [row("Y", "B", "NER"), row("Y", "A", "NER"), row("X", "C", "EGY")]}
        entries, _ = codebook.codebook({}, published)
        columns, _ = wide.table(published, entries, [])
        self.assertEqual(columns, codebook.IDENTIFIERS + tuple(dict.fromkeys(
            e["column"] for e in entries)))
        self.assertEqual(columns[len(codebook.IDENTIFIERS):], ("X", "Y_A", "Y_B", "A"))  # by source

    def test_the_same_rows_in_any_order_give_the_same_bytes(self):
        published = {"a": [row("T", c, iso3) for c in ("A", "B") for iso3 in ("NER", "EGY")],
                     "b": [row("U", "C", "NER"), row("U", "D", "EGY", country="Egypt")]}
        m49 = [m49_row("EGY", "EG", "818", "Egypt"), m49_row("NER", "NE", "562", "Niger")]
        entries, _ = codebook.codebook({}, published)
        first = wide.dumps(published, entries, m49)
        shuffle = random.Random(7)
        for _ in range(5):
            mixed = {s: shuffle.sample(rows, len(rows)) for s, rows in
                     shuffle.sample(list(published.items()), len(published))}
            self.assertEqual(wide.dumps(mixed, codebook.codebook({}, mixed)[0],
                                        shuffle.sample(m49, len(m49))), first)


class LongAndWide(unittest.TestCase):
    """Every row of the long table is a filled cell of the wide one, and every filled cell a row."""

    def test_the_wide_table_gives_back_the_long_one(self):
        published = {
            "a": [row("INCOME", "Low income", "AFG"), row("INCOME", "High income", "CHE"),
                  row("ab", "A", "NER"), row("in", "NA", "NER")],
            "b": [row("AB", "B", "NER"), row("AB", "B", "AFG"),       # ab and AB: one name
                  row("R", "Asia", "AFG"), row("R", "Asia", "CHE"), row("R", "West", "CHE"),
                  row("R", "", "XKX"), row("R", "!", "XKX"),          # codes with no letter
                  row("country_name", "A", "AFG")],                   # one of the table's own
        }
        entries, _ = codebook.codebook({}, published)
        columns, rows = wide.table(published, entries, [m49_row("ABW", "AW", "533", "Aruba")])
        back = set()
        for r in rows:
            for c in columns[len(codebook.IDENTIFIERS):]:
                if r[c]:
                    (entry,) = [e for e in entries if e["column"] == c and e["value"] == r[c]]
                    back.add((entry["source"], entry["aggregate_type_id"],
                              entry["native_aggregate_code"], r["country_iso3"]))
        self.assertEqual(back, {(s, r["aggregate_type_id"], r["native_aggregate_code"],
                                 r["country_iso3"]) for s, rs in published.items() for r in rs})
        self.assertEqual(len({c.lower() for c in columns}), len(columns))
        self.assertEqual(columns[:len(codebook.IDENTIFIERS)], codebook.IDENTIFIERS)


class Refused(unittest.TestCase):
    """A codebook that does not fit the rows stops the table; codebook.codebook() always fits."""

    def setUp(self):
        self.published = {"x": [row("T", "A", "NER"), row("T", "B", "EGY")]}
        self.entries, _ = codebook.codebook({}, self.published)

    def test_a_group_the_codebook_lacks(self):
        with self.assertRaisesRegex(ValueError, "does not have the published group"):
            wide.table(self.published, self.entries[:1], [])

    def test_two_values_for_one_cell(self):
        published = {"x": self.published["x"] + [row("T", "B", "NER")]}   # NER in A and B
        with self.assertRaisesRegex(ValueError, "NER has two values for the column T"):
            wide.table(published, self.entries, [])

    def test_two_owners_of_one_column(self):
        other = [dict(e, source="y") for e in self.entries]
        published = {**self.published, "y": self.published["x"]}
        with self.assertRaisesRegex(ValueError, "two classifications or groups one column"):
            wide.table(published, self.entries + other, [])
        lower = [dict(e, column="t") for e in other]
        with self.assertRaisesRegex(ValueError, "two classifications or groups one column"):
            wide.table(published, self.entries + lower, [])

    def test_a_column_of_the_tables_own(self):
        entries = [dict(e, column="Country_Name") for e in self.entries]
        with self.assertRaisesRegex(ValueError, "one of the wide table's own"):
            wide.table(self.published, entries, [])


class File(unittest.TestCase):
    def test_the_countrys_own_columns_are_pinned(self):
        """A client reads them by name: they may never be renamed, removed or moved."""
        self.assertEqual(codebook.IDENTIFIERS,
                         ("country_iso3", "country_iso2", "country_m49", "country_name"))
        self.assertEqual(wide.WIDE, "country_groupings_wide.csv")

    def test_the_file_is_utf8_with_lf_and_every_value_text(self):
        published = {"x": [row("T", "002", "NAM"), row("T", "002", "CIV")]}
        entries, _ = codebook.codebook({}, published)
        data = wide.dumps(published, entries, [m49_row("NAM", "NA", "516", "Namibia"),
                                               m49_row("CIV", "CI", "384", "Côte d'Ivoire")])
        self.assertNotIn(b"\r", data)
        self.assertEqual(data.decode("utf-8").split("\n"), [
            "country_iso3,country_iso2,country_m49,country_name,T",
            "CIV,CI,384,Côte d'Ivoire,002", "NAM,NA,516,Namibia,002", ""])
        self.assertEqual(list(csv.DictReader(io.StringIO(data.decode("utf-8"))))[1]["country_iso2"],
                         "NA")


class Runs(unittest.TestCase):
    """The run writes the wide table beside the codebook, from the published rows."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / "data"
        self.answer = [row("T", "Low income", "AFG"), row("T", "High income", "CHE")]
        self.config = {"x": {"agency": "X", "enabled": True, "url": "x://", "min_rows": 1,
                             "max_shrink": 0.5}}

    def tearDown(self):
        self.tmp.cleanup()

    def go(self, fetch=None, m49=None):
        fetchers = {"x": fetch or (lambda settings: [dict(r) for r in self.answer])}
        if m49 is not None:
            self.config["m49"] = {"agency": "UNSD", "enabled": True, "url": "m49://",
                                  "min_rows": 1}
            fetchers["m49"] = lambda settings: [dict(r) for r in m49]
        return run_module.run(self.config, self.data, fetchers, "2026-01-01")

    def read(self):
        return store.read(self.data / wide.WIDE)

    def test_the_run_writes_the_wide_table_and_keeps_it_while_a_source_is_held(self):
        self.assertEqual(self.go().exit_code, 0)
        self.assertEqual([(r["country_iso3"], r["T"]) for r in self.read()],
                         [("AFG", "LOW_INCOME"), ("CHE", "HIGH_INCOME")])
        written = (self.data / wide.WIDE).read_bytes()
        self.assertFalse(self.go().files_changed)              # the same rows: not rewritten

        def broken(settings):
            raise RuntimeError("down")
        report = self.go(broken)
        self.assertEqual(report.new_holds, ["x"])
        self.assertEqual((self.data / wide.WIDE).read_bytes(), written)   # its last good rows

    def test_the_run_takes_rows_and_the_countrys_own_columns_from_the_m49_list(self):
        self.answer[0]["native_country_name"] = "Afghanistan, Islamic Republic of"
        self.assertEqual(self.go(m49=[m49_row("AFG", "AF", "004", "Afghanistan"),
                                      m49_row("ABW", "AW", "533", "Aruba")]).exit_code, 0)
        self.assertEqual([tuple(r[c] for c in codebook.IDENTIFIERS) + (r["T"],)
                          for r in self.read()],
                         [("ABW", "AW", "533", "Aruba", ""),
                          ("AFG", "AF", "004", "Afghanistan", "LOW_INCOME"),
                          ("CHE", "", "", "CHE", "HIGH_INCOME")])

    def test_a_change_of_shape_changes_the_columns(self):
        self.go()
        self.answer.append(row("T", "Low income", "CHE"))       # CHE now in two groups
        self.assertEqual(self.go().exit_code, 0)
        self.assertEqual([(r["country_iso3"], r["T_HIGH_INCOME"], r["T_LOW_INCOME"])
                          for r in self.read()], [("AFG", "", "1"), ("CHE", "1", "1")])
        self.assertEqual([e["column"] for e in store.read(self.data / codebook.CODEBOOK)],
                         list(self.read()[0])[len(codebook.IDENTIFIERS):])


if __name__ == "__main__":
    unittest.main()
