"""Offline tests for the codebook: codes that serve, labels, columns, and the holds.

Run from the repository root:  python -m unittest discover -s tests
"""
import sys
import tempfile
import unittest
from pathlib import Path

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


class Rule(unittest.TestCase):
    def test_a_safe_code_stays_and_a_name_becomes_capitals_digits_and_underscores(self):
        self.assertEqual([codebook.code(c) for c in (
            "LIC", "002", "1N", "UNICEF_EAP", "Non-Regional Members", "Côte d’Ivoire",
            "Least developed countries (LDCs) subregion", "  Asia & the Pacific ", "—")],
            ["LIC", "002", "1N", "UNICEF_EAP", "NON_REGIONAL_MEMBERS", "COTE_D_IVOIRE",
             "LEAST_DEVELOPED_COUNTRIES_LDCS_SUBREGION", "ASIA_THE_PACIFIC", ""])


class Entries(unittest.TestCase):
    def test_one_group_per_country_is_one_column_whose_value_is_the_code(self):
        rows = [row("T", "Low income", "AFG"), row("T", "Low income", "NER"),
                row("T", "High income", "CHE", "High-income countries")]
        found, problems = codebook.entries("x", {}, rows)
        self.assertEqual(problems, [])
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

    def test_several_groups_gives_each_group_a_column_whose_value_is_1(self):
        rows = [row("REG", "002", "NER"), row("REG", "202", "NER"), row("REG", "002", "EGY")]
        found, problems = codebook.entries("x", {"several_groups": ["REG"]}, rows)
        self.assertEqual(problems, [])
        self.assertEqual(columns(found), [("002", "REG_002", "1"), ("202", "REG_202", "1")])
        self.assertEqual({e["groups_per_country"] for e in found}, {"several"})
        self.assertEqual([e["countries"] for e in found], ["2", "1"])

    def test_a_country_in_two_groups_of_an_undeclared_classification_has_no_column(self):
        rows = [row("T", "A", "NER"), row("T", "B", "NER"), row("T", "B", "EGY"),
                row("U", "C", "NER")]
        found, problems = codebook.entries("x", {}, rows)
        self.assertEqual(problems, ["T: 1 country is in more than one group, e.g. NER in A, B; "
                                    "if the agency means it, add T to several_groups"])
        self.assertEqual(columns(found), [("A", "", ""), ("B", "", ""), ("C", "U", "C")])

    def test_a_declared_code_and_a_declared_start_are_used(self):
        settings = {"several_groups": ["A_LONG_CLASSIFICATION"],
                    "codes": {"A_LONG_CLASSIFICATION": {"Sub-Saharan Africa": "SSA"}},
                    "columns": {"A_LONG_CLASSIFICATION": "LONG"}}
        rows = [row("A_LONG_CLASSIFICATION", "Sub-Saharan Africa", "NER"),
                row("A_LONG_CLASSIFICATION", "World", "NER")]
        found, problems = codebook.entries("x", settings, rows)
        self.assertEqual(problems, [])
        self.assertEqual(sorted((e["column"], e["code"], e["code_from"]) for e in found),
                         [("LONG_SSA", "SSA", "sources.toml"), ("LONG_WORLD", "WORLD", "rule")])

    def test_a_column_over_32_characters_is_a_problem_until_a_shorter_code_is_declared(self):
        rows = [row("UNESCO_REGION", "Central and Eastern Europe", "POL"),
                row("UNESCO_REGION", "World", "POL")]
        found, problems = codebook.entries("uis", {"several_groups": ["UNESCO_REGION"]}, rows)
        self.assertEqual(problems, [
            "UNESCO_REGION: the column name UNESCO_REGION_CENTRAL_AND_EASTERN_EUROPE has 40 "
            "characters, more than 32; declare a shorter code under "
            "[uis.codes.UNESCO_REGION] or a shorter start under [uis.columns]"])
        self.assertEqual(columns(found), [("Central and Eastern Europe", "", ""),
                                          ("World", "UNESCO_REGION_WORLD", "1")])
        exactly_32 = [row("UNESCO_REGION", "X" * 18, "POL")]
        self.assertEqual(codebook.entries("uis", {"several_groups": ["UNESCO_REGION"]},
                                          exactly_32)[1], [])

    def test_a_one_group_column_over_32_characters_is_a_problem(self):
        found, problems = codebook.entries("x", {}, [row("T" * 33, "A", "NER")])
        self.assertEqual(problems, [f"{'T' * 33}: the column name {'T' * 33} has 33 characters, "
                                    "more than 32; declare a shorter start under [x.columns]"])
        self.assertEqual(columns(found), [("A", "", "")])
        self.assertEqual(codebook.entries("x", {}, [row("T" * 32, "A", "NER")])[1], [])

    def test_codes_that_clash_or_are_read_as_missing_or_are_empty_are_problems(self):
        rows = [row("T", "Arab-States", "EGY"), row("T", "Arab States", "JOR"),
                row("T", "na", "USA"), row("T", "—", "FRA"), row("T", "Africa", "NER")]
        found, problems = codebook.entries("x", {}, rows)
        self.assertEqual(problems, [
            "T: groups 'Arab States' and 'Arab-States' have one code, ARAB_STATES; declare "
            "another for one under [x.codes.T]",
            "T: group 'na' has the code NA, which R and pandas read as missing; declare "
            "another under [x.codes.T]",
            "T: group '—' has no code by the rule; declare one under [x.codes.T]"])
        self.assertEqual(columns(found), [("Africa", "T", "AFRICA"), ("Arab States", "", ""),
                                          ("Arab-States", "", ""), ("na", "", ""),
                                          ("—", "", "")])

    def test_a_declared_code_that_is_not_capitals_is_a_problem(self):
        settings = {"codes": {"T": {"Africa": "afr"}}}
        found, problems = codebook.entries("x", settings, [row("T", "Africa", "NER")])
        self.assertEqual(problems, ["T: group 'Africa': the declared code 'afr' is not "
                                    "capitals, digits and _"])
        self.assertEqual(columns(found), [("Africa", "", "")])

    def test_a_declared_start_that_is_not_a_name_is_a_problem(self):
        found, problems = codebook.entries("x", {"columns": {"T": "1T"}}, [row("T", "A", "NER")])
        self.assertEqual(problems, ["T: the column name '1T' is not a valid name (a letter, "
                                    "then letters, digits and _)"])
        self.assertEqual(columns(found), [("A", "", "")])

    def test_two_classifications_sharing_a_column_name_lose_both(self):
        published = {"a": [row("X_Y", "B", "NER")], "b": [row("X", "Y", "NER")],
                     "c": [row("Z", "Y", "NER")]}
        found, problems = codebook.codebook({"b": {"several_groups": ["X"]}}, published)
        self.assertEqual(problems, ["the column X_Y would hold two classifications: a X_Y, b X"])
        self.assertEqual([(e["source"], e["column"]) for e in found],
                         [("a", ""), ("b", ""), ("c", "Z")])

    def test_check_names_the_codebook_in_every_reason(self):
        self.assertEqual(codebook.check("x", {}, [row("T", "A", "NER"), row("T", "B", "NER")]),
                         ["codebook: T: 1 country is in more than one group, e.g. NER in A, B; "
                          "if the agency means it, add T to several_groups"])
        self.assertEqual(codebook.check("x", {}, [row("T", "A", "NER")]), [])


class File(unittest.TestCase):
    def test_the_columns_are_pinned(self):
        self.assertEqual(codebook.COLUMNS, (
            "column", "value", "source", "source_agency", "aggregate_type_id", "aggregate_type",
            "groups_per_country", "native_aggregate_code", "native_aggregate_name", "code",
            "code_from", "countries"))

    def test_the_file_is_one_row_per_group_in_a_fixed_order(self):
        published = {"b": [row("B_T", "Z", "NER"), row("B_T", "A", "EGY")],
                     "a": [row("A_T", "Q", "NER")]}
        data, problems = codebook.dumps({}, published)
        self.assertEqual(problems, [])
        self.assertEqual(data, codebook.dumps({}, dict(reversed(list(published.items()))))[0])
        lines = data.decode("utf-8").splitlines()
        self.assertEqual(lines[0], ",".join(codebook.COLUMNS))
        self.assertEqual([line.split(",")[:3] for line in lines[1:]],
                         [["A_T", "Q", "a"], ["B_T", "A", "b"], ["B_T", "Z", "b"]])


class Declarations(unittest.TestCase):
    def test_the_declarations_in_sources_toml_are_well_formed_and_serve_every_group(self):
        config = run_module.load_config(ROOT / "sources.toml")
        self.assertEqual(codebook.problems(config), [])
        self.assertEqual(config["unsd"]["several_groups"],
                         ["UNSD_LDC", "UNSD_LLDC", "UNSD_M49_REGION", "UNSD_MDG_REGION",
                          "UNSD_SDG_REGION", "UNSD_SIDS"])
        for source, settings in config.items():
            for type_id, table in settings.get("codes", {}).items():
                for c in table.values():          # each declared code makes a column that fits
                    self.assertLessEqual(len(f"{settings.get('columns', {}).get(type_id, type_id)}"
                                             f"_{c}"), codebook.MAX_NAME, (source, c))

    def test_malformed_declarations_are_named(self):
        config = {"x": {"several_groups": "T", "codes": {"T": {"A": "a", "B": "NA"}},
                        "columns": {"T": "1T", "U": "U" * 33}},
                  "y": {"codes": {"T": "A"}, "columns": ["T"]},
                  "z": {"several_groups": ["T"], "codes": {"T": {"A": "AFR"}},
                        "columns": {"T": "T2"}}}
        self.assertEqual(codebook.problems(config), [
            "x: several_groups is not a list of classification ids",
            "x: codes.T: the code for 'A' is not capitals, digits and _",
            "x: codes.T: the code for 'B' is NA, which R and pandas read as missing",
            "x: columns.T is not a valid column name of at most 32 characters",
            "x: columns.U is not a valid column name of at most 32 characters",
            "y: codes is not a table per classification ([y.codes.<aggregate_type_id>])",
            "y: columns is not a table ([y.columns])"])

    def test_malformed_declarations_count_as_not_declared(self):
        settings = {"several_groups": "T", "codes": ["A"], "columns": "T"}
        found, problems = codebook.entries("x", settings, [row("T", "A", "NER")])
        self.assertEqual((problems, columns(found)), ([], [("A", "T", "A")]))


class Runs(unittest.TestCase):
    """The run writes codebook.csv and holds a source the codebook cannot serve."""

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

    def test_the_run_writes_the_codebook_and_holds_a_source_it_cannot_serve(self):
        report = self.go()
        self.assertEqual((report.exit_code, report.codebook), (0, []))
        book = store.read(self.data / codebook.CODEBOOK)
        self.assertEqual(tuple(book[0]), codebook.COLUMNS)
        self.assertEqual([(e["column"], e["value"]) for e in book],
                         [("T", "HIGH_INCOME"), ("T", "LOW_INCOME")])
        published = (self.data / "sources" / "x.csv").read_bytes()

        self.answer.append(row("T", "Low income", "CHE"))       # CHE now in two groups
        report = self.go()
        self.assertEqual((report.exit_code, report.new_holds), (run_module.EXIT_NEW_HOLD, ["x"]))
        reasons = store.read_json(self.data / "alerts.json", {})["x"]["reasons"]
        self.assertEqual(reasons, ["codebook: T: 1 country is in more than one group, e.g. CHE "
                                   "in High income, Low income; if the agency means it, add T "
                                   "to several_groups"])
        self.assertEqual((self.data / "sources" / "x.csv").read_bytes(), published)
        self.assertEqual(store.read(self.data / codebook.CODEBOOK), book)

        self.config["x"]["several_groups"] = ["T"]             # a person declares it
        report = self.go()
        self.assertEqual((report.exit_code, report.recovered), (0, ["x"]))
        self.assertEqual([(e["column"], e["value"]) for e in
                          store.read(self.data / codebook.CODEBOOK)],
                         [("T_HIGH_INCOME", "1"), ("T_LOW_INCOME", "1")])

    def test_the_summary_lists_what_the_codebook_cannot_serve(self):
        self.go()
        self.config["x"]["columns"] = {"T": "1T"}              # the published rows lose their column
        report = self.go()
        self.assertEqual(report.new_holds, ["x"])
        self.assertEqual(report.codebook, ["x: T: the column name '1T' is not a valid name (a "
                                           "letter, then letters, digits and _)"])
        text = run_module.summary(report)
        self.assertIn("### Codebook (1)", text)
        self.assertIn("- x: T: the column name '1T' is not a valid name", text)
        self.assertNotIn("### Codebook", run_module.summary(run_module.Report(date="2026-01-01")))


if __name__ == "__main__":
    unittest.main()
