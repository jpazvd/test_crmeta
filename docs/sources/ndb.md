# New Development Bank: founding, new and prospective members (`ndb`)

The New Development Bank (NDB) lists its member countries on its own site,
under three headings: founding members, new members and prospective
members. The table carries the list as one classification, `NDB_MEMBERS`,
so that a user can see which countries are NDB members, and which have been
admitted and have not yet joined. It is read every day from the NDB's page.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `ndb` |
| agency | New Development Bank (`NDB`, as the column `source_agency` gives it) |
| the agency's page | <https://www.ndb.int/about-ndb/members/> |
| contacted by | HTML: web page ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://www.ndb.int/about-ndb/members/> |
| other addresses | `m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| agency's country id | name |
| published as | `sources/ndb.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/dev_banks.py`, function `fetch_ndb` |
| tested in | `tests/test_dev_banks.py`, `tests/test_pipeline.py` |
| checks | at least 8 rows; no more than 30% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

The NDB's members page (<https://www.ndb.int/about-ndb/members/>, read on
19 December 2026) has three headings, each with its countries:

- **Founding Member Countries:** Brazil, Russia, India, China and South
  Africa, each with the date 3 July 2015.
- **New Members:** Bangladesh, the United Arab Emirates, Egypt, Algeria and
  Uzbekistan, each with a date, the latest 5 June 2026.
- **Prospective Members:** Uruguay, Ethiopia, Angola, Zimbabwe, Belarus and
  Indonesia, with no date.

The page quotes Article 2 of the Agreement on the New Development Bank:
"The membership shall be open to members of the United Nations", in
accordance with the bank's Articles of Agreement, and "shall be open to
borrowing and non-borrowing members". Prospective members "have been
admitted by NDB's Board of Governors" and "will officially become a member
country once they deposit their instrument of accession". The page carries
no date of its own.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

16 rows: 3 groups in 1 classification, covering 16 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `NDB_MEMBERS` | New Development Bank members | 3 | 16 | 16 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `NDB_MEMBERS` | `Founding Member Countries` | Founding Member Countries | 5 |
| `NDB_MEMBERS` | `New Members` | New Members | 5 |
| `NDB_MEMBERS` | `Prospective Members` | Prospective Members | 6 |
<!-- snapshot: end -->

**Carried:** the three headings, as the groups `Founding Member Countries`,
`New Members` and `Prospective Members`. The NDB gives them no code, so the
name is the code too. Prospective members are kept as their own group and
are not members: of the 16 countries in the table, ten are members.

**Left out:** the date the page gives for each member.

## How it is read

1. `fetch_ndb` in
   [`pipeline/sources/dev_banks.py`](../../pipeline/sources/dev_banks.py)
   downloads the members page (`url`) and the UN M49 list (`m49_url`).
   `names.index` builds the known spellings from the M49 list and the
   spellings declared in [`pipeline/names.py`](../../pipeline/names.py).
2. `parse_ndb` removes scripts and styles, then finds every member card (an
   element whose class begins `country-simple-title`, `NDB_NAME`) and every
   heading from `<h1>` to `<h4>` (`HEADING`). Each card belongs to the last
   heading above it.
3. That heading must be one of the three in `NDB_SECTIONS`. A card under
   any other heading fails the read.
4. `rows_for` writes one row per card, under its heading. `names.resolve`
   gives the ISO alpha-3 code; it never guesses, so a spelling it does not
   know leaves the code empty, which fails the checks and holds the source.
5. The run stamps every row with its M49 code and ISO alpha-2 code from the
   M49 list. Every country in the list is in the M49 list.

## Checks and holds

- **Known headings only.** `parse_ndb` fails if a member card sits under a
  heading other than the three it knows, so a new section on the page holds
  the source until a person decides what it is.
- **No empty page.** `parse_ndb` fails if it finds no member card.
- **Unknown names hold the source,** as above.
- **The usual checks,** with a wide limit on lost rows: at least 8 rows, no
  blank code or label, no membership listed twice, no more than 30% of the
  published rows lost (16 rows today, so four may go and five are held),
  and no group that loses every member. [`sources.toml`](../../sources.toml)
  gives no reason for 30%.
- **A prospective member that joins** moves from one group to another,
  which the checks allow. If every prospective member joins, or the page
  drops them, the group `Prospective Members` loses every member and
  the source is held until a person accepts the change in a run by hand.

**Past holds:** none so far. No `source-alert` issue names `ndb`.

## Decisions and caveats

- **Prospective members are kept apart.** The code's note says a
  prospective member "has been admitted by the Board and has not yet
  joined; it is kept apart, under the bank's own heading, and is not a
  member". To count the NDB's members, leave out `Prospective Members`.
- **Founding and new members are both members.** Only `Prospective
  Members` holds countries that have not yet joined.
- **Names are the NDB's own.** One differs from M49: "Russia". Join on the
  codes, not the names.

## How to check it by hand

1. Open <https://www.ndb.int/about-ndb/members/> in a browser. Count the
   countries under each of the three headings.
2. Open `sources/ndb.csv` on the `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/ndb.csv>).
   Count the rows for each value of `native_aggregate_code`; the snapshot
   above gives 5, 5 and 6.
3. Compare the names, heading by heading. A country that has moved from
   "Prospective Members" to "New Members" on the page should have moved in
   the file after the next daily run.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not stated by the agency |
| licence or terms for reuse | not yet checked: the members page links no terms of use; its footer reads "All Rights Reserved" |
| terms of use | not yet checked |
| citation | New Development Bank. Members (web page, undated). https://www.ndb.int/about-ndb/members/. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle:** Not yet checked: the page states none and carries no
  date of its own. The latest date beside a member is 5 June 2026
  (Uzbekistan), as read on 19 December 2026.
- **Terms of use:** Not yet checked: the members page links no terms of
  use. Its footer reads "Copyright © NDB, 2023. All Rights Reserved".

## Related sources

- [`unctad`](unctad.md): UNCTAD's group BRICS (`2711`) has ten countries.
  Seven are NDB members: Brazil, China, India, the Russian Federation, South
  Africa, the United Arab Emirates and Egypt. Three NDB members are not in
  it (Bangladesh, Algeria, Uzbekistan), and three of its countries are not
  NDB members (Ethiopia, Indonesia, Iran), of which Ethiopia and Indonesia
  are NDB prospective members.
- [`aiib`](aiib.md): the Asian Infrastructure Investment Bank also keeps
  its prospective members as a group of their own.
- [`wbg`](wbg.md): membership of the five World Bank Group institutions.
  All 16 countries in the NDB's list have an IBRD row there.
- The other development banks: [`adb`](adb.md), [`afdb`](afdb.md),
  [`cdb`](cdb.md), [`ebrd`](ebrd.md), [`idb`](idb.md), [`isdb`](isdb.md).

## History

- PR #4, merged 2026-12-09: added, read from the members page by
  `fetch_ndb`: founding, new and prospective members, 16 rows.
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
