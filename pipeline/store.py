"""Deterministic files: the same content always gives the same bytes."""
from __future__ import annotations

import csv
import hashlib
import io
import json
from pathlib import Path

from .schema import COLUMNS, sort_rows


def dumps(rows: list[dict]) -> bytes:
    """Rows as CSV bytes: fixed columns, sorted rows, LF, UTF-8, no timestamp."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    writer.writerow(COLUMNS)
    for row in sort_rows(rows):
        writer.writerow([row[c] for c in COLUMNS])
    return buffer.getvalue().encode("utf-8")


def dumps_table(rows: list[dict], columns: tuple[str, ...]) -> bytes:
    """Any table as CSV bytes, in the given column order and the rows' own order."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    writer.writerow(columns)
    for row in rows:
        writer.writerow([row[c] for c in columns])
    return buffer.getvalue().encode("utf-8")


def read(path: Path) -> list[dict[str, str]] | None:
    """The rows of a committed file, or None when there is no such file."""
    if not path.is_file():
        return None
    with path.open(encoding="utf-8", newline="") as handle:
        return [dict(r) for r in csv.DictReader(handle)]


def dumps_json(value) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def read_json(path: Path, default):
    if not path.is_file():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_if_changed(path: Path, data: bytes) -> bool:
    """Write only when the bytes differ. True when the file was written."""
    if path.is_file() and path.read_bytes() == data:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return True


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
