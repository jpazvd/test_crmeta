# Economic Commission for Europe: member States (`ece`)

The Economic Commission for Europe (UNECE), one of the five UN regional
commissions, lists 56 member States. This table carries them as one
membership indicator. unece.org answers a program with a browser check, so the
list is kept by hand in [`static/ece.csv`](../../static/ece.csv), copied from
an Internet Archive copy of UNECE's member States page.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `ece` |
| agency | Economic Commission for Europe (`ECE`, as the column `source_agency` gives it) |
| the agency's page | <https://unece.org/member-states> |
| contacted by | static: CSV file in this repository ([the four ways](../SOURCES.md#the-four-ways)) |
| copied from | <https://unece.org/member-states> |
| hand-kept list | [`static/ece.csv`](../../static/ece.csv), with its notes in [`static/ece.md`](../../static/ece.md) |
| agency's country id | name, coded by hand |
| published as | `sources/ece.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/static.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | exactly 56 rows, the number its table states; at least 56 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

Not yet checked: the site does not answer a program. On 19 December 2026
<https://unece.org/member-states> answered a request for this sheet with
HTTP 403.

What the repository's note records, from UNECE's page
["Member States"](https://unece.org/member-states) as the Internet Archive
copied it on 1 October 2025
(<https://web.archive.org/web/20251001215609/https://unece.org/member-states>):
the page lists 56 member States, each with its date of membership. The note
also says UNECE publishes no subregions of its own
([`static/ece.md`](../../static/ece.md)).

How UNECE's membership is decided: not yet checked.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

56 rows: 1 group in 1 classification, covering 56 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `ECE_MEMBERS` | UNECE member States | 1 | 56 | 56 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `ECE_MEMBERS` | `Member States` | Member States | 56 |
<!-- snapshot: end -->

One classification, `ECE_MEMBERS`, with one group, `Member States`: a
membership indicator. A country has a row if it is a member State and no row
if it is not. UNECE gives the group no code, so the name is the code too.

How the commission's membership is carried:

- **Member States:** all 56 on the page, one row each.
- **Associate members:** none are carried.
- **Subregions:** none. The note says UNECE publishes none of its own.

Left out: each member State's date of membership. The commissions' analytical
groups that repeat another agency's grouping are not added (PR #8): the table
carries those from the agencies that define them.

## How it is read

The list is kept by hand, so the run contacts no UNECE page.

1. `fetch` in [`static.py`](../../pipeline/sources/static.py) reads
   `static/ece.csv` from the repository.
2. `parse` checks that the file has the columns every source uses and exactly
   the number of rows `rows` states in `sources.toml` (56); a file with any
   other number is refused.
3. The ISO alpha-3 code of each member State was written into the file by
   hand, from the name UNECE gives. Nothing is resolved from the name during
   the run.
4. The run fills `country_iso2` and `country_m49` from the UN M49 list, as for
   every source.

The daily name check matches every name: 54 are the M49 name and 2 are
another spelling that `pipeline/names.py` gives the same code ("Czech
Republic", "Netherlands").

## Checks and holds

- **The stated count.** The file must have exactly 56 rows, the number in
  `sources.toml`, so a line lost or doubled in an edit holds the source.
  Whoever changes the list changes that number in the same pull request.
- **The usual checks**, with the thresholds in "At a glance": at least 56
  rows, and no more than 5% of the published rows lost in one run.
- **The offline tests** read every hand-kept list in `sources.toml` through
  the checks and require its `.md` note
  (`test_every_hand_kept_list_in_sources_toml_reads_and_passes_the_checks`).
- **Only an edit changes it.** The file changes only through a pull request,
  so the daily run cannot hold it for an agency's answer.
- **Past holds:** none so far. No `source-alert` issue has named `ece`.

## Decisions and caveats

- **Copied from an archived page.** The list comes from the Internet Archive
  copy of 1 October 2025, the newest found when the list was last checked, on
  9 December 2026. A member State that joined or left UNECE after that copy is
  not reflected. Copies from the Internet Archive are used only where the
  repository's owner approved it, case by case (rule 7 in
  [`HANDOVER.md`](../HANDOVER.md)).
- **Spellings are UNECE's** ("Czech Republic", "Türkiye").
- **Not only Europe.** 13 of the 56 member States are outside the UN M49
  region Europe: Armenia, Azerbaijan, Canada, Cyprus, Georgia, Israel,
  Kazakhstan, Kyrgyzstan, Tajikistan, Türkiye, Turkmenistan, the United States
  of America and Uzbekistan.

## How to check it by hand

1. Open the archived page,
   <https://web.archive.org/web/20251001215609/https://unece.org/member-states>,
   or the live page <https://unece.org/member-states> in a browser.
2. Count the member States: 56 in the copy of 1 October 2025.
3. Compare the names with `static/ece.csv`, or with `sources/ece.csv` on the
   `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/ece.csv>),
   and the count with the snapshot above.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not yet checked: the site does not answer a program |
| licence or terms for reuse | not yet checked: the site does not answer a program |
| terms of use | not yet checked |
| citation | Economic Commission for Europe. Member States. https://unece.org/member-states. Internet Archive copy of 1 October 2025: https://web.archive.org/web/20251001215609/https://unece.org/member-states. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle.** Not yet checked: the site does not answer a program. The
  list here was last checked against its origin on 9 December 2026;
  `static/ece.md` says how to update it.

## Related sources

- [`unsd`](unsd.md): the M49 region Europe (`150`) holds 43 of UNECE's 56
  member States. It also holds eight areas that are not UNECE members: the
  Åland Islands, the Faroe Islands, Gibraltar, Guernsey, the Holy See, the
  Isle of Man, Jersey, and the Svalbard and Jan Mayen Islands.
- [`escap`](escap.md): 13 countries are members of both commissions:
  Armenia, Azerbaijan, France, Georgia, Kazakhstan, Kyrgyzstan, the
  Netherlands, the Russian Federation, Tajikistan, Türkiye, Turkmenistan, the
  United Kingdom and Uzbekistan.
- [`unfpa`](unfpa.md): 15 of the 16 countries and areas in UNFPA's Eastern
  Europe and Central Asia region are UNECE member States; the other is Kosovo
  (UNSCR 1244). UNFPA's region is a region of its offices, not a membership.

## History

- PR #8, merged 9 December 2026: the source is added, kept by hand: 56
  member States.
- PR #39, merged 18 December 2026: `sources.toml` declares what UNECE
  identifies a country by: its name, coded by hand.
- PR #45, merged 19 December 2026: `sources.toml` declares how it is read (a
  list kept by hand); the daily name check starts.
- PR #51, merged 19 December 2026: the run summary and `docs/SOURCES.md` name
  its way of contact, static, with the page it was copied from.
