# United Nations Children's Fund: regional classifications (`unicef`)

UNICEF's regional classifications as its data warehouse publishes them: the
reporting regions, the programme regions and two groups of UNICEF's
Strategic Plan, high burden and humanitarian. All four come from one public
SDMX dataflow, `UNICEF_REGIONS_CLASSIFICATION`, which lists every membership
as a row. The table carries every classification the dataflow gives, so
that UNICEF's own regions sit beside the other agencies' groupings.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `unicef` |
| agency | United Nations Children's Fund (`UNICEF`, as the column `source_agency` gives it) |
| the agency's page | <https://data.unicef.org/regionalclassifications/> |
| contacted by | API: SDMX, as CSV ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://sdmx.data.unicef.org/sdmx/v2/data/dataflow/UNICEF/UNICEF_REGIONS_CLASSIFICATION/1.0/?format=sdmx-csv-1.0.0> |
| other addresses | `names_url`: <https://sdmx.data.unicef.org/ws/public/sdmxapi/rest/codelist/UNICEF/CL_COUNTRY/latest/> |
| agency's country id | ISO3 |
| published as | `sources/unicef.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/unicef.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | at least 400 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification, except in `UNICEF_REP_REG_GLOBAL` (declared in `several_groups`); for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

UNICEF's page on its regional classifications, on data.unicef.org, was not
read. Not yet checked: the site does not answer a program (it answered HTTP
403 on 19 December 2026). What UNICEF uses each classification for, and who
decides membership on what basis, is therefore not yet checked.

UNICEF's SDMX API names the dataflow "UNICEF Regions classification"
(`UNICEF_REGIONS_CLASSIFICATION`, version 1.0) and gives it no description.
It uses the warehouse's country codelist, `CL_COUNTRY`, "Statistical
Reference Areas", whose codes cover both countries and UNICEF's regional
groups
([dataflow structure](https://sdmx.data.unicef.org/ws/public/sdmxapi/rest/dataflow/UNICEF/UNICEF_REGIONS_CLASSIFICATION/1.0/?references=all&detail=referencepartial),
read on 19 December 2026). Each row of the data gives a classification
(`CLASSIFICATION_TYPE`), a group (`CODE_PARENT`), a country (`CODE_CHILD`),
a reference year (`TIME_PERIOD`) and a value (`OBS_VALUE`), 1 for a
membership ([`pipeline/sources/unicef.py`](../../pipeline/sources/unicef.py)).

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

518 rows: 20 groups in 4 classifications, covering 203 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `UNICEF_PROG_REG_GLOBAL` | Programme Region | 7 | 158 | 158 |
| `UNICEF_REP_REG_GLOBAL` | Reporting Region | 11 | 203 | 307 |
| `UNICEF_SP_HIGHBURDEN` | UNICEF SP High burden | 1 | 19 | 19 |
| `UNICEF_SP_HUMANITARIAN` | UNICEF SP Humanitarian | 1 | 34 | 34 |

<details><summary>Every group (20)</summary>

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `UNICEF_PROG_REG_GLOBAL` | `UNICEF_EAPRO` | East Asia and Pacific (UNICEF Prog.regions) | 27 |
| `UNICEF_PROG_REG_GLOBAL` | `UNICEF_ECARO` | Europe and Central Asia (UNICEF Prog.regions) | 22 |
| `UNICEF_PROG_REG_GLOBAL` | `UNICEF_ESARO` | Eastern and Southern Africa (UNICEF Prog.regions) | 21 |
| `UNICEF_PROG_REG_GLOBAL` | `UNICEF_LACRO` | Latin America and the Caribbean (UNICEF Prog.regions) | 36 |
| `UNICEF_PROG_REG_GLOBAL` | `UNICEF_MENARO` | Middle East and North Africa (UNICEF Prog.regions) | 20 |
| `UNICEF_PROG_REG_GLOBAL` | `UNICEF_ROSA` | South Asia (UNICEF Prog.regions) | 8 |
| `UNICEF_PROG_REG_GLOBAL` | `UNICEF_WCARO` | West and Central Africa (UNICEF Prog.regions) | 24 |
| `UNICEF_REP_REG_GLOBAL` | `UNICEF_EAP` | East Asia and Pacific (UNICEF Rep.Regions) | 33 |
| `UNICEF_REP_REG_GLOBAL` | `UNICEF_ECA` | Europe and Central Asia (UNICEF Rep.Regions) | 55 |
| `UNICEF_REP_REG_GLOBAL` | `UNICEF_EECA` | Eastern Europe and Central Asia (UNICEF Rep.Regions) | 22 |
| `UNICEF_REP_REG_GLOBAL` | `UNICEF_ESA` | Eastern and Southern Africa (UNICEF Rep.Regions) | 25 |
| `UNICEF_REP_REG_GLOBAL` | `UNICEF_LAC` | Latin America and the Caribbean (UNICEF Rep.Regions) | 37 |
| `UNICEF_REP_REG_GLOBAL` | `UNICEF_MENA` | Middle East and North Africa (UNICEF Rep.Regions) | 19 |
| `UNICEF_REP_REG_GLOBAL` | `UNICEF_NA` | North America (UNICEF Rep.Regions) | 2 |
| `UNICEF_REP_REG_GLOBAL` | `UNICEF_SA` | South Asia (UNICEF Rep.Regions) | 8 |
| `UNICEF_REP_REG_GLOBAL` | `UNICEF_SSA` | Sub-Saharan Africa (UNICEF Rep.Regions) | 49 |
| `UNICEF_REP_REG_GLOBAL` | `UNICEF_WCA` | West and Central Africa (UNICEF Rep.Regions) | 24 |
| `UNICEF_REP_REG_GLOBAL` | `UNICEF_WE` | Western Europe (UNICEF Rep.Regions) | 33 |
| `UNICEF_SP_HIGHBURDEN` | `UNICEF_SP_HIGHBURDEN` | UNICEF SP High burden | 19 |
| `UNICEF_SP_HUMANITARIAN` | `UNICEF_SP_HUMANITARIAN` | UNICEF SP Humanitarian | 34 |

</details>
<!-- snapshot: end -->

The table carries every classification in the dataflow, four on 19 December
2026. Left out:

- **Rows whose value is not 1:** they are not memberships.
- **Earlier reference years.** If a classification carries more than one
  year, only the latest is kept, as the current one.

A classification that the module does not yet name is kept under its id, so
a new one shows up instead of being dropped.

**The reporting regions nest.** On 19 December 2026, Europe and Central
Asia (`UNICEF_ECA`, 55) was Eastern Europe and Central Asia (`UNICEF_EECA`,
22) and Western Europe (`UNICEF_WE`, 33) together, and Sub-Saharan Africa
(`UNICEF_SSA`, 49) was Eastern and Southern Africa (`UNICEF_ESA`, 25) and
West and Central Africa (`UNICEF_WCA`, 24) together. That is why the
reporting regions have 307 rows for 203 countries and areas. The programme
regions cover 158 of the 203; the other 45 have a reporting region and no
programme region. The two Strategic Plan groups are membership indicators,
one group each.

## How it is read

All of it is read by
[`pipeline/sources/unicef.py`](../../pipeline/sources/unicef.py).

1. `fetch` reads the country codelist (`names_url`) with `sdmx.names`, which
   gives each code its English name, for countries and groups alike. If
   that query fails, the names are left empty.
2. It downloads the dataflow as SDMX-CSV (`url`). `parse` refuses a payload
   without the columns `CLASSIFICATION_TYPE`, `CODE_PARENT`, `CODE_CHILD`,
   `TIME_PERIOD` and `OBS_VALUE`.
3. For each classification it finds the latest `TIME_PERIOD`, and keeps the
   rows of that year whose `OBS_VALUE` is 1.
4. Each row's classification id is `CLASSIFICATION_TYPE`. Its name comes
   from `TYPE_NAMES` in the module, this repository's names for the four
   ids: "Reporting Region", "Programme Region", "UNICEF SP High burden" and
   "UNICEF SP Humanitarian". The group code is `CODE_PARENT` and the group
   name its name in the codelist.
5. The country is `CODE_CHILD`, an ISO alpha-3 code as UNICEF gives it, with
   its name from the codelist. No name is matched;
   [`pipeline/names.py`](../../pipeline/names.py) is not used. The run
   stamps the ISO alpha-2 and M49 codes from the M49 list.

## Checks and holds

Besides the checks in the table above, a payload that is not the regions
table (one without its five columns) is refused.

**The group names are needed.** Every group must have a name, and the names
come only from the codelist. If the codelist query fails, every row's group
name is empty and the source is held, although the module's comments call
the names optional.

**Past holds:** none so far in the daily run. No `source-alert` issue has
been opened for `unicef`. During the trial run for pull request #1, on 9
December 2026, the warehouse answered HTTP 503 and the source was held with
its published rows kept, as intended.

## Decisions and caveats

- **Latest year only.** A membership is a row with value 1 in the latest
  reference year of its classification.
- **The classification names are this repository's,** set in `TYPE_NAMES`;
  the group and country names are UNICEF's, from its codelist.
- **Reporting regions overlap by nesting** (see above). To divide the world
  without overlap, use either the two wide regions (`UNICEF_ECA`,
  `UNICEF_SSA`) or their parts, not both.
- **Kosovo** is given as `XKX`, "Kosovo (UNSCR 1244)". The M49 list has no
  entry for it, so its three rows have no ISO alpha-2 or M49 code.
- **Names are UNICEF's,** such as "United Kingdom" and "United States"; the
  daily name check counts them as other spellings of their codes.

## How to check it by hand

1. Open the dataflow address from the table above,
   <https://sdmx.data.unicef.org/sdmx/v2/data/dataflow/UNICEF/UNICEF_REGIONS_CLASSIFICATION/1.0/?format=sdmx-csv-1.0.0>,
   and load the CSV into a spreadsheet with every column as text.
2. Keep the rows whose `OBS_VALUE` is 1 and whose `TIME_PERIOD` is the
   latest for their `CLASSIFICATION_TYPE`.
3. Count `CODE_CHILD` by `CLASSIFICATION_TYPE` and `CODE_PARENT`. Compare
   with the snapshot above and with
   <https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/unicef.csv>.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not yet checked: data.unicef.org does not answer a program; the dataflow dates each membership by reference year |
| licence or terms for reuse | no licence named; UNICEF reserves all copyrights on its web pages, gives them for personal and educational use, and asks written permission to reproduce more than a de minimis portion (whether this covers data.unicef.org and the data warehouse is not yet checked) |
| terms of use | <https://www.unicef.org/legal> |
| citation | UNICEF. UNICEF Regions classification (SDMX dataflow UNICEF_REGIONS_CLASSIFICATION, version 1.0). UNICEF data warehouse; 2026. https://sdmx.data.unicef.org/sdmx/v2/data/dataflow/UNICEF/UNICEF_REGIONS_CLASSIFICATION/1.0/?format=sdmx-csv-1.0.0. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

**Update cycle.** Not yet checked: data.unicef.org, where UNICEF describes
its classifications, does not answer a program. The dataflow dates each
membership by reference year, and the pipeline reads it every day.

**Terms of use.** UNICEF's
[legal information page](https://www.unicef.org/legal) (read on 19 December
2026) names no licence. It says "UNICEF reserves all copyrights on material
on its Web pages", that the site is "provided by UNICEF for personal use and
educational purposes only", and that reproducing or translating more than a
de minimis portion needs "the express prior written permission of UNICEF".
It adds that the use of particular designations of countries or territories
"does not imply any judgment by UNICEF as to the legal status of such
countries or territories". Whether these terms cover the data warehouse, or
data.unicef.org has terms of its own: not yet checked, as that site does not
answer a program.

## Related sources

- [`vas_priority`](vas_priority.md): another UNICEF list, the vitamin A
  supplementation priority countries, kept by hand.
- [`unsd`](unsd.md): the UN's SDG regions also have a Sub-Saharan Africa
  (code `202`). On 19 December 2026 it had 53 countries and areas to
  UNICEF's 49: UNICEF's includes Sudan, which the SDG region does not, and
  the SDG region includes five territories that UNICEF's does not (British
  Indian Ocean Territory, French Southern Territories, Mayotte, Réunion and
  Saint Helena).

## History

- Commit `762bb80`, 9 December 2026, to `main` before the first pull
  request: added.
- PR #1, merged 9 December 2026: country and group names from the
  warehouse's country codelist (`names_url`), and every row stamped with
  its M49 code from the UN M49 list.
