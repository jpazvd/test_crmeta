# Bank for International Settlements: country groups of its international banking statistics (`bis`)

The Bank for International Settlements (BIS) groups the countries of its
international banking statistics into advanced economies, emerging market
and developing economies, offshore centres, and regions beneath them, and
publishes the grouping as an SDMX hierarchy. The table carries it because
it is the BIS's own grouping, published through its API with ISO codes.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `bis` |
| agency | Bank for International Settlements (`BIS`, as the column `source_agency` gives it) |
| the agency's page | <https://www.bis.org/statistics/about_banking_stats.htm> |
| contacted by | API: SDMX, as JSON ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://stats.bis.org/api/v2/structure/hierarchicalcodelist/BIS/WS_BS_CTPY_COUNTRY_HIERARCHY_COUNTRY/+> |
| other addresses | `labels_url`: <https://stats.bis.org/api/v2/structure/codelist/BIS/CL_BIS_IF_REF_AREA/+?detail=full><br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| agency's country id | ISO2 |
| published as | `sources/bis.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/bis.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | at least 300 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; no more than 60 entries that the UN M49 list cannot give an ISO code; each country in one group of each classification, except in `BIS_COUNTRY_GROUP` (declared in `several_groups`); for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

The BIS publishes the groups as the hierarchical codelist
`WS_BS_CTPY_COUNTRY_HIERARCHY_COUNTRY`, named "IBFS_COUNTRY", version 1.0,
at the main address above (read on 19 December 2026). Under the totals
"All countries" (`5J`) and "Non-residents/Cross-border" (`5Z`) it places:

- the advanced economies (`5R`), with Advanced Europe (`5K`), which holds
  the euro area (`5C`), and Other advanced (`4L`);
- the offshore centres (`1N`), split into Caribbean (`1O`), Asian (`1P`),
  European (`1R`) and other (`1T`) offshore centres;
- the emerging market and developing economies (`4T`), split into
  Emerging Europe (`3C`), Emerging Latin America and Caribbean (`4U`),
  Emerging Africa and Middle East (`4W`), and Emerging Asia and Pacific
  (`4Y`).

The hierarchy gives codes only; the names come from the BIS codelist
`CL_BIS_IF_REF_AREA` (`labels_url`).

The BIS page [About BIS international banking statistics](https://www.bis.org/statistics/about_banking_stats.htm)
(read on 19 December 2026) says the statistics are compiled in cooperation
with central banks and other national authorities: the locational banking
statistics give the geographical and currency composition of banks' assets
and liabilities, and the consolidated banking statistics measure banks'
country risk exposures. It does not describe the country groups or say who
decides them. The BIS document that defines the groups is not yet checked.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

447 rows: 14 groups in 1 classification, covering 215 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `BIS_COUNTRY_GROUP` | BIS country groups (international banking statistics) | 14 | 215 | 447 |

<details><summary>Every group (14)</summary>

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `BIS_COUNTRY_GROUP` | `1N` | Offshore centres | 21 |
| `BIS_COUNTRY_GROUP` | `1O` | Caribbean offshore | 9 |
| `BIS_COUNTRY_GROUP` | `1P` | Asian offshore | 3 |
| `BIS_COUNTRY_GROUP` | `1R` | European offshore | 4 |
| `BIS_COUNTRY_GROUP` | `1T` | Other offshore | 5 |
| `BIS_COUNTRY_GROUP` | `3C` | Emerging Europe | 18 |
| `BIS_COUNTRY_GROUP` | `4L` | Other advanced | 5 |
| `BIS_COUNTRY_GROUP` | `4T` | Emerging market and developing economies | 159 |
| `BIS_COUNTRY_GROUP` | `4U` | Emerging Latin America and Caribbean | 31 |
| `BIS_COUNTRY_GROUP` | `4W` | Emerging Africa and Middle East | 67 |
| `BIS_COUNTRY_GROUP` | `4Y` | Emerging Asia and Pacific | 43 |
| `BIS_COUNTRY_GROUP` | `5C` | Euro area | 17 |
| `BIS_COUNTRY_GROUP` | `5K` | Advanced Europe | 30 |
| `BIS_COUNTRY_GROUP` | `5R` | Advanced economies | 35 |

</details>
<!-- snapshot: end -->

All 14 groups below the two totals, as one classification,
`BIS_COUNTRY_GROUP` ("BIS country groups (international banking
statistics)"), with the BIS's codes and names. A country belongs to every
group above it, so it has one row per level: Germany has rows for the euro
area, Advanced Europe and the advanced economies.

Left out on purpose:

- the two totals, `5J` and `5Z` (`TOTALS`), which every country sits
  under;
- entries that are not countries, such as international organisations,
  residual areas and former states: any entry whose code is not the ISO
  alpha-2 code of an entry in the M49 list.

## How it is read

[`pipeline/sources/bis.py`](../../pipeline/sources/bis.py), function
`fetch`:

1. It asks the BIS codelist (`labels_url`) for every code's English name
   (`parse_labels`), and reads the UN M49 list (`m49_url`), indexed by ISO
   alpha-2 code (`iso2_to_country`). Both BIS queries ask for SDMX
   structures as JSON.
2. It asks for the hierarchy (`url`) and walks it (`parse`): a node with
   children is a group, and a node without children is an entry. Each
   node's code is taken from its URN (`code_of`).
3. An entry is a country when its code is an ISO alpha-2 code in the M49
   list. It then gets one row for each group above it, with the ISO
   alpha-3 code from the list and the BIS codelist's name ("The Bahamas",
   "Hong Kong SAR", "Türkiye").

No name is matched: the ISO alpha-2 code identifies the country.

## Checks and holds

- **The join.** No more than 60 entries may lack an ISO code
  (`max_unmapped`); more holds the source (`JoinError`).
- **A group without a name.** A group the codelist does not name gets no
  invented name: its rows carry an empty label, which fails the checks and
  holds the source.
- **No hierarchy** in the answer holds the source.
- The usual checks: at least 300 rows, no more than 5% of the rows lost,
  and no group losing every member.

Past holds: none so far. No `source-alert` issue has named `bis`.

## Decisions and caveats

- **The BIS's composition, not another body's.** The euro area (`5C`) has
  17 countries; Bulgaria, Croatia, Latvia and Lithuania sit under Emerging
  Europe (`3C`) and the emerging market and developing economies (`4T`).
  The euro area in [`world_bank`](world_bank.md), `WB_EMU`, has 21. Why
  the BIS hierarchy keeps 17 is not yet checked.
- **Offshore centres are a group of their own.** The 21 offshore centres
  (`1N`), such as Bahrain, Hong Kong SAR, Panama and Singapore, are in
  neither the advanced economies nor the emerging market and developing
  economies.
- **Territories and areas.** The 215 entries include areas such as Aruba,
  Guernsey, Jersey and the Faroe Islands. 33 entries of the M49 list do not
  appear, among them Antigua and Barbuda, Saint Kitts and Nevis, Puerto
  Rico and Guam; whether the hierarchy lists them under a code that does
  not match is not yet checked.
- **Names are the BIS's own.** 28 differ from the M49 name ("Russia", "The
  Bahamas"), and the name check matches all of them to the right code.

## How to check it by hand

1. Open the hierarchy at the main address above, and the codelist at
   `labels_url` for the names.
2. Pick one group, say `1N` (Offshore centres), and list the codes beneath
   it, following its sub-groups down to the entries.
3. Compare with the rows of `sources/bis.csv` on the `data` branch whose
   `native_aggregate_code` is `1N` (21 on the snapshot above), by ISO
   alpha-2 code (`country_iso2`).

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not yet checked |
| licence or terms for reuse | no licence named; use is unrestricted on conditions, chiefly that the BIS is cited as the source and that a commercial product adds no charge for them |
| terms of use | <https://data.bis.org/help/legal> |
| citation | Bank for International Settlements (2026). IBFS_COUNTRY hierarchical codelist (WS_BS_CTPY_COUNTRY_HIERARCHY_COUNTRY), version 1.0, BIS SDMX API. https://stats.bis.org/api/v2/structure/hierarchicalcodelist/BIS/WS_BS_CTPY_COUNTRY_HIERARCHY_COUNTRY/+. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Revision.** Not yet checked: the page read does not say how often the
  groups change. It links to the BIS release calendar,
  <https://data.bis.org/release-calendar>.
- **Terms of use.** The BIS
  [Terms of permitted use of BIS statistics](https://data.bis.org/help/legal)
  (read on 19 December 2026) say use of the statistics is unrestricted
  provided that: the BIS is cited as the source when they are reproduced;
  a translation says it is not an official BIS translation; the use is not
  misleading, for example by implying endorsement by or affiliation with
  the BIS; their inclusion in a commercial product adds no charge for
  users; and nothing in them is taken as investment advice. The page says
  no other use is permissible, and names no licence.

## Related sources

- **Euro area.** [`world_bank`](world_bank.md) `WB_EMU` (21 countries)
  against `5C` here (17).
- **Advanced and developed.** All 35 of the BIS's advanced economies
  (`5R`) are among [`unctad`](unctad.md)'s 67 developed economies (`1500`);
  UNCTAD's also include, for example, Bulgaria, Israel, Poland, the
  Republic of Korea, the Russian Federation and Ukraine. The MDG
  "Developed regions" in [`unsd`](unsd.md) (`514`) are a third split.
- **Regions.** The BIS's regions (`3C`, `4U`, `4W`, `4Y`) group emerging
  market and developing economies only, and are not the M49 regions of
  [`unsd`](unsd.md).

## History

- PR #2, merged 9 December 2026: added, with UNCTAD and the World Bank's
  analytical groups: 14 groups, 447 rows.
- PR #39, merged 18 December 2026: `country_id = "ISO2"` declared.
- PR #45, merged 19 December 2026: `read_from = "API (SDMX, JSON)"`
  declared.
