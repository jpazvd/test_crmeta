# United Nations Children's Fund: vitamin A supplementation priority countries (`vas_priority`)

The countries UNICEF identifies as priority countries for national vitamin A
supplementation (VAS) programmes: 64 since the 2018 reporting year. UNICEF
publishes the list in a workbook on data.unicef.org, which answers a program
with a browser check, so the list is kept by hand in this repository. The
table carries it as a membership indicator, `VAS_PRIORITY`.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `vas_priority` |
| agency | United Nations Children's Fund (`UNICEF`, as the column `source_agency` gives it) |
| the agency's page | <https://data.unicef.org/topic/nutrition/vitamin-a-deficiency/> |
| contacted by | static: CSV file in this repository ([the four ways](../SOURCES.md#the-four-ways)) |
| copied from | <https://data.unicef.org/topic/nutrition/vitamin-a-deficiency/> |
| hand-kept list | [`static/vas_priority.csv`](../../static/vas_priority.csv), with its notes in [`static/vas_priority.md`](../../static/vas_priority.md) |
| agency's country id | name, coded by hand |
| published as | `sources/vas_priority.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/static.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | exactly 64 rows, the number its table states; at least 64 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

UNICEF's own pages were not read for this sheet. Not yet checked: the site
does not answer a program (data.unicef.org answered HTTP 403 on 19 December
2026). What follows is from the list's note,
[`static/vas_priority.md`](../../static/vas_priority.md), which was written
from Internet Archive copies of UNICEF's pages.

- **The list** is the sheet "current PC list 2000-present", headed "Current
  vitamin A supplementation priority countries for database", of UNICEF's
  workbook "Vitamin A supplementation coverage and priority country lists",
  linked from the vitamin A deficiency topic page
  (<https://data.unicef.org/topic/nutrition/vitamin-a-deficiency/>) under
  "Access the data".
- **What it means:** the countries "identified as 'priority' for current
  national VAS programming", in the topic page's words (Internet Archive
  copy of 5 December 2026). Countries that need only sub-national
  programmes are not included.
- **How it changed:** the list had 82 countries for 2000–2017 and was
  reduced to 64 as of the 2018 reporting year.

Who decides that a country is a priority country, and on what basis beyond
the need for a national programme, is not yet checked.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

64 rows: 1 group in 1 classification, covering 64 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `VAS_PRIORITY` | UNICEF vitamin A supplementation priority countries | 1 | 64 | 64 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `VAS_PRIORITY` | `PRIORITY` | Vitamin A supplementation priority countries | 64 |
<!-- snapshot: end -->

The table carries the current list, 64 countries, as one classification with
one group, `PRIORITY`. Left out: the older list of 82 countries for
2000–2017, which is in the same workbook, and the workbook's coverage
figures (the table holds groupings only).

## How it is read

The list is read by
[`pipeline/sources/static.py`](../../pipeline/sources/static.py), which
reads every hand-kept list. The run does not contact UNICEF: `url` in
[`sources.toml`](../../sources.toml) is the page the list was copied from.

1. `fetch` reads [`static/vas_priority.csv`](../../static/vas_priority.csv).
2. `parse` checks that the file has the columns every source uses, and that
   it has exactly the number of rows `sources.toml` states for it (`rows =
   64`).
3. The ISO alpha-3 codes were written in the file by hand. No name is
   matched; [`pipeline/names.py`](../../pipeline/names.py) is not used.
4. The run stamps the ISO alpha-2 and M49 codes from the M49 list, and the
   list goes through the same checks as a source read from an agency.

## Checks and holds

Besides the checks in the table above, the file must have exactly 64 rows,
the number `sources.toml` states. A line lost or doubled in an edit holds
the source instead of being published. Whoever changes the list changes
that number in the same pull request.

**Past holds:** none so far. No `source-alert` issue has been opened for
`vas_priority`.

## Decisions and caveats

- **Kept by hand.** The site answers a program with a browser check, and
  the pipeline does not get past bot checks (rule 7 in
  [`docs/HANDOVER.md`](../HANDOVER.md)).
- **Read from an archived copy.** The list was read from the Internet
  Archive copy of the workbook of 4 May 2026. Such copies were used only
  where the repository's owner approved it, case by case (rule 7 in
  [`docs/HANDOVER.md`](../HANDOVER.md)).
- **As current as its note.** The list was last checked on 9 December 2026,
  against that copy. It does not follow UNICEF by itself; a change on
  data.unicef.org reaches this table only when a person updates the file.
- **Names are UNICEF's,** as the workbook writes them. The daily name check
  counts four as other spellings of their codes: "Bolivia", "Congo DR", "Lao
  PDR" and "Tanzania".

## How to check it by hand

1. Open the workbook. Its address and the Internet Archive copy read are in
   [`static/vas_priority.md`](../../static/vas_priority.md).
2. In the sheet "current PC list 2000-present", count the countries (64 in
   the copy of 4 May 2026) and compare them with
   [`static/vas_priority.csv`](../../static/vas_priority.csv) and with
   <https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/vas_priority.csv>.
3. If the list has changed, update the CSV, `rows` for `vas_priority` in
   `sources.toml` and the date in the note, all in one pull request, as the
   note says.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not yet checked: the site does not answer a program |
| licence or terms for reuse | no licence named; UNICEF reserves all copyrights on its web pages, gives them for personal and educational use, and asks written permission to reproduce more than a de minimis portion (whether this covers data.unicef.org and the data warehouse is not yet checked) |
| terms of use | <https://www.unicef.org/legal> |
| citation | UNICEF. Vitamin A supplementation coverage and priority country lists (workbook), sheet "current PC list 2000-present". data.unicef.org. https://data.unicef.org/wp-content/uploads/2019/02/Vitamin-A-supplementation-2000-2023-with-priority-country-lists.xlsx (Internet Archive copy of 4 May 2026). |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

**Update cycle.** Not yet checked: the site does not answer a program. The
note records one change, from 82 to 64 countries as of the 2018 reporting
year.

**Terms of use.** UNICEF's
[legal information page](https://www.unicef.org/legal) (read on 19 December
2026) names no licence. It says "UNICEF reserves all copyrights on material
on its Web pages", that the site is "provided by UNICEF for personal use and
educational purposes only", and that reproducing or translating more than a
de minimis portion needs "the express prior written permission of UNICEF".
Whether data.unicef.org has terms of its own: not yet checked, as that site
does not answer a program.

## Related sources

- [`unicef`](unicef.md): UNICEF's regional classifications and its two
  Strategic Plan groups, read from its data warehouse. No other source here
  carries the vitamin A priority list.

## History

- PR #8, merged 9 December 2026: added as a list kept by hand, 64 countries
  from the workbook's current sheet (Internet Archive copy of 4 May 2026).
