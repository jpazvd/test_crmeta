# Islamic Development Bank: member countries (`isdb`)

The Islamic Development Bank (IsDB) lists its member countries on its own
site, in a table with each country's capital subscription. The table
carries the list as one classification, `ISDB_MEMBERS`, so that a user can
see which countries are IsDB members. It is read every day from the IsDB's
page.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `isdb` |
| agency | Islamic Development Bank (`ISDB`, as the column `source_agency` gives it) |
| the agency's page | <https://www.isdb.org/isdb-member-countries> |
| contacted by | HTML: web page ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://www.isdb.org/isdb-member-countries> |
| other addresses | `m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| agency's country id | name |
| published as | `sources/isdb.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/dev_banks.py`, function `fetch_isdb` |
| tested in | `tests/test_dev_banks.py`, `tests/test_pipeline.py` |
| checks | at least 52 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

The IsDB's member countries page (<https://www.isdb.org/isdb-member-countries>,
read on 19 December 2026) says: "The present membership of the Bank
consists of 57 countries." On who may join: "The basic condition for
membership is that the prospective member country should be a member of the
Organization of the Islamic Cooperation (OIC)." The page adds that the
"IsDB Board of Governors has the authority to set the terms and conditions
on the subscription and payment to the capital of the Bank".

The member table has four columns: an unlabelled first column with a logo
for each country, then "Name", "Capital subscription" and "Percentage total
capital". It has 57 rows, the number the page states. The page carries no
date.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

57 rows: 1 group in 1 classification, covering 57 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `ISDB_MEMBERS` | Islamic Development Bank member countries | 1 | 57 | 57 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `ISDB_MEMBERS` | `Member Countries` | Member Countries | 57 |
<!-- snapshot: end -->

**Carried:** the 57 member countries, as one group, `Member Countries`. The
page gives one list, so the row is a plain membership indicator: a country
has a row if it is a member.

**Left out:** each member's capital subscription and its percentage of the
total capital, which the table gives.

## How it is read

1. `fetch_isdb` in
   [`pipeline/sources/dev_banks.py`](../../pipeline/sources/dev_banks.py)
   downloads the member countries page (`url`) and the UN M49 list
   (`m49_url`). `names.index` builds the known spellings from the M49 list
   and the spellings declared in
   [`pipeline/names.py`](../../pipeline/names.py).
2. `parse_isdb` removes scripts and styles, then reads every table on the
   page, row by row and cell by cell (`TABLE`, `ROW`, `CELL`). The first
   table whose first row has a cell "Name" is the member table. The text in
   that column of every other row is a member's name.
3. `rows_for` writes one row per name. `names.resolve` gives the ISO
   alpha-3 code. The IsDB writes each country's formal name ("Kingdom of
   Saudi Arabia", "Hashemite Kingdom of Jordan"); `names.py` drops a formal
   opening only if it is one declared in `FORMAL`, and never guesses. A
   spelling it does not know leaves the code empty, which fails the checks
   and holds the source.
4. The run stamps every row with its M49 code and ISO alpha-2 code from the
   M49 list. Every IsDB member is in that list.

## Checks and holds

- **The member table must be there.** `parse_isdb` fails if no table on
  the page has a "Name" column.
- **Unknown names hold the source,** as above.
- **The usual checks:** at least 52 rows, no blank code or label, no
  membership listed twice, no more than 5% of the published rows lost (57
  rows today, so two may go and three are held), and no group that loses
  every member.

**Past holds:** none so far. No `source-alert` issue names `isdb`.

## Decisions and caveats

- **Formal names, matched by declared openings.** 50 of the 57 names are
  not the M49 name, and each is matched by a formal opening declared in
  `names.py` ("Republic of", "Kingdom of", "State of", "Sultanate of" and
  others) or by a declared spelling ("Gabonese Republic", "Togolese
  Republic", "Kyrgyz Republic"). The name check reports none unmatched.
  Join on the codes, not the names.
- **The State of Palestine** is an IsDB member, coded `PSE`. It has no IBRD
  row in [`wbg`](wbg.md).
- **The OIC condition is not checked here.** No source in this table
  carries the membership of the Organization of the Islamic Cooperation.

## How to check it by hand

1. Open <https://www.isdb.org/isdb-member-countries> in a browser. Note the
   number of members the page states, and count the rows of the member
   table.
2. Open `sources/isdb.csv` on the `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/isdb.csv>).
   Count its rows; the snapshot above gives 57.
3. Compare the names. The file keeps the page's spelling in
   `native_country_name`, so the two can be compared line by line.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not stated by the agency; the bank "periodically adds, changes, improves, or updates" its site without notice |
| licence or terms for reuse | no licence named; personal, non-commercial use; a limited extract may be reproduced without permission if the IsDB is cited as the source |
| terms of use | <https://www.isdb.org/terms-conditions> |
| citation | Islamic Development Bank. Member countries (web page, undated). https://www.isdb.org/isdb-member-countries. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle:** Not yet checked: the members page states none and
  carries no date. The IsDB's terms (item 4) say: "IsDB periodically adds,
  changes, improves, or updates the Materials on this Site without notice."
- **Terms of use:** the IsDB's "Terms & Conditions"
  (<https://www.isdb.org/terms-conditions>, last updated December 2018, read
  on 19 December 2026) name no licence. They allow the materials for
  personal, non-commercial use, "without any right to resell, redistribute
  or create derivative works therefrom" (item 1). A "limited extract" (not
  more than 400 words of text or two tables or graphs, and not more than 10%
  of the material) may be reproduced or translated free of charge and
  without written permission, provided that "IsDB (including the reference
  www.isdb.org) is cited as the source" (item 10). More than that needs a
  permission request to the IsDB (item 11).

## Related sources

- [`world_bank`](world_bank.md): all 22 countries in the World Bank's group
  `WB_ARB` ("Arab World") are IsDB members.
- [`wbg`](wbg.md): membership of the five World Bank Group institutions.
  The State of Palestine is the one IsDB member with no IBRD row there.
- The other development banks: [`adb`](adb.md), [`afdb`](afdb.md),
  [`aiib`](aiib.md), [`cdb`](cdb.md), [`ebrd`](ebrd.md), [`idb`](idb.md),
  [`ndb`](ndb.md).

## History

- PR #4, merged 2026-12-09: added, read from the member countries page by
  `fetch_isdb`: 57 rows.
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
