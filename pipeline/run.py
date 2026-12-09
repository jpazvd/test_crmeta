"""One run: fetch every enabled source, check it, and write only what changed.

THE RULE THIS FILE EXISTS FOR. A source that fails, answers with nothing, or
answers with something that fails a check is HELD. Its committed file is not
touched, so what was published yesterday is still what is published today,
and the hold is recorded in data/alerts.json with its reason and start date.
A missing answer is an alert about the source. It is never a statement that
the agency's groupings no longer exist.
"""
from __future__ import annotations

import tomllib
from dataclasses import asdict, dataclass, field
from pathlib import Path

from . import store, validate
from .schema import key, sort_rows

SOURCES_DIR = "sources"
COMBINED = "country_groupings.csv"
ALERTS = "alerts.json"
PROVENANCE = "provenance.json"

#: Exit status when a hold STARTED in this run. A hold that was already
#: recorded does not repeat it: one red run and one issue per incident.
EXIT_NEW_HOLD = 3


@dataclass
class Outcome:
    source: str
    status: str                      # new | changed | unchanged | held
    rows: int = 0                    # rows now published for this source
    added: int = 0
    removed: int = 0
    reasons: list[str] = field(default_factory=list)


@dataclass
class Report:
    date: str
    outcomes: list[Outcome] = field(default_factory=list)
    new_holds: list[str] = field(default_factory=list)
    still_held: list[str] = field(default_factory=list)
    recovered: list[str] = field(default_factory=list)
    data_changed: bool = False       # any source file written
    files_changed: bool = False      # anything under data/ written

    @property
    def exit_code(self) -> int:
        return EXIT_NEW_HOLD if self.new_holds else 0

    def to_dict(self) -> dict:
        return {**asdict(self), "exit_code": self.exit_code}


def load_config(path: Path) -> dict:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def run(config: dict, data_dir: Path, fetchers: dict, today: str,
        accept: tuple[str, ...] = (), only: tuple[str, ...] = ()) -> Report:
    report = Report(date=today)
    sources_dir = data_dir / SOURCES_DIR
    alerts = store.read_json(data_dir / ALERTS, {})
    provenance = store.read_json(data_dir / PROVENANCE, {})
    wrote = False

    for source in sorted(config):
        settings = config[source]
        if not settings.get("enabled") or (only and source not in only):
            continue
        path = sources_dir / f"{source}.csv"
        previous = store.read(path)
        outcome = Outcome(source=source, status="held", rows=len(previous or []))

        try:
            if source not in fetchers:
                raise LookupError("enabled in sources.toml but no fetcher is registered")
            rows = sort_rows(fetchers[source](settings))
            outcome.reasons = validate.structural(rows, int(settings.get("min_rows", 1)))
        except Exception as exc:                      # held, whatever went wrong
            rows = []
            outcome.reasons = [f"fetch failed: {type(exc).__name__}: {exc}"]

        if not outcome.reasons and previous is not None and source not in accept:
            outcome.reasons = validate.against_previous(
                previous, rows, float(settings.get("max_shrink", 0.05)))

        if outcome.reasons:
            # HELD. The committed file stays exactly as it is.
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
            report.outcomes.append(outcome)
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
        outcome.rows = len(rows)
        if source in alerts:
            del alerts[source]
            report.recovered.append(source)
        report.outcomes.append(outcome)

    # The combined table is always rebuilt from the committed per-source
    # files, so a held source contributes the rows it last published.
    combined = []
    for path in sorted(sources_dir.glob("*.csv")):
        combined.extend(store.read(path) or [])
    wrote |= store.write_if_changed(data_dir / COMBINED, store.dumps(combined))
    wrote |= store.write_if_changed(data_dir / ALERTS, store.dumps_json(alerts))
    wrote |= store.write_if_changed(data_dir / PROVENANCE, store.dumps_json(provenance))
    report.files_changed = wrote
    return report


def check(data_dir: Path) -> list[str]:
    """Problems with what is committed. An empty list means none."""
    problems = []
    provenance = store.read_json(data_dir / PROVENANCE, {})
    combined = []
    for path in sorted((data_dir / SOURCES_DIR).glob("*.csv")):
        source, raw = path.stem, path.read_bytes()
        rows = store.read(path) or []
        combined.extend(rows)
        problems += [f"{source}: {p}" for p in validate.structural(sort_rows(rows))]
        if store.dumps(rows) != raw:
            problems.append(f"{source}: the file is not in the canonical form this pipeline writes")
        recorded = provenance.get(source, {}).get("sha256")
        if recorded != store.sha256(raw):
            problems.append(f"{source}: sha256 differs from {PROVENANCE}")
    target = data_dir / COMBINED
    if not combined and not target.exists():
        return problems                      # nothing published yet
    if not target.is_file() or target.read_bytes() != store.dumps(combined):
        problems.append(f"{COMBINED} is not the union of the per-source files")
    return problems


def summary(report: Report) -> str:
    """The run in Markdown, for the job summary and the release notes."""
    lines = [f"## Country groupings refresh, {report.date}", "",
             "| source | status | rows published | added | removed | note |",
             "| --- | --- | ---: | ---: | ---: | --- |"]
    for o in report.outcomes:
        note = "; ".join(o.reasons) if o.reasons else ""
        lines.append(f"| {o.source} | {o.status} | {o.rows} | {o.added} | {o.removed} | {note} |")
    if report.new_holds or report.still_held:
        held = ", ".join(report.new_holds + report.still_held)
        lines += ["", f"**Held: {held}.** The rows published for a held source are the ones from "
                      "its last good run. Nothing was removed."]
    if report.recovered:
        lines += ["", f"Recovered: {', '.join(report.recovered)}."]
    if not report.files_changed:
        lines += ["", "Nothing changed, so nothing is committed."]
    return "\n".join(lines) + "\n"


def commit_message(report: Report) -> str:
    parts = [f"{o.source} {o.status} (+{o.added} -{o.removed})"
             for o in report.outcomes if o.status in ("new", "changed")]
    parts += [f"{s} held" for s in report.new_holds]
    parts += [f"{s} recovered" for s in report.recovered]
    return f"data {report.date}: " + ("; ".join(parts) or "bookkeeping")
