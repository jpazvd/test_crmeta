# African Union: Member States by geographic region (`au`)

The African Union (AU) divides its 55 Member States into five geographic
regions. This table carries each Member State with its region, as the AU's
member states page lists them. The AU publishes its regions only on that page
and has no API, so the pipeline reads the page every day.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `au` |
| agency | African Union (`AU`, as the column `source_agency` gives it) |
| the agency's page | <https://au.int/en/member_states/countryprofiles2> |
| contacted by | HTML: web page ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://au.int/en/member_states/countryprofiles2> |
| agency's country id | name |
| published as | `sources/au.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/au.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | at least 50 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

The AU's [member states page](https://au.int/en/member_states/countryprofiles2)
(read on 19 December 2026) says: "The AU is made up of 55 Member States which
represent all the countries on the African continent." It says the Member
States "are divided into five geographic regions", which "were defined by the
OAU in 1976", and cites the decision as `CM/Res.464QCXVI`, as the page writes
it.

The page gives one table per region, under the region's name: Central Africa,
Eastern Africa, Northern Africa, Southern Africa and Western Africa. Each table
has three columns: the Member State's formal name, an abbreviation (a short
name, such as "DR Congo") and the date the state joined the OAU or AU. On
19 December 2026 the tables had 9, 14, 7, 10 and 15 rows, 55 in all. The page
says nothing about suspended members.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

55 rows: 5 groups in 1 classification, covering 55 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `AU_AFRICA` | African Union Regions | 5 | 55 | 55 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `AU_AFRICA` | `Central Africa` | Central Africa | 9 |
| `AU_AFRICA` | `Eastern Africa` | Eastern Africa | 14 |
| `AU_AFRICA` | `Northern Africa` | Northern Africa | 7 |
| `AU_AFRICA` | `Southern Africa` | Southern Africa | 10 |
| `AU_AFRICA` | `Western Africa` | Western Africa | 15 |
<!-- snapshot: end -->

One classification, `AU_AFRICA`, with one group per region. The AU gives its
regions a name and no code, so the name is the code too. Every Member State on
the page is carried, the Sahrawi Arab Democratic Republic included (see
"Decisions and caveats").

Left out: the date each state joined the OAU or AU, and the short names, which
serve only to find each state's ISO code. The page is the only AU publication
read; no other AU grouping is carried.

## How it is read

1. `fetch` downloads the page at `url` with `get` from `pipeline/http.py`,
   which tries an address up to five times when it times out, drops the
   connection or answers 429 or a 5xx error.
2. `decode` reads the bytes as UTF-8 and, if that fails, as Windows-1252: the
   page says UTF-8 and has been served as Windows-1252.
3. `parse` finds every table on the page. A table's region is the last of the
   five names in `REGIONS` found in the 600 characters of text before it. A
   table with none of the five names before it is skipped.
4. In each table the header row is skipped, and so is any row with fewer than
   two cells or an empty second cell. The first cell, the formal name, becomes
   `native_country_name`. The second, the short name, is matched to an ISO
   alpha-3 code.
5. The match is made through `MEMBERS`, a table in the module of the 55 short
   names the page uses and their ISO codes, compared after `fold` from
   `pipeline/names.py` (letters only, unaccented, lower case, "St" read as
   "Saint"). The resolver in `pipeline/names.py` is not used. A short name
   that is not in `MEMBERS` is not guessed: its row gets an empty country
   code.
6. The AU gives no ISO alpha-2 or M49 code. The run fills `country_iso2` and
   `country_m49` from the UN M49 list, as for every source.

## Checks and holds

- **The usual checks**, with the thresholds in "At a glance": at least 50
  rows, and no more than 5% of the published rows lost in one run. With 55
  rows published, a run that returns 52 or fewer is held.
- **An undeclared short name holds the source.** A new member or a respelling
  on the page gives a row with an empty `country_iso3`, which fails the
  checks, until a person adds the name to `MEMBERS`. The offline test
  `test_african_union_reads_each_table_under_its_region` checks this, and that
  `MEMBERS` has 55 entries.
- **An empty answer is refused.** `parse` raises an error when it finds no
  member table under a region name, so a page that has changed shape holds the
  source instead of publishing nothing.
- **A renamed region loses its rows.** A table under any heading other than the
  five names is skipped. The 5% limit, and the check that no group loses every
  member, then hold the source.
- **No stated count.** The page states 55 Member States; the run does not
  compare its count with that number.
- **Past holds:** none so far. No `source-alert` issue has named `au` (the six
  issues to 19 December 2026, #22, #23, #24, #43, #44 and #47, concern
  `ebrd`, `wmr` and `world_bank`).

## Decisions and caveats

- **The Sahrawi Arab Democratic Republic** is an AU Member State, in the
  Northern Africa table, with "Sahrawi Republic" as its short name. ISO 3166
  has no entry under that name. The module codes it ESH, the ISO code for
  Western Sahara; its docstring states this as a judgement call. The UN M49
  list names ESH "Western Sahara" and gives it the M49 code 732, so the row
  is stamped with those codes.
- **The name check leaves that name unmatched.** The daily check of country
  names (`pipeline/name_check.py`) reports "Sahrawi Arab Democratic Republic"
  for ESH as "not matched", in the run summary and in
  `reference/country_names.csv` on the `data` branch. The check is a report
  and holds nothing. PR #45 left the name undeclared as "the AU parser's
  stated judgement; not extended to every source". Whether to declare it is
  open: the repository's owner has not yet decided.
- **Formal names.** `native_country_name` is the formal name from the page's
  first column ("Republic of Burundi", "Kingdom of Eswatini"), not the short
  name. In the name check the other 54 names all match: 4 are the M49 name
  ("Burkina Faso", "Libya") and 50 are another spelling of it.
- **The AU's regions are its own.** Their names are close to those of the UN
  M49 subregions of Africa, but the members differ. The AU places Burundi in
  Central Africa, Mauritania in Northern Africa, Sudan in Eastern Africa, and
  Angola, Malawi, Mozambique, Zambia and Zimbabwe in Southern Africa (see
  "Related sources").

## How to check it by hand

1. Open the [member states page](https://au.int/en/member_states/countryprofiles2)
   and count the rows of each region's table. On 19 December 2026 they were 9
   (Central Africa), 14 (Eastern), 7 (Northern), 10 (Southern) and 15
   (Western).
2. Compare the counts with the snapshot above, or with `sources/au.csv` on the
   `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/au.csv>),
   grouped by `native_aggregate_code`.
3. For each row, the page's "Member State" column should equal
   `native_country_name`, and `country_iso3` should be that state's ISO code
   (ESH for the Sahrawi Arab Democratic Republic).
4. A short name on the page that is not a key of `MEMBERS` in
   [`au.py`](../../pipeline/sources/au.py) would hold the source.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not stated by the agency |
| licence or terms for reuse | no licence named; the Legal Notice asks written permission to reproduce the site's content, except as its Terms and Conditions of Use provide (those terms are not yet checked) |
| terms of use | <https://au.int/en/legal_notice> |
| citation | African Union (2026). [AU Member States, by geographic region]. https://au.int/en/member_states/countryprofiles2. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle.** The page does not say how often it is revised (read on
  19 December 2026). The pipeline reads it every day; the published rows last
  changed on 9 December 2026, the day the source was added.
- **Terms of use.** The AU's [Legal Notice](https://au.int/en/legal_notice)
  (read on 19 December 2026) names no licence. It says the site's content
  "cannot be used, transmitted or reproduced in whole or part" without
  "permission in writing from the publisher", except as the site's Terms and
  Conditions of Use provide. It says news content "can be used as long as
  appropriate credit is given and the African Union is advised". The Terms and
  Conditions of Use themselves: not yet checked.

## Related sources

- [`eca`](eca.md): the Economic Commission for Africa's subregions, four of
  its five, covering 39 countries. They differ from the AU's regions: ECA
  places Burundi and the Democratic Republic of the Congo in Eastern Africa,
  Sudan in North Africa and Mauritius in Southern Africa, and its list has no
  West Africa.
- [`unsd`](unsd.md): the M49 region Africa (`002`) holds all 55 AU Member
  States, ESH as "Western Sahara", and five more areas (ATF, IOT, MYT, REU,
  SHN). Its subregions Northern, Eastern, Middle, Southern and Western Africa
  have 7, 22, 9, 5 and 17 members, against the AU's 7, 14, 9, 10 and 15.
- [`world_bank`](world_bank.md): the analytical group Africa (`WB_AFR`) has
  54 countries, the AU's Member States without ESH.
- [`afdb`](afdb.md): the African Development Bank's 54 regional member
  countries are the same 54.

## History

- PR #1, merged 9 December 2026: the source is added, read from the member
  states page: 55 members in five regions.
- PR #4, merged 9 December 2026: the spelling comparison, `fold`, moves to
  `pipeline/names.py`, shared with the development banks' sources.
- PR #25, merged 18 December 2026: every source has a time budget, and is held
  if it runs past it.
- PR #39, merged 18 December 2026: `sources.toml` declares what the AU
  identifies a country by: its name.
- PR #45, merged 19 December 2026: `sources.toml` declares how it is read (a
  web page); the daily name check starts, and reports the Sahrawi Arab
  Democratic Republic as not matched; `fold` reads "St" as "Saint".
- PR #48 and PR #50, merged 19 December 2026: each address is tried five
  times, with a pause that doubles each time; the default time budget becomes
  600 seconds.
- PR #51, merged 19 December 2026: the run summary and `docs/SOURCES.md` name
  its way of contact, HTML.
