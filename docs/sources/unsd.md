# United Nations Statistics Division: SDG, M49 and MDG regions, LDC, LLDC and SIDS (`unsd`)

The United Nations Statistics Division publishes, with the SDG global
database, a tree of geographic areas: the regions of the SDG reports, the
M49 continental regions, the older MDG regions, and the lists of least
developed countries (LDC), landlocked developing countries (LLDC) and small
island developing States (SIDS). The table carries six of its trees because
they are the UN's statistical groupings, published through an API with M49
codes.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `unsd` |
| agency | United Nations Statistics Division (`UNSD`, as the column `source_agency` gives it) |
| the agency's page | <https://unstats.un.org/sdgs/indicators/regional-groups/> |
| contacted by | API: JSON ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://unstats.un.org/sdgs/UNSDGAPIV5/v1/sdg/GeoArea/Tree> |
| other addresses | `m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| agency's country id | M49 |
| published as | `sources/unsd.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/unsd.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | at least 1,500 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; no more than 40 entries that the UN M49 list cannot give an ISO code; each country in one group of each classification, except in `UNSD_LDC`, `UNSD_LLDC`, `UNSD_M49_REGION`, `UNSD_MDG_REGION`, `UNSD_SDG_REGION`, `UNSD_SIDS` (declared in `several_groups`); for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

- **SDG regions.** The page
  [Regional groupings used in the SDG report and database](https://unstats.un.org/sdgs/indicators/regional-groups/)
  (read on 19 December 2026) says the groupings are based on the
  geographic regions of the M49 standard, with some M49 regions combined
  for presentation. It says that using geographic regions is a change from
  the 2016 SDG report and the MDG progress reports, which presented data
  for "developed" and "developing" regions.
- **M49 regions.** The continental regions and sub-regions of the M49
  standard, which the Statistics Division prepares (see [`m49`](m49.md)).
- **MDG regions.** The regions of the earlier MDG progress reports, with
  "Developed regions" and "Developing regions"; the tree keeps them as
  "World (total) by MDG regions".
- **LDC, LLDC and SIDS.** The SDG page calls them "country groups
  requiring special attention" and says the statistical annex and the
  database give data for them where possible. The UNSD pages read do not
  say who designates them; UNCTAD's classifications page says they are as
  defined by UN-OHRLLS, the UN Office of the High Representative for the
  Least Developed Countries, Landlocked Developing Countries and Small
  Island Developing States (see [`unctad`](unctad.md)).

The SDG page says its designations "do not imply the expression of any
opinion whatsoever on the part of the Secretariat of the United Nations".
The tree itself is at
<https://unstats.un.org/sdgs/UNSDGAPIV5/v1/sdg/GeoArea/Tree>.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

1,884 rows: 89 groups in 6 classifications, covering 247 countries and areas. The rows last changed on 2026-12-16.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `UNSD_LDC` | Least Developed Countries (LDC) | 5 | 43 | 86 |
| `UNSD_LLDC` | Land Locked Developing Countries (LLDC) | 5 | 32 | 64 |
| `UNSD_M49_REGION` | World (total) by continental regions | 29 | 247 | 599 |
| `UNSD_MDG_REGION` | World (total) by MDG regions | 15 | 247 | 484 |
| `UNSD_SDG_REGION` | World (total) by SDG regions | 30 | 247 | 545 |
| `UNSD_SIDS` | Small Island Developing States (SIDS) | 5 | 53 | 106 |

<details><summary>Every group (89)</summary>

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `UNSD_LDC` | `199` | Least Developed Countries (LDC) | 43 |
| `UNSD_LDC` | `927` | LDC Africa | 32 |
| `UNSD_LDC` | `928` | LDC Americas | 1 |
| `UNSD_LDC` | `929` | LDC Asia | 7 |
| `UNSD_LDC` | `930` | LDC Oceania | 3 |
| `UNSD_LLDC` | `432` | Land Locked Developing Countries (LLDC) | 32 |
| `UNSD_LLDC` | `923` | LLDC Africa | 16 |
| `UNSD_LLDC` | `924` | LLDC Americas | 2 |
| `UNSD_LLDC` | `925` | LLDC Asia | 12 |
| `UNSD_LLDC` | `926` | LLDC Europe | 2 |
| `UNSD_M49_REGION` | `002` | Africa | 60 |
| `UNSD_M49_REGION` | `005` | South America | 16 |
| `UNSD_M49_REGION` | `009` | Oceania | 29 |
| `UNSD_M49_REGION` | `011` | Western Africa | 17 |
| `UNSD_M49_REGION` | `013` | Central America | 8 |
| `UNSD_M49_REGION` | `014` | Eastern Africa | 22 |
| `UNSD_M49_REGION` | `015` | Northern Africa | 7 |
| `UNSD_M49_REGION` | `017` | Middle Africa | 9 |
| `UNSD_M49_REGION` | `018` | Southern Africa | 5 |
| `UNSD_M49_REGION` | `019` | Americas | 57 |
| `UNSD_M49_REGION` | `021` | Northern America | 5 |
| `UNSD_M49_REGION` | `029` | Caribbean | 28 |
| `UNSD_M49_REGION` | `030` | Eastern Asia | 7 |
| `UNSD_M49_REGION` | `034` | Southern Asia | 9 |
| `UNSD_M49_REGION` | `035` | South-Eastern Asia | 11 |
| `UNSD_M49_REGION` | `039` | Southern Europe | 16 |
| `UNSD_M49_REGION` | `053` | Australia and New Zealand | 6 |
| `UNSD_M49_REGION` | `054` | Melanesia | 5 |
| `UNSD_M49_REGION` | `057` | Micronesia | 8 |
| `UNSD_M49_REGION` | `061` | Polynesia | 10 |
| `UNSD_M49_REGION` | `142` | Asia | 50 |
| `UNSD_M49_REGION` | `143` | Central Asia | 5 |
| `UNSD_M49_REGION` | `145` | Western Asia | 18 |
| `UNSD_M49_REGION` | `150` | Europe | 51 |
| `UNSD_M49_REGION` | `151` | Eastern Europe | 10 |
| `UNSD_M49_REGION` | `154` | Northern Europe | 16 |
| `UNSD_M49_REGION` | `155` | Western Europe | 9 |
| `UNSD_M49_REGION` | `202` | Sub-Saharan Africa | 53 |
| `UNSD_M49_REGION` | `419` | Latin America and the Caribbean | 52 |
| `UNSD_MDG_REGION` | `005` | South America | 16 |
| `UNSD_MDG_REGION` | `013` | Central America | 8 |
| `UNSD_MDG_REGION` | `029` | Caribbean | 28 |
| `UNSD_MDG_REGION` | `034` | Southern Asia | 9 |
| `UNSD_MDG_REGION` | `035` | South-Eastern Asia | 11 |
| `UNSD_MDG_REGION` | `135` | Caucasus and Central Asia | 8 |
| `UNSD_MDG_REGION` | `223` | Eastern Asia (excluding Japan and China) | 3 |
| `UNSD_MDG_REGION` | `419` | Latin America and the Caribbean | 52 |
| `UNSD_MDG_REGION` | `485` | Western Asia (exc. Armenia, Azerbaijan, Cyprus, Israel and Georgia) | 13 |
| `UNSD_MDG_REGION` | `514` | Developed regions (Europe, Cyprus, Israel, Northern America, Japan, Australia & New Zealand) | 65 |
| `UNSD_MDG_REGION` | `515` | Developing regions | 182 |
| `UNSD_MDG_REGION` | `518` | Eastern Asia (excluding Japan) | 6 |
| `UNSD_MDG_REGION` | `543` | Oceania (exc. Australia and New Zealand) | 23 |
| `UNSD_MDG_REGION` | `738` | Sub-Saharan Africa (inc. Sudan) | 54 |
| `UNSD_MDG_REGION` | `746` | Northern Africa (exc. Sudan) | 6 |
| `UNSD_SDG_REGION` | `005` | South America | 16 |
| `UNSD_SDG_REGION` | `009` | Oceania | 29 |
| `UNSD_SDG_REGION` | `011` | Western Africa | 17 |
| `UNSD_SDG_REGION` | `013` | Central America | 8 |
| `UNSD_SDG_REGION` | `014` | Eastern Africa | 22 |
| `UNSD_SDG_REGION` | `015` | Northern Africa | 7 |
| `UNSD_SDG_REGION` | `017` | Middle Africa | 9 |
| `UNSD_SDG_REGION` | `018` | Southern Africa | 5 |
| `UNSD_SDG_REGION` | `021` | Northern America | 5 |
| `UNSD_SDG_REGION` | `029` | Caribbean | 28 |
| `UNSD_SDG_REGION` | `030` | Eastern Asia | 7 |
| `UNSD_SDG_REGION` | `034` | Southern Asia | 9 |
| `UNSD_SDG_REGION` | `035` | South-Eastern Asia | 11 |
| `UNSD_SDG_REGION` | `039` | Southern Europe | 16 |
| `UNSD_SDG_REGION` | `053` | Australia and New Zealand | 6 |
| `UNSD_SDG_REGION` | `054` | Melanesia | 5 |
| `UNSD_SDG_REGION` | `057` | Micronesia | 8 |
| `UNSD_SDG_REGION` | `061` | Polynesia | 10 |
| `UNSD_SDG_REGION` | `062` | Central and Southern Asia | 14 |
| `UNSD_SDG_REGION` | `143` | Central Asia | 5 |
| `UNSD_SDG_REGION` | `145` | Western Asia | 18 |
| `UNSD_SDG_REGION` | `150` | Europe | 51 |
| `UNSD_SDG_REGION` | `151` | Eastern Europe | 10 |
| `UNSD_SDG_REGION` | `154` | Northern Europe | 16 |
| `UNSD_SDG_REGION` | `155` | Western Europe | 9 |
| `UNSD_SDG_REGION` | `202` | Sub-Saharan Africa | 53 |
| `UNSD_SDG_REGION` | `419` | Latin America and the Caribbean | 52 |
| `UNSD_SDG_REGION` | `513` | Europe and Northern America | 56 |
| `UNSD_SDG_REGION` | `747` | Northern Africa and Western Asia | 25 |
| `UNSD_SDG_REGION` | `753` | Eastern and South-Eastern Asia | 18 |
| `UNSD_SIDS` | `722` | Small Island Developing States (SIDS) | 53 |
| `UNSD_SIDS` | `931` | SIDS Africa | 6 |
| `UNSD_SIDS` | `932` | SIDS Americas | 25 |
| `UNSD_SIDS` | `933` | SIDS Asia | 3 |
| `UNSD_SIDS` | `934` | SIDS Oceania | 19 |

</details>
<!-- snapshot: end -->

Six of the tree's seven roots, each as its own classification, named as the
UN names the tree (`TREES` in the code):

| classification | the tree | a country's rows |
| --- | --- | --- |
| `UNSD_SDG_REGION` | World (total) by SDG regions | one per region above it, below the world total |
| `UNSD_M49_REGION` | World (total) by continental regions | one per region above it, below the world total |
| `UNSD_MDG_REGION` | World (total) by MDG regions | one per region above it, below the world total |
| `UNSD_LDC` | Least Developed Countries (LDC) | one for the list, one for its sub-group (Africa, Americas, Asia, Oceania) |
| `UNSD_LLDC` | Land Locked Developing Countries (LLDC) | one for the list, one for its sub-group (Africa, Americas, Asia, Europe) |
| `UNSD_SIDS` | Small Island Developing States (SIDS) | one for the list, one for its sub-group (Africa, Americas, Asia, Oceania) |

So Nigeria has rows for Western Africa (`011`), Sub-Saharan Africa (`202`)
and Africa (`002`) in `UNSD_M49_REGION`. Groups are coded with their M49
number in three digits; the LDC list is `199`, the LLDC list `432`, the
SIDS list `722`.

Left out on purpose:

- the world total at the root of each regional tree, which every country
  is in;
- the seventh tree, "Custom groupings of data providers" (DAC members, WTO
  members, ILO regions and others): the API lists those groups by name
  only, with no member countries;
- areas with no ISO alpha-3 code in the M49 list: former states, parts of
  countries and "other non-specified" areas.

## How it is read

[`pipeline/sources/unsd.py`](../../pipeline/sources/unsd.py), function
`fetch`:

1. It reads the UN M49 list (`m49_url`) and keeps, by M49 code, each entry
   that has an ISO alpha-3 code (`parse_m49`).
2. It reads the geographic-area tree (`url`). `parse` refuses an answer
   that is not a list of roots, or that lacks any of the six trees.
3. It walks each tree down to the nodes of type "Country" and looks each
   up by its M49 code (`geoAreaCode`) in the M49 list, which gives its ISO
   alpha-3 and alpha-2 codes and its English name. A country node the list
   cannot code is counted and not written.
4. Each country gets one row per group above it, as in the table above; a
   repeated row is kept once.

The name in `native_country_name` is the M49 list's English name (the
tree's own only where the list has none), so every name in this source
matches M49.

## Checks and holds

- **The join.** No more than 40 tree areas may lack an ISO code
  (`max_unmapped`); more holds the source (`JoinError`), so a break in the
  join between the two addresses holds the source instead of emptying it.
- **Every tree present.** If any of the six trees is missing, the source
  is held.
- The usual checks: at least 1,500 rows, no more than 5% of the rows lost,
  and no classification or group losing every member.

Past holds: none so far. No `source-alert` issue has named `unsd`.

## Decisions and caveats

- **Classifications named as the UN names its trees** (PR #1), for example
  "World (total) by continental regions" for `UNSD_M49_REGION`.
- **The LDC list in the tree changed on 16 December 2026.** The tree
  stopped listing Lao People's Democratic Republic as an LDC: its two rows,
  in the list and in "LDC Asia", were removed. The M49 overview page,
  <https://unstats.un.org/unsd/methodology/m49/overview/>, still marked it
  as an LDC when read on 19 December 2026, and [`unctad`](unctad.md) and
  [`world_bank`](world_bank.md) still list it.
- **Territories are included** where the tree lists them. The SIDS list
  includes American Samoa, Bonaire, Sint Eustatius and Saba, French
  Polynesia, Guam, New Caledonia, the Northern Mariana Islands, Puerto Rico
  and the United States Virgin Islands.
- **The MDG regions** are carried as the tree still publishes them,
  although the SDG reports use the SDG regions instead.
- **Coverage.** The source covers 247 of the 248 entries of the M49 list;
  Antarctica is in the list and not in the tree.

## How to check it by hand

1. Open the tree at <https://unstats.un.org/sdgs/UNSDGAPIV5/v1/sdg/GeoArea/Tree>.
   Find the root named "Least Developed Countries (LDC)" and count its
   nodes of type "Country".
2. Compare with the rows of `sources/unsd.csv` on the `data` branch whose
   `native_aggregate_code` is `199` (43 on the snapshot above). Do the
   same with `432` for the LLDC and `722` for the SIDS.
3. For a region, pick one from the snapshot (for example `UNSD_SDG_REGION`
   `747`, Northern Africa and Western Asia) and count the countries under
   that node in the tree.
4. The M49 overview page marks LDC, LLDC and SIDS for each country. It is a
   second view, and it can differ from the tree (see above).

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not yet checked |
| licence or terms for reuse | not yet checked: the site does not answer a program |
| terms of use | not yet checked |
| citation | United Nations Statistics Division (2026). SDG Global Database: geographic area tree (GeoArea/Tree). https://unstats.un.org/sdgs/UNSDGAPIV5/v1/sdg/GeoArea/Tree. For the SDG regions: Regional groupings used in the SDG report and database, https://unstats.un.org/sdgs/indicators/regional-groups/. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Revision.** Not yet checked: the pages read give no schedule. The SDG
  regional groupings page links to a note, "Update of the regional
  groupings for the SDG report and database", whose file name gives 2017.
  On the `data` branch, the tree's lists last changed on 16 December 2026.
- **Terms of use.** Not yet checked: the site does not answer a program.
  The United Nations' terms of use page,
  <https://www.un.org/en/about-us/terms-of-use>, answered HTTP 403 when
  read on 19 December 2026, and the UNSD pages read state no terms.

## Related sources

**LDC, LLDC and SIDS across this repository**, counted on the published
files:

| list | `unsd` | [`unctad`](unctad.md) | [`world_bank`](world_bank.md) | [`uis`](uis.md) |
| --- | ---: | ---: | ---: | ---: |
| LDC | 43 (`199`) | 44 (`1610`) | 44 (`WB_LDC`) | not carried |
| LLDC | 32 (`432`) | 32 (`1620`) | not carried | not carried |
| SIDS | 53 (`722`) | 57 (`1640`) | not carried | 47 (`SIDS`) |

- **LDC.** The only difference is Lao People's Democratic Republic: in
  `unctad` and `world_bank`, whose files last changed on 9 December 2026,
  and no longer in `unsd` since 16 December 2026. The sub-groups differ:
  UNSD splits the list by continent; UNCTAD into Africa, Asia, and
  "Islands and Haiti". [`escwa`](escwa.md) also has an LDC subregion of the
  Arab region (six countries), from its Arab Sustainable Development Report
  2024.
- **LLDC.** The same 32 countries in `unsd` and `unctad`.
- **SIDS.** 45 countries and areas are in all three lists. `unsd` and
  `unctad` also list American Samoa, French Polynesia, Guam, New Caledonia,
  the Northern Mariana Islands, Puerto Rico and the United States Virgin
  Islands. Only `unsd` lists Bonaire, Sint Eustatius and Saba. Only
  `unctad` lists Bermuda, Guadeloupe, Martinique and the Turks and Caicos
  Islands. `unctad` and `uis` list the Cayman Islands, and only `uis`
  lists Tokelau. UNCTAD labels its list "(UN-OHRLLS)"; the UIS list is
  UNESCO's.

**Regions.** [`unctad`](unctad.md) says its regions follow M49. They match
`UNSD_M49_REGION` but for two differences: UNCTAD places Cyprus in Europe
and Southern Europe, where M49 has Asia and Western Asia (and the same
holds for UNCTAD's SDG-style groups `5702` and `5705`); and UNCTAD's
Australia and New Zealand has those two countries only, where M49 adds
Christmas Island, Cocos (Keeling) Islands, Heard Island and McDonald
Islands and Norfolk Island. The regions of [`uis`](uis.md),
[`who`](who.md), [`unicef`](unicef.md) and [`world_bank`](world_bank.md)
are those agencies' own.

[`m49`](m49.md) is the same agency's country list, which this source reads
for ISO codes.

## History

- Added on 9 December 2026 in the repository's first commits (762bb80),
  before the first pull request: the SDG regions, the M49 regions and the
  LDC, LLDC and SIDS lists.
- PR #1, merged 9 December 2026: the MDG tree and the sub-groups of the
  LDC, LLDC and SIDS lists added; classifications named as the UN names
  its trees.
- PR #39, merged 18 December 2026: `country_id = "M49"` declared.
- PR #45, merged 19 December 2026: `read_from = "API (JSON)"` declared.
