# United Nations Conference on Trade and Development: groups of economies in UNCTADstat (`unctad`)

UNCTAD publishes, with its statistics, one file that lists every economy in
each of its groups: developing and developed economies and their regions,
the M49 regions, LDCs, LLDCs and SIDS, and the members of bodies it reports
on, such as the OECD, the G20, the G-77, the European Union, BRICS and
MERCOSUR. The table carries all 78 groups because the file is UNCTAD's own
published list, coded by M49 number.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `unctad` |
| agency | United Nations Conference on Trade and Development (`UNCTAD`, as the column `source_agency` gives it) |
| the agency's page | <https://unctadstat.unctad.org/EN/Classifications.html> |
| contacted by | other: CSV file ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://unctadstat.unctad.org/EN/Classifications/Dim_Countries_Hierarchy_UnctadStat_All_Flat.csv> |
| other addresses | `m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| agency's country id | M49 |
| published as | `sources/unctad.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/unctad.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | at least 2,500 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; no more than 60 entries that the UN M49 list cannot give an ISO code; each country in one group of each classification, except in `UNCTAD_GROUP` (declared in `several_groups`); for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

UNCTAD's [Classifications](https://unctadstat.unctad.org/EN/Classifications.html)
page (read on 19 December 2026) says economies are grouped by geographic
location, development status, and economic and institutional criteria:

- **Regions** follow the M49 standard of UNSD: the five M49 regions and
  their subregions.
- **Development status.** Every economy is either developing (`1400`) or
  developed (`1500`). The page says this follows the distinction between
  developed and developing regions that UNSD maintains, and that being
  part of either is through the sovereign decision of a state.
- **LDCs, LLDCs and SIDS**, as defined by UN-OHRLLS, the UN Office of the
  High Representative for the Least Developed Countries, Landlocked
  Developing Countries and Small Island Developing States.
- **Membership groups**, defined by institutionalised membership, often
  grounded on a treaty or an association agreement.

The file this source reads,
<https://unctadstat.unctad.org/EN/Classifications/Dim_Countries_Hierarchy_UnctadStat_All_Flat.csv>,
gives every group and each of its members as a pair of a parent and a
child, each with a code and a label.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

3,019 rows: 78 groups in 1 classification, covering 248 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `UNCTAD_GROUP` | UNCTADstat economic, regional and membership groups | 78 | 248 | 3019 |

<details><summary>Every group (78)</summary>

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `UNCTAD_GROUP` | `1400` | Developing economies | 180 |
| `UNCTAD_GROUP` | `1410` | Developing economies: Africa | 60 |
| `UNCTAD_GROUP` | `1411` | Developing economies: Northern Africa | 7 |
| `UNCTAD_GROUP` | `1412` | Developing economies: Sub-Saharan Africa | 53 |
| `UNCTAD_GROUP` | `1420` | Developing economies: Americas | 52 |
| `UNCTAD_GROUP` | `1430` | Developing economies: Asia | 46 |
| `UNCTAD_GROUP` | `1431` | Developing economies: Central Asia | 5 |
| `UNCTAD_GROUP` | `1432` | Developing economies: Southern Asia | 9 |
| `UNCTAD_GROUP` | `1433` | Developing economies: Eastern Asia | 5 |
| `UNCTAD_GROUP` | `1434` | Developing economies: Western Asia | 16 |
| `UNCTAD_GROUP` | `1435` | Developing economies: South-eastern Asia | 11 |
| `UNCTAD_GROUP` | `1450` | Developing economies: Oceania | 22 |
| `UNCTAD_GROUP` | `1460` | Developing economies: Asia and Oceania | 68 |
| `UNCTAD_GROUP` | `1500` | Developed economies | 67 |
| `UNCTAD_GROUP` | `1520` | Developed economies: Americas | 5 |
| `UNCTAD_GROUP` | `1530` | Developed economies: Asia | 3 |
| `UNCTAD_GROUP` | `1540` | Developed economies: Europe | 52 |
| `UNCTAD_GROUP` | `1550` | Developed economies: Oceania | 7 |
| `UNCTAD_GROUP` | `1560` | Developed economies: Asia and Oceania | 10 |
| `UNCTAD_GROUP` | `1600` | Developing economies excluding China | 179 |
| `UNCTAD_GROUP` | `1601` | Developing economies excluding LDCs | 136 |
| `UNCTAD_GROUP` | `1610` | LDCs (Least developed countries) | 44 |
| `UNCTAD_GROUP` | `1612` | LDCs: Asia | 7 |
| `UNCTAD_GROUP` | `1614` | LDCs: Africa | 31 |
| `UNCTAD_GROUP` | `1615` | LDCs: Islands and Haiti | 6 |
| `UNCTAD_GROUP` | `1620` | LLDCs (Landlocked developing countries) | 32 |
| `UNCTAD_GROUP` | `1640` | SIDS (Small island developing States) (UN-OHRLLS) | 57 |
| `UNCTAD_GROUP` | `1641` | SIDS: Atlantic and Indian Ocean | 9 |
| `UNCTAD_GROUP` | `1642` | SIDS: Caribbean | 28 |
| `UNCTAD_GROUP` | `1643` | SIDS: Pacific | 20 |
| `UNCTAD_GROUP` | `2711` | BRICS | 10 |
| `UNCTAD_GROUP` | `3380` | CBD (Convention on Biological Diversity) | 202 |
| `UNCTAD_GROUP` | `3381` | CITES (Convention on International Trade in Endangered Species of Wild Fauna and Flora) | 193 |
| `UNCTAD_GROUP` | `3382` | Nagoya Protocol on Access and Benefit Sharing | 149 |
| `UNCTAD_GROUP` | `3383` | LMMC (Like-Minded Megadiverse Countries) | 20 |
| `UNCTAD_GROUP` | `3384` | BioTrade countries | 76 |
| `UNCTAD_GROUP` | `3412` | European Union (2020 …) | 33 |
| `UNCTAD_GROUP` | `3905` | OECD (Organisation for Economic Cooperation and Development) | 45 |
| `UNCTAD_GROUP` | `3910` | GSTP (Global System of Trade Preferences) participants | 43 |
| `UNCTAD_GROUP` | `3911` | GSTP Sao Paulo Round signatories | 11 |
| `UNCTAD_GROUP` | `3912` | GSTP Sao Paulo Round ratifying participants | 3 |
| `UNCTAD_GROUP` | `3913` | MERCOSUR (Southern Common Market) | 4 |
| `UNCTAD_GROUP` | `3916` | G20 (Group of Twenty) | 19 |
| `UNCTAD_GROUP` | `3919` | G-77 (Group of 77) | 134 |
| `UNCTAD_GROUP` | `5100` | Africa | 60 |
| `UNCTAD_GROUP` | `5110` | Northern Africa | 7 |
| `UNCTAD_GROUP` | `5120` | Sub-Saharan Africa | 53 |
| `UNCTAD_GROUP` | `5121` | Eastern Africa | 22 |
| `UNCTAD_GROUP` | `5122` | Middle Africa | 9 |
| `UNCTAD_GROUP` | `5123` | Southern Africa | 5 |
| `UNCTAD_GROUP` | `5124` | Western Africa | 17 |
| `UNCTAD_GROUP` | `5200` | Americas | 57 |
| `UNCTAD_GROUP` | `5210` | Northern America | 5 |
| `UNCTAD_GROUP` | `5220` | Latin America and the Caribbean | 52 |
| `UNCTAD_GROUP` | `5221` | Caribbean | 28 |
| `UNCTAD_GROUP` | `5222` | Central America | 8 |
| `UNCTAD_GROUP` | `5223` | South America | 16 |
| `UNCTAD_GROUP` | `5300` | Asia | 49 |
| `UNCTAD_GROUP` | `5310` | Central Asia | 5 |
| `UNCTAD_GROUP` | `5320` | Southern Asia | 9 |
| `UNCTAD_GROUP` | `5330` | Eastern Asia | 7 |
| `UNCTAD_GROUP` | `5340` | Western Asia | 17 |
| `UNCTAD_GROUP` | `5350` | South-eastern Asia | 11 |
| `UNCTAD_GROUP` | `5400` | Europe | 52 |
| `UNCTAD_GROUP` | `5410` | Eastern Europe | 10 |
| `UNCTAD_GROUP` | `5420` | Northern Europe | 16 |
| `UNCTAD_GROUP` | `5430` | Southern Europe | 17 |
| `UNCTAD_GROUP` | `5440` | Western Europe | 9 |
| `UNCTAD_GROUP` | `5500` | Oceania | 29 |
| `UNCTAD_GROUP` | `5510` | Oceania excluding Australia and New Zealand | 27 |
| `UNCTAD_GROUP` | `5520` | Australia and New Zealand | 2 |
| `UNCTAD_GROUP` | `5600` | Asia and Oceania | 78 |
| `UNCTAD_GROUP` | `5702` | Northern America and Europe | 57 |
| `UNCTAD_GROUP` | `5703` | Central and Southern Asia | 14 |
| `UNCTAD_GROUP` | `5704` | Eastern and South-Eastern Asia | 18 |
| `UNCTAD_GROUP` | `5705` | Western Asia and Northern Africa | 24 |
| `UNCTAD_GROUP` | `5706` | Europe, Northern America, Australia and New Zealand | 59 |
| `UNCTAD_GROUP` | `5900` | Other territories | 1 |

</details>
<!-- snapshot: end -->

All 78 groups in the file, as one classification, `UNCTAD_GROUP`
("UNCTADstat economic, regional and membership groups"), each with
UNCTAD's four-digit code and its label. Groups such as the G20 (`3916`)
are membership indicators: pick one by `native_aggregate_code`. The
snapshot above lists every group with its code.

Left out on purpose:

- the group "World" (`0000`), the total every economy is in;
- members with no ISO alpha-3 code in the M49 list, such as residuals
  ("World n.e.s.") and former states.

The 78 groups cover all 248 entries of the M49 list. Antarctica is in
neither development group; the file lists it under "Other territories"
(`5900`).

## How it is read

[`pipeline/sources/unctad.py`](../../pipeline/sources/unctad.py), function
`fetch`:

1. It downloads the file (`url`) and the UN M49 list (`m49_url`).
2. `decode` reads the file as UTF-8 and falls back to Windows-1252, the
   encoding the file has been served in.
3. `parse` refuses a file without the columns `Parent_Code`,
   `Parent_Label`, `Child_Code` and `Child_Label`. Each line is one group
   (the parent) and one member (the child).
4. The member's M49 code (`Child_Code`) is looked up in the M49 list
   (`m49_to_country`) for its ISO alpha-3 and alpha-2 codes. A member the
   list cannot code is counted and not written.
5. It writes one row per group and member; a pair given twice is kept
   once. The member's name is UNCTAD's (`Child_Label`), for example "Dem.
   Rep. of the Congo" and "China, Hong Kong SAR".

No name is matched: the M49 code identifies the economy.

## Checks and holds

- **The join.** No more than 60 members may lack an ISO code
  (`max_unmapped`); more holds the source (`JoinError`).
- **The columns.** A file without the four columns holds the source.
- The usual checks: at least 2,500 rows, no more than 5% of the rows lost,
  and no group losing every member.

Past holds: none so far. No `source-alert` issue has named `unctad`.

## Decisions and caveats

- **One classification for all 78 groups** (PR #2). Development status,
  regions, the three UN lists and the memberships are told apart by their
  code and label, not by classification.
- **Territories as economies of their own** (PR #2). UNCTAD lists
  territories separately, so its OECD (`3905`, 45 entries) and European
  Union (`3412`, 33) groups have more entries than the organisations have
  member States: both add Åland Islands, French Guiana, Guadeloupe,
  Martinique, Mayotte and Réunion, and the OECD group also Svalbard and Jan
  Mayen Islands.
- **Cyprus** is in Europe and Southern Europe here; the M49 regions in
  [`unsd`](unsd.md) put it in Asia and Western Asia.
- **Development status is UNCTAD's own.** "Developed economies" (`1500`)
  has 67 entries; UNSD's MDG "Developed regions" (`514`) has 65, without
  the Republic of Korea and the United States Minor Outlying Islands.
- **Labels kept as published**, including "European Union (2020 …)", with
  its ellipsis, and "SIDS (Small island developing States) (UN-OHRLLS)".
- **Names.** Seven of UNCTAD's names differ from the M49 name ("Dem. Rep.
  of the Congo", "Lao People's Dem. Rep."); the name check matches all of
  them to the right code.

## How to check it by hand

1. Download
   <https://unctadstat.unctad.org/EN/Classifications/Dim_Countries_Hierarchy_UnctadStat_All_Flat.csv>
   and open it in a spreadsheet with every column read as text, so codes
   keep their leading zeros.
2. Filter `Parent_Code` to one group, say `1610` (LDCs), and count the
   lines.
3. Compare with the rows of `sources/unctad.csv` on the `data` branch
   whose `native_aggregate_code` is `1610` (44 on the snapshot above). Any
   difference should be a member with no ISO code in the M49 list.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | once a year ("UNCTAD Data Hub Classification is updated once a year") |
| licence or terms for reuse | CC BY 3.0 IGO: data and metadata may be copied and distributed if the source is credited |
| terms of use | <https://unctadstat.unctad.org/EN/About.html> |
| citation | United Nations Trade and Development (UNCTAD) (2026). UNCTAD Data Hub: Classifications, file Dim_Countries_Hierarchy_UnctadStat_All_Flat.csv. https://unctadstat.unctad.org/EN/Classifications.html. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Revision.** The Classifications page says: "UNCTAD Data Hub
  Classification is updated once a year."
- **Terms of use.** The [About](https://unctadstat.unctad.org/EN/About.html)
  page (read on 19 December 2026) says all materials on the website are
  under the Creative Commons Attribution 3.0 IGO licence, and that data and
  metadata may be copied, duplicated and further distributed provided the
  source is credited, naming the "United Nations Trade and Development Data
  Hub".

## Related sources

- **LDC, LLDC and SIDS** are also in [`unsd`](unsd.md), and in
  [`world_bank`](world_bank.md) (LDC) and [`uis`](uis.md) (SIDS). The
  [`unsd`](unsd.md) sheet compares them in full. In short: this source's
  LDCs (44) include Lao People's Democratic Republic, which the UNSD tree
  dropped on 16 December 2026; its LLDCs match UNSD's 32; and its SIDS (57)
  are the widest list, with four entries no other source has (Bermuda,
  Guadeloupe, Martinique, the Turks and Caicos Islands).
- **Regions.** The `5xxx` groups match the M49 regions of
  [`unsd`](unsd.md) but for Cyprus and Australia and New Zealand (the
  [`unsd`](unsd.md) sheet has the detail).
- **OECD and European Union.** [`world_bank`](world_bank.md) lists their
  member countries only (`WB_OED` 38, `WB_EUU` 27).
- **Developed and advanced.** [`bis`](bis.md)'s advanced economies (`5R`,
  35) are all in UNCTAD's developed economies; UNCTAD's 67 also include,
  for example, Bulgaria, Israel, Poland, the Republic of Korea, the Russian
  Federation and Ukraine.
- The G20, G-77, BRICS, MERCOSUR, the GSTP groups and the biodiversity
  groups (CBD, CITES, the Nagoya Protocol, LMMC, BioTrade) are carried by
  no other source.

## History

- PR #2, merged 9 December 2026: added, with BIS and the World Bank's
  analytical groups: 78 groups, 3,019 rows.
- PR #39, merged 18 December 2026: `country_id = "M49"` declared.
- PR #45, merged 19 December 2026: `read_from = "file (CSV)"` declared.
