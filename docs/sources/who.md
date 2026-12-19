# World Health Organization: WHO regions (`who`)

The six regions of the World Health Organization (WHO), with every country,
territory and area WHO places in one, as WHO's reference data API (xMart
REFMART) gives them. WHO groups its Member States into these regions, each
with a regional office. The table carries the regions under the codes AFR,
AMR, EMR, EUR, SEAR and WPR, so that a country's WHO region sits beside the
other agencies' groupings.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `who` |
| agency | World Health Organization (`WHO`, as the column `source_agency` gives it) |
| the agency's page | <https://www.who.int/about/who-we-are/regional-offices> |
| contacted by | API: JSON ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://xmart-api-public.who.int/REFMART/REF_GROUPS_CURRENT> |
| other addresses | `countries_url`: <https://xmart-api-public.who.int/REFMART/REF_COUNTRY> |
| agency's country id | M49 |
| published as | `sources/who.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/who.py`, function `fetch` |
| tested in | `tests/test_pipeline.py`, `tests/test_who.py` |
| checks | at least 180 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

WHO's page on its regional offices says: "WHO Member States are grouped into
six regions. Each region has a regional office". The six are Africa, the
Americas, South-East Asia, Europe, the Eastern Mediterranean and the Western
Pacific
([Regional offices](https://www.who.int/about/who-we-are/regional-offices),
read on 19 December 2026). The page does not say who decides which region a
Member State belongs to, or on what basis: not yet checked.

WHO also publishes the regions as data, in its reference data API, xMart
REFMART:

- **`REF_GROUPS_CURRENT`**, the table of current groups, holds the groups of
  type `WHO_REGION`: one row per country, territory or area, with its M49
  code. Each region has a numeric code and a legacy code; the legacy codes
  are AFR, AMR, EMR, EUR, SEAR and WPR, the codes the Global Health
  Observatory (GHO) also uses
  ([`pipeline/sources/who.py`](../../pipeline/sources/who.py)). The same
  table repeats other agencies' groupings, such as UNSD's and the World
  Bank's.
- **`REF_COUNTRY`**, the country table, gives each area's ISO codes, its
  English short name and its legal status in WHO.

The regions cover more than the Member States. On 18 December 2026 they
placed 238 countries, territories and areas: the 194 Member States, the
three Associate Members and 41 others (counted on the published files of
this source, [`who_members`](who_members.md) and
[`who_associates`](who_associates.md)).

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

238 rows: 6 groups in 1 classification, covering 238 countries and areas. The rows last changed on 2026-12-18.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `WHO_REG_GLOBAL` | WHO regions | 6 | 238 | 238 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `WHO_REG_GLOBAL` | `AFR` | Africa | 51 |
| `WHO_REG_GLOBAL` | `AMR` | Americas | 54 |
| `WHO_REG_GLOBAL` | `EMR` | Eastern Mediterranean | 22 |
| `WHO_REG_GLOBAL` | `EUR` | Europe | 62 |
| `WHO_REG_GLOBAL` | `SEAR` | South-East Asia | 10 |
| `WHO_REG_GLOBAL` | `WPR` | Western Pacific | 39 |
<!-- snapshot: end -->

The table carries the `WHO_REGION` groups and nothing else from
`REF_GROUPS_CURRENT`. Left out on purpose:

- **Other agencies' groupings in the same table** (UNSD's, the World
  Bank's). Each is read from the agency that defines it
  ([`unsd`](unsd.md), [`world_bank`](world_bank.md)): the table does not copy
  groupings a source happens to repeat (rule 4 in
  [`docs/HANDOVER.md`](../HANDOVER.md)).
- **The regions' numeric codes** (953 to 960 in the reference data). They
  are not used, so that anything matched on AFR or WPR keeps working.
- **Legal status in WHO.** Member States and Associate Members are their own
  sources, [`who_members`](who_members.md) and
  [`who_associates`](who_associates.md).

Of the 238 areas carried, 41 are neither Member States nor Associate
Members: territories and areas such as Aruba, Greenland, Guernsey, Mayotte
and Western Sahara, and also Liechtenstein, the Holy See and the area WHO
names "occupied Palestinian territory, including east Jerusalem".

## How it is read

All of it is read by
[`pipeline/sources/who.py`](../../pipeline/sources/who.py).

1. `fetch` reads two tables of the API with `xmart_records`: the groups
   table (`url`) and the country table (`countries_url`). `xmart_records`
   takes each page's `value` list and follows `@odata.nextLink` until there
   is none. A payload with no `value` list, or next-page links that go round
   in a loop, is refused.
2. `parse_regions` keeps the groups whose `GROUP_TYPE_CODE` is `WHO_REGION`.
   Each becomes one row: the region's `GROUP_LEGACY_CODE` is the group code
   and its `GROUP_NAME` the group name, under the classification
   `WHO_REG_GLOBAL` ("WHO regions").
3. Each area is identified by its M49 code, `GEO_CODE_M49`. Its ISO alpha-3
   and alpha-2 codes and its name (`CODE_ISO_3`, `CODE_ISO_2`,
   `NAME_SHORT_EN`) come from the row of the country table with the same
   M49 code (`GEO_M49_CODE`). Where the country table gives no name, the
   groups table's `GEO_NAME_SHORT` is used.
4. No name is matched: the ISO code is WHO's own, joined on the M49 code,
   and [`pipeline/names.py`](../../pipeline/names.py) is not used. The run
   then stamps `country_m49` from the UN M49 list, as for every source.

## Checks and holds

Besides the checks in the table above:

- a groups table with no `WHO_REGION` groups is refused;
- a region with no legacy code is refused;
- an area with no M49 code is refused;
- an area in two regions is refused, since WHO's regions do not overlap;
- an area whose M49 code is not in the country table gets no ISO code, so
  its row fails the checks and the source is held.

WHO's reference data API states no count, so this list is held by the usual
checks only (rule 8 in [`docs/HANDOVER.md`](../HANDOVER.md)).

**Past holds:** none so far. No `source-alert` issue has been opened for
`who`.

## Decisions and caveats

- **The source moved on 18 December 2026.** Until then the regions came from
  the GHO's country dimension
  (`https://ghoapi.azureedge.net/api/DIMENSION/COUNTRY/DimensionValues`).
  The reference data is the same API that gives WHO membership. The two
  agreed on all 227 areas published before the move, Indonesia in the
  Western Pacific (`WPR`) included; the reference data placed 11 more:
  Christmas Island, Cocos (Keeling) Islands, Guernsey, the Holy See, Jersey,
  Norfolk Island, Pitcairn, Saint Barthélemy, Saint Martin (French part),
  Svalbard and Jan Mayen, and Western Sahara (pull request #33).
- **The regions keep their legacy codes**, AFR to WPR, not the numeric
  codes the reference data now gives as current. A region that comes with no
  legacy code holds the source rather than being given one.
- **Territories are in the regions.** To keep the Member States only, join
  this table with [`who_members`](who_members.md) on `country_iso3`.
- **Names follow WHO's reference spelling**, which can differ from the M49
  list: "Naoero" for Nauru (`NRU`), "occupied Palestinian territory,
  including east Jerusalem" (`PSE`, "State of Palestine" in M49), "Svalbard
  and Jan Mayen" and "Wallis and Futuna" (M49 adds "Islands" to both). The
  daily name check counts each as another spelling of the same code. Six
  names changed with the move, for example "Cote d'Ivoire" to
  "Côte d’Ivoire" and "Virgin Islands (USA)" to "United States Virgin
  Islands" (pull request #33).
- **Every row has an ISO alpha-2 code and an M49 code** in the published
  file.

## How to check it by hand

1. Open <https://xmart-api-public.who.int/REFMART/REF_GROUPS_CURRENT> in a
   browser. It answers in JSON, a page at a time: the records are in
   `value`, and `@odata.nextLink`, where present, is the next page.
2. Keep the records whose `GROUP_TYPE_CODE` is `WHO_REGION` and count them by
   `GROUP_LEGACY_CODE`. Compare with the snapshot above.
3. Compare with the published rows,
   <https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/who.csv>,
   counted by `native_aggregate_code`.
4. For a single area, take its `GEO_CODE_M49` from the groups table, find
   the same code in `GEO_M49_CODE` in
   <https://xmart-api-public.who.int/REFMART/REF_COUNTRY>, and check that its
   `CODE_ISO_3` is the row's `country_iso3`.
5. The six region names can be checked against WHO's
   [regional offices page](https://www.who.int/about/who-we-are/regional-offices).

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not stated by the agency |
| licence or terms for reuse | no licence named; WHO's terms for its datasets allow use with attribution to WHO, need WHO's written authorization for any alteration, and exclude use promoting a commercial enterprise (whether they cover xMart REFMART is not yet checked) |
| terms of use | <https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions> |
| citation | WHO, WHO regions (reference data, table REF_GROUPS_CURRENT, groups of type WHO_REGION), 2026. https://xmart-api-public.who.int/REFMART/REF_GROUPS_CURRENT. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

**Update cycle.** WHO's regional offices page does not say how often the
regions change: not yet checked. The groups table holds the current groups,
and the pipeline reads it every day.

**Terms of use.** WHO's
[terms and conditions for its datasets](https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions)
(read on 19 December 2026) grant "the royalty-free, worldwide, non-exclusive
right to use, reproduce, extract, download" the datasets, on conditions:
users must "appropriately acknowledge and provide attribution to WHO"; "any
other alteration or modification of the Datasets" needs "prior written
authorization of WHO"; the datasets "shall not be used for or in conjunction
with the promotion of a commercial enterprise"; WHO's name and emblem are not
to be used; and no one may "state or imply that WHO endorses the manner or
purpose of your use". The page names no licence such as Creative Commons,
and does not name the reference data API: whether these terms cover xMart
REFMART is not yet checked. WHO's
[copyright page](https://www.who.int/about/policies/publishing/copyright)
(read on 19 December 2026) says WHO publications are generally under the
CC BY-NC-SA 3.0 IGO licence.

**Citation.** WHO's terms ask for "WHO, title of dataset, year, date of
access, acknowledgement of the country or countries"; the record's citation
follows that form. Add the date of access when citing.

## Related sources

- [`who_members`](who_members.md) and [`who_associates`](who_associates.md):
  the same API's country table, read for legal status in WHO. Every Member
  State and every Associate Member has a region here; the other 41 areas
  here are neither.
- [`gavi_partners`](gavi_partners.md): Gavi lists its partner countries under
  six regions with WHO's region names. On 19 December 2026 each of its 77
  countries was under the region this table gives it.
- [`wmr`](wmr.md): the World malaria report's Annex 3A lists the endemic
  countries and areas under WHO region headings. That source does not carry
  the region; this one does, for all 80 of them.
- [`unsd`](unsd.md): the UN's geographic (M49) and SDG regions, a different
  division of the world, which WHO's groups table also repeats.

## History

- Commit `762bb80`, 9 December 2026, to `main` before the first pull
  request: added, read from the GHO's country dimension.
- PR #1, merged 9 December 2026: every row stamped with its M49 code from the
  UN M49 list, as for every source.
- PR #33, merged 18 December 2026: read from WHO's reference data API
  (`REF_GROUPS_CURRENT` and `REF_COUNTRY`); 11 areas added, 238 in all; six
  names changed to WHO's reference spelling; the legacy codes kept.
