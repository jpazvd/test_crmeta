# United Nations Population Fund: the six UNFPA regions (`unfpa`)

The United Nations Population Fund (UNFPA) organises its work in six regions,
each with a regional office whose "Where we work" page names the countries and
territories it covers. This table carries each of them with its UNFPA region.
Two regions point to sub-regional offices whose countries are written on
other pages, in running text, which is too loose to read every day, so the
list is kept by hand in [`static/unfpa.csv`](../../static/unfpa.csv).

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `unfpa` |
| agency | United Nations Population Fund (`UNFPA`, as the column `source_agency` gives it) |
| the agency's page | <https://www.unfpa.org/worldwide> |
| contacted by | static: CSV file in this repository ([the four ways](../SOURCES.md#the-four-ways)) |
| copied from | <https://www.unfpa.org/worldwide> |
| hand-kept list | [`static/unfpa.csv`](../../static/unfpa.csv), with its notes in [`static/unfpa.md`](../../static/unfpa.md) |
| agency's country id | name, coded by hand |
| published as | `sources/unfpa.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/static.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | exactly 153 rows, the number its table states; at least 153 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

UNFPA's [worldwide page](https://www.unfpa.org/worldwide) (read on
19 December 2026) says UNFPA "works in more than 150 countries". Its Regions
menu names six regions: Arab States; Asia & the Pacific; East & Southern
Africa; Eastern Europe & Central Asia; Latin America & the Caribbean; and
West & Central Africa. Its filter also offers "HQ in North America & Western
Europe", which is not in the Regions menu. The page sorts UNFPA's offices by
type: headquarters, representational, regional, sub-regional and country
offices. It does not say what the regions are for.

Each regional office names its countries on its own "Where we work" page. Two
of them list a sub-regional office instead of the countries it covers: the
Pacific Sub-Regional Office (in Asia and the Pacific) and the Caribbean
Sub-Regional Office (in Latin America and the Caribbean), whose own pages name
those countries. Every page used is listed in
[`static/unfpa.md`](../../static/unfpa.md).

Who assigns a country to a region, and on what basis: not yet checked. The
pages read do not say.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

153 rows: 6 groups in 1 classification, covering 153 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `UNFPA_REGIONS` | UNFPA regions | 6 | 153 | 153 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `UNFPA_REGIONS` | `Arab States` | Arab States | 14 |
| `UNFPA_REGIONS` | `Asia and the Pacific` | Asia and the Pacific | 37 |
| `UNFPA_REGIONS` | `East and Southern Africa` | East and Southern Africa | 22 |
| `UNFPA_REGIONS` | `Eastern Europe and Central Asia` | Eastern Europe and Central Asia | 16 |
| `UNFPA_REGIONS` | `Latin America and the Caribbean` | Latin America and the Caribbean | 41 |
| `UNFPA_REGIONS` | `West and Central Africa` | West and Central Africa | 23 |
<!-- snapshot: end -->

One classification, `UNFPA_REGIONS`, with one group per region. UNFPA gives
its regions no code, so the name is the code too. A country or territory is
in a region when that region's page lists it, or when the region's page lists
a sub-regional office whose page names it: the Pacific Sub-Regional Office's
14 countries and territories are in Asia and the Pacific (23 + 14), and the
Caribbean Sub-Regional Office's 22 are in Latin America and the Caribbean
(19 + 22).

Left out, as `static/unfpa.md` records:

- the offices themselves: the sub-regional offices are not groups of their
  own;
- three entries that are offices naming no country of their own: "UNFPA Gulf
  Cooperation Council" (its page does not say which Gulf states it covers),
  "Seoul Representation Office" and "Addis Ababa Representational Office";
- Chile, which an older UNFPA page
  (<https://www.unfpa.org/latin-america-caribbean>) lists and the current
  Latin America and the Caribbean page does not;
- the worldwide page's "HQ in North America & Western Europe" filter, which
  is not one of the six regions.

## How it is read

The list is kept by hand, so the run contacts no UNFPA page.

1. `fetch` in [`static.py`](../../pipeline/sources/static.py) reads
   `static/unfpa.csv` from the repository.
2. `parse` checks that the file has the columns every source uses and exactly
   the number of rows `rows` states in `sources.toml` (153); a file with any
   other number is refused.
3. The ISO alpha-3 code of each country was written into the file by hand,
   from the name UNFPA gives. Nothing is resolved from the name during the
   run.
4. The run fills `country_iso2` and `country_m49` from the UN M49 list, as for
   every source. Kosovo is coded `XKX`, as the World Bank codes it. The M49
   list does not carry it, so its `country_iso2` and `country_m49` are empty.

The daily name check matches every name: 148 are the M49 name and 5 are
another spelling that `pipeline/names.py` gives the same code ("Republic of
the Congo", "Federated States of Micronesia", "Sint Maarten", "Tokelau
Islands", "Kosovo (UNSCR 1244)").

## Checks and holds

- **The stated count.** The file must have exactly 153 rows, the number in
  `sources.toml`, so a line lost or doubled in an edit holds the source.
  Whoever changes the list changes that number in the same pull request.
- **The usual checks**, with the thresholds in "At a glance": at least 153
  rows, and no more than 5% of the published rows lost in one run.
- **The offline tests** read every hand-kept list in `sources.toml` through
  the checks and require its `.md` note
  (`test_every_hand_kept_list_in_sources_toml_reads_and_passes_the_checks`).
- **Only an edit changes it.** The file changes only through a pull request,
  so the daily run cannot hold it for an agency's answer.
- **Past holds:** none so far. No `source-alert` issue has named `unfpa`.

## Decisions and caveats

- **Kept by hand, and dated.** The list was read from UNFPA's own pages on
  9 December 2026 and does not follow them by itself: it is as current as the
  date in `static/unfpa.md`.
- **Sub-regional offices are read as their countries**, as described above.
- **Kept as listed.** Japan is in the Asia and the Pacific list, and is kept.
  "UNFPA Seychelles", in the East and Southern Africa list, is written as
  Seychelles.
- **Countries and territories.** The list includes territories as well as
  countries, for example Anguilla, Bermuda, the British Virgin Islands, the
  Cook Islands, Montserrat, Niue and Tokelau.
- **Spellings are UNFPA's** ("St. Lucia", "Tokelau Islands", "Kosovo (UNSCR
  1244)").
- **Not every country is in a region.** The six regions hold 153 countries
  and territories. A country with no row here is one that none of the pages
  read names.

## How to check it by hand

1. Open each page listed in [`static/unfpa.md`](../../static/unfpa.md): the
   six regional "Where we work" pages and the Pacific and Caribbean
   sub-regional office pages.
2. Count the countries and territories each names, leaving out the offices
   listed above. On 9 December 2026: Arab States 14, Asia and the Pacific 37
   (23 + 14), East and Southern Africa 22, Eastern Europe and Central Asia 16,
   Latin America and the Caribbean 41 (19 + 22), West and Central Africa 23.
3. Compare the counts with the snapshot above, and the names with
   `static/unfpa.csv`, or with `sources/unfpa.csv` on the `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/unfpa.csv>),
   grouped by `native_aggregate_code`.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not yet checked |
| licence or terms for reuse | no licence named; extracts may be reproduced for research or private study with acknowledgement of UNFPA; other use needs its written authorization |
| terms of use | <https://www.unfpa.org/terms-use> |
| citation | United Nations Population Fund (2026). Where we work: the pages of the six UNFPA regional offices and of the Pacific and Caribbean sub-regional offices, listed in static/unfpa.md. Overview: https://www.unfpa.org/worldwide. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle.** Not yet checked: the pages read do not say how often the
  regional lists change. The list here was last checked against its origin on
  9 December 2026; `static/unfpa.md` says how to update it.
- **Terms of use.** UNFPA's [Terms of Use](https://www.unfpa.org/terms-use)
  (read on 19 December 2026) name no licence. They say "Copyright (c) United
  Nations Population Fund, 2008. All rights reserved." Extracts may be
  reproduced for "research or private study", not for sale or commercial
  purposes, and any use should include "an acknowledgment of UNFPA as the
  source", with the address of the page. Reproducing or translating
  substantial portions of the site, or use beyond educational or other
  non-commercial purposes, needs "explicit, prior authorization in writing".

## Related sources

- [`unicef`](unicef.md): UNICEF's programme regions
  (`UNICEF_PROG_REG_GLOBAL`), seven regions covering 158 countries and areas,
  are also the regions of a UN agency's offices. 145 countries and areas are
  in both. Only UNFPA's list has Aruba, the Bahamas, Bermuda, the Cayman
  Islands, Curaçao, Japan, Seychelles and Sint Maarten; only UNICEF's has
  Azerbaijan, Bahrain, Bulgaria, Chile, Croatia, Greece, Kuwait, Montenegro,
  Oman, Qatar, Romania, Saudi Arabia and the United Arab Emirates. The
  regions are cut differently: UNICEF has a South Asia region and a Middle
  East and North Africa region, where UNFPA has Asia and the Pacific and Arab
  States.
- [`escwa`](escwa.md): the Arab region of ESCWA's report has 22 countries;
  UNFPA's Arab States has 14, all of them in that region.

## History

- PR #8, merged 9 December 2026: the source is added, kept by hand: 153
  countries and territories in six regions.
- PR #39, merged 18 December 2026: `sources.toml` declares what UNFPA
  identifies a country by: its name, coded by hand.
- PR #45, merged 19 December 2026: `sources.toml` declares how it is read (a
  list kept by hand); the daily name check starts, and `pipeline/names.py`
  declares UNFPA's spellings "Tokelau Islands" and "Kosovo (UNSCR 1244)".
- PR #51, merged 19 December 2026: the run summary and `docs/SOURCES.md` name
  its way of contact, static, with the page it was copied from.
