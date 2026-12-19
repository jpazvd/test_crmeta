# Asian Development Bank: regional and nonregional members (`adb`)

The Asian Development Bank (ADB) lists its members on its own site in two
tables: members from the region and members from outside it. The table
carries that list as one classification, `ADB_MEMBERS`, so that a user can
see which countries and areas are ADB members, and of which kind. ADB's site
answers a program with a browser check, so the list is kept by hand in
[`static/adb.csv`](../../static/adb.csv) and the daily run does not contact
ADB.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `adb` |
| agency | Asian Development Bank (`ADB`, as the column `source_agency` gives it) |
| the agency's page | <https://www.adb.org/who-we-are/about#members> |
| contacted by | static: CSV file in this repository ([the four ways](../SOURCES.md#the-four-ways)) |
| copied from | <https://www.adb.org/who-we-are/about#members> |
| hand-kept list | [`static/adb.csv`](../../static/adb.csv), with its notes in [`static/adb.md`](../../static/adb.md) |
| agency's country id | name, coded by hand |
| published as | `sources/adb.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/static.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | exactly 69 rows, the number its table states; at least 69 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

ADB's page "About ADB", section "Members"
(<https://www.adb.org/who-we-are/about#members>), states 69 members, 50
from the region and 19 from outside it. It lists them in two tables,
"Regional Members" and "Nonregional Members", with the year each joined.
This is what [`static/adb.md`](../../static/adb.md) records of the Internet
Archive copy of 26 November 2026
(<https://web.archive.org/web/20261126004349/https://www.adb.org/who-we-are/about>),
from which the list was copied.

On that copy the "Nonregional Members" table lists 18 names, while the page
states 19. The UN Treaty Collection, which holds ADB's founding agreement,
records Israel's participation on 27 September 2024
(<https://treaties.un.org/Pages/ViewDetails.aspx?src=TREATY&mtdsg_no=X-4&chapter=10&clang=_en>).

Who decides membership, and on what basis: Not yet checked: the site does
not answer a program. ADB's site was not read for this sheet.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

69 rows: 2 groups in 1 classification, covering 69 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `ADB_MEMBERS` | Asian Development Bank members | 2 | 69 | 69 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `ADB_MEMBERS` | `Nonregional Members` | Nonregional Members | 19 |
| `ADB_MEMBERS` | `Regional Members` | Regional Members | 50 |
<!-- snapshot: end -->

**Carried:** both of ADB's tables, as the groups `Regional Members` and
`Nonregional Members`, named as ADB names them. ADB gives them no code, so
the name is the code too.

**Left out:**

- the year each member joined, which ADB's page gives
  ([`static/adb.md`](../../static/adb.md));
- ADB's lending classes: no source a program can read was found when the
  development banks were added (PR #4).

## How it is read

The daily run does not contact ADB. It reads the file kept in this
repository:

1. `fetch` in [`pipeline/sources/static.py`](../../pipeline/sources/static.py)
   reads [`static/adb.csv`](../../static/adb.csv).
2. `parse` refuses the file if one of the seven expected columns is
   missing, or if its number of rows is not the `rows = 69` that
   [`sources.toml`](../../sources.toml) states.
3. Each country's ISO alpha-3 code (`country_iso3`) was written in by hand.
   Nothing is resolved from the name, and
   [`pipeline/names.py`](../../pipeline/names.py) is not used.
4. The run stamps every row with its M49 code and ISO alpha-2 code from the
   UN M49 list (`_stamp` in [`pipeline/run.py`](../../pipeline/run.py)).
   Taipei,China (`TWN`) is not in that list, so its `country_m49` and
   `country_iso2` are empty.

`native_country_name` keeps ADB's spelling: "Taipei,China", "Naoero",
"Hong Kong, China", "People's Republic of China", "Kyrgyz Republic".

## Checks and holds

- **A stated row count.** The file must have exactly 69 rows, the number in
  `sources.toml`. A line lost or doubled in an edit holds the source instead
  of being published. Whoever changes the list changes that number in the
  same pull request.
- **The usual checks:** at least 69 rows, no blank code or label, no
  membership listed twice, no more than 5% of the rows lost, and no group
  that loses every member.
- **Tests.** `tests/test_pipeline.py` reads every hand-kept list named in
  `sources.toml`, runs the checks on it, and requires its note file.
- **The name check.** Each run's summary lists "Taipei,China" (`TWN`) as a
  name the M49 list does not match. The check reports and holds nothing.

**Past holds:** none so far. No `source-alert` issue names `adb`.

## Decisions and caveats

- **Kept by hand.** ADB's site answers a program with a browser check, and
  the pipeline does not pretend to be a browser, so the list is a file in
  this repository. It does not follow ADB by itself. It is as current as the
  date in its note: last checked on 9 December 2026.
- **Read from an Internet Archive copy.** Such a copy is used only where the
  repository's owner approved it, case by case
  ([`docs/HANDOVER.md`](../HANDOVER.md), rule 7).
- **Israel** is the one member not taken from ADB's page. It comes from the
  UN Treaty Collection, and with it the list has the 69 members the page
  states.
- **Taipei,China** is coded `TWN` by hand. It is not in the M49 list, so it
  has no M49 code and no ISO alpha-2 code in the table. It is one of the
  four names the name check leaves unmatched. The repository's owner has
  not yet decided how to treat it ([`docs/HANDOVER.md`](../HANDOVER.md),
  "Open decisions").
- **Names are ADB's own** and differ from M49 in places: "Naoero" (M49:
  Nauru), "Hong Kong, China", "Federated States of Micronesia", "Kyrgyz
  Republic". Join on the codes, not the names.

## How to check it by hand

1. Open <https://www.adb.org/who-we-are/about#members> in a browser (a
   program is refused). Note how many members the page states, and count
   the names in "Regional Members" and in "Nonregional Members".
2. Open `sources/adb.csv` on the `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/adb.csv>).
   [`static/adb.csv`](../../static/adb.csv) holds the same memberships,
   without the M49 and ISO alpha-2 codes. Count the rows for each value of
   `native_aggregate_code`; the snapshot above gives 50 and 19.
3. Compare the names, group by group. Expect Israel among the nonregional
   members even where the page's table leaves it out.
4. If the page differs, follow "Keeping it current" in
   [`static/adb.md`](../../static/adb.md): change the CSV, the `rows` number
   in `sources.toml` and the date in the note, in one pull request.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not yet checked: the site does not answer a program |
| licence or terms for reuse | not yet checked: the site does not answer a program |
| terms of use | not yet checked |
| citation | Asian Development Bank. About ADB: Members. https://www.adb.org/who-we-are/about#members. Internet Archive copy of 26 November 2026: https://web.archive.org/web/20261126004349/https://www.adb.org/who-we-are/about. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle:** Not yet checked: the site does not answer a program.
  The copy used here was archived on 26 November 2026. The list in this
  repository changes only when a person edits it.
- **Citation:** the record's citation covers ADB's page. Cite Israel's
  membership from the UN Treaty Collection, as in
  [What the agency publishes](#what-the-agency-publishes).

## Related sources

- [`aiib`](aiib.md): the Asian Infrastructure Investment Bank also sorts
  its members into regional and non-regional. In the published files, 40
  countries and areas are regional members of both banks. Ten are regional
  members of ADB only (`BTN`, `FSM`, `JPN`, `KIR`, `MHL`, `NIU`, `PLW`,
  `TKM`, `TUV`, `TWN`) and 12 of AIIB only (`ARE`, `BHR`, `CYP`, `IRN`,
  `IRQ`, `ISR`, `JOR`, `KWT`, `OMN`, `QAT`, `RUS`, `SAU`).
- [`escap`](escap.md): 49 of ADB's 50 regional members are members or
  associate members of ESCAP in its hand-kept list; Taipei,China is the
  exception. ESCAP's list has 12 that are not ADB regional members, among
  them France, the Netherlands and the United Kingdom, which ADB counts as
  nonregional.
- [`wbg`](wbg.md): membership of the five World Bank Group institutions.
  Four ADB members have no IBRD row there: Cook Islands, Hong Kong, China,
  Niue and Taipei,China.
- The other development banks: [`afdb`](afdb.md), [`cdb`](cdb.md),
  [`ebrd`](ebrd.md), [`idb`](idb.md), [`isdb`](isdb.md), [`ndb`](ndb.md).

## History

- PR #4, merged 2026-12-09: ADB was left out of the first seven development
  banks. Its site answered a plain request with a browser check (HTTP 403).
- PR #6, merged 2026-12-09: added as a hand-kept list, `static/adb.csv` with
  its note `static/adb.md`, 69 rows. `static.py` gained the stated row count
  (`rows`), and a test reads every hand-kept list.
- PR #39, merged 2026-12-18: `country_id` declared as "name, coded by hand"
  and shown in the run summary.
- PR #45, merged 2026-12-19: `read_from` declared as "list kept by hand".
  The new name check lists "Taipei,China" as not matched.
- PR #51, merged 2026-12-19: the run summary and
  [`docs/SOURCES.md`](../SOURCES.md) show the source as static, with its two
  files and the page it was copied from.

The published rows have not changed since they were first published on
9 December 2026.
