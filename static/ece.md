# UNECE member States (`static/ece.csv`)

Kept by hand. unece.org answers a program with a browser check, so the daily
run cannot read it.

## Where the list comes from

- **UNECE, "Member States"**: <https://unece.org/member-states>, read from
  the Internet Archive copy of 1 October 2025:
  <https://web.archive.org/web/20251001215609/https://unece.org/member-states>.
  The page lists 56 member States, each with its date of membership.

## How it is written

- One classification, `ECE_MEMBERS`, with one group, `Member States`: a
  membership indicator. UNECE gives the group no code, so the name is the code.
- `native_country_name` is UNECE's spelling ("Czech Republic", "Türkiye").
  `country_iso3` was written in by hand.
- UNECE publishes no subregions of its own; none are carried.

## Keeping it current

Last checked against its origin: **9 December 2026** (the newest archive copy
is of 1 October 2025).

To update it, compare the list with the page above, change the CSV, change
`rows` for `ece` in `sources.toml`, and update the date above, all in one
pull request.
