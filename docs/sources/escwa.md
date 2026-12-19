# Economic and Social Commission for Western Asia: member States and Arab subregions (`escwa`)

The Economic and Social Commission for Western Asia (ESCWA), one of the five
UN regional commissions, has 21 member States. This table carries them, and
the Arab region and four subregions that ESCWA's Arab Sustainable Development
Report 2024 defines. unescwa.org answers a program with a browser check, and
the subregions are defined in a report, not a list, so both are kept by hand
in [`static/escwa.csv`](../../static/escwa.csv).

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `escwa` |
| agency | Economic and Social Commission for Western Asia (`ESCWA`, as the column `source_agency` gives it) |
| the agency's page | <https://www.unescwa.org/about/member-states> |
| contacted by | static: CSV file in this repository ([the four ways](../SOURCES.md#the-four-ways)) |
| copied from | <https://www.unescwa.org/about/member-states> |
| hand-kept list | [`static/escwa.csv`](../../static/escwa.csv), with its notes in [`static/escwa.md`](../../static/escwa.md) |
| agency's country id | name, coded by hand |
| published as | `sources/escwa.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/static.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | exactly 68 rows, the number its table states; at least 68 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification, except in `ESCWA_ASDR_SUBREGIONS` (declared in `several_groups`); for every group, a code and a column name of at most 32 characters in the codebook |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

Not yet checked: the site does not answer a program. On 19 December 2026
<https://www.unescwa.org/about/member-states> answered a request for this
sheet with HTTP 403.

What the repository's note,
[`static/escwa.md`](../../static/escwa.md), records:

- **Member States.** ESCWA's page "Our Member States"
  (<https://www.unescwa.org/about/member-states>), as the Internet Archive
  copied it on 14 May 2026
  (<https://web.archive.org/web/20260514033704/https://unescwa.org/about/member-states>),
  lists 21 member States, each with the year it joined.
- **Subregions.** The Arab Sustainable Development Report 2024, "Note to the
  reader", section "Composition of subregions"
  (<https://asdr-2024.unescwa.org/reports/NOTE%20TO%20THE%20READER.pdf>,
  read on 9 December 2026), defines the Arab region as the 22 member States
  of the League of Arab States, and four subregions "used in most chapters of
  the report": the Gulf Cooperation Council (6), middle-income countries (6),
  least developed countries (6) and countries in conflict (7). Somalia, the
  Sudan and Yemen are in both of the last two, as the report says. The report
  notes that some chapters use other groupings.

How ESCWA's membership is decided: not yet checked.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

68 rows: 6 groups in 2 classifications, covering 22 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `ESCWA_ASDR_SUBREGIONS` | Arab region and subregions of the Arab Sustainable Development Report 2024 | 5 | 22 | 47 |
| `ESCWA_MEMBERS` | ESCWA member States | 1 | 21 | 21 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `ESCWA_ASDR_SUBREGIONS` | `Arab region` | Arab region | 22 |
| `ESCWA_ASDR_SUBREGIONS` | `Countries in conflict subregion` | Countries in conflict subregion | 7 |
| `ESCWA_ASDR_SUBREGIONS` | `Gulf Cooperation Council (GCC) subregion` | Gulf Cooperation Council (GCC) subregion | 6 |
| `ESCWA_ASDR_SUBREGIONS` | `Least developed countries (LDCs) subregion` | Least developed countries (LDCs) subregion | 6 |
| `ESCWA_ASDR_SUBREGIONS` | `Middle-income countries (MICs) subregion` | Middle-income countries (MICs) subregion | 6 |
| `ESCWA_MEMBERS` | `Member States` | Member States | 21 |
<!-- snapshot: end -->

Two classifications, named as their sources name their groups. Neither
source gives codes, so each group's name is its code too.

How the commission's membership and subregions are carried:

- **Member States:** `ESCWA_MEMBERS`, one group, `Member States`: a
  membership indicator, one row for each of the 21.
- **Associate members:** none are carried.
- **Subregions:** `ESCWA_ASDR_SUBREGIONS`, with the group `Arab region` (22)
  and the report's four subregions. Each of the 22 countries has a row in
  `Arab region` and one in its subregion; Somalia, the Sudan and Yemen have
  one in each of their two. That makes 47 rows.

Left out: the year each member State joined, and the other groupings the
report says some chapters use. The commissions' groups that repeat another
agency's grouping are not added (PR #8).

## How it is read

The list is kept by hand, so the run contacts no ESCWA page.

1. `fetch` in [`static.py`](../../pipeline/sources/static.py) reads
   `static/escwa.csv` from the repository.
2. `parse` checks that the file has the columns every source uses and exactly
   the number of rows `rows` states in `sources.toml` (68); a file with any
   other number is refused.
3. The ISO alpha-3 code of each country was written into the file by hand,
   from the name each source gives. Nothing is resolved from the name during
   the run.
4. The run fills `country_iso2` and `country_m49` from the UN M49 list, as for
   every source.

`native_country_name` is the spelling of each source: the formal names of the
members page in `ESCWA_MEMBERS` ("Hashemite Kingdom of Jordan"), the short
names of the report in `ESCWA_ASDR_SUBREGIONS` ("Jordan"). The daily name
check matches every one of the 40 spellings: 22 are the M49 name and 18
another spelling that `pipeline/names.py` gives the same code.

## Checks and holds

- **The stated count.** The file must have exactly 68 rows, the number in
  `sources.toml`, so a line lost or doubled in an edit holds the source.
  Whoever changes the list changes that number in the same pull request.
- **The usual checks**, with the thresholds in "At a glance": at least 68
  rows, and no more than 5% of the published rows lost in one run.
- **The offline tests** read every hand-kept list in `sources.toml` through
  the checks and require its `.md` note
  (`test_every_hand_kept_list_in_sources_toml_reads_and_passes_the_checks`).
- **Only an edit changes it.** The file changes only through a pull request,
  so the daily run cannot hold it for an agency's answer.
- **Past holds:** none so far. No `source-alert` issue has named `escwa`.

## Decisions and caveats

- **The Arab region is not ESCWA's membership.** The region has 22 countries
  and ESCWA 21 member States: the Comoros is in the League of Arab States and
  is not an ESCWA member.
- **The subregions are the 2024 report's.** They are the ones the report says
  most of its chapters use, and the classification's name says which report
  defines them. "Countries in conflict" is the report's own label.
- **The member States come from an archived page**, the Internet Archive copy
  of 14 May 2026, last checked on 9 December 2026. Copies from the Internet
  Archive are used only where the repository's owner approved it, case by
  case (rule 7 in [`HANDOVER.md`](../HANDOVER.md)).
- **Two spellings per country.** The formal and short names above differ for
  most countries; the code is the same.

## How to check it by hand

1. Open the archived members page,
   <https://web.archive.org/web/20260514033704/https://unescwa.org/about/member-states>,
   or the live page in a browser, and count the member States (21).
2. Open the report's
   [note to the reader](https://asdr-2024.unescwa.org/reports/NOTE%20TO%20THE%20READER.pdf),
   section "Composition of subregions", and list the countries of the Arab
   region (22) and of each subregion (6, 6, 6 and 7).
3. Compare the counts with the snapshot above, and the names with
   `static/escwa.csv`, or with `sources/escwa.csv` on the `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/escwa.csv>),
   grouped by `aggregate_type_id` and `native_aggregate_code`.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not yet checked: the site does not answer a program; the subregions are those of the Arab Sustainable Development Report 2024 |
| licence or terms for reuse | not yet checked: the site does not answer a program |
| terms of use | not yet checked |
| citation | Economic and Social Commission for Western Asia. Our Member States. https://www.unescwa.org/about/member-states (Internet Archive copy of 14 May 2026: https://web.archive.org/web/20260514033704/https://unescwa.org/about/member-states). Economic and Social Commission for Western Asia (2024). Arab Sustainable Development Report 2024, Note to the reader. https://asdr-2024.unescwa.org/reports/NOTE%20TO%20THE%20READER.pdf. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle.** Not yet checked: the site does not answer a program. The
  subregions belong to the 2024 edition of the report. The list here was last
  checked against its origin on 9 December 2026; `static/escwa.md` says how
  to update it.

## Related sources

- [`world_bank`](world_bank.md): the analytical group Arab World (`WB_ARB`)
  has the same 22 countries as the report's Arab region.
- [`unsd`](unsd.md): the report's least developed countries subregion has
  the same six countries as the Arab countries on the UN list of least
  developed countries (`UNSD_LDC`, group `199`): the Comoros, Djibouti,
  Mauritania, Somalia, the Sudan and Yemen.
- [`unfpa`](unfpa.md): UNFPA's Arab States region has 14 countries, all of
  them in the Arab region; it has none of the six Gulf Cooperation Council
  countries.
- No other source carries the Gulf Cooperation Council.

## History

- PR #8, merged 9 December 2026: the source is added, kept by hand: 21
  member States, and the Arab region with four subregions.
- PR #39, merged 18 December 2026: `sources.toml` declares what ESCWA
  identifies a country by: its name, coded by hand.
- PR #45, merged 19 December 2026: `sources.toml` declares how it is read (a
  list kept by hand); the daily name check starts.
- PR #51, merged 19 December 2026: the run summary and `docs/SOURCES.md` name
  its way of contact, static, with the page it was copied from.
