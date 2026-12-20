"""One run: fetch every enabled source, check it, and write only what changed.

THE RULE THIS FILE EXISTS FOR. A source that fails, answers with nothing, or
answers with something that fails a check is HELD. Its committed file is not
touched, so what was published yesterday is still what is published today,
and the hold is recorded in data/alerts.json with its reason and start date.
A missing answer is an alert about the source. It is never a statement that
the agency's groupings no longer exist.

A SOURCE THAT IS TOO SLOW IS HELD TOO. Each source has a time budget,
retries included (`budget_seconds` in sources.toml, else DEFAULT_BUDGET). One
that has not answered by then is held like any other failure, and the run
moves on. Without the budget, a source that does not answer stops the whole
run: on 11 and 18 Dec 2026 the job reached its time limit and was cancelled,
so nothing was committed for any source and no alert was raised.

A SOURCE CAN HOLD ONE CLASSIFICATION AND UPDATE THE REST. A source made of
many separate queries (the World Bank's groups) returns a schema.Partial
naming the classifications it could not read. Those keep their published
rows and are held one by one, as `<source>:<aggregate_type_id>`, with their
own alert and issue; the rest of the source is checked and written as usual.

THE CODEBOOK HOLDS NOTHING. Every published group gets a code and a column
name that R, Stata and Python accept, by fixed rules (pipeline/codebook.py),
so the same published rows always give the same codebook. Where the plain
rule does not give a name that serves, a fixed fallback does, and the run
summary notes it. The wide table, one row per country (pipeline/wide.py),
takes its columns and values from the codebook the run has just written.
"""
from __future__ import annotations

import threading
import time
import tomllib
from dataclasses import asdict, dataclass, field
from pathlib import Path

from . import codebook, name_check, store, validate, wide
from .schema import COLUMNS, key, sort_rows

SOURCES_DIR = "sources"
REFERENCE_DIR = "reference"
#: Every published country name with its code and how it matched the M49 list.
COUNTRY_NAMES = "country_names.csv"
M49 = "m49"
COMBINED = "country_groupings.csv"
ALERTS = "alerts.json"
PROVENANCE = "provenance.json"

#: Exit status when a hold STARTED in this run. A hold that was already
#: recorded does not repeat it: one red run and one issue per incident.
EXIT_NEW_HOLD = 3

#: The values `country_id` may take in sources.toml: what an agency identifies
#: a country by. A name is matched to ISO3 by the pipeline, or coded by hand
#: in a hand-kept list.
COUNTRY_IDS = ("ISO3", "ISO2", "M49", "name", "ISO3, else name", "name, coded by hand")

#: How the pipeline contacts an agency, as the run summary and
#: docs/SOURCES.md name it. Every source falls in one of these four.
CONTACT = {
    "API": "a data service the agency runs for programs. The pipeline sends it a query and "
           "gets data back, as JSON, XML or CSV.",
    "HTML": "a web page written for people. The pipeline downloads the page and reads the "
            "list out of its HTML. A change to the page's layout can break the reading, and "
            "the source is then held.",
    "static": "not contacted during the run. The list is kept by hand in this repository, as "
              "`static/<source>.csv`, and `static/<source>.md` says where it was copied from "
              "and when. It changes only when a person edits it.",
    "other": "a file the agency publishes for download (CSV, Excel, a zip of CSV files) or the "
             "data file behind one of its web pages. The pipeline downloads the file and reads it.",
}

#: The values `read_from` may take in sources.toml, each with the way of
#: contact (a key of CONTACT) and the format, as the summary shows them. A
#: list kept by hand is a file in this repository, static/<name>.csv, with
#: where it came from in static/<name>.md.
READ_FROM = {
    "API (JSON)": ("API", "JSON"),
    "API (SDMX, JSON)": ("API", "SDMX, as JSON"),
    "API (SDMX, XML)": ("API", "SDMX, as XML"),
    "API (SDMX, CSV)": ("API", "SDMX, as CSV"),
    "web page (HTML)": ("HTML", "web page"),
    "list kept by hand": ("static", "CSV file in this repository"),
    "file (CSV)": ("other", "CSV file"),
    "file (zip of CSV)": ("other", "zip of CSV files"),
    "file (Excel)": ("other", "Excel file"),
    "file (JavaScript)": ("other", "JavaScript data file behind a web page"),
}
#: A source whose `read_from` is missing or not one of READ_FROM.
NOT_STATED = "not stated"

#: The fields the run summary checks for blanks, as (label, column).
FIELDS = (("country code", "country_iso3"), ("country name", "native_country_name"),
          ("group code", "native_aggregate_code"), ("group name", "native_aggregate_name"))
M49_FIELDS = (("country code", "country_iso3"), ("country name", "name_en"))

#: Seconds a source may take, retries included, when sources.toml sets no
#: `budget_seconds`. Every source answers in seconds on a normal day. One URL
#: that fails all five attempts takes 525 seconds (http.worst_case_seconds), so
#: this leaves room for that and still bounds the run. A budget shorter than
#: that would hold a source as too slow before its retries are spent.
DEFAULT_BUDGET = 600


class OverBudget(TimeoutError):
    """The source did not answer within its time budget."""


def _within(fetch, settings: dict, published: list[dict] | None = None):
    """fetch(settings), or OverBudget if it has not returned in time.

    The fetch runs in a daemon thread. A thread cannot be stopped from outside,
    so one that overruns is abandoned, not killed: its answer, if it ever
    comes, is never read, and it does not keep the process open at exit.

    A fetcher marked `uses_published` is also given a copy of the rows last
    published for its source, for what it may reuse when part of its answer
    fails (the World Bank's group labels).
    """
    seconds = float(settings.get("budget_seconds", DEFAULT_BUDGET))
    box: dict = {}

    def work() -> None:
        try:
            if getattr(fetch, "uses_published", False):
                box["rows"] = fetch(settings, published=[dict(r) for r in published or []])
            else:
                box["rows"] = fetch(settings)
        except BaseException as exc:              # raised again below, in the run
            box["error"] = exc

    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    thread.join(seconds)
    if thread.is_alive():
        raise OverBudget(f"no answer within the time budget of {seconds:g} seconds")
    if "error" in box:
        raise box["error"]
    return box["rows"]


@dataclass
class Contact:
    """How a source is contacted, from its table in sources.toml."""
    by: str = NOT_STATED               # a key of CONTACT
    format: str = ""                   # e.g. "SDMX, as XML", "Excel file"
    #: Every address in the source's table, `url` first, as {key: URL}. For a
    #: list kept by hand, `url` is where it was copied from, not an address the
    #: run contacts. An address with {braces} is filled in by the run.
    addresses: dict[str, str] = field(default_factory=dict)
    #: A list kept by hand: its file, static/<name>.csv. Empty otherwise.
    file: str = ""

    @property
    def notes(self) -> str:
        """A hand-kept list's note of where it came from, static/<name>.md."""
        return self.file[:-len(".csv")] + ".md" if self.file.endswith(".csv") else ""


def contact(settings: dict) -> Contact:
    """How a source is contacted: its way (API, HTML, static, other), format and addresses."""
    by, form = READ_FROM.get(settings.get("read_from", ""),
                             (NOT_STATED, settings.get("read_from", "")))
    keys = sorted((k for k in settings if k == "url" or k.endswith("_url")),
                  key=lambda k: (k != "url", k))
    return Contact(by=by, format=form, addresses={k: str(settings[k]) for k in keys},
                   file=settings.get("file", ""))


@dataclass
class Outcome:
    source: str
    status: str                      # new | changed | unchanged | held
    rows: int = 0                    # rows now published for this source
    added: int = 0
    removed: int = 0
    #: The agency, as `agency` in sources.toml gives it.
    agency: str = ""
    #: What the agency identifies a country by (`country_id` in sources.toml).
    country_id: str = ""
    #: How the agency is contacted, from `read_from` and the addresses in sources.toml.
    contact: Contact = field(default_factory=Contact)
    #: In the rows now published: groups (a code within a classification),
    #: distinct country codes (ISO alpha-3), and how many of those countries
    #: have a group code. The M49 list has no groups: None.
    groups: int | None = None
    countries: int = 0
    countries_with_group: int | None = None
    #: Rows with a blank field, by field, e.g. {"country name": 3}. Empty if none.
    missing: dict[str, int] = field(default_factory=dict)
    reasons: list[str] = field(default_factory=list)
    #: Classifications held inside a source that otherwise updated, with why.
    held_parts: dict[str, str] = field(default_factory=dict)


@dataclass
class Agency:
    """One agency's rows in the published table, across all of its sources.

    Counted once over the agency's rows, not added up from its sources: a
    country in two of an agency's sources is one country code.
    """
    agency: str
    sources: list[str]
    rows: int
    groups: int
    countries: int
    countries_with_group: int
    missing: dict[str, int] = field(default_factory=dict)
    #: How its sources are contacted: {way of contact: number of sources}.
    contacted_by: dict[str, int] = field(default_factory=dict)


@dataclass
class Report:
    date: str
    outcomes: list[Outcome] = field(default_factory=list)
    new_holds: list[str] = field(default_factory=list)
    still_held: list[str] = field(default_factory=list)
    recovered: list[str] = field(default_factory=list)
    data_changed: bool = False       # any source file written
    files_changed: bool = False      # anything under data/ written
    #: The published table by agency, and the whole table ("all agencies").
    agencies: list[Agency] = field(default_factory=list)
    total: Agency | None = None
    #: Every published country name against the M49 list; None with no M49 list.
    names: name_check.NameCheck | None = None
    #: Where the codebook used a fallback for a name, and the classifications
    #: whose shape changed since it was last written: a report, it holds nothing.
    codebook: list[str] = field(default_factory=list)

    @property
    def exit_code(self) -> int:
        return EXIT_NEW_HOLD if self.new_holds else 0

    def to_dict(self) -> dict:
        return {**asdict(self), "exit_code": self.exit_code}


def load_config(path: Path) -> dict:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def _m49_reference(settings: dict, data_dir: Path, fetch, today: str,
                   alerts: dict, report: Report) -> tuple[dict, bool]:
    """The UN M49 country list: ISO alpha-3 -> its M49 and ISO alpha-2 codes.

    Queried once per run and kept at reference/m49.csv. It follows the same
    rule as a source: if the query fails or comes back short, the published
    list is used as it stands and the hold is recorded.
    """
    path = data_dir / REFERENCE_DIR / "m49.csv"
    outcome = Outcome(source=M49, status="held", agency=settings.get("agency", ""),
                      country_id=settings.get("country_id", ""), contact=contact(settings))
    wrote = False
    try:
        entries = sorted(_within(fetch, settings), key=lambda e: e["country_iso3"])
        if len(entries) < int(settings.get("min_rows", 1)):
            raise ValueError(f"{len(entries)} countries, fewer than the minimum of "
                             f"{settings.get('min_rows')}")
        data = store.dumps_table(entries, M49_COLUMNS)
        outcome.status = "unchanged" if path.is_file() else "new"
        if store.write_if_changed(path, data):
            wrote = True
            if outcome.status == "unchanged":
                outcome.status = "changed"
        if M49 in alerts:
            del alerts[M49]
            report.recovered.append(M49)
    except Exception as exc:
        outcome.reasons = [f"fetch failed: {type(exc).__name__}: {exc}"]
        if M49 not in alerts:
            report.new_holds.append(M49)
            alerts[M49] = {"since": today, "reasons": outcome.reasons,
                           "published_rows": len(store.read(path) or [])}
        else:
            report.still_held.append(M49)
    published = store.read(path) or []
    outcome.rows = len(published)
    outcome.countries = len({e["country_iso3"] for e in published if e.get("country_iso3")})
    outcome.missing = _missing(published, M49_FIELDS)
    report.outcomes.append(outcome)
    return {e["country_iso3"]: e for e in published}, wrote


M49_COLUMNS = ("country_iso3", "country_iso2", "country_m49", "name_en")


def _stamp(rows: list[dict], reference: dict) -> list[dict]:
    """Fill country_m49, and country_iso2 where the agency gave none."""
    for row in rows:
        entry = reference.get(row.get("country_iso3", ""))
        if entry:
            row["country_m49"] = entry["country_m49"]
            if not row.get("country_iso2"):
                row["country_iso2"] = entry["country_iso2"]
    return rows


def _blank(value) -> bool:
    return not (value or "").strip()


def _missing(rows: list[dict], fields) -> dict[str, int]:
    """For each field with blanks, how many rows leave it blank."""
    counts = {label: sum(1 for r in rows if _blank(r.get(column))) for label, column in fields}
    return {label: n for label, n in counts.items() if n}


def _counts(rows: list[dict]) -> tuple[int, int, int, dict[str, int]]:
    """Groups, distinct country codes, those with a group code, and blank fields."""
    groups = len({(r.get("aggregate_type_id"), r.get("native_aggregate_code")) for r in rows})
    coded = [r for r in rows if not _blank(r.get("country_iso3"))]
    countries = len({r["country_iso3"] for r in coded})
    with_group = len({r["country_iso3"] for r in coded
                      if not _blank(r.get("native_aggregate_code"))})
    return groups, countries, with_group, _missing(rows, FIELDS)


def _count(outcome: Outcome, rows: list[dict]) -> None:
    """What the run summary says about the rows published for a source."""
    outcome.groups, outcome.countries, outcome.countries_with_group, outcome.missing = \
        _counts(rows)


def _ways(config: dict, sources) -> dict[str, int]:
    """How many of these sources are contacted each way, in the order of CONTACT."""
    ways = [contact(config.get(source, {})).by for source in sources]
    order = list(CONTACT) + [NOT_STATED]
    return {way: ways.count(way) for way in order if way in ways}


def _agency(name: str, sources: set[str], rows: list[dict], config: dict | None = None) -> Agency:
    groups, countries, with_group, missing = _counts(rows)
    return Agency(name, sorted(sources), len(rows), groups, countries, with_group, missing,
                  _ways(config or {}, sources))


def _keep_held_parts(answer: list[dict], previous: list[dict] | None) -> tuple[list[dict], dict]:
    """The answer, with the published rows of each classification it could not read.

    A source that read only some of its classifications says so by returning
    a schema.Partial. Its held classifications keep the rows last published,
    so to the checks and to the file they look as they did yesterday.
    """
    held = dict(getattr(answer, "held", {}))
    rows = [r for r in answer if r.get("aggregate_type_id") not in held]
    rows += [dict(r) for r in previous or [] if r["aggregate_type_id"] in held]
    return rows, held


def _part_alerts(source: str, outcome: Outcome, previous: list[dict] | None, alerts: dict,
                 report: Report, today: str) -> None:
    """One hold per classification held inside a source, `<source>:<id>`.

    They follow the rule for a source: a hold is reported on the day it
    starts, keeps the reasons of that day, and ends when the classification
    is read again (or is no longer asked for). Called only when the source
    itself updated: a source held whole says nothing about its parts.
    """
    prefix = f"{source}:"
    for type_id, reason in sorted(outcome.held_parts.items()):
        name = prefix + type_id
        if name in alerts:
            report.still_held.append(name)
            continue
        report.new_holds.append(name)
        alerts[name] = {"since": today, "reasons": [f"fetch failed: {reason}"],
                        "published_rows": sum(1 for r in previous or []
                                              if r["aggregate_type_id"] == type_id)}
    for name in sorted(k for k in alerts if k.startswith(prefix)):
        if name[len(prefix):] not in outcome.held_parts:
            del alerts[name]
            report.recovered.append(name)


def _timed(log, outcome: Outcome, started: float) -> None:
    """One line per source as it finishes, so a slow source is named in the log."""
    if log:
        parts = f"; held: {', '.join(sorted(outcome.held_parts))}" if outcome.held_parts else ""
        log(f"{outcome.source}: {outcome.status} in {time.monotonic() - started:.1f}s{parts}")


def run(config: dict, data_dir: Path, fetchers: dict, today: str,
        accept: tuple[str, ...] = (), only: tuple[str, ...] = (), log=None) -> Report:
    report = Report(date=today)
    sources_dir = data_dir / SOURCES_DIR
    alerts = store.read_json(data_dir / ALERTS, {})
    provenance = store.read_json(data_dir / PROVENANCE, {})
    wrote = False

    reference: dict = {}
    if config.get(M49, {}).get("enabled") and M49 in fetchers:
        started = time.monotonic()
        reference, wrote = _m49_reference(config[M49], data_dir, fetchers[M49], today,
                                          alerts, report)
        _timed(log, report.outcomes[-1], started)

    for source in sorted(config):
        settings = config[source]
        if source == M49:
            continue
        if not settings.get("enabled") or (only and source not in only):
            continue
        started = time.monotonic()
        path = sources_dir / f"{source}.csv"
        previous = store.read(path)
        outcome = Outcome(source=source, status="held", rows=len(previous or []),
                          agency=settings.get("agency", ""),
                          country_id=settings.get("country_id", ""), contact=contact(settings))

        try:
            fetch = fetchers.get(source) or (fetchers.get("static") if settings.get("file") else None)
            if fetch is None:
                raise LookupError("enabled in sources.toml but no fetcher is registered")
            rows, outcome.held_parts = _keep_held_parts(_within(fetch, settings, previous), previous)
            rows = sort_rows(_stamp(rows, reference))
            outcome.reasons = validate.structural(rows, int(settings.get("min_rows", 1)))
        except Exception as exc:                      # held, whatever went wrong
            rows = []
            outcome.reasons = [f"fetch failed: {type(exc).__name__}: {exc}"]

        if not outcome.reasons and previous is not None and source not in accept:
            outcome.reasons = validate.against_previous(
                previous, rows, float(settings.get("max_shrink", 0.05)))

        if outcome.reasons:
            outcome.held_parts = {}       # held whole: its parts are not reported apart
            # HELD. The memberships last published stay published. Only the
            # codes stamped from the M49 list are refreshed, which also brings
            # an older file up to the current columns; with no change in the
            # list the file is byte for byte what it was.
            if previous is not None:
                data = store.dumps(_stamp([dict(r) for r in previous], reference))
                if store.write_if_changed(path, data):
                    wrote = True
                    entry = provenance.setdefault(source, {})
                    entry.update({"rows": len(previous), "sha256": store.sha256(data)})
            entry = alerts.get(source)
            if entry is None:
                report.new_holds.append(source)
                alerts[source] = {"since": today, "reasons": outcome.reasons,
                                  "published_rows": outcome.rows}
            else:
                # The entry keeps the reasons from the day the hold started.
                # Rewriting them daily would commit a file every day for a
                # message that merely alternates between two transport errors.
                report.still_held.append(source)
            _count(outcome, previous or [])
            report.outcomes.append(outcome)
            _timed(log, outcome, started)
            continue

        data = store.dumps(rows)
        if previous is None:
            outcome.status, outcome.added = "new", len(rows)
        else:
            before, after = {key(r) for r in previous}, {key(r) for r in rows}
            outcome.added, outcome.removed = len(after - before), len(before - after)
            outcome.status = "unchanged"
        if store.write_if_changed(path, data):
            if outcome.status == "unchanged":
                outcome.status = "changed"
            report.data_changed = wrote = True
            provenance[source] = {
                "agency": settings.get("agency", ""),
                "url": settings.get("url", ""),
                "rows": len(rows),
                "sha256": store.sha256(data),
                "last_changed": today,
            }
        elif source in provenance and provenance[source].get("url") != settings.get("url", ""):
            # Read from a new address with the same result: the rows did not
            # change, but where they come from did. Say so; last_changed and
            # the sha256 stay, because the bytes are the same.
            provenance[source]["url"] = settings.get("url", "")
        outcome.rows = len(rows)
        _count(outcome, rows)
        if source in alerts:
            del alerts[source]
            report.recovered.append(source)
        _part_alerts(source, outcome, previous, alerts, report, today)
        report.outcomes.append(outcome)
        _timed(log, outcome, started)

    # The combined table is always rebuilt from the committed per-source
    # files, so a held source contributes the rows it last published. The
    # summary's table by agency is counted on the same rows.
    combined, published = [], set()
    by_agency: dict[str, tuple[set[str], list[dict]]] = {}
    by_source: dict[str, list[dict]] = {}
    for path in sorted(sources_dir.glob("*.csv")):
        rows = store.read(path) or []
        combined.extend(rows)
        if rows:
            published.add(path.stem)
            by_source[path.stem] = rows
        for row in rows:
            sources, agency_rows = by_agency.setdefault(row.get("source_agency") or "", (set(), []))
            sources.add(path.stem)
            agency_rows.append(row)
    report.agencies = [_agency(name, sources, rows, config)
                       for name, (sources, rows) in sorted(by_agency.items())]
    report.total = _agency("all agencies", published, combined, config)
    if reference:
        report.names = name_check.check(by_source, reference)
        wrote |= store.write_if_changed(
            data_dir / REFERENCE_DIR / COUNTRY_NAMES,
            store.dumps_table(name_check.crosswalk(by_source, reference), name_check.CROSSWALK_COLUMNS))
    wrote |= store.write_if_changed(data_dir / COMBINED, store.dumps(combined))
    wrote |= store.write_if_changed(data_dir / ALERTS, store.dumps_json(alerts))
    wrote |= store.write_if_changed(data_dir / PROVENANCE, store.dumps_json(provenance))
    # The catalogue imports this module, so it is imported here, at the end.
    from . import catalogue
    m49_rows = store.read(data_dir / REFERENCE_DIR / f"{M49}.csv") or []
    for name, data in catalogue.files(config, {**by_source, M49: m49_rows}, provenance).items():
        wrote |= store.write_if_changed(data_dir / name, data)
    data, report.codebook = codebook.dumps(config, by_source,
                                           store.read(data_dir / codebook.CODEBOOK))
    wrote |= store.write_if_changed(data_dir / codebook.CODEBOOK, data)
    wrote |= store.write_if_changed(data_dir / wide.WIDE, wide.dumps(
        by_source, store.read(data_dir / codebook.CODEBOOK) or [], m49_rows))
    report.files_changed = wrote
    return report


def _header(raw: bytes) -> tuple[str, ...]:
    return tuple(raw.split(b"\n", 1)[0].decode("utf-8").strip("\r").split(","))


def check(data_dir: Path) -> list[str]:
    """Problems with what is committed. An empty list means none.

    A FILE WRITTEN BEFORE A COLUMN WAS ADDED IS IN AN OLDER LAYOUT, and that is
    not a problem: the next run rewrites it. Its bytes are still verified
    against provenance.json, so an edit by hand is caught either way. What it
    is excused from is today's layout and today's required columns, which it
    could not have known about.
    """
    problems = []
    provenance = store.read_json(data_dir / PROVENANCE, {})
    combined = []
    older_layout = False
    for path in sorted((data_dir / SOURCES_DIR).glob("*.csv")):
        source, raw = path.stem, path.read_bytes()
        rows = store.read(path) or []
        combined.extend(rows)
        if _header(raw) == COLUMNS:
            problems += [f"{source}: {p}" for p in validate.structural(sort_rows(rows))]
            if store.dumps(rows) != raw:
                problems.append(
                    f"{source}: the file is not in the canonical form this pipeline writes")
        else:
            older_layout = True
        recorded = provenance.get(source, {}).get("sha256")
        if recorded != store.sha256(raw):
            problems.append(f"{source}: sha256 differs from {PROVENANCE}")
    target = data_dir / COMBINED
    if not combined and not target.exists():
        return problems                      # nothing published yet
    if older_layout:
        return problems                      # the union is rebuilt by the next run
    if not target.is_file() or target.read_bytes() != store.dumps(combined):
        problems.append(f"{COMBINED} is not the union of the per-source files")
    return problems


def summary(report: Report) -> str:
    """The run in Markdown, for the job summary and the release notes."""
    lines = [f"## Country groupings refresh, {report.date}", "",
             "| source | contacted by | status | agency's country id | rows published | groups "
             "| unique country codes | countries with a group | missing fields | added "
             "| removed | note |",
             "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- |"]
    for o in report.outcomes:
        notes = list(o.reasons) + [f"{t} held: {r}" for t, r in sorted(o.held_parts.items())]
        note = "; ".join(notes)
        groups = "" if o.groups is None else o.groups
        with_group = "" if o.countries_with_group is None else o.countries_with_group
        missing = "; ".join(f"{label}: {n}" for label, n in o.missing.items()) or "none"
        lines.append(f"| {o.source} | {o.contact.by} | {o.status} | {o.country_id} | {o.rows} | {groups} "
                     f"| {o.countries} | {with_group} | {missing} | {o.added} | {o.removed} "
                     f"| {note} |")
    if report.new_holds or report.still_held:
        held = ", ".join(report.new_holds + report.still_held)
        lines += ["", f"**Held: {held}.** The rows published for a held source, or for a held "
                      "classification (`source:classification`), are the ones from its last good "
                      "run. Nothing was removed."]
    if report.recovered:
        lines += ["", f"Recovered: {', '.join(report.recovered)}."]
    if not report.files_changed:
        lines += ["", "Nothing changed, so nothing is committed."]
    if report.outcomes:
        lines += _contact_lines(report.outcomes)
    if report.agencies:
        lines += ["", "### By agency", "",
                  "Counted on the published table, once over all of an agency's sources: a country "
                  "in two of them is one country code.", "",
                  "| agency | sources | contacted by | rows published | groups | unique country codes "
                  "| countries with a group | missing fields |",
                  "| --- | --- | --- | ---: | ---: | ---: | ---: | --- |"]
        for a in report.agencies + ([report.total] if report.total else []):
            name, sources = a.agency, ", ".join(a.sources)
            ways = ", ".join(a.contacted_by)
            if a is report.total:
                name, sources = f"**{a.agency}**", f"{len(a.sources)} sources"
                ways = ways_count(a.contacted_by)
            missing = "; ".join(f"{label}: {n}" for label, n in a.missing.items()) or "none"
            lines.append(f"| {name} | {sources} | {ways} | {a.rows} | {a.groups} | {a.countries} "
                         f"| {a.countries_with_group} | {missing} |")
    if report.codebook:
        lines += ["", f"### Codebook ({len(report.codebook)})", "",
                  "Where `codebook.csv` used a fixed fallback for a code or a column name, "
                  "and the classifications whose shape changed since it was last written. A "
                  "name easier to read can be declared in `sources.toml`. This is a report: it "
                  "holds nothing.", ""]
        lines += [f"- {p}" for p in report.codebook]
    if report.names:
        lines += _name_lines(report.names)
    return "\n".join(lines) + "\n"


def _cell(text: str) -> str:
    return text.replace("|", "\\|")


def ways_count(ways: dict[str, int]) -> str:
    """{"API": 9, "HTML": 10} as "API 9, HTML 10"."""
    return ", ".join(f"{way} {n}" for way, n in ways.items())


def host(url: str) -> str:
    """The host of an address, to name it in a table: "api.worldbank.org"."""
    return url.split("://", 1)[-1].split("/", 1)[0]


def address(url: str) -> str:
    """An address as a link named by its host; one the run fills in is shown as text."""
    if "{" in url:
        return f"{host(url)} (the full address is filled in by the run)"
    return f"[{host(url)}]({url})"


def contact_address(c: Contact) -> str:
    """Where a source is read, for the summary: its main address, or a hand-kept list's files."""
    main = c.addresses.get("url", "")
    if c.file:
        kept = ", ".join(f"`{f}`" for f in (c.file, c.notes) if f)
        return kept + (f"; copied from {address(main)}" if main else "")
    more = len(c.addresses) - (1 if main else 0)
    return (address(main) if main else "none given") + (f" and {more} more" if more else "")


def _contact_lines(outcomes: list[Outcome]) -> list[str]:
    """The summary's section on how each source in this run was contacted."""
    order = list(CONTACT) + [NOT_STATED]
    ranked = sorted(outcomes, key=lambda o: order.index(o.contact.by) if o.contact.by in order
                    else len(order))
    ways = {way: sum(1 for o in outcomes if o.contact.by == way) for way in CONTACT}
    if any(o.contact.by == NOT_STATED for o in outcomes):
        ways[NOT_STATED] = sum(1 for o in outcomes if o.contact.by == NOT_STATED)
    lines = ["", "### How each source is contacted", "",
             f"{len(outcomes)} sources: {ways_count(ways)}. Every address is public and needs no "
             "key. `docs/SOURCES.md` lists every address of every source.", ""]
    lines += [f"- **{way}**: {text}" for way, text in CONTACT.items()]
    lines += ["", "| source | agency | contacted by | format | address |",
              "| --- | --- | --- | --- | --- |"]
    lines += [f"| {o.source} | {o.agency} | {o.contact.by} | {o.contact.format} "
              f"| {contact_address(o.contact)} |" for o in ranked]
    return lines


def _name_lines(check: name_check.NameCheck) -> list[str]:
    """The summary's last section: every published country name against the M49 list."""
    bins = name_check.BINS
    lines = ["", "### Country names against the master list", "",
             "The master list is the UN M49 list with the spellings declared in "
             "`pipeline/names.py`. Each distinct pair of country code and country name is "
             "counted once per source. Names are compared ignoring case, spaces, accents and "
             "punctuation. This is a report: it holds nothing.", "",
             "| source | names | " + " | ".join(bins) + " |",
             "| --- | ---: | " + " | ".join("---:" for _ in bins) + " |"]
    for source, counts in list(check.counts.items()) + [("**all sources**", check.total())]:
        lines.append(f"| {source} | {sum(counts.values())} | "
                     + " | ".join(str(counts[b]) for b in bins) + " |")
    if check.another_country:
        lines += ["", f"**Another country's name ({len(check.another_country)}).** The row's "
                      "country code and its name are two different countries: one is wrong.", "",
                  "| source | country code | name | the name is |", "| --- | --- | --- | --- |"]
        lines += [f"| {m['source']} | {m['country_iso3']} | {_cell(m['name'])} | {m['name_is']} |"
                  for m in check.another_country]
    else:
        lines += ["", "**Another country's name: none.** Every name the master list knows "
                      "has its row's country code."]
    if check.one_name_two_codes:
        lines += ["", f"**One name, different codes ({len(check.one_name_two_codes)}).**", "",
                  "| name | codes |", "| --- | --- |"]
        lines += [f"| {_cell(n['name'])} | "
                  + "; ".join(f"{code} ({', '.join(sources)})" for code, sources in n["codes"].items())
                  + " |" for n in check.one_name_two_codes]
    else:
        lines += ["", "**One name, different codes: none.** No name is given two codes."]
    if check.not_matched:
        lines += ["", f"**Not matched ({len(check.not_matched)}).** Names the master list does "
                      "not know. A source that publishes codes needs no match; declaring the "
                      "spelling in `pipeline/names.py` matches it from then on. The closest M49 "
                      "name is a hint for a person, never applied.", "",
                  "| source | country code | name | closest M49 name |",
                  "| --- | --- | --- | --- |"]
        lines += [f"| {o['source']} | {o['country_iso3']} | {_cell(o['name'])} "
                  f"| {_cell(o['closest'])} |" for o in check.not_matched]
    else:
        lines += ["", "**Not matched: none.** The master list knows every published name."]
    return lines


def commit_message(report: Report) -> str:
    parts = [f"{o.source} {o.status} (+{o.added} -{o.removed})"
             for o in report.outcomes if o.status in ("new", "changed")]
    parts += [f"{s} held" for s in report.new_holds]
    parts += [f"{s} recovered" for s in report.recovered]
    return f"data {report.date}: " + ("; ".join(parts) or "bookkeeping")
