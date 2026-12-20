"""The status card at the top of the README: what the latest full run found.

`python -m pipeline status` reads the published data (`--data`) after a run and
writes `status.json` and `status.svg`. They give the time of the check, so
they change every run. That is why they are not kept on the data branch,
which commits only on change (rule 1). The workflow puts them on the `status`
branch, replacing it with one commit each run. Everything else on the card is
counted from the published files, so the same data always gives the same card
but for its time.

The card is drawn for a light surface, with the ink and status colours of a
fixed palette. A status colour never carries meaning alone: it comes with an
icon and a label. Whether the run itself passed is not on the card, because a
run cannot know its result while it is still writing files. GitHub's own
badge for the workflow, beside the card in the README, gives that.
"""
from __future__ import annotations

import datetime
from pathlib import Path
from xml.sax.saxutils import escape

from . import store
from .catalogue import CATALOGUE_JSON
from .run import ALERTS, COMBINED, CONTACT, M49

JSON = "status.json"
SVG = "status.svg"
SCHEMA_VERSION = 1

#: When the daily workflow runs (.github/workflows/daily.yml), as the card says it.
SCHEDULE = "Runs daily at 05:23 UTC"
#: Held parts named on the card; any more are counted.
NAMED = 3
#: The card has no month names from the locale, so it reads the same anywhere.
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

WIDTH, HEIGHT, PAD = 840, 236, 24
FONT = "system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
SURFACE = "#ffffff"
INK = "#191919"            # primary ink: values
INK_2 = "#666666"          # secondary ink: labels
RULE = "#e7e7e7"           # hairline
BORDER = "#0b0b0b"         # drawn at 10% opacity
GOOD, WARNING = "#0aac23", "#fbb315"
ON_GOOD, ON_WARNING = "#ffffff", "#0b0b0b"


def status(data_dir: Path, checked_at: datetime.datetime, release: str = "") -> dict:
    """What the card shows, counted from the published files in `data_dir`.

    `checked_at` is the time of the run; `release` the tag of the latest data
    release, or empty if there is none.
    """
    rows = store.read(data_dir / COMBINED) or []
    catalogue = store.read_json(data_dir / CATALOGUE_JSON, {}).get("sources", [])
    sources = [s for s in catalogue if s["source"] != M49]    # the M49 list is a reference
    alerts = store.read_json(data_dir / ALERTS, {})
    ways = [s["contacted_by"] for s in sources]
    return {
        "schema_version": SCHEMA_VERSION,
        "checked_at": checked_at.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "latest_release": release,
        "institutions": len({s["source_agency"] for s in sources}),
        "sources": len(sources),
        "sources_held": len({part.split(":")[0] for part in alerts}),
        "held": [{"part": part, "since": alerts[part].get("since", "")} for part in sorted(alerts)],
        "classifications": len({r["aggregate_type_id"] for r in rows}),
        "groups": len({(r["aggregate_type_id"], r["native_aggregate_code"]) for r in rows}),
        "countries": len({r["country_iso3"] for r in rows if r["country_iso3"]}),
        "rows": len(rows),
        "contacted_by": {way: ways.count(way) for way in CONTACT if way in ways},
    }


def day(iso: str) -> str:
    """2026-12-20 as 20 Dec 2026; anything else as given."""
    try:
        date = datetime.date.fromisoformat(iso[:10])
    except ValueError:
        return iso
    return f"{date.day} {MONTHS[date.month - 1]} {date.year}"


def when(checked_at: str) -> str:
    """2026-12-21T05:24Z as 21 Dec 2026, 05:24 UTC."""
    return f"{day(checked_at)}, {checked_at[11:16]} UTC"


def verdict(s: dict) -> str:
    """The card's first line: are the published lists current?"""
    held = s["held"]
    if not held:
        return f"All {s['sources']} sources current"
    start = f"{s['sources_held']} of {s['sources']} sources held: "
    if len(held) == 1:
        since = held[0]["since"]
        return start + held[0]["part"] + (f", since {day(since)}" if since else "")
    more = len(held) - NAMED
    return start + ", ".join(h["part"] for h in held[:NAMED]) + (f" and {more} more" if more > 0 else "")


def tiles(s: dict) -> list[tuple[str, str]]:
    return [("Institutions", f"{s['institutions']:,}"), ("Sources", f"{s['sources']:,}"),
            ("Classifications", f"{s['classifications']:,}"), ("Groups", f"{s['groups']:,}"),
            ("Countries and territories", f"{s['countries']:,}")]


def ways(s: dict) -> str:
    """The ways of contact in the order of run.CONTACT, which status.json does not keep."""
    counts = s["contacted_by"]
    return " · ".join(f"{way} {counts[way]}" for way in CONTACT if way in counts)


def svg(s: dict) -> str:
    """The card, as an SVG file: the same status always gives the same bytes."""
    held = bool(s["held"])
    release = s["latest_release"] or "none yet"
    cx, cy = PAD + 9, 66
    if held:
        icon = (f'<circle cx="{cx}" cy="{cy}" r="9" fill="{WARNING}"/>'
                f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" font-size="14" '
                f'font-weight="700" fill="{ON_WARNING}">!</text>')
    else:
        icon = (f'<circle cx="{cx}" cy="{cy}" r="9" fill="{GOOD}"/>'
                f'<path d="M{cx - 4.5} {cy} l3 3 l6 -6.5" fill="none" stroke="{ON_GOOD}" '
                f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    step = (WIDTH - 2 * PAD) / len(tiles(s))
    cells = "".join(
        f'<text x="{PAD + i * step:.1f}" y="152" font-size="26" font-weight="600" '
        f'fill="{INK}">{escape(value)}</text>'
        f'<text x="{PAD + i * step:.1f}" y="174" font-size="12" fill="{INK_2}">{escape(label)}</text>'
        for i, (label, value) in enumerate(tiles(s)))
    summary = (f"{verdict(s)}. Latest check {when(s['checked_at'])}. Latest release {release}. "
               + "; ".join(f"{label} {value}" for label, value in tiles(s))
               + f". Contacted by {ways(s)}. {s['rows']:,} rows.")
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title desc">',
        '<title id="title">Country groupings: status of the daily refresh</title>',
        f'<desc id="desc">{escape(summary)}</desc>',
        f'<g font-family="{FONT}">',
        f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="8" fill="{SURFACE}" '
        f'stroke="{BORDER}" stroke-opacity="0.1"/>',
        f'<text x="{PAD}" y="36" font-size="15" font-weight="600" fill="{INK}">Country groupings'
        f'<tspan fill="{INK_2}" font-weight="400"> · daily refresh</tspan></text>',
        f'<text x="{WIDTH - PAD}" y="36" text-anchor="end" font-size="12" fill="{INK_2}">'
        f'{SCHEDULE}</text>',
        icon,
        f'<text x="{PAD + 26}" y="71" font-size="14" font-weight="600" fill="{INK}">'
        f'{escape(verdict(s))}</text>',
        f'<text x="{PAD}" y="96" font-size="13" fill="{INK_2}">Latest check '
        f'<tspan fill="{INK}">{escape(when(s["checked_at"]))}</tspan>'
        f'<tspan dx="20">Latest release </tspan><tspan fill="{INK}">{escape(release)}</tspan></text>',
        f'<line x1="{PAD}" y1="114.5" x2="{WIDTH - PAD}" y2="114.5" stroke="{RULE}"/>',
        cells,
        f'<line x1="{PAD}" y1="192.5" x2="{WIDTH - PAD}" y2="192.5" stroke="{RULE}"/>',
        f'<text x="{PAD}" y="216" font-size="12" fill="{INK_2}">Contacted by '
        f'<tspan fill="{INK}">{escape(ways(s))}</tspan></text>',
        f'<text x="{WIDTH - PAD}" y="216" text-anchor="end" font-size="12" fill="{INK_2}">'
        f'<tspan fill="{INK}">{s["rows"]:,}</tspan> rows in the table</text>',
        '</g>',
        '</svg>',
    ]
    return "\n".join(lines) + "\n"


def write(out: Path, s: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / JSON).write_bytes(store.dumps_json(s))
    (out / SVG).write_bytes(svg(s).encode("utf-8"))
