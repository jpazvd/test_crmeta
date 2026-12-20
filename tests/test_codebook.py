"""Offline tests for the codebook: codes that serve, labels, columns, and its fixed rules.

Run from the repository root:  python -m unittest discover -s tests
"""
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline import codebook, run as run_module, store  # noqa: E402


def row(type_id, code, iso3, name=None, type_name="The groups", agency="X"):
    return {"source_agency": agency, "aggregate_type_id": type_id, "aggregate_type": type_name,
            "native_aggregate_code": code, "native_aggregate_name": name or code,
            "country_iso3": iso3, "country_iso2": "", "country_m49": "",
            "native_country_name": iso3}


def columns(entries):
    return sorted((e["native_aggregate_code"], e["column"], e["value"]) for e in entries)


def fingerprint(text, length=4):
    """The fingerprint, worked out here apart from the module: SHA-256, hexadecimal, capitals."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:length].upper()


class Rule(unittest.TestCase):
    def test_a_safe_code_stays_and_a_name_becomes_capitals_digits_and_underscores(self):
        self.assertEqual([codebook.code(c) for c in (
            "LIC", "002", "1N", "UNICEF_EAP", "Non-Regional Members", "Côte d’Ivoire",
            "Least developed countries (LDCs) subregion", "  Asia & the Pacific ", "—")],
            ["LIC", "002", "1N", "UNICEF_EAP", "NON_REGIONAL_MEMBERS", "COTE_D_IVOIRE",
             "LEAST_DEVELOPED_COUNTRIES_LDCS_SUBREGION", "ASIA_THE_PACIFIC", ""])

    def test_a_valid_name_stays_and_any_other_is_made_one_as_r_does(self):
        self.assertEqual([codebook.valid_name(t) for t in (
            "unesco_uis_region", "WB_INCOME", "1T", "_T", "WB.INCOME-2", "Région", "")],
            ["unesco_uis_region", "WB_INCOME", "X1T", "X_T", "WB_INCOME_2", "Region", "X"])

    def test_the_fingerprint_is_the_start_of_the_sha256_in_capitals(self):
        self.assertEqual(codebook.tag("Arab States"), fingerprint("Arab States"))
        self.assertEqual(len(codebook.tag("Arab States")), 4)
        self.assertEqual(codebook.tag("Côte", 8), fingerprint("Côte", 8))

    def test_a_name_over_32_characters_is_cut_and_ends_with_its_fingerprint(self):
        self.assertEqual(codebook.fit("T" * 32), "T" * 32)
        self.assertEqual(codebook.fit("T" * 33), "T" * 27 + "_" + fingerprint("T" * 33))
        name = "A" * 25 + "__" + "B" * 10            # no "__" left where the name is cut
        self.assertEqual(codebook.fit(name), "A" * 25 + "_" + fingerprint(name))
        self.assertEqual(codebook.marked("X_Y", "a\tX_Y"), "X_Y_" + fingerprint("a\tX_Y"))
        self.assertEqual(codebook.marked("T" * 40, "k", 99), "T_" + fingerprint("k", 30))


class Entries(unittest.TestCase):
    def test_one_group_per_country_is_one_column_whose_value_is_the_code(self):
        rows = [row("T", "Low income", "AFG"), row("T", "Low income", "NER"),
                row("T", "High income", "CHE", "High-income countries")]
        found, notes = codebook.entries("x", {}, rows)
        self.assertEqual(notes, [])
        self.assertEqual(columns(found), [("High income", "T", "HIGH_INCOME"),
                                          ("Low income", "T", "LOW_INCOME")])
        high = next(e for e in found if e["native_aggregate_code"] == "High income")
        self.assertEqual({k: high[k] for k in ("source", "source_agency", "aggregate_type",
                                               "groups_per_country", "native_aggregate_name",
                                               "code", "code_from", "countries")},
                         {"source": "x", "source_agency": "X", "aggregate_type": "The groups",
                          "groups_per_country": "one",
                          "native_aggregate_name": "High-income countries",
                          "code": "HIGH_INCOME", "code_from": "rule", "countries": "1"})

    def test_a_country_in_two_groups_gives_each_group_a_column_whose_value_is_1(self):
        rows = [row("REG", "002", "NER"), row("REG", "202", "NER"), row("REG", "002", "EGY"),
                row("U", "C", "NER")]
        found, notes = codebook.entries("x", {}, rows)
        self.assertEqual(notes, [])
        self.assertEqual(columns(found), [("002", "REG_002", "1"), ("202", "REG_202", "1"),
                                          ("C", "U", "C")])
        self.assertEqual([(e["groups_per_country"], e["countries"]) for e in found],
                         [("several", "2"), ("several", "1"), ("one", "1")])

    def test_the_order_of_the_rows_does_not_matter(self):
        rows = [row("T", "Arab-States", "EGY"), row("T", "Arab States", "JOR"),
                row("REG", "002", "NER"), row("REG", "202", "NER"), row("T", "na", "USA")]
        self.assertEqual(codebook.entries("x", {}, rows), codebook.entries("x", {}, rows[::-1]))

    def test_a_declared_code_and_a_declared_start_are_used(self):
        settings = {"codes": {"A_LONG_CLASSIFICATION": {"Sub-Saharan Africa": "SSA"}},
                    "columns": {"A_LONG_CLASSIFICATION": "LONG"}}
        rows = [row("A_LONG_CLASSIFICATION", "Sub-Saharan Africa", "NER"),
                row("A_LONG_CLASSIFICATION", "World", "NER")]
        found, notes = codebook.entries("x", settings, rows)
        self.assertEqual(notes, [])
        self.assertEqual(sorted((e["column"], e["code"], e["code_from"]) for e in found),
                         [("LONG_SSA", "SSA", "sources.toml"), ("LONG_WORLD", "WORLD", "rule")])

    def test_a_column_over_32_characters_is_cut_and_marked(self):
        rows = [row("UNESCO_REGION", "Central and Eastern Europe", "POL"),
                row("UNESCO_REGION", "World", "POL")]
        found, notes = codebook.entries("uis", {}, rows)
        whole = "UNESCO_REGION_CENTRAL_AND_EASTERN_EUROPE"
        cut = "UNESCO_REGION_CENTRAL_AND_E_" + fingerprint(whole)
        self.assertEqual(notes, [f"UNESCO_REGION: the column {whole} has 40 characters, more "
                                 f"than 32; it is {cut}"])
        self.assertEqual(columns(found), [("Central and Eastern Europe", cut, "1"),
                                          ("World", "UNESCO_REGION_WORLD", "1")])
        exactly_32 = [row("UNESCO_REGION", "X" * 18, "POL"), row("UNESCO_REGION", "Y", "POL")]
        self.assertEqual(codebook.entries("uis", {}, exactly_32)[1], [])

    def test_a_one_group_column_over_32_characters_is_cut_once(self):
        found, notes = codebook.entries("x", {}, [row("T" * 33, "A", "NER"),
                                                  row("T" * 33, "B", "EGY")])
        cut = "T" * 27 + "_" + fingerprint("T" * 33)
        self.assertEqual(notes, [f"{'T' * 33}: the column {'T' * 33} has 33 characters, more "
                                 f"than 32; it is {cut}"])
        self.assertEqual(columns(found), [("A", cut, "A"), ("B", cut, "B")])
        self.assertEqual(codebook.entries("x", {}, [row("T" * 32, "A", "NER")])[1], [])

    def test_codes_that_clash_or_are_read_as_missing_or_are_empty_get_a_fingerprint(self):
        rows = [row("T", "Arab-States", "EGY"), row("T", "Arab States", "JOR"),
                row("T", "na", "USA"), row("T", "—", "FRA"), row("T", "Africa", "NER")]
        found, notes = codebook.entries("x", {}, rows)
        arab, dash = f"ARAB_STATES_{fingerprint('Arab States')}", f"ARAB_STATES_{fingerprint('Arab-States')}"
        na, empty = f"NA_{fingerprint('na')}", f"X{fingerprint('—')}"
        self.assertEqual(notes, [
            f"T: group 'na': R and pandas read the code NA as missing; its code is {na}",
            f"T: group '—' has no letter or digit for a code; its code is {empty}",
            f"T: group 'Arab States': another group has the code ARAB_STATES; its code is {arab}",
            f"T: group 'Arab-States': another group has the code ARAB_STATES; its code is {dash}"])
        self.assertEqual(columns(found), [("Africa", "T", "AFRICA"), ("Arab States", "T", arab),
                                          ("Arab-States", "T", dash), ("na", "T", na),
                                          ("—", "T", empty)])
        self.assertEqual(codebook.entries("x", {}, [row("T", "NULL", "USA")])[0][0]["code"],
                         f"NULL_{fingerprint('NULL')}")

    def test_a_declared_code_that_does_not_serve_gives_way_to_the_rule(self):
        settings = {"codes": {"T": {"Africa": "afr", "Asia": "NA", "Europe": 7}}}
        found, notes = codebook.entries("x", settings, [
            row("T", "Africa", "NER"), row("T", "Asia", "CHN"), row("T", "Europe", "FRA")])
        self.assertEqual([(e["code"], e["code_from"]) for e in found],
                         [("AFRICA", "rule"), ("ASIA", "rule"), ("EUROPE", "rule")])
        self.assertEqual(notes, [
            "T: group 'Africa': the declared code 'afr' is not capitals, digits and _ other "
            "than NA and NULL; the rule's is used",
            "T: group 'Asia': the declared code 'NA' is not capitals, digits and _ other than "
            "NA and NULL; the rule's is used",
            "T: group 'Europe': the declared code 7 is not capitals, digits and _ other than "
            "NA and NULL; the rule's is used"])

    def test_a_start_that_is_not_a_name_gives_way_to_the_rule(self):
        found, notes = codebook.entries("x", {"columns": {"T": "1T", "U": "U" * 33}},
                                        [row("T", "A", "NER"), row("U", "B", "NER"),
                                         row("2V", "C", "NER")])
        self.assertEqual([e["column"] for e in found], ["X2V", "T", "U"])
        self.assertEqual(notes, [
            "2V: the id is not a valid column name; its columns start X2V",
            "T: the declared column start '1T' is not a valid name of at most 32 characters; "
            "the rule's is used",
            f"U: the declared column start '{'U' * 33}' is not a valid name of at most 32 "
            "characters; the rule's is used"])

    def test_two_classifications_with_one_column_name_each_get_their_own_fingerprint(self):
        published = {"a": [row("X_Y", "B", "NER")],
                     "b": [row("X", "Y", "NER"), row("X", "Z", "NER")],
                     "c": [row("Z", "Y", "NER")]}
        found, notes = codebook.codebook({}, published)
        a, b = "X_Y_" + fingerprint("a\tX_Y"), "X_Y_" + fingerprint("b\tX\tY")
        self.assertEqual([(e["source"], e["column"]) for e in found],
                         [("a", a), ("b", b), ("b", "X_Z"), ("c", "Z")])
        self.assertEqual(notes, [
            f"a: X_Y: another classification or group has the column X_Y; its column is {a}",
            f"b: X: group 'Y': another classification or group has the column X_Y; its column "
            f"is {b}"])


    def test_columns_that_differ_only_in_capitals_each_get_their_own_fingerprint(self):
        found, notes = codebook.codebook({}, {"a": [row("ab", "A", "NER")],
                                              "b": [row("AB", "B", "NER")],
                                              "c": [row("Ab_C", "C", "NER")]})
        a, b = "ab_" + fingerprint("a\tab"), "AB_" + fingerprint("b\tAB")
        self.assertEqual([e["column"] for e in found], [a, b, "Ab_C"])
        self.assertEqual(notes, [
            f"a: ab: another classification or group has the column ab in other capitals; its "
            f"column is {a}",
            f"b: AB: another classification or group has the column AB in other capitals; its "
            f"column is {b}"])


class Reserved(unittest.TestCase):
    """No column is a name R or Stata reserves, or one of the wide table's own."""

    def test_the_names_reserved_in_any_capitals(self):
        for name in sorted(codebook.RESERVED) + list(codebook.IDENTIFIERS):
            for written in (name, name.upper(), name.capitalize()):
                self.assertTrue(codebook.reserved(written), written)
        for name in ("str1", "STR2045", "strL", "NA", "TRUE", "Inf"):
            self.assertTrue(codebook.reserved(name), name)
        for name in ("string", "str", "str1a", "strength", "in_", "INCOME", "NAM", "country",
                     "country_iso", "country_names", "X_byte"):
            self.assertFalse(codebook.reserved(name), name)

    def test_every_word_r_and_stata_reserve_is_reserved(self):
        """Listed here from R's ?Reserved and Stata's [U] 11.3, apart from the module."""
        r = ("if", "else", "repeat", "while", "function", "for", "in", "next", "break", "TRUE",
             "FALSE", "NULL", "Inf", "NaN", "NA", "NA_integer_", "NA_real_", "NA_character_",
             "NA_complex_")
        stata = ("byte", "double", "float", "int", "long", "str1", "str2045", "strL", "using",
                 "with", "if", "in")
        for name in r + stata:
            self.assertTrue(codebook.reserved(name), name)

    def test_a_reserved_column_gets_a_fingerprint_and_a_note(self):
        published = {"x": [row(t, "A", "NER") for t in ("in", "NA", "STR12", "country_name",
                                                         "COUNTRY_ISO3", "strength")]}
        found, notes = codebook.codebook({}, published)
        made = {t: f"{t}_{fingerprint('x' + chr(9) + t)}"
                for t in ("in", "NA", "STR12", "country_name", "COUNTRY_ISO3")}
        self.assertEqual({e["aggregate_type_id"]: e["column"] for e in found},
                         {**made, "strength": "strength"})
        self.assertEqual(notes, [
            f"x: {t}: the column {t} is a name R or Stata reserves, or one of the wide table's "
            f"own; its column is {made[t]}" for t in sorted(made)])

    def test_a_column_per_group_is_kept_off_reserved_names_too(self):
        found, notes = codebook.codebook({}, {"x": [row("STR", "1", "NER"), row("STR", "2", "NER"),
                                                    row("STR", "A", "EGY")]})
        made = {"1": "STR_1", "2": "STR_2", "A": "STR_A"}       # "_" keeps them off str1, str2
        self.assertEqual({e["native_aggregate_code"]: e["column"] for e in found}, made)
        self.assertEqual(notes, [])

    def test_a_reserved_word_may_be_a_code(self):
        """Codes are values, not names: IN stays IN; only NA and NULL are read as missing."""
        found, notes = codebook.entries("x", {}, [row("T", "IN", "IND"), row("T", "IF", "NER")])
        self.assertEqual((columns(found), notes), ([("IF", "T", "IF"), ("IN", "T", "IN")], []))


class Apart(unittest.TestCase):
    """Names still the same after one fingerprint get a longer one; it never depends on order."""

    def test_a_longer_fingerprint_when_four_digits_are_not_enough(self):
        weak = lambda text, length=4: ("0000" + fingerprint(text, 60))[:length]
        with mock.patch.object(codebook, "tag", weak):
            found, notes = codebook.entries("x", {}, [row("T", "A B", "NER"),
                                                      row("T", "A-B", "EGY")])
        self.assertEqual(sorted(e["code"] for e in found),
                         sorted(f"A_B_0000{fingerprint(n, 4)}" for n in ("A B", "A-B")))

    def test_names_that_cannot_be_told_apart_stop_the_codebook(self):
        broken = lambda text, length=4: "0" * min(length, 8)
        with mock.patch.object(codebook, "tag", broken):
            with self.assertRaisesRegex(ValueError, "cannot be made different"):
                codebook.entries("x", {}, [row("T", "A B", "NER"), row("T", "A-B", "EGY")])


class File(unittest.TestCase):
    def test_the_columns_are_pinned(self):
        self.assertEqual(codebook.COLUMNS, (
            "column", "value", "source", "source_agency", "aggregate_type_id", "aggregate_type",
            "groups_per_country", "native_aggregate_code", "native_aggregate_name", "code",
            "code_from", "countries"))

    def test_the_file_is_one_row_per_group_in_a_fixed_order(self):
        published = {"b": [row("B_T", "Z", "NER"), row("B_T", "A", "EGY")],
                     "a": [row("A_T", "Q", "NER")]}
        data, notes = codebook.dumps({}, published)
        self.assertEqual(notes, [])
        self.assertEqual(data, codebook.dumps({}, dict(reversed(list(published.items()))))[0])
        lines = data.decode("utf-8").splitlines()
        self.assertEqual(lines[0], ",".join(codebook.COLUMNS))
        self.assertEqual([line.split(",")[:3] for line in lines[1:]],
                         [["A_T", "Q", "a"], ["B_T", "A", "b"], ["B_T", "Z", "b"]])

    def test_a_change_of_shape_since_the_last_codebook_is_noted(self):
        one = codebook.codebook({}, {"x": [row("T", "A", "NER"), row("T", "B", "EGY")],
                                     "y": [row("U", "A", "NER")]})[0]
        several = codebook.codebook({}, {"x": [row("T", "A", "NER"), row("T", "B", "NER")],
                                         "y": [row("U", "A", "NER")],
                                         "z": [row("V", "A", "NER"), row("V", "B", "NER")]})[0]
        self.assertEqual(codebook.changes(one, several), [
            "x: T: some country is now in more than one group, so its one column is now a "
            "column per group"])
        self.assertEqual(codebook.changes(several, one), [
            "x: T: each country is now in one group, so its columns per group are now one column"])
        self.assertEqual(codebook.changes([], several), [])
        self.assertEqual(codebook.dumps({}, {"x": [row("T", "A", "NER"), row("T", "B", "NER")]},
                                        one)[1], codebook.changes(one, several)[:1])


class Declarations(unittest.TestCase):
    def test_the_declarations_in_sources_toml_are_well_formed_and_used(self):
        config = run_module.load_config(ROOT / "sources.toml")
        self.assertEqual(codebook.problems(config), [])
        for source, settings in config.items():
            self.assertNotIn("several_groups", settings, source)    # the shape is the data's
            for type_id, table in settings.get("codes", {}).items():
                for c in table.values():          # each declared code makes a column that fits
                    self.assertLessEqual(len(f"{settings.get('columns', {}).get(type_id, type_id)}"
                                             f"_{c}"), codebook.MAX_NAME, (source, c))

    def test_malformed_declarations_are_named(self):
        config = {"x": {"codes": {"T": {"A": "a", "B": "NA"}},
                        "columns": {"T": "1T", "U": "U" * 33}},
                  "y": {"codes": {"T": "A"}, "columns": ["T"]},
                  "z": {"codes": {"T": {"A": "AFR"}}, "columns": {"T": "T2"}}}
        self.assertEqual(codebook.problems(config), [
            "x: codes.T: the code for 'A' is not capitals, digits and _",
            "x: codes.T: the code for 'B' is NA, which R and pandas read as missing",
            "x: columns.T is not a valid column name of at most 32 characters",
            "x: columns.U is not a valid column name of at most 32 characters",
            "y: codes is not a table per classification ([y.codes.<aggregate_type_id>])",
            "y: columns is not a table ([y.columns])"])

    def test_malformed_declarations_count_as_not_declared(self):
        settings = {"codes": ["A"], "columns": "T"}
        found, notes = codebook.entries("x", settings, [row("T", "A", "NER")])
        self.assertEqual((notes, columns(found)), ([], [("A", "T", "A")]))
        found, notes = codebook.entries("x", {"codes": {"T": "A"}, "columns": {"T": 5}},
                                        [row("T", "A", "NER")])
        self.assertEqual((notes, columns(found)), ([], [("A", "T", "A")]))


class Runs(unittest.TestCase):
    """The run writes codebook.csv and never holds a source for it."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / "data"
        self.answer = [row("T", "Low income", "AFG"), row("T", "High income", "CHE")]
        self.config = {"x": {"agency": "X", "enabled": True, "url": "x://", "min_rows": 1,
                             "max_shrink": 0.5}}

    def tearDown(self):
        self.tmp.cleanup()

    def go(self):
        fetchers = {"x": lambda settings: [dict(r) for r in self.answer]}
        return run_module.run(self.config, self.data, fetchers, "2026-01-01")

    def test_the_run_writes_the_codebook_and_a_new_shape_holds_nothing(self):
        report = self.go()
        self.assertEqual((report.exit_code, report.codebook), (0, []))
        book = store.read(self.data / codebook.CODEBOOK)
        self.assertEqual(tuple(book[0]), codebook.COLUMNS)
        self.assertEqual([(e["column"], e["value"]) for e in book],
                         [("T", "HIGH_INCOME"), ("T", "LOW_INCOME")])

        self.answer.append(row("T", "Low income", "CHE"))       # CHE now in two groups
        report = self.go()
        self.assertEqual((report.exit_code, report.new_holds), (0, []))
        self.assertEqual(store.read_json(self.data / "alerts.json", {}), {})
        self.assertEqual(report.codebook, [
            "x: T: some country is now in more than one group, so its one column is now a "
            "column per group"])
        self.assertEqual(len(store.read(self.data / "sources" / "x.csv")), 3)
        self.assertEqual([(e["column"], e["value"]) for e in
                          store.read(self.data / codebook.CODEBOOK)],
                         [("T_HIGH_INCOME", "1"), ("T_LOW_INCOME", "1")])
        self.assertEqual(self.go().codebook, [])                # the same rows: nothing to note

    def test_the_summary_lists_the_notes(self):
        self.go()
        self.config["x"]["columns"] = {"T": "1T"}
        report = self.go()
        self.assertEqual((report.exit_code, report.new_holds), (0, []))
        self.assertEqual(report.codebook, ["x: T: the declared column start '1T' is not a valid "
                                           "name of at most 32 characters; the rule's is used"])
        text = run_module.summary(report)
        self.assertIn("### Codebook (1)", text)
        self.assertIn("- x: T: the declared column start '1T' is not a valid name", text)
        self.assertNotIn("### Codebook", run_module.summary(run_module.Report(date="2026-01-01")))


if __name__ == "__main__":
    unittest.main()
