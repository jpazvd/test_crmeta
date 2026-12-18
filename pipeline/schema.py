"""The one table every source is written in."""
from __future__ import annotations

import re

#: Column order of every CSV this repository writes.
COLUMNS = (
    "source_agency",
    "aggregate_type_id",
    "aggregate_type",
    "native_aggregate_code",
    "native_aggregate_name",
    "country_iso3",
    "country_iso2",
    "country_m49",
    "native_country_name",
)

#: One row per classification, grouping and country.
KEY = ("aggregate_type_id", "native_aggregate_code", "country_iso3")

#: Columns that may never be blank. EVERY CLASSIFICATION AND EVERY GROUP HAS A
#: CODE AND A LABEL: aggregate_type_id with aggregate_type, and
#: native_aggregate_code with native_aggregate_name. A source that returns a
#: group with no label fails its checks and is held.
#: country_iso2, country_m49 and the country's name may be blank: not every
#: agency publishes them, and not every area has an M49 code.
REQUIRED = (
    "source_agency",
    "aggregate_type_id",
    "aggregate_type",
    "native_aggregate_code",
    "native_aggregate_name",
    "country_iso3",
)

ISO3 = re.compile(r"^[A-Z0-9]{3}$")


class Partial(list):
    """The rows of a source that could read some of its classifications only.

    `held` maps each aggregate_type_id the source could not read to the
    reason. The run keeps the rows last published for those classifications,
    holds each one on its own (alert `<source>:<aggregate_type_id>`), and
    takes the rest of the answer as usual. A key may also name another part
    of the answer that failed and was replaced by what was last published,
    such as the World Bank's group list: it has no rows of its own, but it is
    held and alerted the same way. A source that returns a plain list read
    everything.
    """

    def __init__(self, rows=(), held: dict[str, str] | None = None):
        super().__init__(rows)
        self.held = dict(held or {})


def clean(row: dict) -> dict[str, str]:
    """Every column present, every value a string with tidy whitespace.

    Strings throughout, so "NA" (Namibia's alpha-2) and "004" stay what they
    are.
    """
    return {c: " ".join(str(row.get(c) if row.get(c) is not None else "").split())
            for c in COLUMNS}


def sort_rows(rows: list[dict]) -> list[dict[str, str]]:
    """A fixed order, so the same content is always the same bytes."""
    return sorted((clean(r) for r in rows), key=lambda r: tuple(r[c] for c in COLUMNS))


def key(row: dict) -> tuple[str, ...]:
    return tuple(row[c] for c in KEY)


def grouping(row: dict) -> tuple[str, str]:
    return (row["aggregate_type_id"], row["native_aggregate_code"])
