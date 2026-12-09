"""The checks a new extraction must pass before it replaces a committed file."""
from __future__ import annotations

from collections import Counter

from .schema import ISO3, REQUIRED, grouping, key


def structural(rows: list[dict], min_rows: int = 1) -> list[str]:
    """Problems with the rows themselves. An empty list means none."""
    if not rows:
        return ["the source returned no rows"]
    problems = []
    if len(rows) < min_rows:
        problems.append(f"{len(rows)} rows, fewer than the minimum of {min_rows}")
    for column in REQUIRED:
        blank = sum(1 for r in rows if not r[column])
        if blank:
            problems.append(f"{blank} row(s) with an empty {column}")
    bad = sorted({r["country_iso3"] for r in rows if r["country_iso3"] and not ISO3.match(r["country_iso3"])})
    if bad:
        problems.append(f"country_iso3 is not three characters: {', '.join(bad[:5])}")
    repeats = [k for k, n in Counter(key(r) for r in rows).items() if n > 1]
    if repeats:
        problems.append(f"{len(repeats)} membership(s) appear more than once, e.g. {' / '.join(repeats[0])}")
    return problems


def against_previous(previous: list[dict], new: list[dict], max_shrink: float = 0.05) -> list[str]:
    """Problems that only show against what is already published.

    These are the failures that arrive as a complete, well-formed answer: a
    source that drops a whole region, or a tenth of its rows, and reports
    success. Either may also be a real change, which is why a person can
    accept it for one run.
    """
    problems = []
    before, after = len(previous), len(new)
    if before and after < before * (1 - max_shrink):
        drop = 100 * (before - after) / before
        problems.append(
            f"rows fell from {before} to {after} ({drop:.1f}%), more than the {100 * max_shrink:.0f}% allowed")
    lost_types = sorted({r["aggregate_type_id"] for r in previous} - {r["aggregate_type_id"] for r in new})
    if lost_types:
        problems.append(f"classification(s) no longer returned: {', '.join(lost_types)}")
    lost = sorted({grouping(r) for r in previous} - {grouping(r) for r in new})
    lost = [g for g in lost if g[0] not in lost_types]
    if lost:
        shown = ", ".join(f"{t}/{c}" for t, c in lost[:5])
        problems.append(f"{len(lost)} grouping(s) lost every member: {shown}")
    return problems
