"""The same data as a SQLite file, built from the committed CSV.

A convenience for people who would rather query than read a file. It is a
product of the CSV, never the other way round, and it is not committed.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from . import store
from .run import ALERTS, COMBINED, PROVENANCE
from .schema import COLUMNS


def build(data_dir: Path, target: Path) -> int:
    rows = store.read(data_dir / COMBINED) or []
    provenance = store.read_json(data_dir / PROVENANCE, {})
    alerts = store.read_json(data_dir / ALERTS, {})
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        target.unlink()
    connection = sqlite3.connect(target)
    try:
        columns = ", ".join(f"{c} TEXT NOT NULL" for c in COLUMNS)
        connection.execute(
            f"CREATE TABLE memberships ({columns}, "
            "PRIMARY KEY (aggregate_type_id, native_aggregate_code, country_iso3))")
        connection.executemany(
            f"INSERT INTO memberships VALUES ({', '.join('?' * len(COLUMNS))})",
            [[r[c] for c in COLUMNS] for r in rows])
        connection.execute("CREATE INDEX memberships_country ON memberships (country_iso3)")
        connection.execute(
            "CREATE TABLE sources (source TEXT PRIMARY KEY, agency TEXT, url TEXT, rows INTEGER, "
            "sha256 TEXT, last_changed TEXT, held_since TEXT)")
        connection.executemany(
            "INSERT INTO sources VALUES (?, ?, ?, ?, ?, ?, ?)",
            [(s, p.get("agency"), p.get("url"), p.get("rows"), p.get("sha256"),
              p.get("last_changed"), alerts.get(s, {}).get("since"))
             for s, p in sorted(provenance.items())])
        connection.commit()
    finally:
        connection.close()
    return len(rows)
