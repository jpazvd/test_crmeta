# Caribbean Development Bank: borrowing and non-borrowing members (`cdb`)

The Caribbean Development Bank (CDB) lists its members on two pages of its
own site: the members that may borrow from the Bank, and those that provide
capital and do not borrow. The table carries both as one classification,
`CDB_MEMBERS`, so that a user can see which countries and areas are CDB
members, and of which kind. Both pages are read every day.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `cdb` |
| agency | Caribbean Development Bank (`CDB`, as the column `source_agency` gives it) |
| the agency's page | <https://www.caribank.org/countries-and-members/borrowing-members> |
| contacted by | HTML: web page ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://www.caribank.org/countries-and-members/borrowing-members> |
| other addresses | `m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49><br>`non_borrowing_url`: <https://www.caribank.org/countries-and-members/non-borrowing-members> |
| agency's country id | name |
| published as | `sources/cdb.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/dev_banks.py`, function `fetch_cdb` |
| tested in | `tests/test_dev_banks.py`, `tests/test_pipeline.py` |
| checks | at least 24 rows; no more than 10% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

Two pages, read on 19 December 2026:

- **Borrowing members**
  (<https://www.caribank.org/countries-and-members/borrowing-members>): "The
  Caribbean Development Bank's 19 borrowing member countries, are allowed to
  borrow funds from the Bank". "Together, they have 55.26 percent of the
  voting power on the Bank's Board." The page lists the 19.
- **Non-borrowing members**
  (<https://www.caribank.org/countries-and-members/non-borrowing-members>):
  the "nine non-borrowing member countries provide capital". "Together, they
  have 44.74 percent of the voting power on the Bank's Board." The page lists
  the nine.

Neither page carries a date. Who decides membership, and on what basis:
Not yet checked. Neither page says.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

28 rows: 2 groups in 1 classification, covering 28 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `CDB_MEMBERS` | Caribbean Development Bank members | 2 | 28 | 28 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `CDB_MEMBERS` | `Borrowing Members` | Borrowing Members | 19 |
| `CDB_MEMBERS` | `Non-Borrowing Members` | Non-Borrowing Members | 9 |
<!-- snapshot: end -->

**Carried:** the two kinds of member, as the groups `Borrowing Members`
and `Non-Borrowing Members`, one for each page. CDB gives them no code, so
the name is the code too.

**Left out:** the share of voting power each kind holds, which the pages
state.

## How it is read

1. `fetch_cdb` in
   [`pipeline/sources/dev_banks.py`](../../pipeline/sources/dev_banks.py)
   downloads the borrowing members page (`url`), the non-borrowing members
   page (`non_borrowing_url`) and the UN M49 list (`m49_url`). `names.index`
   builds the known spellings from the M49 list and the spellings declared
   in [`pipeline/names.py`](../../pipeline/names.py).
2. `parse_cdb` removes scripts and styles from each page (`page`), then
   takes the text of every element whose class ends in
   `field--taxonomy-term--name` (`CDB_NAME`): one member name each.
3. `rows_for` writes one row per name, under the group of its page.
   `names.resolve` gives the ISO alpha-3 code; it never guesses, so a
   spelling it does not know leaves the code empty, which fails the checks
   and holds the source.
4. The run stamps every row with its M49 code and ISO alpha-2 code from the
   M49 list. Every CDB member is in that list.

## Checks and holds

- **No empty page.** `parse_cdb` fails if either page gives no member
  names. Either page failing holds the whole source.
- **Unknown names hold the source,** as above.
- **The usual checks,** with a wider limit on lost rows: at least 24 rows,
  no blank code or label, no membership listed twice, no more than 10% of
  the published rows lost (28 rows today, so two may go and three are
  held), and no group that loses every member.
  [`sources.toml`](../../sources.toml) gives no reason for 10% where most
  banks have 5%.

**Past holds:** none so far. No `source-alert` issue names `cdb`.

## Decisions and caveats

- **Every member is kept as CDB lists it.** The borrowing members include
  Anguilla, the British Virgin Islands, the Cayman Islands, Montserrat and
  the Turks and Caicos Islands. Each has its own ISO and M49 code in the
  table. None of the five has an IBRD row in [`wbg`](wbg.md).
- **Two pages, one source.** Each kind of member has its own page, and both
  are one source, so a change to either page holds the whole list.
- **Names are CDB's own** and differ from M49 in places: "The Bahamas",
  "United Kingdom", "Venezuela". Join on the codes, not the names.

## How to check it by hand

1. Open both pages in a browser:
   <https://www.caribank.org/countries-and-members/borrowing-members> and
   <https://www.caribank.org/countries-and-members/non-borrowing-members>.
   Note the number each page states, and count the names on each.
2. Open `sources/cdb.csv` on the `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/cdb.csv>).
   Count the rows for each value of `native_aggregate_code`; the snapshot
   above gives 19 and 9.
3. Compare the names, page by page.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not stated by the agency; the bank "periodically adds, changes, improves, or updates" its site without notice |
| licence or terms for reuse | no licence named, and no condition on reuse or attribution stated |
| terms of use | <https://www.caribank.org/legal> |
| citation | Caribbean Development Bank. Borrowing members; Non-borrowing members (two web pages, undated). https://www.caribank.org/countries-and-members/borrowing-members; https://www.caribank.org/countries-and-members/non-borrowing-members. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle:** Not yet checked: neither members page states one or
  carries a date. CDB's "Legal" page (<https://www.caribank.org/legal>,
  read on 19 December 2026) says: "The CDB periodically adds, changes,
  improves, or updates the Materials on this Site without notice."
- **Terms of use:** CDB's "Legal and Privacy Notices" page
  (<https://www.caribank.org/legal-and-privacy-notices>) and its "Legal"
  page (<https://www.caribank.org/legal>), read on 19 December 2026, name no
  licence and state no condition on reuse or attribution.

## Related sources

- [`idb`](idb.md): the Inter-American Development Bank also has borrowing
  and non-borrowing members. Eight countries are borrowing members of both
  banks: `BHS`, `BLZ`, `BRB`, `GUY`, `HTI`, `JAM`, `SUR`, `TTO`.
- [`unsd`](unsd.md): 16 of CDB's 19 borrowing members are in the M49 region
  Caribbean (`029`). Belize, Guyana and Suriname are not.
- [`world_bank`](world_bank.md): all 12 countries in the World Bank's group
  `WB_CSS` ("Caribbean small states") are CDB borrowing members. CDB's list
  adds `AIA`, `CYM`, `HTI`, `JAM`, `MSR`, `TCA` and `VGB`.
- [`wbg`](wbg.md): membership of the five World Bank Group institutions;
  five CDB members have no IBRD row there (above).
- The other development banks: [`adb`](adb.md), [`afdb`](afdb.md),
  [`aiib`](aiib.md), [`ebrd`](ebrd.md), [`isdb`](isdb.md), [`ndb`](ndb.md).

## History

- PR #4, merged 2026-12-09: added, read from the bank's two member pages by
  `fetch_cdb`: borrowing and non-borrowing members, 28 rows.
- PR #25, merged 2026-12-18: every source has a time budget, retries
  included (300 seconds at first), and is held if it runs over.
- PR #39, merged 2026-12-18: `country_id` declared as "name" and shown in
  the run summary.
- PR #45, merged 2026-12-19: `read_from` declared as "web page (HTML)", and
  every published name checked against the M49 list.
- PR #48, merged 2026-12-19: each address is tried five times, not three.
- PR #50, merged 2026-12-19: the pause between attempts doubles (15, 30, 60
  and 120 seconds); the default time budget is 600 seconds.
- PR #51, merged 2026-12-19: the run summary and
  [`docs/SOURCES.md`](../SOURCES.md) show the source as HTML, a web page.

The published rows have not changed since they were first published on
9 December 2026.
