# Asian Infrastructure Investment Bank: regional, non-regional and prospective members (`aiib`)

The Asian Infrastructure Investment Bank (AIIB) lists its members and its
prospective members on its "Members of the Bank" page. The table carries
that list as one classification, `AIIB_MEMBERS`, so that a user can see
which countries and areas are AIIB members, of which kind, and which are
approved and not yet members. It is read every day from the data file
behind the page.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `aiib` |
| agency | Asian Infrastructure Investment Bank (`AIIB`, as the column `source_agency` gives it) |
| the agency's page | <https://www.aiib.org/en/about-aiib/governance/members-of-bank/index.html> |
| contacted by | other: JavaScript data file behind a web page ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://www.aiib.org/en/about-aiib/governance/members-of-bank/.content/voting-power.js> |
| other addresses | `m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| agency's country id | name |
| published as | `sources/aiib.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/dev_banks.py`, function `fetch_aiib` |
| tested in | `tests/test_dev_banks.py`, `tests/test_pipeline.py` |
| checks | at least 90 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

AIIB's page "Members of the Bank"
(<https://www.aiib.org/en/about-aiib/governance/members-of-bank/index.html>,
read on 19 December 2026) says AIIB has "grown to 111 approved members
worldwide". It has three tables:

- **Regional Members** and **Nonregional Members**: each member with its
  membership date, total subscriptions and voting power, "As of" a date;
- **Prospective Members**: two columns, "Regional" and "Non-regional".

The page fills its tables from a data file,
<https://www.aiib.org/en/about-aiib/governance/members-of-bank/.content/voting-power.js>
(read on 19 December 2026). That file gives "December 03, 2026" as its
update date. It lists 52 regional members, 54 non-regional members and five
prospective members: Lebanon in the regional column, and Bolivia, Colombia,
Nigeria and Venezuela in the non-regional column. Together they make the 111
the page states.

Who decides membership, on what basis, and what makes a member
"prospective": Not yet checked. The members page does not say.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

111 rows: 3 groups in 1 classification, covering 111 countries and areas. The rows last changed on 2026-12-20.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `AIIB_MEMBERS` | Asian Infrastructure Investment Bank members | 3 | 111 | 111 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `AIIB_MEMBERS` | `Non-Regional Members` | Non-Regional Members | 54 |
| `AIIB_MEMBERS` | `Prospective Members` | Prospective Members | 5 |
| `AIIB_MEMBERS` | `Regional Members` | Regional Members | 52 |
<!-- snapshot: end -->

**Carried:** the three kinds of member, as the groups `Regional Members`,
`Non-Regional Members` and `Prospective Members`. AIIB gives them no code,
so the name is the code too. Prospective members are kept as their own group
and are not members.

**Left out:**

- each member's membership date, total subscriptions and voting power, and
  the lines that are sums of the two tables ("Total Regional", "Total
  Non-Regional", "Grand Total");
- the date the data file gives for its update;
- which column of the prospective table a name sits in, "Regional" or
  "Non-regional": all five are in one group, `Prospective Members`, as
  AIIB's tab names them.

## How it is read

1. `fetch_aiib` in
   [`pipeline/sources/dev_banks.py`](../../pipeline/sources/dev_banks.py)
   downloads the data file (`url`) and the UN M49 list (`m49_url`).
   `names.index` builds the known spellings from the M49 list and the
   spellings declared in [`pipeline/names.py`](../../pipeline/names.py).
2. `parse_aiib` finds each JavaScript list, `var <name> = [...]`, and keeps
   those named in `AIIB_KINDS`: `regional_members` gives "Regional Members",
   `nonregional_members` (or `non_regional_members`) "Non-Regional Members",
   and `prospective_members` "Prospective Members". Other variables are
   ignored.
3. Each entry is a string of fields separated by `|`. In the two members
   lists an entry is one member: the first field is its name, and the
   others (date, subscriptions, voting power) are left out. In the
   prospective list an entry is one row of the page's two-column table,
   so every field is a name, and an empty one is skipped: "Lebanon|Bolivia"
   gives two names, "|Colombia" one. `_aiib_names` makes this choice. The
   sums in `AIIB_TOTALS` are dropped.
4. `rows_for` writes one row per name. `names.resolve` gives the ISO alpha-3
   code; it never guesses, so a spelling it does not know leaves the code
   empty, which fails the checks and holds the source. Shareholders in
   `NOT_COUNTRIES` (the European Union, the European Investment Bank) would
   be left out; AIIB's file has none.
5. The run stamps every row with its M49 code and ISO alpha-2 code from the
   M49 list.

## Checks and holds

- **Both lists must be there.** `parse_aiib` fails unless it finds both the
  regional and the non-regional list. A failure holds the source.
- **Unknown names hold the source,** as above.
- **The usual checks:** at least 90 rows, no blank code or label, no
  membership listed twice, no more than 5% of the published rows lost (111
  rows when read on 19 December 2026, so up to five may go), and no group
  that loses every member.
- **A prospective member that joins** moves from `Prospective Members` to
  `Regional Members` or `Non-Regional Members`. The number of rows does not
  change, and nothing is held. Only if all five joined at once would
  `Prospective Members` lose every member, and the source be held until a
  person accepts the change in a run by hand.
- **Nothing checks the number AIIB states** (111 approved members). The
  data file does not carry it; only the page's text does.

**Past holds:** none so far. No `source-alert` issue names `aiib`.

## Decisions and caveats

- **The data file, not the page.** The page's tables are filled by the data
  file, so the file is read. [`sources.toml`](../../sources.toml) says so,
  and the way of contact is "other" (a file), not HTML.
- **Prospective members are kept apart,** under AIIB's own heading, and are
  not members ([`README.md`](../../README.md)).
- **Both columns of the prospective table are read.** In the data file each
  prospective entry is one row of a two-column table: "Lebanon|Bolivia",
  "|Colombia", "|Nigeria", "|Venezuela". Until PR #56 the reader kept only
  the first field of each entry, as for members, and so read Lebanon and
  dropped Bolivia, Colombia, Nigeria and Venezuela: 107 rows where AIIB
  states 111 approved members. It now reads every field of a prospective
  entry, and the table has the 111.
- **The two columns are not kept apart.** The page heads them "Regional"
  and "Non-regional", but the data file does not name them, and AIIB's tab
  is one: "Prospective Members". Splitting them would add two groups and
  remove one, and would rest on the column order alone.
- **Names are AIIB's own** and often short: "UAE", "Russia", "Korea", "Lao
  PDR", "Iran", "Naoero", "Hong Kong, China". Each is a spelling declared in
  `pipeline/names.py` or matched by its rules. Join on the codes, not the
  names.

## How to check it by hand

1. Open
   <https://www.aiib.org/en/about-aiib/governance/members-of-bank/index.html>
   in a browser. Note the number of approved members the page states and
   the "As of" date. Count the rows of the Regional Members and Nonregional
   Members tables, and the names in both columns of Prospective Members.
2. Open `sources/aiib.csv` on the `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/aiib.csv>).
   Count the rows for each value of `native_aggregate_code` and compare them
   with the snapshot above and with the page.
3. Compare the names, group by group. `Prospective Members` holds the names
   of both columns of the page's Prospective Members table.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not stated by the agency; the data file behind the page carries its own date (3 December 2026 when read) |
| licence or terms for reuse | CC BY-NC-ND 3.0 IGO: personal and non-commercial use with attribution to the AIIB; derivative works and commercial use need its written consent |
| terms of use | <https://www.aiib.org/en/general/copyright/index.html> |
| citation | Asian Infrastructure Investment Bank. Members of the Bank. As of 3 December 2026. https://www.aiib.org/en/about-aiib/governance/members-of-bank/index.html. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle:** AIIB states none on the members page (Not yet
  checked). The data file carries its own update date: "December 03, 2026"
  when read on 19 December 2026.
- **Terms of use:** AIIB's copyright page
  (<https://www.aiib.org/en/general/copyright/index.html>, read on
  19 December 2026) and the site's footer give "© AIIB. CC BY-NC-ND 3.0
  IGO." The page says that, unless otherwise stated, materials may be
  printed, downloaded or copied "exclusively for personal and non-commercial
  use". Derivative works and commercial use need AIIB's prior written
  consent. The rights are "conditioned upon providing proper attribution to
  the AIIB".

## Related sources

- [`adb`](adb.md): the Asian Development Bank also sorts its members into
  regional and nonregional. In the published files, 40 countries and areas
  are regional members of both banks. Twelve are regional members of AIIB
  only (`ARE`, `BHR`, `CYP`, `IRN`, `IRQ`, `ISR`, `JOR`, `KWT`, `OMN`,
  `QAT`, `RUS`, `SAU`) and ten of ADB only (`BTN`, `FSM`, `JPN`, `KIR`,
  `MHL`, `NIU`, `PLW`, `TKM`, `TUV`, `TWN`).
- [`wbg`](wbg.md): membership of the five World Bank Group institutions.
  Two AIIB members have no IBRD row there: Cook Islands and Hong Kong,
  China.
- The other development banks: [`afdb`](afdb.md), [`cdb`](cdb.md),
  [`ebrd`](ebrd.md), [`idb`](idb.md), [`isdb`](isdb.md), [`ndb`](ndb.md).
  The New Development Bank also keeps prospective members as a group.

## History

- PR #4, merged 2026-12-09: added, read from the data file behind the
  members page by `fetch_aiib`: regional, non-regional and prospective
  members, 107 rows.
- PR #25, merged 2026-12-18: every source has a time budget, retries
  included (300 seconds at first), and is held if it runs over.
- PR #39, merged 2026-12-18: `country_id` declared as "name" and shown in
  the run summary.
- PR #45, merged 2026-12-19: `read_from` declared as "file (JavaScript)",
  and every published name checked against the M49 list.
- PR #48, merged 2026-12-19: each address is tried five times, not three.
- PR #50, merged 2026-12-19: the pause between attempts doubles (15, 30, 60
  and 120 seconds); the default time budget is 600 seconds.
- PR #51, merged 2026-12-19: the run summary and
  [`docs/SOURCES.md`](../SOURCES.md) show the source as "other", a
  JavaScript data file behind a web page.
- PR #56, merged 2026-12-20: both columns of the prospective table read,
  so Bolivia, Colombia, Nigeria and Venezuela are published with Lebanon
  (111 rows, as AIIB states). Released to `main` in PR #59 and first
  published by the run of the same day.

The published rows did not change from their first publication on
9 December 2026 until 20 December 2026, when PR #56 added the four
prospective members.
