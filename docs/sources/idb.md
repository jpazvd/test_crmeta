# Inter-American Development Bank: borrowing and non-borrowing member countries (`idb`)

The Inter-American Development Bank (IDB) names its member countries on two
pages of its own site: the borrowing members and the non-borrowing members.
The table carries both as one classification, `IDB_MEMBERS`, so that a user
can see which countries are IDB members, and of which kind. Both pages are
read every day.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `idb` |
| agency | Inter-American Development Bank (`IDB`, as the column `source_agency` gives it) |
| the agency's page | <https://www.iadb.org/en/who-we-are/how-we-are-organized/borrowing-member-countries> |
| contacted by | HTML: web page ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://www.iadb.org/en/who-we-are/how-we-are-organized/borrowing-member-countries> |
| other addresses | `m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49><br>`non_borrowing_url`: <https://www.iadb.org/en/who-we-are/how-we-are-organized/non-borrowing-member-countries> |
| agency's country id | name |
| published as | `sources/idb.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/dev_banks.py`, function `fetch_idb` |
| tested in | `tests/test_dev_banks.py`, `tests/test_pipeline.py` |
| checks | at least 44 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

The IDB names its members in running text, not in a table:

- the borrowing member countries page
  (<https://www.iadb.org/en/who-we-are/how-we-are-organized/borrowing-member-countries>),
  in a sentence that begins "These countries include";
- the non-borrowing member countries page
  (<https://www.iadb.org/en/who-we-are/how-we-are-organized/non-borrowing-member-countries>),
  in a sentence that contains "non-borrowing members include".

This much is from the code that reads the pages. The published file has 26
borrowing and 22 non-borrowing member countries.

What else the pages say, who decides membership and on what basis: Not yet
checked: the site does not answer a program. It refused the request made
for this sheet on 19 December 2026 (HTTP 403), although it answers the daily
run.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

48 rows: 2 groups in 1 classification, covering 48 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `IDB_MEMBERS` | IDB member countries | 2 | 48 | 48 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `IDB_MEMBERS` | `Borrowing Member Countries` | Borrowing Member Countries | 26 |
| `IDB_MEMBERS` | `Non-Borrowing Member Countries` | Non-Borrowing Member Countries | 22 |
<!-- snapshot: end -->

**Carried:** the two kinds of member, as the groups `Borrowing Member
Countries` and `Non-Borrowing Member Countries`, one for each page. The IDB
gives them no code, so the name is the code too.

**Left out:** the IDB's lending groups A to D. No source a program can read
was found when the development banks were added (PR #4).

## How it is read

1. `fetch_idb` in
   [`pipeline/sources/dev_banks.py`](../../pipeline/sources/dev_banks.py)
   downloads the UN M49 list (`m49_url`), the borrowing members page (`url`)
   and the non-borrowing members page (`non_borrowing_url`). `names.index`
   builds the known spellings from the M49 list and the spellings declared
   in [`pipeline/names.py`](../../pipeline/names.py).
2. `parse_idb` removes scripts, styles and tags from each page, finds the
   marker ("These countries include" on the first page, "non-borrowing
   members include" on the second), and reads what follows it up to the
   first full stop followed by a space.
3. `names_in` splits that sentence at commas, colons and semicolons. Each
   stretch is tried whole, then without a leading "and" or "the". The first
   form that `names.resolve` knows is kept as the name. "Trinidad and
   Tobago" is one stretch and stays whole.
4. `rows_for` writes one row per name, under the group of its page, with
   the ISO alpha-3 code `names.resolve` gives.
5. The run stamps every row with its M49 code and ISO alpha-2 code from the
   M49 list.

## Checks and holds

- **The sentence must be there.** `parse_idb` fails if a page lacks its
  marker, or if no country name is read after it.
- **The usual checks:** at least 44 rows, no blank code or label, no
  membership listed twice, no more than 5% of the published rows lost (48
  rows today, so two may go and three are held), and no group that loses
  every member.
- **A test** keeps an IDB name as published: "People's Republic of China",
  not "the People's Republic of China" (`tests/test_pipeline.py`).

**Past holds:** none so far. No `source-alert` issue names `idb`.

## Decisions and caveats

- **The most fragile reader of the banks.** The list is read out of a
  sentence, so a change of wording on either page can break it. A page that
  loses its marker holds the source; PR #4 named this parser the most
  fragile of the seven.
- **An unknown name is skipped, not held.** Unlike the other banks, a
  stretch of the sentence that matches no known spelling is dropped by
  `names_in`, with no empty code to fail the checks. A new member with a
  spelling not yet declared would be left out, and only the checks on lost
  rows would notice a large change. This differs from what the module's
  opening note says, and is reported, not yet fixed.
- **Names keep the IDB's article.** The first form that matches is kept,
  so many names keep their "the": "the Bahamas", "the Dominican Republic",
  "the United Kingdom", "the Republic of Korea", "the United States", "The
  Netherlands". A broader rule for a leading "the" was tried and dropped
  because it changed "People's Republic of China" (PR #45). Join on the
  codes, not the names.

## How to check it by hand

1. Open both pages in a browser:
   <https://www.iadb.org/en/who-we-are/how-we-are-organized/borrowing-member-countries>
   and
   <https://www.iadb.org/en/who-we-are/how-we-are-organized/non-borrowing-member-countries>.
   Find the sentence that names the members on each, and count the
   countries in it.
2. Open `sources/idb.csv` on the `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/idb.csv>).
   Count the rows for each value of `native_aggregate_code`; the snapshot
   above gives 26 and 22.
3. Compare the names, page by page. A country in the sentence and not in
   the file is the case described above: an undeclared spelling.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not yet checked: the site does not answer a program |
| licence or terms for reuse | not yet checked: the site does not answer a program |
| terms of use | not yet checked |
| citation | Inter-American Development Bank. Borrowing member countries; Non-borrowing member countries (two web pages). https://www.iadb.org/en/who-we-are/how-we-are-organized/borrowing-member-countries; https://www.iadb.org/en/who-we-are/how-we-are-organized/non-borrowing-member-countries. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

## Related sources

- [`cdb`](cdb.md): the Caribbean Development Bank also has borrowing and
  non-borrowing members. Eight countries are borrowing members of both
  banks: `BHS`, `BLZ`, `BRB`, `GUY`, `HTI`, `JAM`, `SUR`, `TTO`.
- [`eclac`](eclac.md): all 26 IDB borrowing members are member States of
  the Economic Commission for Latin America and the Caribbean, which has 46
  in its hand-kept list.
- [`unsd`](unsd.md): all 26 IDB borrowing members are in the M49 region
  Latin America and the Caribbean (`419`), which has 52 countries and areas.
- [`wbg`](wbg.md): membership of the five World Bank Group institutions.
  All 48 IDB members have an IBRD row there.
- The other development banks: [`adb`](adb.md), [`afdb`](afdb.md),
  [`aiib`](aiib.md), [`ebrd`](ebrd.md), [`isdb`](isdb.md), [`ndb`](ndb.md).

## History

- PR #4, merged 2026-12-09: added, read from the bank's two member pages by
  `fetch_idb`: borrowing and non-borrowing member countries, 48 rows.
- PR #25, merged 2026-12-18: every source has a time budget, retries
  included (300 seconds at first), and is held if it runs over.
- PR #39, merged 2026-12-18: `country_id` declared as "name" and shown in
  the run summary.
- PR #45, merged 2026-12-19: `read_from` declared as "web page (HTML)", and
  every published name checked against the M49 list. A test now keeps the
  IDB's "People's Republic of China" as published.
- PR #48, merged 2026-12-19: each address is tried five times, not three.
- PR #50, merged 2026-12-19: the pause between attempts doubles (15, 30, 60
  and 120 seconds); the default time budget is 600 seconds.
- PR #51, merged 2026-12-19: the run summary and
  [`docs/SOURCES.md`](../SOURCES.md) show the source as HTML, a web page.

The published rows have not changed since they were first published on
9 December 2026.
