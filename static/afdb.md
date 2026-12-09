# African Development Bank member countries (`static/afdb.csv`)

Kept by hand. AfDB's site answers a program with a browser check, so the
daily run cannot read it.

## Where the list comes from

- **AfDB, "Member countries"**:
  <https://www.afdb.org/en/about-us/corporate-information/members>, read from
  the Internet Archive copy of 4 November 2026:
  <https://web.archive.org/web/20261104045400/https://www.afdb.org/en/about-us/corporate-information/members>.
  The page was "Last updated: 30-Jun-2026". It lists 54 regional and 27
  non-regional member countries.
- The **United Arab Emirates** is on the same page marked "(ADF only)": it
  takes part in the African Development Fund and is not a member of the Bank.
  It is left out.

## How it is written

- One classification, `AFDB_MEMBERS`. Its two groups are the page's two
  headings, "Regional member countries" and "Non-regional member countries".
  AfDB gives them no code, so the name is the code.
- `native_country_name` is AfDB's spelling, with one repair: the page's
  markup splits Eswatini into "Es watini", and it is written whole here.
- `country_iso3` was written in by hand.

## Keeping it current

Last checked against its origin: **9 December 2026**.

To update it, compare the list with AfDB's page (in a browser), change the
CSV, change `rows` for `afdb` in `sources.toml` to the new number of rows,
and update the date above, all in one pull request.
