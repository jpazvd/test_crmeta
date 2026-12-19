"""docs/sources/<source>.md: one fact sheet per source in sources.toml.

A sheet is written by hand, apart from its title and three blocks between
markers that `python -m pipeline sources-doc` writes:

- FACTS, from sources.toml and the code: who the agency is, how it is
  contacted, every address, what it identifies a country by, where its rows
  are published, which code reads it and which checks hold it. The offline
  tests fail when this block is not what sources.toml gives.
- ABOUT, from the source's `about` record in sources.toml: its update
  cycle, licence, terms of use and citation, and when they were checked. The
  title comes from the same record: "<name>: <title> (`<source>`)".
- SNAPSHOT, from the published data, written only when the command is given
  `--snapshot` (with `--data`, the data branch's folder): each classification
  and group with its number of countries. The
  data changes on its own schedule, so this block is dated and is not tested.

A source added to sources.toml gets a sheet with its headings and both blocks;
the tests then fail until a person has written its sections. Every sheet has
the headings of SECTIONS, in that order.
"""
from __future__ import annotations

import ast
import csv
import io
import json
import re
from pathlib import Path

from . import codebook
from .catalogue import about
from .run import DEFAULT_BUDGET, M49, REFERENCE_DIR, SOURCES_DIR, contact

#: Where the sheets are kept, from the repository root.
SHEETS = "docs/sources"

#: The sections of every sheet, in order: (heading, what it says). A new
#: sheet carries each one with its description as a placeholder.
SECTIONS = (
    ("At a glance", None),
    ("What the agency publishes",
     "The grouping or groupings, in the agency's own terms: what each is for, who decides "
     "membership and on what basis, and the agency's own page or document for it."),
    ("What this table carries", None),
    ("How it is read",
     "What the pipeline asks for or downloads, what it reads out of the answer, how each "
     "country is identified and matched to its ISO code, and what it leaves out on purpose."),
    ("Checks and holds",
     "The checks beyond the usual ones, and what holds this source. Past holds worth "
     "knowing, with their issues."),
    ("Decisions and caveats",
     "Judgement calls made for this source, who made them, and what a reader of the table "
     "should know: names, territories, members that are not countries, known differences "
     "from other lists."),
    ("How to check it by hand",
     "How a person can compare the published rows with the agency's own list."),
    ("Update cycle, terms of use and citation",
     "How often the agency revises the list, its terms of use, and how to cite it. "
     "Say \"not yet checked\" for anything not yet checked."),
    ("Related sources",
     "Other sources here with the same or an overlapping grouping, and how they differ."),
    ("History",
     "When the source was added and how it changed, with the pull requests."),
)

#: What a new sheet says in a section a person has not written yet.
PLACEHOLDER = "_To be written:_"

FACTS = "facts"
ABOUT_BLOCK = "about"
SNAPSHOT = "snapshot"
#: The section the ABOUT block opens.
ABOUT_SECTION = "Update cycle, terms of use and citation"
_BEGIN, _END = "<!-- {}: begin -->", "<!-- {}: end -->"


def sheet_path(root: Path, source: str) -> Path:
    return root / SHEETS / f"{source}.md"


def _link(url: str) -> str:
    return f"`{url}` (the run fills in the part in braces)" if "{" in url else f"<{url}>"


def _reader(source: str, settings: dict) -> tuple[str, str]:
    """The module and function that read a source: ("pipeline/sources/x.py", "fetch")."""
    from .sources import FETCHERS
    fetch = FETCHERS.get(source) or (FETCHERS.get("static") if settings.get("file") else None)
    if fetch is None:
        return "", ""
    return fetch.__module__.replace(".", "/") + ".py", fetch.__name__


def _tests(root: Path, module: str) -> list[str]:
    """The test files that import a source's module."""
    name = Path(module).stem
    found = []
    for path in sorted((root / "tests").glob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module == "pipeline.sources" \
                    and any(alias.name == name for alias in node.names):
                found.append(f"tests/{path.name}")
                break
    return found


def _checks(source: str, settings: dict) -> list[str]:
    checks = []
    if "rows" in settings:
        checks.append(f"exactly {settings['rows']} rows, the number its table states")
    checks.append(f"at least {_count(int(settings.get('min_rows', 1)), 'row')}")
    if source != M49:     # the M49 list is held only when short or late (run._m49_reference)
        checks.append(f"no more than {float(settings.get('max_shrink', 0.05)):.0%} of its "
                      "published rows lost in one run, unless a person accepts the loss")
    if "max_unmapped" in settings:
        checks.append(f"no more than {settings['max_unmapped']} entries that the UN M49 list "
                      "cannot give an ISO code")
    if source != M49:     # the M49 list is not a grouping: the codebook has no entry for it
        several = [t for t in settings.get("several_groups", []) if isinstance(t, str)]
        checks.append("each country in one group of each classification"
                      + (f", except in {', '.join(f'`{t}`' for t in several)} "
                         "(declared in `several_groups`)" if several else ""))
        checks.append("for every group, a code and a column name of at most "
                      f"{codebook.MAX_NAME} characters in the codebook")
    if not settings.get("file"):    # a file in the repository needs no time budget
        budget = settings.get("budget_seconds", DEFAULT_BUDGET)
        checks.append(f"an answer within {budget} seconds, retries included"
                      + ("" if "budget_seconds" in settings else " (the default)"))
    return checks


def facts(source: str, settings: dict, root: Path) -> str:
    """The FACTS block's body: what sources.toml and the code say about a source."""
    c = contact(settings)
    module, function = _reader(source, settings)
    main, others = c.addresses.get("url", ""), {k: v for k, v in c.addresses.items() if k != "url"}
    published = (f"`{REFERENCE_DIR}/{source}.csv` on the `data` branch, used to stamp every row "
                 "with its M49 code" if source == M49 else
                 f"`{SOURCES_DIR}/{source}.csv` on the `data` branch, and its rows in "
                 "`country_groupings.csv`")
    record = about(settings)
    agency = f"`{settings.get('agency', '')}`, as the column `source_agency` gives it"
    rows = [
        ("source id", f"`{source}`"),
        ("agency", f"{record['name']} ({agency})" if record["name"] else agency),
        ("the agency's page", _link(record["page"]) if record["page"] else "not given"),
        ("contacted by", f"{c.by}: {c.format} ([the four ways](../SOURCES.md#the-four-ways))"),
        ("copied from" if c.file else "main address", _link(main) if main else "not given"),
    ]
    if others:
        rows.append(("other addresses", "<br>".join(f"`{k}`: {_link(v)}"
                                                    for k, v in others.items())))
    if c.file:
        rows.append(("hand-kept list", f"[`{c.file}`](../../{c.file}), with its notes in "
                                       f"[`{c.notes}`](../../{c.notes})"))
    if settings.get("groups"):
        rows.append(("groups queried", f"{len(settings['groups'])}, listed as `groups` in "
                                       "`sources.toml`"))
    rows += [
        ("agency's country id", settings.get("country_id", "") or "not stated"),
        ("published as", published),
        ("read by", f"`{module}`, function `{function}`" if module else "no fetcher registered"),
        ("tested in", ", ".join(f"`{t}`" for t in _tests(root, module)) or "no test file "
                      "imports its module" if module else "not tested"),
        ("checks", "; ".join(_checks(source, settings))),
        ("read daily", "yes" if settings.get("enabled") else "no: `enabled = false`"),
    ]
    lines = ["_Written from [`sources.toml`](../../sources.toml) and the code by "
             "`python -m pipeline sources-doc`; do not edit between the markers._", "",
             "| | |", "| --- | --- |"]
    lines += [f"| {name} | {value} |" for name, value in rows]
    return "\n".join(lines)


def about_block(settings: dict) -> str:
    """The ABOUT block's body: the source's `about` record, as a table."""
    record = about(settings)
    terms = record["terms"]
    rows = [("update cycle", record["update_cycle"]),
            ("licence or terms for reuse", record["licence"]),
            ("terms of use", _link(terms) if terms.startswith("https://") else terms),
            ("citation", record["citation"]),
            ("checked against the agency", record["checked"])]
    lines = ["_Written from the `about` record of this source in "
             "[`sources.toml`](../../sources.toml); do not edit between the markers._", "",
             "| | |", "| --- | --- |"]
    lines += [f"| {name} | {_cell(' '.join(value.split())) or 'not given'} |"
              for name, value in rows]
    return "\n".join(lines)


def title(source: str, settings: dict) -> str | None:
    """The sheet's first line, from the `about` record; None without a name and title."""
    record = about(settings)
    if record["name"] and record["title"]:
        return f"# {record['name']}: {record['title']} (`{source}`)"
    return None


def _cell(text: str) -> str:
    return (text or "").replace("|", "\\|")


def _count(n: int, noun: str) -> str:
    return f"{n:,} {noun}" + ("" if n == 1 else "s")


def snapshot(source: str, rows: list[dict], provenance: dict) -> str:
    """The SNAPSHOT block's body: what is published for a source, by classification and group."""
    countries = {r["country_iso3"] for r in rows if r.get("country_iso3")}
    lines = ["_Counted on the published file by `python -m pipeline --data data sources-doc "
             "--snapshot`. The data changes on its own schedule: the daily run's summary has "
             "today's counts._", ""]
    if source == M49:
        lines.append(f"{len(rows):,} countries and areas, each with its ISO alpha-3, ISO alpha-2 "
                     "and M49 code and its English name. It has no groups.")
        return "\n".join(lines)
    since = provenance.get("last_changed")
    groups = {(r["aggregate_type_id"], r["native_aggregate_code"]) for r in rows}
    types = len({g[0] for g in groups})
    lines.append(f"{_count(len(rows), 'row')}: {_count(len(groups), 'group')} in "
                 f"{_count(types, 'classification')}, covering {len(countries):,} "
                 "countries and areas" + (f". The rows last changed on {since}." if since else "."))
    by_type: dict[str, list[dict]] = {}
    for row in rows:
        by_type.setdefault(row["aggregate_type_id"], []).append(row)
    lines += ["", "| classification | its name | groups | countries and areas | rows |",
              "| --- | --- | ---: | ---: | ---: |"]
    for type_id, members in sorted(by_type.items()):
        lines.append(f"| `{type_id}` | {_cell(members[0]['aggregate_type'])} "
                     f"| {len({r['native_aggregate_code'] for r in members})} "
                     f"| {len({r['country_iso3'] for r in members})} | {len(members)} |")
    by_group: dict[tuple, set] = {}
    names: dict[tuple, str] = {}
    for row in rows:
        group = (row["aggregate_type_id"], row["native_aggregate_code"])
        by_group.setdefault(group, set()).add(row["country_iso3"])
        names[group] = row["native_aggregate_name"]
    table = ["| classification | group code | group name | countries and areas |",
             "| --- | --- | --- | ---: |"]
    table += [f"| `{t}` | `{_cell(code)}` | {_cell(names[(t, code)])} | {len(members)} |"
              for (t, code), members in sorted(by_group.items())]
    if len(by_group) > 12:
        lines += ["", f"<details><summary>Every group ({len(by_group)})</summary>", ""] + table \
                 + ["", "</details>"]
    else:
        lines += ["", "Every group:", ""] + table
    return "\n".join(lines)


def _block(name: str, body: str) -> str:
    return f"{_BEGIN.format(name)}\n{body}\n{_END.format(name)}"


def replace_block(text: str, name: str, body: str) -> str:
    """The sheet with one block's body replaced. The block must be there, once."""
    pattern = re.compile(re.escape(_BEGIN.format(name)) + r"\n.*?\n" + re.escape(_END.format(name)),
                         re.S)
    if len(pattern.findall(text)) != 1:
        raise ValueError(f"the sheet must have one {name} block")
    return pattern.sub(lambda _: _block(name, body), text)


def block(text: str, name: str) -> str | None:
    """A block's body as the sheet has it, or None."""
    found = re.search(re.escape(_BEGIN.format(name)) + r"\n(.*?)\n" + re.escape(_END.format(name)),
                      text, re.S)
    return found.group(1) if found else None


def new_sheet(source: str, settings: dict, root: Path) -> str:
    """A sheet for a source that has none: its headings, both blocks and placeholders."""
    lines = [f"# {source}: {settings.get('agency', '')}", "",
             f"{PLACEHOLDER} one paragraph: what this source is and why it is here.", ""]
    for heading, what in SECTIONS:
        lines += [f"## {heading}", ""]
        if heading == "At a glance":
            lines += [_block(FACTS, facts(source, settings, root)), ""]
        elif heading == ABOUT_SECTION:
            lines += [_block(ABOUT_BLOCK, about_block(settings)), ""]
            continue
        elif heading == "What this table carries":
            lines += [_block(SNAPSHOT, "_Not counted yet: run `python -m pipeline --data data "
                                       "sources-doc --snapshot`._"), "",
                      f"{PLACEHOLDER} what the agency publishes that this table leaves out, "
                      "and why.", ""]
        else:
            lines += [f"{PLACEHOLDER} {what}", ""]
    return "\n".join(lines)


def headings(text: str) -> list[str]:
    return [line[3:].strip() for line in text.splitlines() if line.startswith("## ")]


def published(data_dir: Path, source: str) -> list[dict]:
    path = data_dir / (REFERENCE_DIR if source == M49 else SOURCES_DIR) / f"{source}.csv"
    if not path.is_file():
        return []
    return list(csv.DictReader(io.StringIO(path.read_bytes().decode("utf-8"))))


def _provenance(data_dir: Path | None) -> dict:
    path = data_dir / "provenance.json" if data_dir else None
    return json.loads(path.read_text(encoding="utf-8")) if path and path.is_file() else {}


def _with_about(text: str, source: str, settings: dict) -> str:
    """The sheet with its title and ABOUT block as the `about` record gives them."""
    if block(text, ABOUT_BLOCK) is None:          # a sheet written before the block existed
        heading = f"## {ABOUT_SECTION}\n\n"
        if text.count(heading) != 1:
            raise ValueError(f"the sheet must have one section \"{ABOUT_SECTION}\"")
        text = text.replace(heading, heading + _block(ABOUT_BLOCK, "") + "\n\n")
    text = replace_block(text, ABOUT_BLOCK, about_block(settings))
    first = title(source, settings)
    if first is not None and text.startswith("# "):
        text = first + text[text.index("\n"):]
    return text


def sheet(source: str, settings: dict, root: Path, data_dir: Path | None = None,
          provenance: dict | None = None) -> str:
    """One sheet as it should be: its hand-written parts kept, its blocks refreshed."""
    path = sheet_path(root, source)
    text = path.read_text(encoding="utf-8") if path.is_file() else new_sheet(source, settings, root)
    text = replace_block(text, FACTS, facts(source, settings, root))
    text = _with_about(text, source, settings)
    if data_dir is not None:
        text = replace_block(text, SNAPSHOT, snapshot(source, published(data_dir, source),
                                                      (provenance or {}).get(source, {})))
    return text


def sheets(config: dict, root: Path, data_dir: Path | None = None) -> dict[Path, str]:
    """Every sheet as it should be, by its path."""
    provenance = _provenance(data_dir)
    return {sheet_path(root, source): sheet(source, settings, root, data_dir, provenance)
            for source, settings in sorted(config.items())}


def problems(config: dict, root: Path) -> list[str]:
    """What is wrong with the sheets as committed: missing, stale, unwritten or extra."""
    found = []
    for source, settings in sorted(config.items()):
        path = sheet_path(root, source)
        name = path.relative_to(root).as_posix()
        if not path.is_file():
            found.append(f"{name}: missing")
            continue
        current = path.read_text(encoding="utf-8")
        if block(current, SNAPSHOT) is None:
            found.append(f"{name}: has no snapshot block")
        if block(current, FACTS) != facts(source, settings, root):
            found.append(f"{name}: its facts are not what sources.toml gives")
        if block(current, ABOUT_BLOCK) != about_block(settings):
            found.append(f"{name}: its about block is not what sources.toml gives")
        wanted = title(source, settings)
        if wanted is not None and current.split("\n", 1)[0] != wanted:
            found.append(f"{name}: its title is not what the about record gives")
        if headings(current) != [h for h, _ in SECTIONS]:
            found.append(f"{name}: its sections are not, in order: "
                         + ", ".join(h for h, _ in SECTIONS))
        if PLACEHOLDER in current:
            found.append(f"{name}: has sections still to be written")
    for path in sorted((root / SHEETS).glob("*.md")):
        if path.stem not in config:
            found.append(f"{path.relative_to(root).as_posix()}: no such source in sources.toml")
    return found

