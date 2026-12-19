# Organisation for Economic Co-operation and Development: fragile contexts (`oecd`)

The OECD lists fragile contexts as one node of its hierarchy of DAC
recipients, published through its SDMX API. The table carries that one
list, as a membership indicator: a row means the OECD lists the country as
a fragile context.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `oecd` |
| agency | Organisation for Economic Co-operation and Development (`OECD`, as the column `source_agency` gives it) |
| the agency's page | <https://sdmx.oecd.org/dcd-public/rest/hierarchicalcodelist/OECD.DCD.FSD/HCL_DACRECIPIENTS/latest/> |
| contacted by | API: SDMX, as XML ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://sdmx.oecd.org/dcd-public/rest/hierarchicalcodelist/OECD.DCD.FSD/HCL_DACRECIPIENTS/latest/> |
| other addresses | `names_url`: <https://sdmx.oecd.org/dcd-public/rest/codelist/OECD.DCD.FSD/CL_AREA_ORG/latest> |
| agency's country id | ISO3 |
| published as | `sources/oecd.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/oecd.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | at least 30 rows; no more than 25% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

The OECD publishes the hierarchical codelist `HCL_DACRECIPIENTS`,
"Hierarchy codelist for DAC Recipients concept", under the agency id
`OECD.DCD.FSD`, at the main address above (version 1.7 when read on 19
December 2026). It arranges the codes of the codelist `CL_AREA_ORG` into
nodes such as `ALLR`, `DPGC`, `LDC`, `OLIC` and `LMIC`, and the fragile
contexts, `FSCAC`, which `CL_AREA_ORG` names "Contexts in high and extreme
fragility".

How the OECD decides which contexts are fragile, and what the other nodes
are, is not yet checked: the site does not answer a program. The OECD's
website, www.oecd.org, answered HTTP 403 to both pages tried on 19
December 2026.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

61 rows: 1 group in 1 classification, covering 61 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `OECD_FRAGILEANY` | OECD Fragile Contexts | 1 | 61 | 61 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `OECD_FRAGILEANY` | `FSCAC` | Contexts in high and extreme fragility | 61 |
<!-- snapshot: end -->

One group, `FSCAC`, under the classification `OECD_FRAGILEANY` ("OECD
Fragile Contexts"), with the codelist's name for the group, "Contexts in
high and extreme fragility". The node lists its 61 contexts directly, with
no split between high and extreme fragility, so the table has one group.
All 61 are countries with ISO alpha-3 codes in the M49 list.

Left out: every other node of the hierarchy. The code reads `FSCAC` only;
neither the code nor `sources.toml` says why the other nodes are not read.

## How it is read

[`pipeline/sources/oecd.py`](../../pipeline/sources/oecd.py), function
`fetch`:

1. It asks the codelist `CL_AREA_ORG` (`names_url`) for every code's
   English name, with `sdmx.names` in
   [`pipeline/sdmx.py`](../../pipeline/sdmx.py). The names are a courtesy:
   if this query fails, the rows still stand.
2. It asks for the hierarchy (`url`), as SDMX-ML (XML), and finds the
   `HierarchicalCode` whose id is `FSCAC` (`parse`).
3. Each direct child of that node is one row. The child's id is the
   country's ISO alpha-3 code, taken as given; the OECD gives no ISO
   alpha-2 code, so the run fills it, with the M49 code, from the M49
   list.

No name is matched: the code identifies the country.

## Checks and holds

- **The node must be there.** A hierarchy without `FSCAC` holds the
  source.
- **A wide shrink limit.** `max_shrink` is 25%, against 5% for most
  sources, and the minimum is 30 rows. Neither the code nor `sources.toml`
  gives the reason.
- **Names are not checked.** A failed names query does not hold the
  source; the change shows in the name columns.

Past holds: none so far. No `source-alert` issue has named `oecd`.

## Decisions and caveats

- **The group's label can change without a hold.** If the names query
  fails, the group's name becomes "OECD Fragile Contexts" (the
  classification's name, chosen in this repository) and the country names
  go blank, while the memberships stay as they are. The README says labels
  are kept exactly as the agency publishes them; in this source, this
  fallback is where they would not be.
- **Not the World Bank's list.** The OECD's 61 fragile contexts and the
  World Bank's 24 FCV situations ([`world_bank`](world_bank.md),
  `WB_FCV`) are separate lists: 23 countries are in both, and Ukraine is
  in the World Bank's only.
- **Names are the codelist's**, for example "Lao People’s Democratic
  Republic" with a typographic apostrophe, "Tanzania" and "Venezuela".
  Four differ from the M49 name, and the name check matches all four to
  the right code.

## How to check it by hand

1. Open the hierarchy at the main address above and search for
   `id="FSCAC"`.
2. Count the `HierarchicalCode` elements directly inside it, and note
   their ids.
3. Compare with the rows of `sources/oecd.csv` on the `data` branch (61 on
   the snapshot above), by `country_iso3`.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not yet checked: the site does not answer a program |
| licence or terms for reuse | not yet checked: the site does not answer a program |
| terms of use | not yet checked |
| citation | OECD (2026). HCL_DACRECIPIENTS: Hierarchy codelist for DAC Recipients concept, version 1.7, node FSCAC, Contexts in high and extreme fragility. OECD SDMX API. https://sdmx.oecd.org/dcd-public/rest/hierarchicalcodelist/OECD.DCD.FSD/HCL_DACRECIPIENTS/latest/. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Revision.** Not yet checked: the site does not answer a program. The
  hierarchy read on 19 December 2026 was version 1.7.
- **Terms of use.** Not yet checked: the site does not answer a program.
  The OECD's terms and conditions page,
  <https://www.oecd.org/en/about/terms-conditions.html>, answered HTTP 403
  when read on 19 December 2026.

## Related sources

- [`world_bank`](world_bank.md) `WB_FCV`: the World Bank's list of
  fragility, conflict and violence situations (24), compared above.
- **OECD members** are not in this source. [`world_bank`](world_bank.md)
  (`WB_OED`, 38 countries) and [`unctad`](unctad.md) (`3905`, 45 entries,
  territories included) each restate them.
- **Least developed countries.** The same hierarchy has a node `LDC`,
  which this source does not read; the UN's list is in [`unsd`](unsd.md)
  and [`unctad`](unctad.md).

## History

- Added on 9 December 2026 in the repository's first commits (762bb80),
  before the first pull request.
- PR #1, merged 9 December 2026: the codelist name reader shared with
  [`unicef`](unicef.md), in `pipeline/sdmx.py`.
- PR #39, merged 18 December 2026: `country_id = "ISO3"` declared.
- PR #45, merged 19 December 2026: `read_from = "API (SDMX, XML)"`
  declared.
