# World Bank: country classifications and analytical groups (`world_bank`)

The World Bank classifies every economy it covers by region, income level
and lending type, and keeps analytical groups such as fragile and
conflict-affected situations, heavily indebted poor countries and small
states. The table carries these classifications as the World Bank's own
API publishes them, with each economy's code. Membership of the five World
Bank Group institutions is a separate source, [`wbg`](wbg.md).

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `world_bank` |
| agency | World Bank (`WORLD_BANK`, as the column `source_agency` gives it) |
| the agency's page | <https://datahelpdesk.worldbank.org/knowledgebase/articles/906519-world-bank-country-and-lending-groups> |
| contacted by | API: JSON ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://api.worldbank.org/v2/country?format=json&per_page=1000> |
| other addresses | `groups_list_url`: <https://api.worldbank.org/v2/region?format=json&per_page=1000><br>`groups_url`: `https://api.worldbank.org/v2/region/{code}/country?format=json&per_page=1000` (the run fills in the part in braces) |
| groups queried | 31, listed as `groups` in `sources.toml` |
| agency's country id | ISO3 |
| published as | `sources/world_bank.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/world_bank.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | at least 1,500 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook; an answer within 720 seconds, retries included |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

The World Bank's page
[World Bank Country and Lending Groups](https://datahelpdesk.worldbank.org/knowledgebase/articles/906519-world-bank-country-and-lending-groups)
(read on 19 December 2026) sets out three of the classifications:

- **Income level.** Four groups, set by gross national income (GNI) per
  capita, calculated with the World Bank Atlas method. For the 2027 fiscal
  year the page gives the thresholds as: low income, $1,175 or less in
  2025; lower middle income, $1,176 to $4,635; upper middle income, $4,636
  to $14,375; high income, more than $14,375. It notes that Argentina and
  Türkiye remain classified as upper middle income because of the limits
  of the Atlas method for countries with persistent high inflation.
- **Lending type.** Three lending groups: IDA, Blend and IBRD. The page
  [How does the World Bank classify countries?](https://datahelpdesk.worldbank.org/knowledgebase/articles/378834-how-does-the-world-bank-classify-countries)
  (read on 19 December 2026) says IDA countries are those with low per
  capita incomes that cannot borrow from IBRD, and that Blend economies
  qualify for both IDA and IBRD loans.
- **Region.** Seven regions: East Asia and Pacific; Europe and Central
  Asia; Latin America and the Caribbean; Middle East, North Africa,
  Afghanistan and Pakistan; North America; South Asia; Sub-Saharan Africa.
  The page says they include economies at all income levels.

The World Bank decides all three. Its API also gives each economy that is
not high income an **administrative region**, labelled as the region
without its high-income economies ("East Asia & Pacific (excluding high
income)"). And it keeps **analytical groups**, each with a code and a label
and no definition in the API: fragility, conflict and violence (FCV)
situations, heavily indebted poor countries (HIPC), small states, the IFC's
regions, the demographic-dividend groups, and groups that restate other
bodies' lists (the UN's least developed countries, OECD members, the
European Union, the euro area, the Arab World). How each analytical group
is decided is not yet checked: the pages read do not cover them.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

1,703 rows: 52 groups in 35 classifications, covering 217 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `WB_ADMIN_REGION` | Administrative Region | 6 | 131 | 131 |
| `WB_AFE` | Africa Eastern and Southern | 1 | 26 | 26 |
| `WB_AFR` | Africa | 1 | 54 | 54 |
| `WB_AFW` | Africa Western and Central | 1 | 22 | 22 |
| `WB_ARB` | Arab World | 1 | 22 | 22 |
| `WB_CAA` | Sub-Saharan Africa (IFC classification) | 1 | 49 | 49 |
| `WB_CEA` | East Asia and the Pacific (IFC classification) | 1 | 33 | 33 |
| `WB_CEB` | Central Europe and the Baltics | 1 | 11 | 11 |
| `WB_CEU` | Europe and Central Asia (IFC classification) | 1 | 31 | 31 |
| `WB_CLA` | Latin America and the Caribbean (IFC classification) | 1 | 39 | 39 |
| `WB_CME` | Middle East and North Africa (IFC classification) | 1 | 20 | 20 |
| `WB_CSA` | South Asia (IFC classification) | 1 | 6 | 6 |
| `WB_CSS` | Caribbean small states | 1 | 12 | 12 |
| `WB_EAR` | Early-demographic dividend | 1 | 62 | 62 |
| `WB_EMU` | Euro area | 1 | 21 | 21 |
| `WB_EUU` | European Union | 1 | 27 | 27 |
| `WB_FCV` | Fragility, Conflict, and Violence (FCV) situations | 1 | 24 | 24 |
| `WB_HPC` | Heavily indebted poor countries (HIPC) | 1 | 39 | 39 |
| `WB_INCOME` | Income Level | 4 | 217 | 217 |
| `WB_LDC` | Least developed countries: UN classification | 1 | 44 | 44 |
| `WB_LENDING` | Lending Type | 4 | 217 | 217 |
| `WB_LTE` | Late-demographic dividend | 1 | 54 | 54 |
| `WB_MDE` | Middle East (developing only) | 1 | 8 | 8 |
| `WB_NAF` | North Africa | 1 | 5 | 5 |
| `WB_NRS` | Non-resource rich Sub-Saharan Africa countries | 1 | 27 | 27 |
| `WB_OED` | OECD members | 1 | 38 | 38 |
| `WB_OSS` | Other small states | 1 | 17 | 17 |
| `WB_PRE` | Pre-demographic dividend | 1 | 37 | 37 |
| `WB_PSS` | Pacific island small states | 1 | 11 | 11 |
| `WB_PST` | Post-demographic dividend | 1 | 38 | 38 |
| `WB_REG_GLOBAL` | Region | 7 | 217 | 217 |
| `WB_RRS` | Resource rich Sub-Saharan Africa countries | 1 | 11 | 11 |
| `WB_SST` | Small states | 1 | 40 | 40 |
| `WB_SXZ` | Sub-Saharan Africa excluding South Africa | 1 | 47 | 47 |
| `WB_XZN` | Sub-Saharan Africa excluding South Africa and Nigeria | 1 | 46 | 46 |

<details><summary>Every group (52)</summary>

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `WB_ADMIN_REGION` | `EAP` | East Asia & Pacific (excluding high income) | 22 |
| `WB_ADMIN_REGION` | `ECA` | Europe & Central Asia (excluding high income) | 18 |
| `WB_ADMIN_REGION` | `LAC` | Latin America & Caribbean (excluding high income) | 23 |
| `WB_ADMIN_REGION` | `MNA` | Middle East, North Africa, Afghanistan & Pakistan (excluding high income) | 15 |
| `WB_ADMIN_REGION` | `SAS` | South Asia | 6 |
| `WB_ADMIN_REGION` | `SSA` | Sub-Saharan Africa (excluding high income) | 47 |
| `WB_AFE` | `AFE` | Africa Eastern and Southern | 26 |
| `WB_AFR` | `AFR` | Africa | 54 |
| `WB_AFW` | `AFW` | Africa Western and Central | 22 |
| `WB_ARB` | `ARB` | Arab World | 22 |
| `WB_CAA` | `CAA` | Sub-Saharan Africa (IFC classification) | 49 |
| `WB_CEA` | `CEA` | East Asia and the Pacific (IFC classification) | 33 |
| `WB_CEB` | `CEB` | Central Europe and the Baltics | 11 |
| `WB_CEU` | `CEU` | Europe and Central Asia (IFC classification) | 31 |
| `WB_CLA` | `CLA` | Latin America and the Caribbean (IFC classification) | 39 |
| `WB_CME` | `CME` | Middle East and North Africa (IFC classification) | 20 |
| `WB_CSA` | `CSA` | South Asia (IFC classification) | 6 |
| `WB_CSS` | `CSS` | Caribbean small states | 12 |
| `WB_EAR` | `EAR` | Early-demographic dividend | 62 |
| `WB_EMU` | `EMU` | Euro area | 21 |
| `WB_EUU` | `EUU` | European Union | 27 |
| `WB_FCV` | `FCV` | Fragility, Conflict, and Violence (FCV) situations | 24 |
| `WB_HPC` | `HPC` | Heavily indebted poor countries (HIPC) | 39 |
| `WB_INCOME` | `HIC` | High income | 86 |
| `WB_INCOME` | `LIC` | Low income | 25 |
| `WB_INCOME` | `LMC` | Lower middle income | 47 |
| `WB_INCOME` | `UMC` | Upper middle income | 59 |
| `WB_LDC` | `LDC` | Least developed countries: UN classification | 44 |
| `WB_LENDING` | `IBD` | IBRD | 67 |
| `WB_LENDING` | `IDB` | Blend | 19 |
| `WB_LENDING` | `IDX` | IDA | 59 |
| `WB_LENDING` | `LNX` | Not classified | 72 |
| `WB_LTE` | `LTE` | Late-demographic dividend | 54 |
| `WB_MDE` | `MDE` | Middle East (developing only) | 8 |
| `WB_NAF` | `NAF` | North Africa | 5 |
| `WB_NRS` | `NRS` | Non-resource rich Sub-Saharan Africa countries | 27 |
| `WB_OED` | `OED` | OECD members | 38 |
| `WB_OSS` | `OSS` | Other small states | 17 |
| `WB_PRE` | `PRE` | Pre-demographic dividend | 37 |
| `WB_PSS` | `PSS` | Pacific island small states | 11 |
| `WB_PST` | `PST` | Post-demographic dividend | 38 |
| `WB_REG_GLOBAL` | `EAS` | East Asia & Pacific | 37 |
| `WB_REG_GLOBAL` | `ECS` | Europe & Central Asia | 58 |
| `WB_REG_GLOBAL` | `LCN` | Latin America & Caribbean | 42 |
| `WB_REG_GLOBAL` | `MEA` | Middle East, North Africa, Afghanistan & Pakistan | 23 |
| `WB_REG_GLOBAL` | `NAC` | North America | 3 |
| `WB_REG_GLOBAL` | `SAS` | South Asia | 6 |
| `WB_REG_GLOBAL` | `SSF` | Sub-Saharan Africa | 48 |
| `WB_RRS` | `RRS` | Resource rich Sub-Saharan Africa countries | 11 |
| `WB_SST` | `SST` | Small states | 40 |
| `WB_SXZ` | `SXZ` | Sub-Saharan Africa excluding South Africa | 47 |
| `WB_XZN` | `XZN` | Sub-Saharan Africa excluding South Africa and Nigeria | 46 |

</details>
<!-- snapshot: end -->

All four classifications in the country list, and the 31 analytical groups
listed as `groups` in [`sources.toml`](../../sources.toml): every code in
the API's group list except the world total and the regions and
administrative regions already read from the country list. Each analytical
group is its own classification, `WB_<code>`, holding one group: a row
means the economy is in the group, and no row means it is not.

Left out on purpose:

- the World Bank's own aggregates ("World", "Low income" and the like),
  which the country list marks with the region "Aggregates": they are not
  economies;
- the world total in the group list, which every economy is in;
- an administrative region for high-income economies, which have none:
  `WB_ADMIN_REGION` covers 131 of the 217 economies.

The income thresholds, the lending criteria and the definitions of the
analytical groups are not carried: the table holds memberships only.

## How it is read

[`pipeline/sources/world_bank.py`](../../pipeline/sources/world_bank.py),
function `fetch`:

1. It asks the country list (`url`) for up to 1,000 economies on one page.
   `parse` refuses an answer that is not `[metadata, records]` or that runs
   to more than one page, skips every record whose region is "Aggregates",
   and writes one row per economy for each of the four classifications it
   has (`region`, `incomeLevel`, `lendingType`, `adminregion`, declared in
   `CLASSIFICATIONS`).
2. It asks the group list (`groups_list_url`) for every group's label
   (`parse_group_labels`).
3. It asks for the members of each declared group (`groups_url`, one query
   per code), six at a time (`WORKERS`). `parse_group` writes one row per
   member under the classification `WB_<code>`, with the API's label as the
   name of both the classification and the group.

The API identifies each economy by a three-letter code (`id`), its ISO
alpha-3 code, and gives its ISO alpha-2 code (`iso2Code`) and its name.
Both codes are taken as given and no name is matched; the run then stamps
the M49 code from the UN M49 list. Two of the API's codes are not in the
M49 list, Kosovo (`XKX`) and the Channel Islands (`CHI`), so their
`country_m49` is empty.

## Checks and holds

Besides the usual checks (at least 1,500 rows; no more than 5% of the rows
lost; no classification or group losing every member; 720 seconds for the
whole source, retries included):

- **A group with no label or no members is refused** (`parse_group`), and
  so is a country list or group that comes back in more than one page.
- **A group is held on its own.** A group that fails, or answers with
  something refused, is held as `world_bank:WB_<code>`: its last published
  rows stay, it gets its own alert and issue, and the rest of the source
  updates.
- **The group list.** If it fails, the labels last published are used
  (`published_labels`) and the list is held as `world_bank:WB_GROUP_LIST`.
  On a first run, with nothing published, the whole source is held.
- **The whole source is held** if the country list fails, or if more than
  a quarter of the groups fail at once (`MAX_HELD_SHARE`): with 31 groups,
  eight or more.

Past holds:

- Issue #24, opened 17 December 2026, closed 18 December 2026: the whole
  source held when the group list timed out. While it was open, the `MDE`
  group answered HTTP 502 every time on 18 December, and the confirmation
  run that day saw `LDC` time out (PRs #25 and #27). It closed on the first
  run after PR #27, which holds each group on its own.
- Issue #47, opened and closed 19 December 2026: `world_bank:WB_CSA` held
  when its group query timed out. The rest of the source updated, and the
  hold cleared on the next run.

Before the time budget existed, the scheduled runs of 11 and 18 December
2026 were cancelled at the job's 15-minute limit while this source asked
its 33 queries one after another ([`docs/HANDOVER.md`](../HANDOVER.md)).

## Decisions and caveats

- **Every analytical group is a membership indicator** (PR #2): its own
  classification with one group, so it can be turned into a 0/1 column.
  The ids `WB_LENDING`, `WB_ADMIN_REGION` and `WB_<code>` are this
  repository's choice ([`docs/HANDOVER.md`](../HANDOVER.md)).
- **Lending type is not membership.** `WB_LENDING` gives the World Bank's
  lending category ("IBRD", "Blend", "IDA", "Not classified"). Membership
  of IDA and the other institutions is in [`wbg`](wbg.md).
- **Groups that restate other lists** (`WB_LDC` "Least developed
  countries: UN classification", `WB_OED` "OECD members", `WB_EUU`,
  `WB_EMU`) are carried as the World Bank publishes them, under its codes.
  They can differ from the list of the body that owns it; see "Related
  sources".
- **Labels and names are the API's own**, kept as given: "Middle East,
  North Africa, Afghanistan & Pakistan", "Korea, Dem. People's Rep.",
  "Hong Kong SAR, China". The name check finds no name that belongs to
  another country, and one name that the M49 list does not know: "Channel
  Islands".
- **Economies, not only countries.** The 217 economies include areas such
  as Aruba, Greenland, Puerto Rico and the West Bank and Gaza. 28 of them
  are not members of IBRD, and all 28 are "Not classified" for lending.
- **The API is the least steady source** ([`docs/HANDOVER.md`](../HANDOVER.md)):
  it timed out on 17 and 18 December 2026 and answered HTTP 502 for most of
  its groups on the afternoon of 18 December. Its holds clear by
  themselves; if one lasts, check the API before the code.

## How to check it by hand

1. Open <https://api.worldbank.org/v2/country?format=json&per_page=1000>
   in a browser. Leave out the records whose `region` is "Aggregates" and
   count the records by `incomeLevel`. Compare with the rows of
   `sources/world_bank.csv` on the `data` branch whose `aggregate_type_id`
   is `WB_INCOME`, group by group (the snapshot above has the counts).
2. For one analytical group, open
   `https://api.worldbank.org/v2/region/<code>/country?format=json&per_page=1000`
   with the code in place, for example `FCV`, and compare its records with
   the rows whose `aggregate_type_id` is `WB_FCV`.
3. For the income thresholds, and the lists as the World Bank presents
   them to people, use the page
   [World Bank Country and Lending Groups](https://datahelpdesk.worldbank.org/knowledgebase/articles/906519-world-bank-country-and-lending-groups).

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | income groups are assigned on 1 July each year and stay fixed for the fiscal year; lending categories can change at any time; analytical groups not yet checked |
| licence or terms for reuse | CC BY 4.0, the default licence for datasets the World Bank produces (whether the Data Catalog gives the classifications that licence is not yet checked) |
| terms of use | <https://datacatalog.worldbank.org/public-licenses> |
| citation | World Bank (2026). World Bank Country and Lending Groups, fiscal year 2027. https://datahelpdesk.worldbank.org/knowledgebase/articles/906519-world-bank-country-and-lending-groups. Read through the World Bank API, https://api.worldbank.org/v2/country. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Revision.** The page
  [How does the World Bank classify countries?](https://datahelpdesk.worldbank.org/knowledgebase/articles/378834-how-does-the-world-bank-classify-countries)
  (read on 19 December 2026) says economies are assigned to income groups
  on 1 July each year, from the previous calendar year's GNI per capita,
  and that the groups stay fixed for the whole fiscal year even if the
  estimates are revised. It says lending categories can be reassigned at
  any time. How often the analytical groups change is not yet checked.
- **Terms of use.** The World Bank Data Catalog page
  [Data Access And Licensing](https://datacatalog.worldbank.org/public-licenses)
  (read on 19 December 2026) says the Creative Commons Attribution 4.0
  International licence (CC BY 4.0), with additional terms, is the default
  licence for all datasets produced by the World Bank itself, and that
  users must give appropriate credit and indicate any changes. Third-party
  datasets can carry other licences. Which licence the Data Catalog gives
  the country classifications in particular is not yet checked.

## Related sources

- [`wbg`](wbg.md): the same agency code, `WORLD_BANK`, and a different
  list. `wbg` is membership of the five World Bank Group institutions, read
  from a web page and matched by name; this source is the API's
  classification of 217 economies, coded by the API. All 189 IBRD members
  are among the API's economies, and every economy in the IDA or Blend
  lending category is a member of IDA.
- **Least developed countries.** [`unsd`](unsd.md) (`UNSD_LDC`, group
  `199`), [`unctad`](unctad.md) (`UNCTAD_GROUP`, group `1610`) and this
  source (`WB_LDC`) all carry the UN's LDC list. On the published files,
  `unctad` and this source list 44 countries and `unsd` 43: Lao People's
  Democratic Republic left the UNSD tree on 16 December 2026, and the two
  other files last changed on 9 December 2026. The [`unsd`](unsd.md) sheet
  compares the LDC, LLDC and SIDS lists in full.
- **OECD members and the European Union.** `WB_OED` (38) and `WB_EUU` (27)
  list member countries only. [`unctad`](unctad.md) groups `3905` (45) and
  `3412` (33) also list territories as economies of their own: Åland
  Islands, French Guiana, Guadeloupe, Martinique, Mayotte and Réunion, and
  for the OECD also Svalbard and Jan Mayen Islands.
- **Euro area.** `WB_EMU` has 21 countries; [`bis`](bis.md) group `5C` has
  17, without Bulgaria, Croatia, Latvia and Lithuania, which the BIS
  hierarchy places under Emerging Europe.
- **Fragility.** `WB_FCV` (24) and [`oecd`](oecd.md)'s fragile contexts
  (61) are separate lists: 23 of the World Bank's 24 are in the OECD's
  list, and Ukraine is not.
- **Small states.** `WB_SST`, `WB_CSS`, `WB_PSS` and `WB_OSS` are the World
  Bank's own groups, not the small island developing States in
  [`unsd`](unsd.md), [`unctad`](unctad.md) and [`uis`](uis.md).
- [`gavi`](gavi.md): the README's note on Gavi's catalytic phase applies
  Gavi's rule to `WB_INCOME` and `WB_LENDING` in this table.

## History

- Added on 9 December 2026 in the repository's first commits (762bb80),
  before the first pull request: region, income level, lending type and
  administrative region, from the country list.
- PR #1, merged 9 December 2026: the FCV group read as its own
  classification, labelled as the API labels it.
- PR #2, merged 9 December 2026: all 31 analytical groups, each a
  membership indicator `WB_<code>`; a group that answers with no members
  is refused.
- PR #25, merged 18 December 2026: the groups asked for six at a time, and
  a time budget for every source.
- PR #27, merged 18 December 2026: a group held on its own, and the labels
  last published used when the group list fails.
- PR #39, merged 18 December 2026: `country_id = "ISO3"` declared.
- PR #45, merged 19 December 2026: `read_from = "API (JSON)"` declared, and
  every published name checked against the M49 list.
- PR #48, merged 19 December 2026: five attempts per address, and
  `budget_seconds = 600` for this source.
- PR #50, merged 19 December 2026: pauses that double between attempts,
  and the budget raised to 720 seconds.
