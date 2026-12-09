# ECLAC member States and associate members (`static/eclac.csv`)

Kept by hand. cepal.org answers a program with a browser check, so the daily
run cannot read it.

## Where the list comes from

- **ECLAC, "Member States and associate members"**:
  <https://www.cepal.org/en/about/member-states-and-associate-members>, read
  from the Internet Archive copy of 6 October 2026:
  <https://web.archive.org/web/20261006175046/https://www.cepal.org/en/about/member-states-and-associate-members>.
  The page states 46 member States and 14 associate members (non-independent
  territories in the Caribbean), and lists them in two tables.
- **The United States** is listed among the member States with a note: "By
  diplomatic note dated 30 January 2026, the United States notified the
  Executive Secretary of ECLAC of its decision to withdraw from the
  Commission." It is kept, because the page still lists it as a member State.
  When ECLAC's page drops it, so should this list.

## How it is written

- One classification, `ECLAC_MEMBERS`, with two groups named as ECLAC names
  them: `Member States` (46) and `Associate members` (14). ECLAC gives them no
  code, so the name is the code.
- ECLAC publishes no list of its own splitting Latin America from the
  Caribbean; none is carried.
- `country_iso3` was written in by hand.

## Keeping it current

Last checked against its origin: **9 December 2026**.

To update it, compare the list with the page above, change the CSV, change
`rows` for `eclac` in `sources.toml`, and update the date above, all in one
pull request.
