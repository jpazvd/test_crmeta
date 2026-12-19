# World Bank Group: member countries of its five institutions (`wbg`)

The World Bank Group's page "Member Countries" lists the member countries
of its five institutions: IBRD, IDA, IFC, MIGA and ICSID. The table carries
the member lists of development banks as each bank publishes them, and no
API gives this one, so the page is read. It shares the agency code
`WORLD_BANK` with [`world_bank`](world_bank.md), which is a different list:
the World Bank's classification of economies.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `wbg` |
| agency | World Bank Group (`WORLD_BANK`, as the column `source_agency` gives it) |
| the agency's page | <https://www.worldbank.org/en/about/leadership/members> |
| contacted by | HTML: web page ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://www.worldbank.org/en/about/leadership/members> |
| other addresses | `m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| agency's country id | name |
| published as | `sources/wbg.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/dev_banks.py`, function `fetch_wbg` |
| tested in | `tests/test_dev_banks.py`, `tests/test_pipeline.py` |
| checks | at least 850 rows; no more than 2% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification, except in `WBG_MEMBERS` (declared in `several_groups`); for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

The page [Member Countries](https://www.worldbank.org/en/about/leadership/members)
(read on 19 December 2026) has one table per institution, listing its
member countries with the date each joined, and states the number of
countries above each table:

| institution | countries the page states | "Last Updated" on the page |
| --- | ---: | --- |
| International Bank for Reconstruction and Development (IBRD) | 189 | 22 July 2026 |
| International Development Association (IDA) | 175 | 18 October 2024 |
| International Finance Corporation (IFC) | 186 | 19 March 2024 |
| Multilateral Investment Guarantee Agency (MIGA) | 182 | 27 October 2023 |
| International Centre for Settlement of Investment Disputes (ICSID) | 159 | 17 August 2026 |

On membership, the page says a country must first join the International
Monetary Fund (IMF) to become a member of IBRD, and that membership of IDA,
IFC and MIGA is conditional on membership of IBRD. It states no condition
for ICSID. It says the Corporate Secretariat Vice Presidency coordinates
the process for new membership and maintains the information on the status
of membership, in tandem with the IMF.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

891 rows: 5 groups in 1 classification, covering 189 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `WBG_MEMBERS` | World Bank Group member countries | 5 | 189 | 891 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `WBG_MEMBERS` | `IBRD` | International Bank for Reconstruction and Development | 189 |
| `WBG_MEMBERS` | `ICSID` | International Centre for Settlement of Investment Disputes (ICSID) | 159 |
| `WBG_MEMBERS` | `IDA` | International Development Association (IDA) | 175 |
| `WBG_MEMBERS` | `IFC` | International Finance Corporation (IFC) | 186 |
| `WBG_MEMBERS` | `MIGA` | Multilateral Investment Guarantee Agency (MIGA) | 182 |
<!-- snapshot: end -->

All five institutions, each as a group of one classification,
`WBG_MEMBERS` ("World Bank Group member countries"). The group code is the
institution's short name (`IBRD`, `IDA`, `IFC`, `MIGA`, `ICSID`), and the
group name is the heading the page gives its table. A country has one row
for each institution it belongs to.

Left out: the date each country joined, which is cut off the name and not
kept. The bank-wide list of institutional shareholders that are not
countries (`NOT_COUNTRIES`: the European Union, the European Investment
Bank, the European Community) would drop any such entry; none is on this
page, since each table's published rows equal the number the page states.

## How it is read

[`pipeline/sources/dev_banks.py`](../../pipeline/sources/dev_banks.py),
function `fetch_wbg`, with `parse_wbg`:

1. It downloads the members page (`url`) and the UN M49 list (`m49_url`).
2. For each institution in `WBG_INSTITUTIONS` it finds the heading on the
   page and the first table after it. Each cell is "country, date joined".
   The date at the end is cut off (`WBG_DATE`, which accepts the page's
   loose forms such as "Sept 23, 2011", "May 21,2022" and "May 14 2016"),
   and the header cell "Country / Date of Membership" is skipped.
3. It reads the number of countries the page states above the table
   (`WBG_STATED`) and refuses the page if the table has a different number
   of entries.
4. `rows_for` drops the declared institutional shareholders and matches
   each name to an ISO alpha-3 code with `names.resolve` in
   [`pipeline/names.py`](../../pipeline/names.py): the M49 names, the
   declared spellings and the declared formal openings.

The page gives names only. Spellings such as "Congo, Democratic Republic
of", "Kyrgyz Republic", "Naoero" and "Kosovo" match through declared
spellings; "Egypt, Arab Republic of" and "Yemen, Republic of" through the
rule for a formal opening after a comma. A name that matches nothing leaves
the country code empty, which fails the checks and holds the source until
a person declares the spelling.

## Checks and holds

- **The stated counts.** Each of the five tables is held to the number the
  page states above it ([`docs/HANDOVER.md`](../HANDOVER.md), rule 8). When
  the source was added, all five matched: 189, 175, 186, 182 and 159
  (PR #4). If the page stops stating a number, that table is read without
  the check.
- **A tight shrink limit.** `max_shrink` is 2%, against 5% for most
  sources, and at least 850 rows are required.
- **Unknown names** hold the source, as above.
- **A missing table.** A heading with no table after it, or an empty
  table, holds the source.

Past holds: none so far. No `source-alert` issue has named `wbg`.

## Decisions and caveats

- **Two World Bank sources.** This source is membership of the five
  institutions, as the World Bank Group lists it on a web page.
  [`world_bank`](world_bank.md) is the World Bank's classification of
  economies (region, income level, lending type, analytical groups), from
  its API. Both carry the `source_agency` `WORLD_BANK`; tell them apart by
  `aggregate_type_id`: `WBG_MEMBERS` here, `WB_*` there.
- **IDA membership is not the IDA lending category.** The `IDA` group lists
  the 175 members of IDA. In [`world_bank`](world_bank.md), 78 economies
  are in the IDA or Blend lending category (`WB_LENDING` `IDX` or `IDB`);
  all 78 are IDA members, and the other 97 IDA members are not in either
  category.
- **Names as the page writes them.** `native_country_name` keeps the
  page's spelling, stray spaces included: "K enya", "Guinea - Bissau",
  "Bahamas , The" (and "Bahamas, The" in another table). The code is
  matched correctly; only the name column shows the page's typing.
- **Kosovo** is listed in all five tables. It has no M49 code, so its
  `country_m49` is empty.

## How to check it by hand

1. Open the [Member Countries](https://www.worldbank.org/en/about/leadership/members)
   page. Above each institution's table it states how many countries it
   lists.
2. Compare each number with the rows of `sources/wbg.csv` on the `data`
   branch whose `native_aggregate_code` is that institution (`IBRD`, `IDA`,
   `IFC`, `MIGA`, `ICSID`); the snapshot above has the counts.
3. To check one country, find it in the table and look for its row by
   `country_iso3`; the name in `native_country_name` is the page's own
   spelling.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not stated by the agency; the page dates each institution's list ("Last Updated") |
| licence or terms for reuse | no licence named; non-commercial use with attribution to the World Bank Group; derivative works and commercial use need its written consent |
| terms of use | <https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets> |
| citation | World Bank Group (2026). Member Countries. https://www.worldbank.org/en/about/leadership/members. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Revision.** The page gives a "Last Updated" date for each institution
  (see above) and no schedule. How often the World Bank Group reviews the
  page is not yet checked.
- **Terms of use.** The address of the World Bank's terms of use for
  datasets, <https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets>,
  served the general "Terms & Conditions" page of the World Bank Group when
  read on 19 December 2026. That page allows non-commercial use of the
  site's materials on condition of proper attribution to the World Bank
  Group, and requires prior written consent for derivative works and
  commercial use. It suggests the wording "The World Bank Group authorizes
  the use of this material subject to the terms and conditions on its
  website".

## Related sources

- [`world_bank`](world_bank.md): the same agency code, a different list.
  All 189 IBRD members are among the API's 217 economies. The other 28 are
  Andorra, Cuba, Liechtenstein, Monaco, the Democratic People's Republic of
  Korea, the West Bank and Gaza, and 22 other areas such as Aruba,
  Greenland and Hong Kong SAR, China; all 28 are "Not classified" for
  lending.
- The other development banks, each read from its own pages and matched by
  name the same way: [`aiib`](aiib.md), [`cdb`](cdb.md), [`ebrd`](ebrd.md),
  [`idb`](idb.md), [`isdb`](isdb.md) and [`ndb`](ndb.md); and the two kept
  by hand, [`adb`](adb.md) and [`afdb`](afdb.md).

## History

- PR #4, merged 9 December 2026: added with six other development banks,
  read from the members page, each table held to the number the page
  states, and names matched by `pipeline/names.py`.
- PR #39, merged 18 December 2026: `country_id = "name"` declared.
- PR #45, merged 19 December 2026: `read_from = "web page (HTML)"`
  declared; spelling rules and declared spellings added to
  `pipeline/names.py`, and every published name checked against the M49
  list.
