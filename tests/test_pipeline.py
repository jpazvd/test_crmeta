"""Offline tests. No network: every fetch is replaced by a function in here.

Run from the repository root:  python -m unittest discover -s tests
"""
import io
import json
import os
import sqlite3
import sys
import tempfile
import threading
import unittest
import urllib.error
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline import (alerts, catalogue, cli, fact_sheets, http, name_check,  # noqa: E402
                      names, run as run_module, sources_doc, sqlite_build, store, validate)
from pipeline.http import FetchError  # noqa: E402
from pipeline.schema import COLUMNS, Partial, sort_rows  # noqa: E402
from pipeline.sources import (au, bis, fao, m49, oecd, static, uis, unctad, unicef, unsd,  # noqa: E402
                              who, world_bank)

FIXTURES = ROOT / "tests" / "fixtures"

#: The daily workflow sets this: there documentation that lags sources.toml
#: warns, in a step of its own, instead of stopping the data refresh.
SKIP_DOC_CHECKS = unittest.skipIf(os.environ.get("SKIP_DOC_CHECKS"),
                                  "the daily run checks the documentation in a step that warns")
WB = world_bank.parse((FIXTURES / "world_bank.json").read_bytes())
WHO = who.parse_regions(json.loads((FIXTURES / "who_groups.json").read_bytes())["value"],
                        json.loads((FIXTURES / "who_countries.json").read_bytes())["value"])

CONFIG = {
    "who": {"agency": "WHO", "enabled": True, "url": "who://", "min_rows": 2, "max_shrink": 0.3,
            "country_id": "M49", "read_from": "API (JSON)"},
    "world_bank": {"agency": "WORLD_BANK", "enabled": True, "url": "wb://", "min_rows": 2,
                   "max_shrink": 0.3, "country_id": "ISO3", "read_from": "API (JSON)"},
    "planned": {"agency": "X", "enabled": False, "url": "x://"},
}


def returning(rows):
    return lambda settings: [dict(r) for r in rows]


def raising(settings):
    raise FetchError("who:// failed after 5 attempts (HTTP 503)")


class Parsers(unittest.TestCase):
    def test_world_bank_leaves_out_the_banks_own_aggregates(self):
        self.assertNotIn("WLD", {r["country_iso3"] for r in WB})

    def test_world_bank_gives_four_classifications_and_skips_an_empty_one(self):
        by_country = {}
        for r in WB:
            by_country.setdefault(r["country_iso3"], set()).add(r["aggregate_type_id"])
        self.assertEqual(by_country["BRA"],
                         {"WB_REG_GLOBAL", "WB_INCOME", "WB_LENDING", "WB_ADMIN_REGION"})
        self.assertEqual(by_country["CHE"], {"WB_REG_GLOBAL", "WB_INCOME", "WB_LENDING"})

    def test_world_bank_group_is_its_own_classification_with_the_apis_label(self):
        labels = world_bank.parse_group_labels(json.dumps(
            [{"page": 1}, [{"code": "FCV", "name": "Fragility, Conflict, and  Violence (FCV) situations"},
                           {"code": "HPC", "name": "Heavily indebted poor countries (HIPC)"}]]).encode())
        members = json.dumps([{"page": 1, "pages": 1},
                              [{"id": "AFG", "iso2Code": "AF", "name": "Afghanistan"},
                               {"id": "HTI", "iso2Code": "HT", "name": "Haiti"}]]).encode()
        rows = world_bank.parse_group(members, "FCV", labels["FCV"])
        self.assertEqual({(r["aggregate_type_id"], r["aggregate_type"], r["native_aggregate_code"],
                           r["native_aggregate_name"]) for r in rows},
                         {("WB_FCV", "Fragility, Conflict, and Violence (FCV) situations", "FCV",
                           "Fragility, Conflict, and Violence (FCV) situations")})
        self.assertEqual(sorted(r["country_iso3"] for r in rows), ["AFG", "HTI"])
        with self.assertRaises(ValueError):
            world_bank.parse_group(members, "XXX", labels.get("XXX", ""))

    def test_world_bank_reads_every_group_through_get_all_in_order(self):
        labels = json.dumps([{"page": 1}, [{"code": "FCV", "name": "FCV situations"},
                                           {"code": "HPC", "name": "HIPC"}]]).encode()
        members = {"FCV": [{"id": "AFG", "iso2Code": "AF", "name": "Afghanistan"}],
                   "HPC": [{"id": "HTI", "iso2Code": "HT", "name": "Haiti"}]}
        pages = {"wb://countries": (FIXTURES / "world_bank.json").read_bytes(),
                 "wb://groups": labels}
        pages.update({f"wb://group/{code}": json.dumps([{"page": 1, "pages": 1}, records]).encode()
                      for code, records in members.items()})
        config = {"url": "wb://countries", "groups_list_url": "wb://groups",
                  "groups_url": "wb://group/{code}", "groups": ["FCV", "HPC"]}
        rows = world_bank.fetch(config, get=pages.__getitem__)
        self.assertEqual(rows[:len(WB)], WB)
        self.assertEqual([(r["aggregate_type_id"], r["country_iso3"]) for r in rows[len(WB):]],
                         [("WB_FCV", "AFG"), ("WB_HPC", "HTI")])

    @staticmethod
    def world_bank_api(codes, broken=(), empty=(), list_broken=False):
        """A stand-in for the API: groups of one member each, some broken."""
        labels = json.dumps([{"page": 1}, [{"code": c, "name": f"Group {c}"} for c in codes]])
        pages = {"wb://countries": (FIXTURES / "world_bank.json").read_bytes(),
                 "wb://groups": labels.encode()}
        for code in codes:
            members = [] if code in empty else [{"id": "AFG", "iso2Code": "AF", "name": "Afghanistan"}]
            pages[f"wb://group/{code}"] = json.dumps([{"page": 1, "pages": 1}, members]).encode()

        def get(url):
            if any(url == f"wb://group/{code}" for code in broken) or (
                    list_broken and url == "wb://groups"):
                raise FetchError(f"{url} failed after 5 attempts (HTTP 502)")
            return pages[url]

        config = {"url": "wb://countries", "groups_list_url": "wb://groups",
                  "groups_url": "wb://group/{code}", "groups": list(codes)}
        return config, get

    def test_a_world_bank_group_that_fails_is_held_alone(self):
        config, get = self.world_bank_api(["AAA", "BBB", "CCC", "MDE"], broken=["MDE"])
        rows = world_bank.fetch(config, get=get)
        self.assertEqual(list(rows.held), ["WB_MDE"])
        self.assertIn("HTTP 502", rows.held["WB_MDE"])
        self.assertEqual(sorted({r["aggregate_type_id"] for r in rows[len(WB):]}),
                         ["WB_AAA", "WB_BBB", "WB_CCC"])

    def test_a_world_bank_group_with_no_members_is_held_alone(self):
        config, get = self.world_bank_api(["AAA", "BBB", "CCC", "DDD"], empty=["DDD"])
        rows = world_bank.fetch(config, get=get)
        self.assertEqual(list(rows.held), ["WB_DDD"])
        self.assertIn("no members", rows.held["WB_DDD"])

    def test_more_than_a_quarter_of_the_groups_failing_holds_the_whole_source(self):
        config, get = self.world_bank_api(["AAA", "BBB", "CCC", "DDD"], broken=["AAA", "BBB"])
        with self.assertRaisesRegex(FetchError, "2 of 4 groups failed"):
            world_bank.fetch(config, get=get)

    def test_a_world_bank_source_that_reads_everything_returns_a_plain_list(self):
        config, get = self.world_bank_api(["AAA", "BBB"])
        self.assertFalse(hasattr(world_bank.fetch(config, get=get), "held"))

    def test_a_failed_group_list_uses_the_published_labels_and_is_held(self):
        codes = ["AAA", "BBB", "CCC", "DDD"]
        config, get = self.world_bank_api(codes)
        published = sort_rows(world_bank.fetch(config, get=get))
        config, get = self.world_bank_api(codes, list_broken=True)
        rows = world_bank.fetch(config, get=get, published=published)
        self.assertEqual(list(rows.held), [world_bank.GROUP_LIST])
        self.assertIn("labels last published were used", rows.held[world_bank.GROUP_LIST])
        self.assertEqual(sort_rows(rows), published)          # same rows, same labels

    def test_a_failed_group_list_holds_a_group_with_no_published_label(self):
        config, get = self.world_bank_api(["AAA", "BBB", "CCC"])
        published = sort_rows(world_bank.fetch(config, get=get))
        config, get = self.world_bank_api(["AAA", "BBB", "CCC", "NEW"], list_broken=True)
        rows = world_bank.fetch(config, get=get, published=published)
        self.assertEqual(sorted(rows.held), [world_bank.GROUP_LIST, "WB_NEW"])
        self.assertIn("no label", rows.held["WB_NEW"])

    def test_a_failed_group_list_with_nothing_published_holds_the_whole_source(self):
        config, get = self.world_bank_api(["AAA", "BBB"], list_broken=True)
        with self.assertRaisesRegex(FetchError, "wb://groups failed"):
            world_bank.fetch(config, get=get, published=[])

    def test_the_run_gives_the_world_bank_fetcher_its_published_rows(self):
        self.assertTrue(world_bank.fetch.uses_published)

    def test_a_group_with_no_label_fails_the_checks(self):
        rows = sort_rows([dict(WHO[0], native_aggregate_name="")] + WHO[1:])
        self.assertTrue(any("empty native_aggregate_name" in p for p in validate.structural(rows)))

    def test_namibias_alpha2_survives_as_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wb.csv"
            path.write_bytes(store.dumps(WB))
            rows = store.read(path)
        self.assertEqual({r["country_iso2"] for r in rows if r["country_iso3"] == "NAM"}, {"NA"})

    def test_names_are_trimmed(self):
        names = {r["native_aggregate_name"] for r in sort_rows(WB) if r["native_aggregate_code"] == "LCN"}
        self.assertEqual(names, {"Latin America & Caribbean"})

    def test_a_payload_of_the_wrong_shape_raises(self):
        with self.assertRaises(ValueError):
            world_bank.parse(b'{"message": "error"}')


UNICEF_CSV = b"""DATAFLOW,CLASSIFICATION_TYPE,CODE_PARENT,CODE_CHILD,TIME_PERIOD,OBS_VALUE
UNICEF:X(1.0),UNICEF_PROG_REG_GLOBAL,UNICEF_ROSA,AFG,2020,1
UNICEF:X(1.0),UNICEF_PROG_REG_GLOBAL,UNICEF_ESARO,KEN,2020,1
UNICEF:X(1.0),UNICEF_PROG_REG_GLOBAL,UNICEF_ESARO,NAM,2019,1
UNICEF:X(1.0),UNICEF_SP_HUMANITARIAN,UNICEF_SP_HUMANITARIAN,AFG,2020,1
UNICEF:X(1.0),UNICEF_SP_HUMANITARIAN,UNICEF_SP_HUMANITARIAN,KEN,2020,0
UNICEF:X(1.0),UNICEF_NEW_THING,UNICEF_NEW_GROUP,BRA,2020,1
"""

OECD_XML = b"""<?xml version="1.0"?>
<m:Structure xmlns:m="urn:m" xmlns:s="urn:s" xmlns:c="urn:c">
 <s:Hierarchy id="H">
  <s:HierarchicalCode id="DPGC"><s:HierarchicalCode id="CHE"/></s:HierarchicalCode>
  <s:HierarchicalCode id="FSCAC">
   <s:HierarchicalCode id="AFG"><s:CodeID><Ref id="AFG"/></s:CodeID></s:HierarchicalCode>
   <s:HierarchicalCode id="KEN"><s:CodeID><Ref id="KEN"/></s:CodeID></s:HierarchicalCode>
  </s:HierarchicalCode>
 </s:Hierarchy>
</m:Structure>"""

OECD_NAMES = b"""<?xml version="1.0"?>
<m:Structure xmlns:m="urn:m" xmlns:s="urn:s" xmlns:c="urn:c">
 <s:Codelist id="CL_AREA_ORG">
  <s:Code id="AFG"><c:Name xml:lang="fr">Afghanistan (fr)</c:Name><c:Name xml:lang="en">Afghanistan</c:Name></s:Code>
  <s:Code id="FSCAC"><c:Name xml:lang="en">Fragile contexts</c:Name></s:Code>
 </s:Codelist>
</m:Structure>"""

M49 = json.dumps([
    {"m49": "004", "isoAlpha2": "AF", "isoAlpha3": "AFG", "nameEN": "Afghanistan"},
    {"m49": "404", "isoAlpha2": "KE", "isoAlpha3": "KEN", "nameEN": "Kenya"},
    {"m49": "516", "isoAlpha2": "NA", "isoAlpha3": "NAM", "nameEN": "Namibia"},
    {"m49": "002", "isoAlpha2": None, "isoAlpha3": None, "nameEN": "Africa"},
]).encode()


def _country(code, name):
    return {"geoAreaCode": code, "geoAreaName": name, "type": "Country", "children": []}


def _region(code, name, children):
    return {"geoAreaCode": code, "geoAreaName": name, "type": "Region", "children": children}


UNSD_TREE = json.dumps([
    _region(1, "World (total) by SDG regions", [
        _region(202, "Sub-Saharan Africa", [
            _region(14, "Eastern Africa", [_country(404, "Kenya"), _country(836, "Zanzibar")]),
            _region(18, "Southern Africa", [_country(516, "Namibia")])]),
        _region(62, "Central and Southern Asia", [
            _region(34, "Southern Asia", [_country(4, "Afghanistan")])])]),
    _region(1, "World (total) by continental regions", [
        _country(10, "Antarctica"),
        _region(2, "Africa", [_country(404, "Kenya"), _country(516, "Namibia")]),
        _region(142, "Asia", [_country(4, "Afghanistan")])]),
    _region(199, "Least Developed Countries (LDC)", [
        _region(910, "LDC Asia", [_country(4, "Afghanistan")])]),
    _region(432, "Land Locked Developing Countries (LLDC)", [
        _region(911, "LLDC Asia", [_country(4, "Afghanistan")])]),
    _region(722, "Small Island Developing States (SIDS)", []),
    _region(1, "World (total) by MDG regions", [
        _region(515, "Developing regions", [
            _region(738, "Sub-Saharan Africa (inc. Sudan)", [_country(404, "Kenya")])])]),
    _region(922, "Custom groupings of data providers", [
        _region(593, "Development Assistance Committee members (DAC)", [])]),
]).encode()


def uis_zip(table: str) -> bytes:
    import io
    import zipfile
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("SCN-SDG_REGION.csv", table)
        archive.writestr("SCN-SDG_DATA_REGIONAL.csv", "indicator_id,region_id\n1,x\n")
    return buffer.getvalue()


UIS_TABLE = """REGION_ID,COUNTRY_ID,COUNTRY_NAME_EN
UIS: World,AFG,Afghanistan
UIS: South and West Asia,AFG,Afghanistan
UNESCO: SIDS,FJI,Fiji
WB: Low income,AFG,Afghanistan
UNFPA: Asia and the Pacific (AAP),AFG,Afghanistan
CECC-SICA,CRI,Costa Rica
"""


class MoreParsers(unittest.TestCase):
    def test_unicef_keeps_memberships_of_the_latest_year_only(self):
        rows = unicef.parse(UNICEF_CSV)
        got = sorted((r["aggregate_type_id"], r["native_aggregate_code"], r["country_iso3"]) for r in rows)
        self.assertEqual(got, [
            ("UNICEF_NEW_THING", "UNICEF_NEW_GROUP", "BRA"),
            ("UNICEF_PROG_REG_GLOBAL", "UNICEF_ESARO", "KEN"),
            ("UNICEF_PROG_REG_GLOBAL", "UNICEF_ROSA", "AFG"),
            ("UNICEF_SP_HUMANITARIAN", "UNICEF_SP_HUMANITARIAN", "AFG"),
        ])

    def test_unicef_shows_an_unnamed_classification_under_its_id(self):
        names = {r["aggregate_type_id"]: r["aggregate_type"] for r in unicef.parse(UNICEF_CSV)}
        self.assertEqual(names["UNICEF_NEW_THING"], "UNICEF_NEW_THING")
        self.assertEqual(names["UNICEF_PROG_REG_GLOBAL"], "Programme Region")

    def test_oecd_takes_the_members_of_the_fragile_node_only(self):
        rows = oecd.parse(OECD_XML, oecd.parse_names(OECD_NAMES))
        self.assertEqual(sorted(r["country_iso3"] for r in rows), ["AFG", "KEN"])
        by = {r["country_iso3"]: r for r in rows}
        self.assertEqual(by["AFG"]["native_country_name"], "Afghanistan")
        self.assertEqual(by["KEN"]["native_country_name"], "")
        self.assertEqual(by["AFG"]["native_aggregate_name"], "Fragile contexts")

    def test_oecd_without_the_node_raises(self):
        with self.assertRaises(ValueError):
            oecd.parse(OECD_XML.replace(b"FSCAC", b"OTHER"))

    def test_unsd_gives_a_row_per_level_in_the_regional_trees(self):
        rows = unsd.parse(UNSD_TREE, unsd.parse_m49(M49))
        got = sorted((r["aggregate_type_id"], r["native_aggregate_code"]) for r in rows
                     if r["country_iso3"] == "AFG")
        self.assertEqual(got, [("UNSD_LDC", "199"), ("UNSD_LDC", "910"),
                               ("UNSD_LLDC", "432"), ("UNSD_LLDC", "911"),
                               ("UNSD_M49_REGION", "142"),
                               ("UNSD_SDG_REGION", "034"), ("UNSD_SDG_REGION", "062")])

    def test_unsd_reads_the_mdg_tree_and_not_the_custom_one(self):
        rows = unsd.parse(UNSD_TREE, unsd.parse_m49(M49))
        mdg = sorted(r["native_aggregate_code"] for r in rows
                     if r["aggregate_type_id"] == "UNSD_MDG_REGION" and r["country_iso3"] == "KEN")
        self.assertEqual(mdg, ["515", "738"])
        self.assertNotIn("593", {r["native_aggregate_code"] for r in rows})
        self.assertEqual({r["aggregate_type"] for r in rows if r["aggregate_type_id"] == "UNSD_SDG_REGION"},
                         {"World (total) by SDG regions"})

    def test_unsd_takes_iso_codes_from_the_m49_list_and_skips_other_trees(self):
        rows = unsd.parse(UNSD_TREE, unsd.parse_m49(M49))
        self.assertEqual({r["country_iso2"] for r in rows if r["country_iso3"] == "NAM"}, {"NA"})
        self.assertEqual({r["country_iso3"] for r in rows}, {"AFG", "KEN", "NAM"})

    def test_unsd_refuses_when_too_many_areas_have_no_iso_code(self):
        with self.assertRaises(unsd.JoinError):
            unsd.parse(UNSD_TREE, unsd.parse_m49(M49), max_unmapped=1)
        with self.assertRaises(ValueError):
            unsd.parse(json.dumps([_region(1, "Something else", [])]).encode(), {})

    def test_unicef_takes_names_from_the_country_list_when_given(self):
        rows = unicef.parse(UNICEF_CSV, {"AFG": "Afghanistan", "UNICEF_ROSA": "South Asia"})
        by = {(r["aggregate_type_id"], r["country_iso3"]): r for r in rows}
        row = by[("UNICEF_PROG_REG_GLOBAL", "AFG")]
        self.assertEqual((row["native_country_name"], row["native_aggregate_name"]),
                         ("Afghanistan", "South Asia"))
        self.assertEqual(by[("UNICEF_PROG_REG_GLOBAL", "KEN")]["native_country_name"], "")

    def test_m49_keeps_countries_and_pads_the_code(self):
        rows = m49.parse(M49)
        self.assertEqual(sorted((r["country_iso3"], r["country_m49"], r["country_iso2"]) for r in rows),
                         [("AFG", "004", "AF"), ("KEN", "404", "KE"), ("NAM", "516", "NA")])

    def test_african_union_reads_each_table_under_its_region(self):
        # Encoded as Windows-1252, which is how the page has been served.
        page = ("<p>Central Africa</p><table><tr><th>Member State</th><th>Abbreviation</th></tr>"
                "<tr><td>Republic of Burundi</td><td>Burundi</td></tr>"
                "<tr><td>Democratic Republic of S\u00e3o Tom\u00e9 and Pr\u00edncipe</td>"
                "<td>S\u00e3o Tom\u00e9 and Pr\u00edncipe</td></tr></table>"
                "<p>Western Africa</p><table><tr><th>Member State</th><th>Abbreviation</th></tr>"
                "<tr><td>Republic of C\u00f4te d\u2019Ivoire</td><td>C\u00f4te d\u2019Ivoire</td></tr>"
                "<tr><td>Republic of Atlantis</td><td>Atlantis</td></tr></table>").encode("cp1252")
        got = sorted((r["native_aggregate_code"], r["country_iso3"]) for r in au.parse(page))
        self.assertEqual(got, [("Central Africa", "BDI"), ("Central Africa", "STP"),
                               ("Western Africa", ""), ("Western Africa", "CIV")])
        # The unknown name is kept with no code, so the checks hold the source.
        self.assertTrue(any("empty country_iso3" in p for p in validate.structural(sort_rows(au.parse(page)))))
        self.assertEqual(len(au.MEMBERS), 55)

    def test_fao_takes_the_code_from_the_link_or_the_name_from_the_un_list(self):
        page = (b'<div><h4>Asia</h4><p><a href="https://www.fao.org/countryprofiles/index/en/?iso3=AFG">'
                b'Afghanistan</a></p><p><a href="https://www.fao.org/nepal">Nepal</a></p>'
                b'<p><a href="https://www.fao.org/x">Atlantis</a></p></div>'
                b'<div><h5>Links</h5><p><a href="https://www.un.org/?iso3=ZZZ">Not a country</a></p></div>')
        m49_list = json.dumps([{"m49": "524", "isoAlpha3": "NPL", "nameEN": "Nepal"}]).encode()
        rows = fao.parse(page, fao.names_to_iso3(m49_list))
        self.assertEqual([(r["native_country_name"], r["country_iso3"]) for r in rows],
                         [("Afghanistan", "AFG"), ("Nepal", "NPL"), ("Atlantis", "")])

    def test_a_hand_kept_list_needs_its_columns(self):
        good = "\n".join([
            "source_agency,aggregate_type_id,aggregate_type,native_aggregate_code,"
            "native_aggregate_name,country_iso3,native_country_name",
            "X,X_LIST,A list,L,A list,KEN,Kenya", ""])
        self.assertEqual(static.parse(good)[0]["country_iso3"], "KEN")
        with self.assertRaises(ValueError):
            static.parse("\n".join(["a,b", "1,2", ""]))

    def test_a_hand_kept_list_must_have_the_rows_its_table_states(self):
        good = "\n".join([
            "source_agency,aggregate_type_id,aggregate_type,native_aggregate_code,"
            "native_aggregate_name,country_iso3,native_country_name",
            "X,X_LIST,A list,L,A list,KEN,Kenya",
            "X,X_LIST,A list,L,A list,UGA,Uganda", ""])
        self.assertEqual(len(static.parse(good, stated=2)), 2)
        with self.assertRaises(ValueError):      # a line lost in an edit
            static.parse(good, stated=3)

    def test_every_hand_kept_list_in_sources_toml_reads_and_passes_the_checks(self):
        config = run_module.load_config(ROOT / "sources.toml")
        kept = {s: c for s, c in config.items() if c.get("file")}
        for source, settings in kept.items():
            with self.subTest(source=source):
                rows = sort_rows(static.fetch(settings))
                self.assertEqual(validate.structural(rows, int(settings.get("min_rows", 1))), [])
                self.assertEqual({r["source_agency"] for r in rows}, {settings["agency"]})
                self.assertTrue((ROOT / settings["file"]).with_suffix(".md").is_file())

    def test_every_source_in_sources_toml_says_what_identifies_a_country(self):
        config = run_module.load_config(ROOT / "sources.toml")
        for source, settings in config.items():
            with self.subTest(source=source):
                self.assertIn(settings.get("country_id"), run_module.COUNTRY_IDS)
                # A hand-kept list is coded by hand, and only a hand-kept list is.
                self.assertEqual(settings["country_id"] == "name, coded by hand",
                                 bool(settings.get("file")))

    def test_every_source_in_sources_toml_says_how_it_is_read(self):
        config = run_module.load_config(ROOT / "sources.toml")
        for source, settings in config.items():
            with self.subTest(source=source):
                self.assertIn(settings.get("read_from"), run_module.READ_FROM)
                # A list kept by hand is a file here with its notes beside it, and
                # only a list kept by hand is.
                kept = settings.get("file")
                self.assertEqual(settings["read_from"] == "list kept by hand", bool(kept))
                if kept:
                    self.assertTrue((ROOT / kept).is_file())
                    self.assertTrue((ROOT / kept).with_suffix(".md").is_file())

    def test_every_way_of_reading_is_one_of_the_four_ways_of_contact(self):
        self.assertEqual(list(run_module.CONTACT), ["API", "HTML", "static", "other"])
        self.assertEqual({way for way, _ in run_module.READ_FROM.values()},
                         set(run_module.CONTACT))
        for value, (way, _) in run_module.READ_FROM.items():
            with self.subTest(value=value):
                # The value in sources.toml says the way itself, in its own words.
                self.assertTrue(value.startswith({"API": "API", "HTML": "web page",
                                                  "static": "list kept by hand",
                                                  "other": "file"}[way]))

    def test_contact_gives_the_way_the_format_and_every_address_main_first(self):
        found = run_module.contact({"read_from": "web page (HTML)", "url": "https://a.example/",
                                    "non_borrowing_url": "https://a.example/nb",
                                    "m49_url": "https://m49.example/", "min_rows": 5})
        self.assertEqual((found.by, found.format, found.file), ("HTML", "web page", ""))
        self.assertEqual(list(found.addresses.items()),
                         [("url", "https://a.example/"), ("m49_url", "https://m49.example/"),
                          ("non_borrowing_url", "https://a.example/nb")])

    def test_a_hand_kept_list_names_its_file_and_its_notes(self):
        found = run_module.contact({"read_from": "list kept by hand", "file": "static/adb.csv",
                                    "url": "https://www.adb.org/about"})
        self.assertEqual((found.by, found.file, found.notes),
                         ("static", "static/adb.csv", "static/adb.md"))
        self.assertEqual(run_module.contact_address(found),
                         "`static/adb.csv`, `static/adb.md`; copied from "
                         "[www.adb.org](https://www.adb.org/about)")

    def test_a_source_that_does_not_say_how_it_is_read_is_shown_so(self):
        self.assertEqual(run_module.contact({}).by, run_module.NOT_STATED)
        self.assertEqual(run_module.contact({"read_from": "carrier pigeon"}).by,
                         run_module.NOT_STATED)

    def test_an_address_the_run_fills_in_is_not_a_link(self):
        self.assertEqual(run_module.address("https://h.example/wmr{edition}.xlsx"),
                         "h.example (the full address is filled in by the run)")
        self.assertEqual(run_module.address("https://h.example/a?b=1"),
                         "[h.example](https://h.example/a?b=1)")


    def test_a_world_bank_group_with_no_members_is_refused(self):
        with self.assertRaises(ValueError):
            world_bank.parse_group(json.dumps([{"page": 1, "pages": 1}, []]).encode(), "FCV", "x")

    def test_bis_gives_a_row_per_group_above_the_country_and_skips_the_totals(self):
        def node(code, children=()):
            return {"code": "urn:sdmx:org.sdmx.infomodel.codelist.Code=BIS:CL(1.0)." + code,
                    "hierarchicalCodes": list(children)}
        tree = json.dumps({"data": {"hierarchicalCodelists": [{"hierarchies": [{"hierarchicalCodes": [
            node("5J", [node("5Z", [node("5R", [node("4L", [node("AU"), node("1C")])]),
                                    node("4T", [node("KE")])])])]}]}]}}).encode()
        labels = bis.parse_labels(json.dumps({"data": {"codelists": [{"codes": [
            {"id": "5R", "name": "Advanced economies"}, {"id": "4L", "name": "Other advanced"},
            {"id": "4T", "names": {"en": "Emerging market and developing economies"}},
            {"id": "AU", "name": "Australia"}]}]}}).encode())
        countries = bis.iso2_to_country(json.dumps([
            {"m49": "036", "isoAlpha2": "AU", "isoAlpha3": "AUS"},
            {"m49": "404", "isoAlpha2": "KE", "isoAlpha3": "KEN"}]).encode())
        rows = bis.parse(tree, labels, countries)
        got = sorted((r["native_aggregate_code"], r["native_aggregate_name"], r["country_iso3"]) for r in rows)
        self.assertEqual(got, [("4L", "Other advanced", "AUS"),
                               ("4T", "Emerging market and developing economies", "KEN"),
                               ("5R", "Advanced economies", "AUS")])
        with self.assertRaises(bis.JoinError):
            bis.parse(tree, labels, countries, max_unmapped=0)

    def test_unctad_keeps_each_groups_members_and_drops_the_world_total(self):
        table = "\n".join([
            "Parent_Code,Parent_Label,Child_Code,Child_Label",
            "0000,World,404,Kenya",
            "1610,LDCs (Least developed countries),004,Afghanistan",
            "3916,G20 (Group of Twenty),076,Brazil",
            "3916,G20 (Group of Twenty),0000u,World n.e.s.", ""]).encode()
        countries = unctad.m49_to_country(json.dumps([
            {"m49": "004", "isoAlpha2": "AF", "isoAlpha3": "AFG"},
            {"m49": "076", "isoAlpha2": "BR", "isoAlpha3": "BRA"},
            {"m49": "404", "isoAlpha2": "KE", "isoAlpha3": "KEN"}]).encode())
        rows = unctad.parse(table, countries)
        got = sorted((r["native_aggregate_code"], r["native_aggregate_name"], r["country_iso3"]) for r in rows)
        self.assertEqual(got, [("1610", "LDCs (Least developed countries)", "AFG"),
                               ("3916", "G20 (Group of Twenty)", "BRA")])
        with self.assertRaises(unctad.JoinError):
            unctad.parse(table, countries, max_unmapped=0)

    def test_uis_keeps_only_unescos_own_groups(self):
        rows = uis.parse(uis_zip(UIS_TABLE))
        got = sorted((r["aggregate_type_id"], r["native_aggregate_code"], r["country_iso3"]) for r in rows)
        self.assertEqual(got, [("unesco_uis_region", "South and West Asia", "AFG"),
                               ("unesco_uis_region", "World", "AFG"),
                               ("unesco_uis_sids", "SIDS", "FJI")])

    def test_uis_tries_release_months_newest_first_and_not_the_future(self):
        import datetime
        versions = json.dumps([{"version": "20261207-ab"}, {"version": "20260507-cd"},
                               {"version": "20270101-ef"}]).encode()
        months = uis.candidate_months(versions, datetime.date(2026, 12, 9))
        self.assertEqual(months[:3], ["202612", "202611", "202610"])
        self.assertEqual(len(months), 25)
        self.assertEqual(uis.candidate_months(b"not json", datetime.date(2026, 1, 15))[:2],
                         ["202601", "202512"])

    def test_uis_skips_a_missing_folder_but_not_an_outage(self):
        import datetime
        from pipeline.http import NotFound
        day = datetime.date(2026, 12, 9)
        config = {"url": "x/{month}/f.zip", "versions_url": "v"}
        asked, checks = [], []

        def get(url, valid=None):
            asked.append(url)
            checks.append(valid)
            if url == "v":
                return b"[]"
            if "202612" in url:
                raise NotFound(url)
            return uis_zip(UIS_TABLE)

        self.assertEqual(len(uis.fetch(config, get=get, today=day)), 3)
        self.assertEqual(asked, ["v", "x/202612/f.zip", "x/202611/f.zip"])
        self.assertEqual(checks, [None, http.is_zip, http.is_zip])    # each file must be a zip

        def outage(url, valid=None):
            if url == "v":
                return b"[]"
            raise FetchError("timed out")

        with self.assertRaises(FetchError):
            uis.fetch(config, get=outage, today=day)

    def test_uis_tries_a_page_again_but_moves_past_a_missing_folder_at_once(self):
        """The real http.get: 404 for December, then a web page and the zip for November."""
        import datetime
        answers = {"https://uis.example/v": [b"[]"],
                   "https://uis.example/202612/f.zip": [urllib.error.HTTPError(
                       "https://uis.example/202612/f.zip", 404, "Not Found", {}, None)],
                   "https://uis.example/202611/f.zip": [
                       b"<!DOCTYPE html><html><body>Please wait</body></html>",
                       uis_zip(UIS_TABLE)]}
        asked, pauses = [], []

        def urlopen(request, timeout):
            asked.append(request.full_url)
            answer = answers[request.full_url].pop(0)
            if isinstance(answer, BaseException):
                raise answer
            return io.BytesIO(answer)

        config = {"url": "https://uis.example/{month}/f.zip",
                  "versions_url": "https://uis.example/v"}
        with mock.patch.object(http.urllib.request, "urlopen", urlopen), \
                mock.patch.object(http.time, "sleep", pauses.append):
            rows = uis.fetch(config, http.get, datetime.date(2026, 12, 21))
        self.assertEqual(len(rows), 3)
        self.assertEqual(asked, ["https://uis.example/v", "https://uis.example/202612/f.zip",
                                 "https://uis.example/202611/f.zip",
                                 "https://uis.example/202611/f.zip"])
        self.assertEqual(pauses, [15])               # one pause, before the second try
        self.assertTrue(all(not left for left in answers.values()))

    def test_uis_holds_when_a_folder_never_sends_a_zip_and_reads_no_older_one(self):
        """Only a 404 means 'no release here': a page on every try must not let November pass for current."""
        import datetime
        page = b"<!DOCTYPE html><html><body>Please wait</body></html>"
        answers = {"https://uis.example/v": [b"[]"],
                   "https://uis.example/202612/f.zip": [page] * 5,
                   "https://uis.example/202611/f.zip": [uis_zip(UIS_TABLE)]}
        asked, pauses = [], []

        def urlopen(request, timeout):
            asked.append(request.full_url)
            return io.BytesIO(answers[request.full_url].pop(0))

        config = {"url": "https://uis.example/{month}/f.zip",
                  "versions_url": "https://uis.example/v"}
        with mock.patch.object(http.urllib.request, "urlopen", urlopen), \
                mock.patch.object(http.time, "sleep", pauses.append), \
                self.assertRaises(FetchError) as caught:
            uis.fetch(config, http.get, datetime.date(2026, 12, 21))
        self.assertIn("is not the file expected; it begins '<!DOCTYPE html>", str(caught.exception))
        self.assertNotIn("https://uis.example/202611/f.zip", asked)
        self.assertEqual(pauses, [15, 30, 60, 120])


class SourcesPage(unittest.TestCase):
    """docs/SOURCES.md is written from sources.toml and never edited by hand."""

    def setUp(self):
        self.config = run_module.load_config(ROOT / "sources.toml")

    @SKIP_DOC_CHECKS
    def test_the_page_is_what_sources_toml_gives(self):
        # If this fails: python -m pipeline sources-doc, then commit docs/SOURCES.md.
        self.assertEqual((ROOT / sources_doc.PAGE).read_text(encoding="utf-8"),
                         sources_doc.page(self.config))

    def test_each_source_is_under_its_own_way_with_every_address(self):
        text = sources_doc.page(self.config)
        sections = {}
        for part in text.split("\n## ")[1:]:
            heading, _, body = part.partition("\n")
            sections[heading] = body
        self.assertEqual([h for h in sections if h in run_module.CONTACT],
                         [w for w in run_module.CONTACT
                          if any(run_module.contact(s).by == w for s in self.config.values())])
        for source, settings in self.config.items():
            with self.subTest(source=source):
                found = run_module.contact(settings)
                cell = f"| [{source}](sources/{source}.md) |"
                rows = [line for heading, body in sections.items() for line in body.splitlines()
                        if line.startswith(cell)]
                self.assertEqual(len(rows), 1)
                self.assertIn(cell, sections[found.by])
                for url in found.addresses.values():
                    self.assertIn(url, rows[0])
                for kept in (found.file, found.notes):
                    if kept:
                        self.assertIn(f"](../{kept})", rows[0])
                        self.assertTrue((ROOT / kept).is_file())

    def test_the_command_writes_the_page_and_its_check_finds_a_stale_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = root / "sources.toml"
            config.write_text('[x]\nagency = "X"\nenabled = true\nread_from = "API (JSON)"\n'
                              'country_id = "ISO3"\nurl = "https://x.example/"\nmin_rows = 5\n'
                              '[x.about]\nname = "Agency X"\ntitle = "its groups"\n'
                              'groupings = "two groups"\npage = "https://x.example/groups"\n'
                              'licence = "CC BY 4.0"\nterms = "https://x.example/terms"\n'
                              'update_cycle = "yearly"\ncitation = "Agency X (2026)."\n'
                              'checked = 2026-12-19\n', encoding="utf-8")
            readme = root / "README.md"
            readme.write_text("# r\n\n<!-- sources table: begin -->\nold\n"
                              "<!-- sources table: end -->\n", encoding="utf-8")
            page, sheet = root / "docs" / "SOURCES.md", root / "docs" / "sources" / "x.md"
            args = ["sources-doc", "--config", str(config), "--page", str(page), "--root", tmp]
            check = lambda: cli.main(args + ["--check"])
            with mock.patch("sys.stdout", io.StringIO()):
                self.assertEqual(check(), 1)                       # no page, no sheet yet
                self.assertEqual(cli.main(args), 0)
                self.assertEqual(check(), 1)                       # the sheet is not written
                sheet.write_text(sheet.read_text(encoding="utf-8").replace(
                    fact_sheets.PLACEHOLDER, "Written."), encoding="utf-8")
                self.assertEqual(check(), 0)
                page.write_text(page.read_text(encoding="utf-8") + "edited by hand\n",
                                encoding="utf-8")
                self.assertEqual(check(), 1)
                self.assertEqual(cli.main(args), 0)
                stale = sheet.read_text(encoding="utf-8").replace("at least 5 rows",
                                                                  "at least 9 rows")
                sheet.write_text(stale, encoding="utf-8")
                self.assertEqual(check(), 1)                       # its facts were edited
                self.assertEqual(cli.main(args), 0)
                self.assertEqual(check(), 0)
                config.write_text(config.read_text(encoding="utf-8").replace(
                    'citation = "Agency X (2026)."\n', ""), encoding="utf-8")
                with mock.patch("sys.stdout", io.StringIO()) as out:
                    self.assertEqual(check(), 1)                   # an about field is missing
                self.assertIn("sources.toml: x: about.citation is missing", out.getvalue())
                config.write_text(config.read_text(encoding="utf-8").replace(
                    "min_rows = 5\n", 'min_rows = 5\ncodes = "T"\n'), encoding="utf-8")
                with mock.patch("sys.stdout", io.StringIO()) as out:
                    self.assertEqual(check(), 1)                   # a codebook declaration is malformed
                self.assertIn("sources.toml: x: codes is not a table per classification "
                              "([x.codes.<aggregate_type_id>])", out.getvalue())
            self.assertNotIn("edited by hand", page.read_text(encoding="utf-8"))
            written = sheet.read_text(encoding="utf-8")
            self.assertIn("at least 5 rows", written)
            self.assertIn("Written.", written)                     # the hand text stays
            self.assertTrue(written.startswith("# Agency X: its groups (`x`)\n"))
            self.assertIn("| citation | Agency X (2026). |", written)
            self.assertIn("| Agency X | [x](docs/sources/x.md) | API (JSON) | two groups |",
                          readme.read_text(encoding="utf-8"))

    @SKIP_DOC_CHECKS
    def test_the_readme_table_of_sources_is_what_sources_toml_gives(self):
        # If this fails: python -m pipeline sources-doc, then commit README.md.
        readme = (ROOT / sources_doc.README).read_text(encoding="utf-8")
        self.assertEqual(fact_sheets.block(readme, sources_doc.README_TABLE),
                         sources_doc.readme_table(self.config))

    def test_the_readme_table_has_every_source_but_the_m49_list_once(self):
        table = sources_doc.readme_table(self.config)
        for source in self.config:
            with self.subTest(source=source):
                self.assertEqual(table.count(f"[{source}](docs/sources/{source}.md)"),
                                 0 if source == run_module.M49 else 1)

    def test_the_page_links_each_source_to_its_fact_sheet(self):
        text = sources_doc.page(self.config)
        for source in self.config:
            with self.subTest(source=source):
                self.assertIn(f"| [{source}](sources/{source}.md) |", text)


class FactSheets(unittest.TestCase):
    """docs/sources/<source>.md: one sheet per source, its facts written from sources.toml."""

    STATIC = {"agency": "ADB", "enabled": True, "read_from": "list kept by hand",
              "country_id": "name, coded by hand", "file": "static/adb.csv", "rows": 69,
              "min_rows": 69, "url": "https://www.adb.org/about"}

    @SKIP_DOC_CHECKS
    def test_every_source_has_a_written_sheet_whose_facts_are_current(self):
        # If this fails: python -m pipeline sources-doc, then write what it lists.
        self.assertEqual(fact_sheets.problems(run_module.load_config(ROOT / "sources.toml"),
                                              ROOT), [])

    def test_a_new_sheet_has_every_section_both_blocks_and_placeholders(self):
        text = fact_sheets.new_sheet("adb", self.STATIC, ROOT)
        self.assertEqual(fact_sheets.headings(text), [h for h, _ in fact_sheets.SECTIONS])
        self.assertEqual(fact_sheets.block(text, fact_sheets.FACTS),
                         fact_sheets.facts("adb", self.STATIC, ROOT))
        self.assertIsNotNone(fact_sheets.block(text, fact_sheets.SNAPSHOT))
        # The opening paragraph, seven sections, and the note after the snapshot; the
        # terms and citation come from the about record.
        self.assertEqual(text.count(fact_sheets.PLACEHOLDER), 9)
        self.assertIsNotNone(fact_sheets.block(text, fact_sheets.ABOUT_BLOCK))

    def test_the_facts_name_the_way_the_files_the_code_and_every_check(self):
        text = fact_sheets.facts("adb", self.STATIC, ROOT)
        for expected in ("| contacted by | static: CSV file in this repository",
                         "| copied from | <https://www.adb.org/about> |",
                         "[`static/adb.csv`](../../static/adb.csv)",
                         "[`static/adb.md`](../../static/adb.md)",
                         "| read by | `pipeline/sources/static.py`, function `fetch` |",
                         "exactly 69 rows, the number its table states; at least 69 rows",
                         "| read daily | yes |"):
            self.assertIn(expected, text)
        # A file in this repository is read at once: no time budget is named.
        self.assertNotIn("seconds", text)
        api = fact_sheets.facts("x", {"agency": "X", "read_from": "API (JSON)",
                                      "url": "https://a.example/"}, ROOT)
        self.assertIn("within 600 seconds, retries included (the default) |", api)
        self.assertIn("no more than 5% of its published rows lost", api)
        # The M49 list is held only when it comes back short or late.
        m49 = fact_sheets.facts("m49", {"agency": "UNSD", "read_from": "API (JSON)",
                                        "url": "https://a.example/", "min_rows": 200}, ROOT)
        self.assertIn("| checks | at least 200 rows; an answer within 600 seconds", m49)
        self.assertNotIn("lost in one run", m49)
        wb = fact_sheets.facts("world_bank", {"agency": "WORLD_BANK", "read_from": "API (JSON)",
                                              "url": "https://a.example/", "groups": ["A", "B"],
                                              "groups_url": "https://a.example/{code}",
                                              "budget_seconds": 720, "max_unmapped": 7}, ROOT)
        for expected in ("| groups queried | 2, listed as `groups` in `sources.toml` |",
                         "`groups_url`: `https://a.example/{code}` (the run fills in",
                         "at least 1 row;",
                         "within 720 seconds, retries included |",
                         "no more than 7 entries",
                         "| tested in | `tests/test_pipeline.py` |",
                         "| read daily | no: `enabled = false` |"):
            self.assertIn(expected, wb)

    def test_a_refresh_keeps_the_hand_text_and_rewrites_only_the_facts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            config = {"adb": self.STATIC}
            path = fact_sheets.sheet_path(root, "adb")
            path.parent.mkdir(parents=True)
            text = fact_sheets.new_sheet("adb", self.STATIC, root).replace(
                fact_sheets.PLACEHOLDER, "By hand.")
            path.write_text(text.replace("exactly 69 rows", "exactly 70 rows"), encoding="utf-8")
            self.assertEqual(fact_sheets.problems(config, root),
                             ["docs/sources/adb.md: its facts are not what sources.toml gives"])
            fixed = fact_sheets.sheets(config, root)[path]
            self.assertEqual(fixed, text)
            (root / "docs" / "sources" / "gone.md").write_text("old", encoding="utf-8")
            path.write_text(fixed.replace("## History", "## Story"), encoding="utf-8")
            found = fact_sheets.problems(config, root)
            self.assertEqual(len(found), 2)
            self.assertIn("docs/sources/adb.md: its sections are not, in order:", found[0])
            self.assertEqual(found[1], "docs/sources/gone.md: no such source in sources.toml")

    def test_the_about_record_writes_the_title_and_its_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            settings = dict(self.STATIC, about=dict(Catalogue.ABOUT))
            path = fact_sheets.sheet_path(root, "adb")
            path.parent.mkdir(parents=True)
            text = fact_sheets.sheet("adb", settings, root).replace(fact_sheets.PLACEHOLDER,
                                                                    "By hand.")
            path.write_text(text, encoding="utf-8")
            self.assertEqual(fact_sheets.problems({"adb": settings}, root), [])
            self.assertTrue(text.startswith("# World Health Organization: WHO regions (`adb`)\n"))
            self.assertIn("| licence or terms for reuse | CC BY-NC-SA 3.0 IGO |", text)
            changed = dict(settings, about=dict(Catalogue.ABOUT, licence="CC BY 4.0",
                                                title="Regions"))
            self.assertEqual(fact_sheets.problems({"adb": changed}, root), [
                "docs/sources/adb.md: its about block is not what sources.toml gives",
                "docs/sources/adb.md: its title is not what the about record gives"])
            fixed = fact_sheets.sheets({"adb": changed}, root)[path]
            self.assertTrue(fixed.startswith("# World Health Organization: Regions (`adb`)\n"))
            self.assertIn("| licence or terms for reuse | CC BY 4.0 |", fixed)
            self.assertNotIn("CC BY-NC-SA", fixed)
            self.assertEqual(fixed.count("By hand."), text.count("By hand."))

    def test_the_snapshot_counts_each_classification_and_group(self):
        text = fact_sheets.snapshot("who", WHO, {"last_changed": "2026-12-18"})
        self.assertIn("4 rows: 3 groups in 1 classification, covering 4 countries and areas. "
                      "The rows last changed on 2026-12-18.", text)
        self.assertIn("| `WHO_REG_GLOBAL` | WHO regions | 3 | 4 | 4 |", text)
        self.assertIn("| `WHO_REG_GLOBAL` | `AFR` | Africa | 2 |", text)
        self.assertIn("Every group:", text)
        self.assertNotIn("<details>", text)
        many = [dict(WHO[0], native_aggregate_code=f"G{i}", native_aggregate_name=f"G {i}")
                for i in range(13)]
        self.assertIn("<details><summary>Every group (13)</summary>",
                      fact_sheets.snapshot("who", many, {}))
        self.assertIn("1 group in", fact_sheets.snapshot("who", WHO[:1], {}))


def _zip_file() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("a.txt", "a")
    return buffer.getvalue()


#: A whole zip file, as an .xlsx file is.
ZIP_FILE = _zip_file()


class Retries(unittest.TestCase):
    """http.get: what is tried again, how often, and how long that can take."""

    def go(self, answers, valid=None):
        """Run http.get against `answers`, one per attempt: an exception or a body."""
        calls, pauses = [], []

        def urlopen(request, timeout):
            calls.append(timeout)
            answer = answers[len(calls) - 1]
            if isinstance(answer, BaseException):
                raise answer
            return io.BytesIO(answer)

        with mock.patch.object(http.urllib.request, "urlopen", urlopen), \
                mock.patch.object(http.time, "sleep", pauses.append):
            try:
                result = http.get("https://example.org/x", valid=valid)
            except FetchError as exc:
                result = exc
        return result, calls, pauses

    def test_a_timeout_is_tried_five_times_with_doubling_pauses(self):
        result, calls, pauses = self.go([TimeoutError("The read operation timed out")] * 5)
        self.assertIsInstance(result, FetchError)
        self.assertIn("failed after 5 attempts (TimeoutError", str(result))
        self.assertEqual((calls, pauses), ([60] * 5, [15, 30, 60, 120]))

    def test_an_answer_on_the_last_attempt_is_used(self):
        server_error = urllib.error.HTTPError("u", 503, "Service Unavailable", {}, None)
        result, calls, _ = self.go([ConnectionResetError("reset"), server_error,
                                    TimeoutError("slow"), urllib.error.URLError("down"), b"body"])
        self.assertEqual((result, len(calls)), (b"body", 5))

    def test_a_client_error_is_an_answer_and_not_tried_again(self):
        for code, kind in ((400, FetchError), (404, http.NotFound)):
            with self.subTest(code=code):
                result, calls, _ = self.go([urllib.error.HTTPError("u", code, "x", {}, None)])
                self.assertIsInstance(result, kind)
                self.assertEqual(len(calls), 1)

    def test_a_body_that_is_not_the_file_expected_is_tried_again(self):
        page = b"<!DOCTYPE html>\n<html>"
        result, calls, pauses = self.go([page, page, ZIP_FILE], valid=http.is_zip)
        self.assertEqual((result, len(calls), pauses), (ZIP_FILE, 3, [15, 30]))

    def test_a_body_refused_every_time_says_how_it_began(self):
        page = b'<!DOCTYPE html>\n<html lang="en">'
        result, calls, pauses = self.go([page] * 5, valid=http.is_zip)
        self.assertIsInstance(result, FetchError)
        self.assertEqual(str(result), "https://example.org/x failed after 5 attempts (the body "
                                      "(32 bytes) is not the file expected; it begins "
                                      "'<!DOCTYPE html> <html lang=?en?>')")
        self.assertEqual((len(calls), pauses), (5, [15, 30, 60, 120]))

    def test_without_a_check_any_body_is_taken(self):
        result, calls, _ = self.go([b"<html>"])
        self.assertEqual((result, len(calls)), (b"<html>", 1))

    def test_a_zip_file_is_whole_or_it_is_not_one(self):
        self.assertTrue(http.is_zip(ZIP_FILE))
        for body in (ZIP_FILE[:len(ZIP_FILE) // 2], ZIP_FILE[:4], b"<html></html>", b""):
            self.assertFalse(http.is_zip(body), body[:8])

    def test_a_glimpse_is_short_and_safe_in_a_table(self):
        self.assertEqual(http.glimpse(b"<p>a|b</p>\r\n\t<b>\xff"), "<p>a?b</p> <b>?")
        self.assertEqual(http.glimpse(b"x" * 100), "x" * 40)

    def test_every_budget_outlasts_one_url_that_fails_every_attempt(self):
        # 5 x 60 seconds of waiting, and 15 + 30 + 60 + 120 of pauses.
        self.assertEqual(http.worst_case_seconds(), 525)
        self.assertGreater(run_module.DEFAULT_BUDGET, http.worst_case_seconds())
        config = run_module.load_config(ROOT / "sources.toml")
        for source, settings in config.items():
            with self.subTest(source=source):
                self.assertGreater(float(settings.get("budget_seconds", run_module.DEFAULT_BUDGET)),
                                   http.worst_case_seconds())
        # The World Bank's groups share its budget after two queries made one by one.
        self.assertGreaterEqual(float(config["world_bank"]["budget_seconds"]),
                                http.worst_case_seconds() + 120)


class GetAll(unittest.TestCase):
    def test_bodies_come_back_in_the_order_asked_whatever_finishes_first(self):
        first_may_finish = threading.Event()

        def get(url):
            if url == "a":
                first_may_finish.wait(2)        # "a" answers last
            elif url == "d":
                first_may_finish.set()
            return url.encode()

        self.assertEqual(http.get_all(["a", "b", "c", "d"], get=get, workers=4),
                         [b"a", b"b", b"c", b"d"])

    def test_the_questions_are_asked_at_the_same_time(self):
        # Each answer waits until three questions are open at once. Asked one
        # after another, the barrier would time out and the call would fail.
        barrier = threading.Barrier(3, timeout=5)

        def get(url):
            barrier.wait()
            return url.encode()

        self.assertEqual(http.get_all(["x", "y", "z"], get=get, workers=3), [b"x", b"y", b"z"])

    def test_one_failure_fails_the_whole_call_and_starts_nothing_new(self):
        asked = []

        def get(url):
            asked.append(url)
            if url == "b":
                raise FetchError("b failed after 5 attempts (HTTP 503)")
            return url.encode()

        with self.assertRaisesRegex(FetchError, "b failed"):
            http.get_all(["a", "b", "c"], get=get, workers=1)
        self.assertEqual(asked, ["a", "b"])

    def test_no_urls_is_an_empty_list(self):
        self.assertEqual(http.get_all([], get=lambda url: b"never"), [])

    def test_with_return_exceptions_every_url_is_asked_and_a_failure_keeps_its_place(self):
        asked = []

        def get(url):
            asked.append(url)
            if url == "b":
                raise FetchError("b failed after 5 attempts (HTTP 503)")
            return url.encode()

        answers = http.get_all(["a", "b", "c"], get=get, workers=1, return_exceptions=True)
        self.assertEqual(asked, ["a", "b", "c"])
        self.assertEqual((answers[0], answers[2]), (b"a", b"c"))
        self.assertIsInstance(answers[1], FetchError)


class Determinism(unittest.TestCase):
    def test_row_order_does_not_change_the_bytes(self):
        self.assertEqual(store.dumps(WB), store.dumps(list(reversed(WB))))

    def test_files_use_lf_and_the_declared_columns(self):
        data = store.dumps(WHO)
        self.assertNotIn(b"\r", data)
        self.assertEqual(data.split(b"\n")[0].decode(), ",".join(COLUMNS))


class Checks(unittest.TestCase):
    def test_no_rows_is_a_problem(self):
        self.assertEqual(validate.structural([]), ["the source returned no rows"])

    def test_a_repeated_membership_is_a_problem(self):
        rows = sort_rows(WHO + WHO[:1])
        self.assertTrue(any("more than once" in p for p in validate.structural(rows)))

    def test_a_blank_required_column_is_a_problem(self):
        rows = sort_rows([dict(WHO[0], country_iso3="")] + WHO[1:])
        self.assertTrue(any("empty country_iso3" in p for p in validate.structural(rows)))

    def test_a_small_change_passes_and_a_lost_grouping_does_not(self):
        moved = [dict(r, native_aggregate_code="EUR", native_aggregate_name="Europe")
                 if r["country_iso3"] == "BRA" else r for r in WHO]
        problems = validate.against_previous(sort_rows(WHO), sort_rows(moved), 0.3)
        self.assertTrue(any("AMR" in p for p in problems))
        one_moved = [dict(r, native_aggregate_code="EUR", native_aggregate_name="Europe")
                     if r["country_iso3"] == "KEN" else r for r in WHO]
        self.assertEqual(validate.against_previous(sort_rows(WHO), sort_rows(one_moved), 0.3), [])


class NameChecks(unittest.TestCase):
    REFERENCE = {code: {"name_en": name} for code, name in (
        ("ALB", "Albania"), ("BDI", "Burundi"), ("BRN", "Brunei Darussalam"), ("CHN", "China"),
        ("COD", "Democratic Republic of the Congo"), ("COG", "Congo"))}

    @staticmethod
    def rows(*pairs):
        return [{"country_iso3": code, "native_country_name": name} for code, name in pairs]

    def test_each_code_and_name_goes_in_one_of_four_bins_once(self):
        result = name_check.check({"a": self.rows(
            ("ALB", "Albania"), ("ALB", "Albania"),           # one pair, counted once
            ("ALB", "Republic of Albania"), ("COD", "Congo"), ("BRN", "Negara Brunei Darussalam"),
            ("", "Albania"), ("ALB", " "))}, self.REFERENCE)  # blanks show in "missing fields"
        self.assertEqual(result.counts["a"], {"M49 name": 1, "other spelling": 1,
                                              "another country's name": 1, "not matched": 1})
        self.assertEqual(result.another_country,
                         [{"source": "a", "country_iso3": "COD", "name": "Congo", "name_is": "COG"}])
        self.assertEqual([(o["country_iso3"], o["name"]) for o in result.not_matched],
                         [("BRN", "Negara Brunei Darussalam")])
        crosswalk = {(r["country_iso3"], r["native_country_name"]): (r["match"], r["name_is"])
                     for r in name_check.crosswalk({"a": self.rows(("COD", "Congo"), ("ALB", "Albania"))},
                                                   self.REFERENCE)}
        self.assertEqual(crosswalk, {("COD", "Congo"): ("another country's name", "COG"),
                                     ("ALB", "Albania"): ("M49 name", "ALB")})

    def test_the_hint_for_an_orphan_is_the_name_it_begins_not_the_most_alike_letters(self):
        official = {code: entry["name_en"] for code, entry in self.REFERENCE.items()}
        folded = {names.fold(name): code for code, name in official.items()}
        hint = lambda name: name_check._closest(names.fold(name), folded, official)
        # Letters alone would offer Burundi for Brunei. Beginning with an M49 name
        # is a hint only with little left over: Hong Kong is not China. Too short
        # a name gets no hint.
        self.assertEqual([hint(n) for n in ("Brunei", "Congo (the)", "China, Hong Kong SAR", "Bur")],
                         ["Brunei Darussalam (BRN)", "Congo (COG)", "", ""])

    def test_st_and_the_at_either_end_are_tidied_before_a_name_is_matched(self):
        known = names.index_names([("LCA", "Saint Lucia"), ("PHL", "Philippines"), ("COG", "Congo"),
                                   ("COD", "Democratic Republic of the Congo")])
        self.assertEqual([names.resolve(n, known) for n in (
            "St Lucia", "St. Lucia", "Stlucia", "Philippines (the)", "the Republic of Naoero",
            "Congo, Dem. Rep.")], ["LCA", "LCA", "", "PHL", "NRU", "COD"])

    def test_the_idb_keeps_a_name_without_the_before_a_formal_opening(self):
        # The IDB keeps the first form of each stretch that matches: whole, then
        # without "the". A name published before the matching rules grew must not change.
        from pipeline.sources import dev_banks
        known = names.index_names([("BHS", "Bahamas"), ("CHN", "China"), ("HRV", "Croatia")])
        self.assertEqual(dev_banks.names_in("the Bahamas, the People's Republic of China, Croatia", known),
                         ["the Bahamas", "People's Republic of China", "Croatia"])

    def test_one_name_given_two_codes_is_listed(self):
        result = name_check.check({"a": self.rows(("COD", "Congo")), "b": self.rows(("COG", "Congo"))},
                                  self.REFERENCE)
        self.assertEqual(result.one_name_two_codes,
                         [{"name": "Congo", "codes": {"COD": ["a"], "COG": ["b"]}}])
        self.assertEqual(result.total()["another country's name"], 1)

    def test_names_in_another_script_are_orphans_and_not_one_name(self):
        result = name_check.check({"a": self.rows(("JPN", "日本")), "b": self.rows(("KOR", "한국"))},
                                  self.REFERENCE)
        self.assertEqual(result.one_name_two_codes, [])
        self.assertEqual([(o["country_iso3"], o["closest"]) for o in result.not_matched],
                         [("JPN", ""), ("KOR", "")])

    def test_the_summary_lists_each_problem_name(self):
        check = name_check.check({"a": self.rows(("COD", "Congo"), ("ALB", "Albania | Shqipëria")),
                                  "b": self.rows(("COG", "Congo"))}, self.REFERENCE)
        summary = run_module.summary(run_module.Report(date="2026-01-01", names=check))
        self.assertIn("**Another country's name (1).**", summary)
        self.assertIn("| a | COD | Congo | COG |", summary)
        self.assertIn("**One name, different codes (1).**", summary)
        self.assertIn("| Congo | COD (a); COG (b) |", summary)
        self.assertIn("**Not matched (1).**", summary)
        self.assertIn("| a | ALB | Albania \\| Shqipëria |", summary)   # a | in a name is escaped


class Runs(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.data = Path(self._tmp.name) / "data"
        self.addCleanup(self._tmp.cleanup)

    def go(self, who_fetch, wb_fetch=None, day="2026-01-01", **kwargs):
        fetchers = {"who": who_fetch, "world_bank": wb_fetch or returning(WB)}
        return run_module.run(CONFIG, self.data, fetchers, day, **kwargs)

    def snapshot(self):
        return {p.relative_to(self.data).as_posix(): p.read_bytes()
                for p in sorted(self.data.rglob("*")) if p.is_file()}

    def status(self, report):
        return {o.source: o.status for o in report.outcomes}

    def with_m49(self, m49_fetch, who_fetch, day):
        config = dict(CONFIG, m49={"agency": "UNSD", "enabled": True, "url": "m49://", "min_rows": 2})
        fetchers = {"m49": m49_fetch, "who": who_fetch, "world_bank": returning(WB)}
        return run_module.run(config, self.data, fetchers, day)

    def test_every_row_is_stamped_with_the_m49_code(self):
        no_alpha2 = [dict(r, country_iso2="") for r in WHO]
        self.with_m49(lambda s: m49.parse(M49), returning(no_alpha2), "2026-01-01")
        rows = store.read(self.data / "country_groupings.csv")
        codes = {(r["source_agency"], r["country_iso3"]): r["country_m49"] for r in rows}
        self.assertEqual(codes[("WHO", "KEN")], "404")
        self.assertEqual(codes[("WORLD_BANK", "NAM")], "516")
        self.assertEqual(codes[("WHO", "BRA")], "")          # not in this small list
        # A source with no alpha-2 gets it from the list; the World Bank's own is kept.
        iso2 = {(r["source_agency"], r["country_iso3"]): r["country_iso2"] for r in rows}
        self.assertEqual((iso2[("WHO", "NAM")], iso2[("WORLD_BANK", "NAM")]), ("NA", "NA"))
        self.assertTrue((self.data / "reference" / "m49.csv").is_file())

    def test_a_failed_m49_query_is_held_and_the_published_list_still_stamps(self):
        self.with_m49(lambda s: m49.parse(M49), returning(WHO), "2026-01-01")
        before = self.snapshot()

        def down(settings):
            raise FetchError("m49:// failed after 5 attempts (HTTP 503)")

        report = self.with_m49(down, returning(WHO), "2026-01-02")
        self.assertEqual(report.new_holds, ["m49"])
        after = self.snapshot()
        self.assertEqual(after["reference/m49.csv"], before["reference/m49.csv"])
        self.assertEqual(after["sources/who.csv"], before["sources/who.csv"])
        self.assertIn("m49", json.loads(after["alerts.json"]))
        again = self.with_m49(lambda s: m49.parse(M49), returning(WHO), "2026-01-03")
        self.assertEqual(again.recovered, ["m49"])

    def test_a_held_source_is_restamped_but_its_memberships_do_not_move(self):
        # Published before the M49 list was in use, then the source goes down
        # on the day the list arrives.
        self.go(returning(WHO))
        keys_before = {(r["native_aggregate_code"], r["country_iso3"])
                       for r in store.read(self.data / "sources" / "who.csv")}
        report = self.with_m49(lambda s: m49.parse(M49), raising, "2026-01-02")
        self.assertEqual(self.status(report)["who"], "held")
        rows = store.read(self.data / "sources" / "who.csv")
        self.assertEqual({(r["native_aggregate_code"], r["country_iso3"]) for r in rows}, keys_before)
        self.assertEqual({r["country_m49"] for r in rows if r["country_iso3"] == "KEN"}, {"404"})
        self.assertEqual(run_module.check(self.data), [])

    def test_first_run_writes_and_second_run_changes_nothing(self):
        first = self.go(returning(WHO))
        self.assertEqual(self.status(first), {"who": "new", "world_bank": "new"})
        self.assertTrue(first.files_changed)
        before = self.snapshot()
        second = self.go(returning(WHO), day="2026-01-02")
        self.assertEqual(self.status(second), {"who": "unchanged", "world_bank": "unchanged"})
        self.assertFalse(second.files_changed)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(run_module.check(self.data), [])

    def test_a_disabled_source_is_not_fetched(self):
        report = self.go(returning(WHO))
        self.assertNotIn("planned", self.status(report))

    def test_a_real_change_is_written_and_counted(self):
        self.go(returning(WHO))
        moved = [dict(r, native_aggregate_code="EUR", native_aggregate_name="Europe")
                 if r["country_iso3"] == "KEN" else r for r in WHO]
        report = self.go(returning(moved), day="2026-01-02")
        who_outcome = next(o for o in report.outcomes if o.source == "who")
        self.assertEqual((who_outcome.status, who_outcome.added, who_outcome.removed), ("changed", 1, 1))
        self.assertTrue(report.data_changed)
        provenance = json.loads((self.data / "provenance.json").read_text(encoding="utf-8"))
        self.assertEqual(provenance["who"]["last_changed"], "2026-01-02")
        self.assertEqual(provenance["world_bank"]["last_changed"], "2026-01-01")

    def summary_row(self, report, source):
        """One source's row of the Markdown summary, by column name."""
        lines = run_module.summary(report).splitlines()
        cells = lambda line: [c.strip() for c in line.strip().strip("|").split("|")]
        header = cells(lines[2])
        return dict(zip(header, cells(next(l for l in lines if l.startswith(f"| {source} |")))))

    def test_the_summary_counts_each_sources_groups_and_country_codes(self):
        report = self.go(returning(WHO))
        # WHO: BRA in AMR, NAM and KEN in AFR, CHE in EUR.
        who_row = self.summary_row(report, "who")
        self.assertEqual((who_row["groups"], who_row["unique country codes"]), ("3", "4"))
        # World Bank fixture: 11 rows, 9 groups across its classifications, 3 economies.
        wb_row = self.summary_row(report, "world_bank")
        self.assertEqual((wb_row["rows published"], wb_row["groups"], wb_row["unique country codes"]),
                         ("11", "9", "3"))

    def test_a_held_source_is_counted_on_the_rows_it_keeps(self):
        self.go(returning(WHO))
        report = self.go(returning(WHO[:1]), day="2026-01-02")     # too few rows: held
        row = self.summary_row(report, "who")
        self.assertEqual((row["status"], row["rows published"], row["groups"],
                          row["unique country codes"]), ("held", "4", "3", "4"))

    def test_the_m49_list_has_country_codes_but_no_groups(self):
        report = self.with_m49(lambda s: m49.parse(M49), returning(WHO), "2026-01-01")
        row = self.summary_row(report, "m49")
        self.assertEqual((row["groups"], row["unique country codes"], row["countries with a group"],
                          row["missing fields"]), ("", "3", "", "none"))

    def test_the_summary_names_each_agencys_country_id_and_checks_every_field(self):
        report = self.go(returning(WHO))
        who_row = self.summary_row(report, "who")
        self.assertEqual((who_row["agency's country id"], who_row["countries with a group"],
                          who_row["missing fields"], who_row["contacted by"]), ("M49", "4", "none", "API"))
        self.assertEqual(self.summary_row(report, "world_bank")["agency's country id"], "ISO3")

    def test_a_blank_country_name_is_published_and_counted(self):
        unnamed = [dict(r, native_country_name="") if r["country_iso3"] == "KEN" else r for r in WHO]
        report = self.go(returning(unnamed))
        row = self.summary_row(report, "who")
        self.assertEqual((row["status"], row["missing fields"], row["countries with a group"]),
                         ("new", "country name: 1", "4"))

    def test_a_country_listed_without_a_group_code_shows_in_the_counts(self):
        # The checks refuse such a row before it is published; the counts are
        # there to show it if one ever gets through.
        outcome = run_module.Outcome(source="who", status="unchanged")
        rows = [dict(r, native_aggregate_code="") if r["country_iso3"] == "KEN" else r for r in WHO]
        rows.append(dict(WHO[0], country_iso3=" "))          # and one with no country code
        run_module._count(outcome, rows)
        self.assertEqual((outcome.countries, outcome.countries_with_group, outcome.missing),
                         (4, 3, {"country code": 1, "group code": 1}))

    def section_table(self, report, heading):
        """The first table under a heading of the summary: {first cell: {column: cell}}."""
        lines = run_module.summary(report).splitlines()
        section = lines[lines.index(heading) + 1:]
        section = section[:next((i for i, l in enumerate(section) if l.startswith("#")), len(section))]
        start = next(i for i, l in enumerate(section) if l.startswith("|"))
        table = section[start:start + next((i for i, l in enumerate(section[start:])
                                            if not l.startswith("|")), len(section) - start)]
        cells = lambda line: [c.strip() for c in line.strip().strip("|").split("|")]
        header = cells(table[0])
        return {row[0]: dict(zip(header, row)) for row in map(cells, table[2:])}

    def agency_table(self, report):
        """The summary's table by agency: {agency: {column: cell}}."""
        return self.section_table(report, "### By agency")

    def test_the_summary_counts_each_agency_and_the_whole_table(self):
        report = self.go(returning(WHO))
        columns = ("sources", "contacted by", "rows published", "groups", "unique country codes",
                   "countries with a group", "missing fields")
        table = self.agency_table(report)
        self.assertEqual(list(table), ["WHO", "WORLD_BANK", "**all agencies**"])
        self.assertEqual({agency: tuple(row[c] for c in columns) for agency, row in table.items()},
                         {"WHO": ("who", "API", "4", "3", "4", "4", "none"),
                          "WORLD_BANK": ("world_bank", "API", "11", "9", "3", "3", "none"),
                          # BRA, CHE and NAM are in both: four countries, not seven.
                          "**all agencies**": ("2 sources", "API 2", "15", "12", "4", "4", "none")})
        saved = json.loads(json.dumps(report.to_dict()))          # as report.json has it
        self.assertEqual([a["agency"] for a in saved["agencies"]], ["WHO", "WORLD_BANK"])
        self.assertEqual(saved["total"]["sources"], ["who", "world_bank"])

    def test_an_agency_with_two_sources_counts_a_shared_country_once(self):
        members = [dict(r, aggregate_type_id="WHO_MEMBERSHIP", aggregate_type="WHO membership",
                        native_aggregate_code="M", native_aggregate_name="Member State")
                   for r in WHO]
        config = dict(CONFIG, who_members={"agency": "WHO", "enabled": True, "url": "whom://",
                                           "min_rows": 2, "country_id": "M49"})
        fetchers = {"who": returning(WHO), "who_members": returning(members),
                    "world_bank": returning(WB)}
        report = run_module.run(config, self.data, fetchers, "2026-01-01")
        table = self.agency_table(report)
        row = table["WHO"]
        self.assertEqual((row["sources"], row["rows published"], row["groups"],
                          row["unique country codes"], row["countries with a group"]),
                         ("who, who_members", "8", "4", "4", "4"))
        self.assertEqual(table["**all agencies**"]["sources"], "3 sources")

    def test_an_agency_names_each_way_its_sources_are_contacted_in_the_order_of_the_legend(self):
        config = {"wmr": {"read_from": "file (Excel)"}, "who": {"read_from": "API (JSON)"},
                  "who_members": {"read_from": "API (JSON)"}, "aa": {}}
        self.assertEqual(list(run_module._ways(config, ["wmr", "who", "who_members", "aa"]).items()),
                         [("API", 2), ("other", 1), (run_module.NOT_STATED, 1)])
        agency = run_module._agency("WHO", {"who", "wmr"}, WHO, config)
        report = run_module.Report(date="2026-01-01", agencies=[agency],
                                   total=run_module._agency("all agencies", {"who", "wmr", "aa"},
                                                            WHO, config))
        table = self.agency_table(report)
        self.assertEqual(table["WHO"]["contacted by"], "API, other")
        self.assertEqual(table["**all agencies**"]["contacted by"], "API 1, other 1, not stated 1")

    def test_the_summary_says_how_each_source_is_contacted(self):
        contact = run_module.contact
        outcomes = [
            run_module.Outcome("adb", "unchanged", agency="ADB", contact=contact(
                {"read_from": "list kept by hand", "file": "static/adb.csv",
                 "url": "https://www.adb.org/about"})),
            run_module.Outcome("wmr", "held", agency="WHO", contact=contact(
                {"read_from": "file (Excel)", "url": "https://h.example/wmr{edition}.xlsx",
                 "m49_url": "https://unstats.un.org/m49"})),
            run_module.Outcome("who", "unchanged", agency="WHO", contact=contact(
                {"read_from": "API (JSON)", "url": "https://xmart.example/REF",
                 "countries_url": "https://xmart.example/C", "m49_url": "https://u.example/"})),
            run_module.Outcome("ebrd", "unchanged", agency="EBRD", contact=contact(
                {"read_from": "web page (HTML)", "url": "https://www.ebrd.com/s.html"})),
        ]
        report = run_module.Report(date="2026-01-01", outcomes=outcomes, files_changed=True,
                                   new_holds=["wmr"],
                                   agencies=[run_module._agency("WHO", {"who"}, WHO)])
        text = run_module.summary(report)
        self.assertIn("4 sources: API 1, HTML 1, static 1, other 1.", text)
        for way in run_module.CONTACT:
            self.assertIn(f"- **{way}**: {run_module.CONTACT[way]}", text)
        table = self.section_table(report, "### How each source is contacted")
        self.assertEqual(list(table), ["who", "ebrd", "adb", "wmr"])        # in the legend's order
        self.assertEqual({s: (r["agency"], r["contacted by"], r["format"], r["address"])
                          for s, r in table.items()},
                         {"who": ("WHO", "API", "JSON",
                                  "[xmart.example](https://xmart.example/REF) and 2 more"),
                          "ebrd": ("EBRD", "HTML", "web page",
                                   "[www.ebrd.com](https://www.ebrd.com/s.html)"),
                          "adb": ("ADB", "static", "CSV file in this repository",
                                  "`static/adb.csv`, `static/adb.md`; copied from "
                                  "[www.adb.org](https://www.adb.org/about)"),
                          "wmr": ("WHO", "other", "Excel file",
                                  "h.example (the full address is filled in by the run) "
                                  "and 1 more")})
        per_source = {s: self.summary_row(report, s)["contacted by"] for s in table}
        self.assertEqual(per_source, {"who": "API", "ebrd": "HTML", "adb": "static", "wmr": "other"})
        # It comes after the holds and before the table by agency.
        lines = text.splitlines()
        held = next(i for i, line in enumerate(lines) if line.startswith("**Held: wmr.**"))
        self.assertLess(held, lines.index("### How each source is contacted"))
        self.assertLess(lines.index("### How each source is contacted"), lines.index("### By agency"))

    def test_a_source_with_no_way_stated_is_counted_apart(self):
        outcomes = [run_module.Outcome("x", "new", contact=run_module.contact({})),
                    run_module.Outcome("y", "new", contact=run_module.contact(
                        {"read_from": "API (JSON)", "url": "https://y.example/"}))]
        text = run_module.summary(run_module.Report(date="2026-01-01", outcomes=outcomes))
        self.assertIn("2 sources: API 1, HTML 0, static 0, other 0, not stated 1.", text)
        self.assertIn("| x |  | not stated |  | none given |", text)

    def test_an_agency_shows_a_country_listed_without_a_group_code(self):
        # The checks refuse such a row before it is published, as above.
        rows = [dict(r, native_aggregate_code="") if r["country_iso3"] == "KEN" else r for r in WHO]
        report = run_module.Report(date="2026-01-01",
                                   agencies=[run_module._agency("WHO", {"who"}, rows)])
        row = self.agency_table(report)["WHO"]
        self.assertEqual((row["unique country codes"], row["countries with a group"],
                          row["missing fields"]), ("4", "3", "group code: 1"))

    def test_a_code_in_two_classifications_is_two_groups(self):
        outcome = run_module.Outcome(source="who", status="unchanged")
        run_module._count(outcome, WHO + [dict(WHO[0], aggregate_type_id="WHO_OTHER")])
        self.assertEqual(outcome.groups, 4)

    def test_a_held_source_counts_in_its_agency_with_the_rows_it_keeps(self):
        self.go(returning(WHO))
        report = self.go(returning(WHO[:1]), day="2026-01-02")     # too few rows: held
        row = self.agency_table(report)["WHO"]
        self.assertEqual((row["rows published"], row["unique country codes"]), ("4", "4"))

    def test_a_blank_field_shows_in_its_agency_and_in_the_whole_table(self):
        unnamed = [dict(r, native_country_name="") if r["country_iso3"] == "KEN" else r for r in WHO]
        table = self.agency_table(self.go(returning(unnamed)))
        self.assertEqual((table["WHO"]["missing fields"], table["WORLD_BANK"]["missing fields"],
                          table["**all agencies**"]["missing fields"]),
                         ("country name: 1", "none", "country name: 1"))

    def test_the_m49_list_is_not_an_agency_in_the_table(self):
        report = self.with_m49(lambda s: m49.parse(M49), returning(WHO), "2026-01-01")
        self.assertEqual(list(self.agency_table(report)), ["WHO", "WORLD_BANK", "**all agencies**"])

    def test_the_summary_ends_with_every_name_against_the_m49_list(self):
        report = self.with_m49(lambda s: m49.parse(M49), returning(WHO), "2026-01-01")
        summary = run_module.summary(report)
        heading = "### Country names against the master list"
        self.assertGreater(summary.index(heading), summary.index("### By agency"))
        columns = ("names", "M49 name", "other spelling", "another country's name", "not matched")
        table = self.section_table(report, heading)
        self.assertEqual({source: tuple(row[c] for c in columns) for source, row in table.items()},
                         {"who": ("4", "2", "0", "0", "2"), "world_bank": ("3", "1", "0", "0", "2"),
                          "**all sources**": ("7", "3", "0", "0", "4")})
        # The fixture's M49 list has no Brazil or Switzerland: those names are the orphans.
        self.assertIn("**Not matched (4).**", summary)
        self.assertIn("| world_bank | CHE | Switzerland |  |", summary)
        self.assertIn("**Another country's name: none.**", summary)
        self.assertIn("**One name, different codes: none.**", summary)
        saved = json.loads(json.dumps(report.to_dict()))          # as report.json has it
        self.assertEqual(saved["names"]["counts"]["who"]["not matched"], 2)

    def test_every_published_name_is_written_with_how_it_matched(self):
        self.with_m49(lambda s: m49.parse(M49), returning(WHO), "2026-01-01")
        path = self.data / "reference" / "country_names.csv"
        rows = store.read(path)
        self.assertEqual(tuple(rows[0]), name_check.CROSSWALK_COLUMNS)
        found = {(r["source"], r["country_iso3"]): (r["country_m49"], r["m49_name"], r["match"],
                                                    r["name_is"]) for r in rows}
        self.assertEqual(len(found), 7)
        self.assertEqual(found[("who", "KEN")], ("404", "Kenya", "M49 name", "KEN"))
        self.assertEqual(found[("world_bank", "BRA")], ("", "", "not matched", ""))
        before = path.read_bytes()
        again = self.with_m49(lambda s: m49.parse(M49), returning(WHO), "2026-01-02")
        self.assertFalse(again.files_changed)                     # rewritten only on a change
        self.assertEqual(path.read_bytes(), before)

    def test_without_the_m49_list_there_is_no_name_check(self):
        report = self.go(returning(WHO))
        self.assertIsNone(report.names)
        self.assertNotIn("### Country names", run_module.summary(report))

    def assert_held(self, failing_fetch, reason_part):
        self.go(returning(WHO))
        published = (self.data / "sources" / "who.csv").read_bytes()
        combined = (self.data / "country_groupings.csv").read_bytes()

        report = self.go(failing_fetch, day="2026-01-02")
        self.assertEqual(self.status(report)["who"], "held")
        self.assertEqual(report.new_holds, ["who"])
        self.assertEqual(report.exit_code, run_module.EXIT_NEW_HOLD)
        # What was published is still published, byte for byte.
        self.assertEqual((self.data / "sources" / "who.csv").read_bytes(), published)
        self.assertEqual((self.data / "country_groupings.csv").read_bytes(), combined)
        alert = json.loads((self.data / "alerts.json").read_text(encoding="utf-8"))["who"]
        self.assertEqual(alert["since"], "2026-01-02")
        self.assertEqual(alert["published_rows"], len(WHO))
        self.assertTrue(any(reason_part in r for r in alert["reasons"]), alert["reasons"])
        return report

    def test_no_rows_is_held_and_the_published_data_stays(self):
        self.assert_held(returning([]), "returned no rows")

    def test_a_failed_fetch_is_held_and_the_published_data_stays(self):
        self.assert_held(raising, "fetch failed")

    def test_a_large_shrink_is_held(self):
        self.assert_held(returning(WHO[:2]), "rows fell from 4 to 2")

    def test_a_lost_grouping_is_held_even_when_the_row_count_holds(self):
        moved = [dict(r, native_aggregate_code="AFR", native_aggregate_name="Africa")
                 if r["country_iso3"] == "CHE" else r for r in WHO]
        self.assert_held(returning(moved), "lost every member")

    def test_a_hold_is_reported_once_then_stays_quiet(self):
        self.assert_held(raising, "fetch failed")
        before = self.snapshot()
        again = self.go(returning([]), day="2026-01-03")
        self.assertEqual((again.new_holds, again.still_held), ([], ["who"]))
        self.assertEqual(again.exit_code, 0)
        self.assertFalse(again.files_changed)
        self.assertEqual(self.snapshot(), before)

    def test_recovery_clears_the_hold(self):
        self.assert_held(raising, "fetch failed")
        report = self.go(returning(WHO), day="2026-01-04")
        self.assertEqual(report.recovered, ["who"])
        self.assertEqual(json.loads((self.data / "alerts.json").read_text(encoding="utf-8")), {})
        self.assertFalse(report.data_changed)
        self.assertTrue(report.files_changed)

    def test_one_source_held_does_not_stop_another(self):
        self.go(returning(WHO))
        # Namibia reclassified to high income: an ordinary change, no grouping emptied.
        moved = [dict(r, native_aggregate_code="HIC", native_aggregate_name="High income")
                 if (r["country_iso3"], r["aggregate_type_id"]) == ("NAM", "WB_INCOME") else r
                 for r in WB]
        report = self.go(raising, wb_fetch=returning(moved), day="2026-01-02")
        self.assertEqual(self.status(report), {"who": "held", "world_bank": "changed"})
        combined = store.read(self.data / "country_groupings.csv")
        self.assertEqual(len(combined), len(WHO) + len(WB))
        income = {r["country_iso3"]: r["native_aggregate_code"] for r in combined
                  if r["aggregate_type_id"] == "WB_INCOME"}
        self.assertEqual(income["NAM"], "HIC")
        self.assertEqual(sum(1 for r in combined if r["source_agency"] == "WHO"), len(WHO))

    def test_a_person_can_accept_a_shrink_for_one_run(self):
        self.go(returning(WHO))
        report = self.go(returning(WHO[:2]), day="2026-01-02", accept=("who",))
        self.assertEqual(self.status(report)["who"], "changed")
        self.assertEqual(report.new_holds, [])

    def test_accepting_never_admits_an_empty_answer(self):
        self.go(returning(WHO))
        report = self.go(returning([]), day="2026-01-02", accept=("who",))
        self.assertEqual(self.status(report)["who"], "held")

    def test_a_source_past_its_time_budget_is_held_and_the_others_still_run(self):
        self.go(returning(WHO))
        published = (self.data / "sources" / "who.csv").read_bytes()
        release = threading.Event()
        self.addCleanup(release.set)

        def hangs(settings):
            release.wait(10)
            return [dict(r) for r in WHO]

        config = dict(CONFIG, who=dict(CONFIG["who"], budget_seconds=0.2))
        fetchers = {"who": hangs, "world_bank": returning(WB)}
        report = run_module.run(config, self.data, fetchers, "2026-01-02")
        self.assertEqual(self.status(report), {"who": "held", "world_bank": "unchanged"})
        self.assertEqual(report.new_holds, ["who"])
        self.assertEqual((self.data / "sources" / "who.csv").read_bytes(), published)
        alert = json.loads((self.data / "alerts.json").read_text(encoding="utf-8"))["who"]
        self.assertTrue(any("OverBudget" in r and "0.2 seconds" in r for r in alert["reasons"]),
                        alert["reasons"])

    def test_a_fetch_error_inside_the_budget_keeps_its_own_name(self):
        report = self.assert_held(raising, "FetchError: who:// failed after 5 attempts")
        self.assertEqual(report.new_holds, ["who"])

    def test_each_source_logs_one_line_when_it_finishes(self):
        lines = []
        self.go(returning(WHO), log=lines.append)
        self.assertEqual([line.split(" in ")[0] for line in lines],
                         ["who: new", "world_bank: new"])
        self.assertTrue(all(line.endswith("s") for line in lines), lines)

    # A World Bank answer that could not read WB_LENDING, and moved Namibia to
    # high income: one held classification inside an ordinary change.
    PART = "world_bank:WB_LENDING"

    def partial(self):
        moved = [dict(r, native_aggregate_code="HIC", native_aggregate_name="High income")
                 if (r["country_iso3"], r["aggregate_type_id"]) == ("NAM", "WB_INCOME") else r
                 for r in WB if r["aggregate_type_id"] != "WB_LENDING"]
        return lambda settings: Partial([dict(r) for r in moved],
                                        {"WB_LENDING": "FetchError: wb:// failed (HTTP 502)"})

    def lending(self):
        return [r for r in store.read(self.data / "sources" / "world_bank.csv")
                if r["aggregate_type_id"] == "WB_LENDING"]

    def test_a_held_classification_keeps_its_rows_and_the_rest_updates(self):
        self.go(returning(WHO))
        published = self.lending()
        self.assertTrue(published)
        report = self.go(returning(WHO), wb_fetch=self.partial(), day="2026-01-02")
        self.assertEqual(self.status(report), {"who": "unchanged", "world_bank": "changed"})
        self.assertEqual(self.lending(), published)
        income = {r["country_iso3"]: r["native_aggregate_code"]
                  for r in store.read(self.data / "sources" / "world_bank.csv")
                  if r["aggregate_type_id"] == "WB_INCOME"}
        self.assertEqual(income["NAM"], "HIC")
        self.assertEqual(report.new_holds, [self.PART])
        self.assertEqual(report.exit_code, run_module.EXIT_NEW_HOLD)
        alert = json.loads((self.data / "alerts.json").read_text(encoding="utf-8"))[self.PART]
        self.assertEqual((alert["since"], alert["published_rows"]), ("2026-01-02", len(published)))
        self.assertIn("HTTP 502", alert["reasons"][0])
        self.assertIn("WB_LENDING held: FetchError", run_module.summary(report))
        self.assertIn(f"{self.PART} held", run_module.commit_message(report))

    def test_a_held_classification_stays_quiet_then_recovers(self):
        self.go(returning(WHO))
        self.go(returning(WHO), wb_fetch=self.partial(), day="2026-01-02")
        before = self.snapshot()
        again = self.go(returning(WHO), wb_fetch=self.partial(), day="2026-01-03")
        self.assertEqual((again.new_holds, again.still_held), ([], [self.PART]))
        self.assertEqual(again.exit_code, 0)
        self.assertEqual(self.snapshot(), before)
        back = self.go(returning(WHO), day="2026-01-04")
        self.assertEqual(back.recovered, [self.PART])
        self.assertEqual(json.loads((self.data / "alerts.json").read_text(encoding="utf-8")), {})

    def test_a_source_held_whole_recovers_into_a_held_classification(self):
        self.go(returning(WHO))
        whole = self.go(returning(WHO), wb_fetch=raising, day="2026-01-02")
        self.assertEqual(whole.new_holds, ["world_bank"])
        report = self.go(returning(WHO), wb_fetch=self.partial(), day="2026-01-03")
        self.assertEqual((report.recovered, report.new_holds), (["world_bank"], [self.PART]))
        self.assertEqual(sorted(json.loads((self.data / "alerts.json").read_text(encoding="utf-8"))),
                         [self.PART])

    def test_a_source_held_whole_leaves_its_classification_holds_alone(self):
        self.go(returning(WHO))
        self.go(returning(WHO), wb_fetch=self.partial(), day="2026-01-02")
        report = self.go(returning(WHO), wb_fetch=raising, day="2026-01-03")
        self.assertEqual((report.new_holds, report.recovered), (["world_bank"], []))
        alerts_now = json.loads((self.data / "alerts.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(alerts_now), ["world_bank", self.PART])
        self.assertEqual(alerts_now[self.PART]["since"], "2026-01-02")
        self.assertEqual(report.outcomes[-1].held_parts, {})

    def test_a_fetcher_that_asks_is_given_a_copy_of_what_was_published(self):
        seen = []

        def wb_fetch(settings, published):
            seen.append(published)
            if published:
                published[0]["country_iso3"] = "XXX"        # a copy: changes nothing
            return [dict(r) for r in WB]

        wb_fetch.uses_published = True
        self.go(returning(WHO), wb_fetch=wb_fetch)
        self.go(returning(WHO), wb_fetch=wb_fetch, day="2026-01-02")
        self.assertEqual((len(seen[0]), len(seen[1])), (0, len(WB)))
        self.assertNotIn("XXX", {r["country_iso3"]
                                 for r in store.read(self.data / "sources" / "world_bank.csv")})

    def test_a_held_part_with_no_rows_of_its_own_is_alerted_and_changes_no_rows(self):
        self.go(returning(WHO))
        before = (self.data / "sources" / "world_bank.csv").read_bytes()
        answer = lambda settings: Partial([dict(r) for r in WB],  # noqa: E731
                                          {"WB_GROUP_LIST": "FetchError: list failed (HTTP 502)"})
        report = self.go(returning(WHO), wb_fetch=answer, day="2026-01-02")
        self.assertEqual(self.status(report)["world_bank"], "unchanged")
        self.assertEqual(report.new_holds, ["world_bank:WB_GROUP_LIST"])
        self.assertEqual((self.data / "sources" / "world_bank.csv").read_bytes(), before)
        alert = json.loads((self.data / "alerts.json").read_text(encoding="utf-8"))
        self.assertEqual(alert["world_bank:WB_GROUP_LIST"]["published_rows"], 0)

    def test_a_held_classification_is_named_in_the_log(self):
        self.go(returning(WHO))
        lines = []
        self.go(returning(WHO), wb_fetch=self.partial(), day="2026-01-02", log=lines.append)
        self.assertTrue(lines[-1].startswith("world_bank: changed in "), lines)
        self.assertTrue(lines[-1].endswith("; held: WB_LENDING"), lines)

    def test_a_new_address_with_the_same_rows_updates_only_where_addresses_are_kept(self):
        self.go(returning(WHO))
        before = self.snapshot()
        config = dict(CONFIG, who=dict(CONFIG["who"], url="who-api://"))
        fetchers = {"who": returning(WHO), "world_bank": returning(WB)}
        report = run_module.run(config, self.data, fetchers, "2026-01-02")
        self.assertEqual(self.status(report)["who"], "unchanged")
        self.assertFalse(report.data_changed)
        self.assertTrue(report.files_changed)
        after = self.snapshot()
        # provenance.json and the catalogue keep each source's address; nothing else changes.
        self.assertEqual({k for k in after if after[k] != before[k]},
                         {"provenance.json", "catalogue.json", "catalogue.csv"})
        old = json.loads(before["provenance.json"])["who"]
        new = json.loads(after["provenance.json"])["who"]
        self.assertEqual(new, dict(old, url="who-api://"))

    def test_a_held_source_keeps_the_address_its_rows_came_from(self):
        self.go(returning(WHO))
        config = dict(CONFIG, who=dict(CONFIG["who"], url="who-api://"))
        run_module.run(config, self.data, {"who": raising, "world_bank": returning(WB)}, "2026-01-02")
        provenance = json.loads((self.data / "provenance.json").read_text(encoding="utf-8"))
        self.assertEqual(provenance["who"]["url"], "who://")

    def test_a_source_that_fails_on_its_first_run_publishes_nothing(self):
        report = self.go(raising)
        self.assertEqual(self.status(report)["who"], "held")
        self.assertFalse((self.data / "sources" / "who.csv").exists())

    def test_check_notices_a_file_edited_by_hand(self):
        self.go(returning(WHO))
        path = self.data / "sources" / "who.csv"
        path.write_bytes(path.read_bytes().replace(b"Kenya", b"Kenia"))
        self.assertTrue(any("sha256" in p for p in run_module.check(self.data)))

    def test_check_excuses_an_older_layout_but_still_catches_an_edit(self):
        # A file published before a column existed: same rows, one column fewer.
        import csv
        import io
        older = [c for c in COLUMNS if c != "country_m49"]
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(older)
        for row in sort_rows(WHO):
            writer.writerow([row[c] for c in older])
        data = buffer.getvalue().encode("utf-8")
        (self.data / "sources").mkdir(parents=True)
        (self.data / "sources" / "who.csv").write_bytes(data)
        (self.data / "country_groupings.csv").write_bytes(data)
        (self.data / "provenance.json").write_bytes(
            store.dumps_json({"who": {"sha256": store.sha256(data)}}))
        self.assertEqual(run_module.check(self.data), [])
        (self.data / "sources" / "who.csv").write_bytes(data.replace(b"Kenya", b"Kenia"))
        self.assertTrue(any("sha256" in p for p in run_module.check(self.data)))
        # And the next run brings it up to the current layout.
        self.go(returning(WHO), day="2026-01-02")
        self.assertEqual(run_module.check(self.data), [])
        self.assertEqual(list(store.read(self.data / "sources" / "who.csv")[0]), list(COLUMNS))

    def test_the_sqlite_file_holds_the_same_rows(self):
        self.go(returning(WHO))
        target = Path(self._tmp.name) / "out.db"
        count = sqlite_build.build(self.data, target)
        connection = sqlite3.connect(target)
        try:
            in_db = connection.execute("select count(*) from memberships").fetchone()[0]
            sources = connection.execute("select count(*) from sources").fetchone()[0]
        finally:
            connection.close()
        self.assertEqual((count, in_db, sources), (len(WHO) + len(WB),) * 2 + (2,))


class Catalogue(unittest.TestCase):
    """catalogue.json, catalogue.csv and catalogue_classifications.csv on the data branch."""

    ABOUT = {"name": "World Health Organization", "title": "WHO regions",
             "groupings": "the six WHO regions", "page": "https://www.who.int/about",
             "licence": "CC BY-NC-SA 3.0 IGO", "terms": "https://www.who.int/terms",
             "update_cycle": catalogue.NOT_CHECKED, "citation": "WHO, \"Regions\",\n2026.",
             "checked": __import__("datetime").date(2026, 12, 19)}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / "data"

    def tearDown(self):
        self.tmp.cleanup()

    def go(self, config):
        fetchers = {"who": returning(WHO), "world_bank": returning(WB)}
        return run_module.run(config, self.data, fetchers, "2026-01-01")

    def test_the_run_writes_every_source_in_three_files(self):
        self.go(dict(CONFIG, who=dict(CONFIG["who"], about=self.ABOUT)))
        whole = json.loads((self.data / "catalogue.json").read_text(encoding="utf-8"))
        self.assertEqual(whole["schema_version"], 1)
        self.assertEqual([e["source"] for e in whole["sources"]], ["planned", "who", "world_bank"])
        who_entry = whole["sources"][1]
        self.assertEqual((who_entry["name"], who_entry["checked"], who_entry["contacted_by"],
                          who_entry["rows"], who_entry["last_changed"], who_entry["read_daily"]),
                         ("World Health Organization", "2026-12-19", "API", 4, "2026-01-01", True))
        self.assertEqual(who_entry["classifications"],
                         [{"aggregate_type_id": "WHO_REG_GLOBAL", "aggregate_type": "WHO regions",
                           "groups": 3, "countries": 4}])
        self.assertEqual(whole["sources"][0]["read_daily"], False)
        rows = store.read(self.data / "catalogue.csv")
        self.assertEqual(tuple(rows[0]), catalogue.CSV_COLUMNS)
        row = next(r for r in rows if r["source"] == "who")
        self.assertEqual((row["read_daily"], row["rows"], row["url"], row["classifications"],
                          row["citation"]), ("yes", "4", "who://", "1", 'WHO, "Regions", 2026.'))
        kinds = store.read(self.data / "catalogue_classifications.csv")
        self.assertEqual(tuple(kinds[0]), catalogue.CLASSIFICATION_COLUMNS)
        self.assertEqual({(k["source"], k["aggregate_type_id"]) for k in kinds} >=
                         {("who", "WHO_REG_GLOBAL"), ("world_bank", "WB_INCOME")}, True)

    def test_the_m49_list_is_in_the_catalogue_with_its_rows(self):
        config = dict(CONFIG, m49={"agency": "UNSD", "enabled": True, "url": "m49://",
                                   "min_rows": 2})
        fetchers = {"m49": lambda s: m49.parse(M49), "who": returning(WHO),
                    "world_bank": returning(WB)}
        run_module.run(config, self.data, fetchers, "2026-01-01")
        whole = json.loads((self.data / "catalogue.json").read_text(encoding="utf-8"))
        entry = next(e for e in whole["sources"] if e["source"] == "m49")
        self.assertEqual((entry["rows"], entry["published_file"], entry["classifications"]),
                         (3, "reference/m49.csv", []))

    def test_the_csv_gives_the_main_address_once(self):
        settings = dict(CONFIG["who"], about=self.ABOUT, names_url="https://n.example/")
        row = catalogue._row(catalogue.entry("who", settings, WHO, {}))
        self.assertEqual((row["url"], row["other_addresses"]),
                         ("who://", "names_url: https://n.example/"))

    def test_no_value_breaks_a_line_of_the_csv(self):
        self.go(dict(CONFIG, who=dict(CONFIG["who"], about=self.ABOUT)))
        raw = (self.data / "catalogue.csv").read_bytes()
        self.assertEqual(raw.count(b"\n"), 4)               # the header and three sources
        self.assertNotIn(b"\r", raw)

    def test_the_files_a_client_reads_keep_their_columns(self):
        # A client in R, Stata or Python relies on these. Add a field, never rename or
        # remove one, and raise SCHEMA_VERSION when you add one.
        self.assertEqual(catalogue.SCHEMA_VERSION, 1)
        self.assertEqual(catalogue.CSV_COLUMNS, (
            "source", "source_agency", "name", "title", "groupings", "page", "licence", "terms",
            "update_cycle", "citation", "checked", "read_daily", "contacted_by", "format", "url",
            "other_addresses", "hand_kept_file", "country_id", "fact_sheet", "published_file",
            "rows", "last_changed", "classifications"))
        self.assertEqual(catalogue.CLASSIFICATION_COLUMNS,
                         ("source", "aggregate_type_id", "aggregate_type", "groups", "countries"))
        entry = catalogue.entry("who", dict(CONFIG["who"], about=self.ABOUT), WHO, {})
        self.assertEqual(sorted(entry), sorted([
            "source", "source_agency", *catalogue.ABOUT, "read_daily", "contacted_by", "format",
            "addresses", "hand_kept_file", "country_id", "fact_sheet", "published_file", "rows",
            "last_changed", "classifications"]))

    def test_a_second_run_leaves_the_catalogue_as_it_was(self):
        config = dict(CONFIG, who=dict(CONFIG["who"], about=self.ABOUT))
        self.go(config)
        first = {n: (self.data / n).read_bytes() for n in
                 ("catalogue.json", "catalogue.csv", "catalogue_classifications.csv")}
        self.go(config)
        self.assertEqual({n: (self.data / n).read_bytes() for n in first}, first)

    def test_the_about_check_finds_each_kind_of_mistake(self):
        good = dict(self.ABOUT)
        self.assertEqual(catalogue.problems({"who": {"about": good}}), [])
        self.assertEqual(catalogue.problems({"who": {}}), ["who: has no `about` table"])
        bad = dict(good, page="http://who.int", terms="soon", checked="19 Dec", extra="x")
        del bad["citation"]
        self.assertEqual(catalogue.problems({"who": {"about": bad}}), [
            "who: about.citation is missing",
            "who: about.extra is not a field of the about record",
            "who: about.page is not an https address",
            'who: about.terms is neither an https address nor "not yet checked"',
            "who: about.checked is not a date (write it as 2026-12-19)"])

    @SKIP_DOC_CHECKS
    def test_every_source_in_sources_toml_has_a_complete_about_record(self):
        self.assertEqual(catalogue.problems(run_module.load_config(ROOT / "sources.toml")), [])


class Issues(unittest.TestCase):
    def test_a_new_hold_opens_one_issue_and_a_recovery_closes_it(self):
        calls = []

        def gh(*args):
            calls.append(args)
            if args[:2] == ("issue", "list"):
                return json.dumps([{"number": 7, "title": "Source held: world_bank"}])
            return ""

        report = {"date": "2026-01-02", "new_holds": ["who"], "recovered": ["world_bank"]}
        current = {"who": {"since": "2026-01-02", "reasons": ["the source returned no rows"],
                           "published_rows": 4}}
        done = alerts.sync(report, current, gh=gh)
        self.assertEqual(done, ["opened: who", "closed: world_bank"])
        created = next(c for c in calls if c[:2] == ("issue", "create"))
        self.assertIn("Source held: who", created)
        self.assertIn("Nothing was removed", created[-1])
        self.assertIn(("issue", "close", "7"), [c[:3] for c in calls])

    def test_a_quiet_run_calls_nothing(self):
        calls = []
        alerts.sync({"date": "d", "new_holds": [], "recovered": []}, {}, gh=lambda *a: calls.append(a))
        self.assertEqual(calls, [])

    def test_a_held_classification_gets_its_own_issue_saying_the_rest_updated(self):
        calls = []

        def gh(*args):
            calls.append(args)
            return "[]" if args[:2] == ("issue", "list") else ""

        name = "world_bank:WB_MDE"
        current = {name: {"since": "2026-01-02", "published_rows": 8,
                          "reasons": ["fetch failed: FetchError: MDE failed (HTTP 502)"]}}
        done = alerts.sync({"date": "2026-01-02", "new_holds": [name], "recovered": []}, current, gh=gh)
        self.assertEqual(done, [f"opened: {name}"])
        created = next(c for c in calls if c[:2] == ("issue", "create"))
        self.assertIn(f"Source held: {name}", created)
        body = created[-1]
        self.assertIn("The rest of `world_bank` updated as usual", body)
        self.assertIn("The 8 rows published for `WB_MDE`", body)
        self.assertIn("sources.toml", body)

    def test_a_held_part_with_no_rows_says_what_stays_in_use(self):
        calls = []

        def gh(*args):
            calls.append(args)
            return "[]" if args[:2] == ("issue", "list") else ""

        name = "world_bank:WB_GROUP_LIST"
        current = {name: {"since": "2026-01-02", "published_rows": 0,
                          "reasons": ["fetch failed: FetchError: list failed (HTTP 502)"]}}
        alerts.sync({"date": "2026-01-02", "new_holds": [name], "recovered": []}, current, gh=gh)
        body = next(c for c in calls if c[:2] == ("issue", "create"))[-1]
        self.assertIn("What was last published for `WB_GROUP_LIST` stays in use", body)
        self.assertNotIn("sources.toml", body)


if __name__ == "__main__":
    unittest.main()
