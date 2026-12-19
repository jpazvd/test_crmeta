# Economic Commission for Africa: subregions of its subregional offices (`eca`)

The Economic Commission for Africa (ECA), one of the five UN regional
commissions, organises its 54 member States in five subregions, each served
by a subregional office. This table carries the countries of the four
subregions whose countries ECA names. ECA names them in running text, and not
on every office's page, so the list is kept by hand in
[`static/eca.csv`](../../static/eca.csv).

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `eca` |
| agency | Economic Commission for Africa (`ECA`, as the column `source_agency` gives it) |
| the agency's page | <https://www.uneca.org/our-work/subregional-offices> |
| contacted by | static: CSV file in this repository ([the four ways](../SOURCES.md#the-four-ways)) |
| copied from | <https://www.uneca.org/our-work/subregional-offices> |
| hand-kept list | [`static/eca.csv`](../../static/eca.csv), with its notes in [`static/eca.md`](../../static/eca.md) |
| agency's country id | name, coded by hand |
| published as | `sources/eca.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/static.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | exactly 39 rows, the number its table states; at least 39 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

ECA's page
[Subregional offices](https://www.uneca.org/our-work/subregional-offices)
(read on 19 December 2026) says ECA "serves 54 Member States which are
organised in five sub-regions". It names five subregional offices: Central
Africa, Eastern Africa, North Africa, Southern Africa and West Africa. It says
the offices "provide policy advisory services to member States", "develop and
maintain sub-regional repositories of statistical information" and "serve as
facilitators of the integration activities" of the UN system's organisations
in their subregions.

That page does not name the countries of each office. Four office pages, two
current and two archived, do; [`static/eca.md`](../../static/eca.md) lists
them. No page or copy found names West Africa's countries, and ECA publishes
no list of its 54 member States that could be found.

Who assigns a country to a subregion, and on what basis: not yet checked. The
pages read do not say.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

39 rows: 4 groups in 1 classification, covering 39 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `ECA_SUBREGIONS` | ECA subregions (subregional offices) | 4 | 39 | 39 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `ECA_SUBREGIONS` | `Central Africa` | Central Africa | 7 |
| `ECA_SUBREGIONS` | `Eastern Africa` | Eastern Africa | 14 |
| `ECA_SUBREGIONS` | `North Africa` | North Africa | 7 |
| `ECA_SUBREGIONS` | `Southern Africa` | Southern Africa | 11 |
<!-- snapshot: end -->

One classification, `ECA_SUBREGIONS`, with one group per subregional office,
named as ECA names it. ECA gives them no code, so the name is the code too.
Each country has one row, in its subregion.

How the commission's membership is carried:

- **Member States:** not carried as a list. ECA says it has 54 and publishes
  no list of them that could be found.
- **Associate members:** none are carried.
- **Subregions:** four of the five. West Africa is not carried, because no
  page or copy found names its countries.

The commissions' analytical groups that repeat another agency's grouping are
not added (PR #8): the table carries those from the agencies that define
them.

## How it is read

The list is kept by hand, so the run contacts no ECA page.

1. `fetch` in [`static.py`](../../pipeline/sources/static.py) reads
   `static/eca.csv` from the repository.
2. `parse` checks that the file has the columns every source uses and exactly
   the number of rows `rows` states in `sources.toml` (39); a file with any
   other number is refused.
3. The ISO alpha-3 code of each country was written into the file by hand,
   from the name ECA gives. Nothing is resolved from the name during the run.
4. The run fills `country_iso2` and `country_m49` from the UN M49 list, as for
   every source.

The daily name check matches every name: 36 are the M49 name and 3 are
another spelling that `pipeline/names.py` gives the same code ("Democratic
Republic of Congo", "Swaziland", "Tanzania").

## Checks and holds

- **The stated count.** The file must have exactly 39 rows, the number in
  `sources.toml`, so a line lost or doubled in an edit holds the source.
  Whoever changes the list changes that number in the same pull request.
- **The usual checks**, with the thresholds in "At a glance": at least 39
  rows, and no more than 5% of the published rows lost in one run.
- **The offline tests** read every hand-kept list in `sources.toml` through
  the checks and require its `.md` note
  (`test_every_hand_kept_list_in_sources_toml_reads_and_passes_the_checks`).
- **Only an edit changes it.** The file changes only through a pull request,
  so the daily run cannot hold it for an agency's answer.
- **Past holds:** none so far. No `source-alert` issue has named `eca`.

## Decisions and caveats

- **The list is incomplete.** It covers 39 of ECA's 54 member States. A
  country with no row, West African countries among them, is not shown to be
  outside ECA. `docs/HANDOVER.md` lists this among the open decisions.
- **Two subregions come from archived pages.** Central Africa and Eastern
  Africa were read from ECA's current office pages on 9 December 2026.
  Southern Africa comes from an Internet Archive copy of 22 October 2026 of
  ECA's page, and North Africa from a copy of 29 October 2020. Copies from the
  Internet Archive are used only where the repository's owner approved it,
  case by case (rule 7 in [`HANDOVER.md`](../HANDOVER.md)).
- **Old wording.** The Southern Africa text is older than the copy that
  carries it: it names "Swaziland" and the Millennium Development Goals. The
  North Africa text is from 2020. Both are the newest ECA wording found.
- **Spellings are ECA's** ("Democratic Republic of Congo", "Swaziland",
  "Tanzania"). "Swaziland" is coded SWZ, Eswatini's code.
- **The subregions are ECA's own.** They differ from the African Union's
  regions: see "Related sources".

## How to check it by hand

1. Open the four pages listed in [`static/eca.md`](../../static/eca.md): the
   current Central Africa and Eastern Africa office pages, and the archived
   Southern Africa and North Africa pages.
2. Count the countries each names. On 9 December 2026: Central Africa 7,
   Eastern Africa 14, Southern Africa 11, North Africa 7.
3. Compare the counts with the snapshot above, and the names with
   `static/eca.csv`, or with `sources/eca.csv` on the `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/eca.csv>),
   grouped by `native_aggregate_code`.
4. Open the West Africa office's page from the
   [subregional offices page](https://www.uneca.org/our-work/subregional-offices)
   to see whether it now names its countries; if it does, they belong here.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not yet checked |
| licence or terms for reuse | no licence named; the United Nations website terms allow personal, non-commercial use, with no right to redistribute or create derivative works |
| terms of use | <https://www.uneca.org/about-us/terms-use> |
| citation | Economic Commission for Africa (2026). Subregional offices. https://www.uneca.org/our-work/subregional-offices, and the office pages listed in static/eca.md. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle.** Not yet checked: the pages read do not say how often an
  office's coverage changes. The list here was last checked against its origin
  on 9 December 2026; `static/eca.md` says how to update it.
- **Terms of use.** ECA's [Terms of Use](https://www.uneca.org/about-us/terms-use)
  (read on 19 December 2026), headed "Terms and Conditions of Use of United
  Nations Web Sites", name no licence. They grant permission to "download and
  copy the information, documents and materials" for the user's "personal,
  non-commercial use", with no right to "resell or redistribute them" or to
  "compile or create derivative works therefrom", and subject to "more
  specific restrictions that may apply to specific Material". They do not
  mention attribution. The site's copyright page
  (<https://www.uneca.org/about-us/copyright>): not yet checked.

## Related sources

- [`au`](au.md): the African Union's five regions cover all 55 of its Member
  States, West Africa included. ECA's Central Africa (7) is the AU's (9)
  without Burundi and the Democratic Republic of the Congo, which ECA places
  in Eastern Africa. ECA places Sudan in North Africa and Mauritius in
  Southern Africa, where the AU has both in Eastern Africa.
- [`unsd`](unsd.md): the M49 subregions of Africa have similar names and
  other members. M49's Northern Africa has Western Sahara where ECA's North
  Africa has Mauritania, and M49's Southern Africa has 5 countries against
  ECA's 11.
- [`unfpa`](unfpa.md): UNFPA divides sub-Saharan Africa into two regions,
  East and Southern Africa, and West and Central Africa.

## History

- PR #8, merged 9 December 2026: the source is added, kept by hand: 39
  countries in four subregions.
- PR #39, merged 18 December 2026: `sources.toml` declares what ECA
  identifies a country by: its name, coded by hand.
- PR #45, merged 19 December 2026: `sources.toml` declares how it is read (a
  list kept by hand); the daily name check starts, and `pipeline/names.py`
  declares ECA's spelling "Swaziland".
- PR #51, merged 19 December 2026: the run summary and `docs/SOURCES.md` name
  its way of contact, static, with the page it was copied from.
