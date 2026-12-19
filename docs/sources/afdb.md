# African Development Bank: regional and non-regional member countries (`afdb`)

The African Development Bank (AfDB) lists its member countries on its own
site under two headings, regional and non-regional. The table carries that
list as one classification, `AFDB_MEMBERS`, so that a user can see which
countries are members of the Bank, and of which kind. AfDB's site answers a
program with a browser check, so the list is kept by hand in
[`static/afdb.csv`](../../static/afdb.csv) and the daily run does not
contact AfDB.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `afdb` |
| agency | African Development Bank (`AFDB`, as the column `source_agency` gives it) |
| the agency's page | <https://www.afdb.org/en/about-us/corporate-information/members> |
| contacted by | static: CSV file in this repository ([the four ways](../SOURCES.md#the-four-ways)) |
| copied from | <https://www.afdb.org/en/about-us/corporate-information/members> |
| hand-kept list | [`static/afdb.csv`](../../static/afdb.csv), with its notes in [`static/afdb.md`](../../static/afdb.md) |
| agency's country id | name, coded by hand |
| published as | `sources/afdb.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/static.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | exactly 81 rows, the number its table states; at least 81 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

AfDB's page "Member countries"
(<https://www.afdb.org/en/about-us/corporate-information/members>) lists 54
regional and 27 non-regional member countries, under the headings "Regional
member countries" and "Non-regional member countries". This is what
[`static/afdb.md`](../../static/afdb.md) records of the Internet Archive
copy of 4 November 2026
(<https://web.archive.org/web/20261104045400/https://www.afdb.org/en/about-us/corporate-information/members>),
from which the list was copied. That copy says the page was "Last updated:
30-Jun-2026".

The same page lists the United Arab Emirates marked "(ADF only)": it takes
part in the African Development Fund and is not a member of the Bank.

Who decides membership, and on what basis: Not yet checked: the site does
not answer a program. AfDB's site was not read for this sheet.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

81 rows: 2 groups in 1 classification, covering 81 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `AFDB_MEMBERS` | African Development Bank member countries | 2 | 81 | 81 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `AFDB_MEMBERS` | `Non-regional member countries` | Non-regional member countries | 27 |
| `AFDB_MEMBERS` | `Regional member countries` | Regional member countries | 54 |
<!-- snapshot: end -->

**Carried:** both of the page's headings, as the groups `Regional member
countries` and `Non-regional member countries`, named as AfDB names them.
AfDB gives them no code, so the name is the code too.

**Left out:**

- the United Arab Emirates, which the page marks "(ADF only)": it takes
  part in the African Development Fund, not the Bank
  ([`static/afdb.md`](../../static/afdb.md));
- AfDB's lending classes (ADF and blend): no source a program can read was
  found when the development banks were added (PR #4).

## How it is read

The daily run does not contact AfDB. It reads the file kept in this
repository:

1. `fetch` in [`pipeline/sources/static.py`](../../pipeline/sources/static.py)
   reads [`static/afdb.csv`](../../static/afdb.csv).
2. `parse` refuses the file if one of the seven expected columns is
   missing, or if its number of rows is not the `rows = 81` that
   [`sources.toml`](../../sources.toml) states.
3. Each country's ISO alpha-3 code (`country_iso3`) was written in by hand.
   Nothing is resolved from the name, and
   [`pipeline/names.py`](../../pipeline/names.py) is not used.
4. The run stamps every row with its M49 code and ISO alpha-2 code from the
   UN M49 list (`_stamp` in [`pipeline/run.py`](../../pipeline/run.py)).
   All 81 countries are in that list.

`native_country_name` keeps AfDB's spelling, with one repair: the page's
markup splits Eswatini into "Es watini", and it is written whole.

## Checks and holds

- **A stated row count.** The file must have exactly 81 rows, the number in
  `sources.toml`. A line lost or doubled in an edit holds the source instead
  of being published. Whoever changes the list changes that number in the
  same pull request.
- **The usual checks:** at least 81 rows, no blank code or label, no
  membership listed twice, no more than 5% of the rows lost, and no group
  that loses every member.
- **Tests.** `tests/test_pipeline.py` reads every hand-kept list named in
  `sources.toml`, runs the checks on it, and requires its note file.
- **The name check.** Every name in the published file matches the M49 list
  or a spelling declared in `pipeline/names.py`.

**Past holds:** none so far. No `source-alert` issue names `afdb`.

## Decisions and caveats

- **Kept by hand.** AfDB's site answers a program with a browser check, and
  the pipeline does not pretend to be a browser, so the list is a file in
  this repository. It does not follow AfDB by itself. It is as current as
  the date in its note: last checked on 9 December 2026.
- **Read from an Internet Archive copy.** Such a copy is used only where the
  repository's owner approved it, case by case
  ([`docs/HANDOVER.md`](../HANDOVER.md), rule 7).
- **The United Arab Emirates is left out.** The page lists it marked "(ADF
  only)". It takes part in the African Development Fund and is not a member
  of the Bank.
- **Eswatini** is written whole; the page's markup splits it into "Es
  watini".
- **Names are AfDB's own** and differ from M49 in places: "Democratic
  Republic of Congo", "Korea", "Tanzania", "United Kingdom". Join on the
  codes, not the names.

## How to check it by hand

1. Open <https://www.afdb.org/en/about-us/corporate-information/members> in
   a browser (a program is refused). Note the "Last updated" date, and count
   the names under "Regional member countries" and "Non-regional member
   countries".
2. Open `sources/afdb.csv` on the `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/afdb.csv>).
   [`static/afdb.csv`](../../static/afdb.csv) holds the same memberships,
   without the M49 and ISO alpha-2 codes. Count the rows for each value of
   `native_aggregate_code`; the snapshot above gives 54 and 27.
3. Compare the names, group by group. A country marked "(ADF only)" is not
   expected in the table.
4. If the page differs, follow "Keeping it current" in
   [`static/afdb.md`](../../static/afdb.md): change the CSV, the `rows`
   number in `sources.toml` and the date in the note, in one pull request.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not yet checked: the site does not answer a program; the page carries a "Last updated" date (30 June 2026 in the copy used) |
| licence or terms for reuse | not yet checked: the site does not answer a program |
| terms of use | not yet checked |
| citation | African Development Bank. Member countries. Last updated 30 June 2026. https://www.afdb.org/en/about-us/corporate-information/members. Internet Archive copy of 4 November 2026: https://web.archive.org/web/20261104045400/https://www.afdb.org/en/about-us/corporate-information/members. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle:** Not yet checked: the site does not answer a program.
  The page carries a "Last updated" date; the copy used here gives
  30 June 2026. The list in this repository changes only when a person
  edits it.

## Related sources

- [`au`](au.md): the African Union's five regions. In the published files
  they hold AfDB's 54 regional member countries and one more, the Sahrawi
  Arab Democratic Republic (`ESH`).
- [`world_bank`](world_bank.md): the World Bank's group `WB_AFR` ("Africa")
  has the same 54 countries as AfDB's regional members.
- [`unsd`](unsd.md): the M49 region Africa (`002`) has 60 countries and
  areas. The six that are not AfDB regional members are `ATF`, `ESH`,
  `IOT`, `MYT`, `REU` and `SHN`.
- [`eca`](eca.md): the Economic Commission for Africa's subregions. That
  list is incomplete: West Africa was not found published.
- [`wbg`](wbg.md): membership of the five World Bank Group institutions.
  All 81 AfDB member countries have an IBRD row there.
- The other development banks: [`adb`](adb.md), [`aiib`](aiib.md),
  [`cdb`](cdb.md), [`ebrd`](ebrd.md), [`idb`](idb.md), [`isdb`](isdb.md),
  [`ndb`](ndb.md).

## History

- PR #4, merged 2026-12-09: AfDB was left out of the first seven
  development banks. Its site answered a plain request with a browser check
  (HTTP 403).
- PR #6, merged 2026-12-09: added as a hand-kept list, `static/afdb.csv`
  with its note `static/afdb.md`, 81 rows. `static.py` gained the stated row
  count (`rows`), and a test reads every hand-kept list.
- PR #39, merged 2026-12-18: `country_id` declared as "name, coded by hand"
  and shown in the run summary.
- PR #45, merged 2026-12-19: `read_from` declared as "list kept by hand",
  and every published name checked against the M49 list.
- PR #51, merged 2026-12-19: the run summary and
  [`docs/SOURCES.md`](../SOURCES.md) show the source as static, with its two
  files and the page it was copied from.

The published rows have not changed since they were first published on
9 December 2026.
