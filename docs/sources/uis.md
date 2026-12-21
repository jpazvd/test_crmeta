# UNESCO Institute for Statistics: UIS regions and UNESCO's SIDS list (`uis`)

The UNESCO Institute for Statistics (UIS) publishes its data as bulk files,
one folder per release, and each file carries a table of the groups each
country belongs to. The table carries UNESCO's own groups from it: the UIS
regions and UNESCO's list of small island developing States (SIDS). The
other agencies' groupings that the same table restates are left to those
agencies.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `uis` |
| agency | UNESCO Institute for Statistics (`UNESCO_UIS`, as the column `source_agency` gives it) |
| the agency's page | <https://www.uis.unesco.org/en/data> |
| contacted by | other: zip of CSV files ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | `https://download.uis.unesco.org/bdds/{month}/SCN-SDG.zip` (the run fills in the part in braces) |
| other addresses | `versions_url`: <https://api.uis.unesco.org/api/public/versions> |
| agency's country id | ISO3 |
| published as | `sources/uis.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/uis.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | at least 350 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

Not yet checked: the UIS pages read on 19 December 2026, its home page
(<https://www.uis.unesco.org/en>) and its data page
(<https://www.uis.unesco.org/en/data>), do not describe the UIS regions or
UNESCO's SIDS list, or say who decides them.

What the bulk files show, as the code reads them
([`pipeline/sources/uis.py`](../../pipeline/sources/uis.py)): each
release's `SCN-SDG.zip` holds a table, `*_REGION.csv`, with one line per
country and group. The group is written as a prefix and a name, separated
by a colon (`REGION_ID`). The prefix `UIS` marks the UIS regions and
`UNESCO` UNESCO's SIDS list; other prefixes carry other agencies'
groupings (World Bank, UNICEF, SDG and more). The code notes that this
smallest file carries the same region table as the large ones.

The UIS versions endpoint, <https://api.uis.unesco.org/api/public/versions>
(read on 19 December 2026), lists 18 versions, from 11 September 2024 to 8
December 2026; the data releases it names include "February 2026 Data
Release" and "November 2026 Data Release".

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

475 rows: 10 groups in 2 classifications, covering 214 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `unesco_uis_region` | UIS | 9 | 214 | 428 |
| `unesco_uis_sids` | UNESCO | 1 | 47 | 47 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `unesco_uis_region` | `Arab States` | Arab States | 21 |
| `unesco_uis_region` | `Central Asia` | Central Asia | 9 |
| `unesco_uis_region` | `Central and Eastern Europe` | Central and Eastern Europe | 21 |
| `unesco_uis_region` | `East Asia and the Pacific` | East Asia and the Pacific | 34 |
| `unesco_uis_region` | `Latin America and the Caribbean` | Latin America and the Caribbean | 43 |
| `unesco_uis_region` | `North America and Western Europe` | North America and Western Europe | 31 |
| `unesco_uis_region` | `South and West Asia` | South and West Asia | 9 |
| `unesco_uis_region` | `Sub-Saharan Africa` | Sub-Saharan Africa | 46 |
| `unesco_uis_region` | `World` | World | 214 |
| `unesco_uis_sids` | `SIDS` | SIDS | 47 |
<!-- snapshot: end -->

Two classifications:

- `unesco_uis_region` ("UIS"): nine groups, the eight UIS regions and
  "World". Every country or area is in exactly one region and in "World",
  so each has two rows.
- `unesco_uis_sids` ("UNESCO"): one group, "SIDS", with 47 countries and
  areas.

UIS gives these groups a name and no code, so the name is used as the code
too. The classifications' names are the prefixes in the file, as declared
in `ALLOWED`.

Left out on purpose: every group under another prefix. Those groupings
belong to their own agencies ([`docs/HANDOVER.md`](../HANDOVER.md), rule
4), and several are read from those agencies directly here
([`world_bank`](world_bank.md), [`unicef`](unicef.md), [`unsd`](unsd.md)).

## How it is read

[`pipeline/sources/uis.py`](../../pipeline/sources/uis.py), function
`fetch`:

1. **Finding the release.** A release folder exists only for a release
   month, and UIS has gone nine months between releases.
   `candidate_months` lists the months to try, newest first: the months
   named by the versions endpoint (`versions_url`, the first six digits of
   each version), then this month and the 24 before it, none later than
   this month. `fetch` asks for `SCN-SDG.zip` in each folder in turn, and
   only "not found" moves on to an older month. A timeout or a server
   error holds the source, so an outage is never taken for an older
   release being current. If the versions endpoint fails, the walk back
   still runs.
2. **A whole zip.** The file is asked for as a whole zip file
   (`http.is_zip`). An answer that is not one, such as a web page or a
   cut-off file, is tried again like a server error: up to five tries, with
   pauses of 15, 30, 60 and 120 seconds. A folder that is not there still
   answers 404 (a 321-byte "WebContentNotFound" page on 21 December 2026),
   so it is passed over at once, without a retry. Only a 404 moves on: a
   folder that never sends a whole zip holds the source, so an older
   release is never read in its place.
3. **Reading it.** `parse` opens the zip and requires exactly one file
   ending `_REGION.csv`, with the columns `REGION_ID`, `COUNTRY_ID` and
   `COUNTRY_NAME_EN`. It splits `REGION_ID` at the colon and keeps the
   lines whose prefix is `UIS` or `UNESCO` (`ALLOWED`).
4. `COUNTRY_ID` is the ISO alpha-3 code, taken as given, and
   `COUNTRY_NAME_EN` the name. The run fills the ISO alpha-2 and M49 codes
   from the M49 list. No name is matched.

## Checks and holds

- **One region table.** A zip with no `*_REGION.csv`, or more than one,
  holds the source; so does a table without the three columns.
- **Not a whole zip.** A file that is still not a whole zip after five
  tries holds the source, and the hold's reason gives its size and how it
  began. The tries take about 225 seconds of pauses; if the versions
  endpoint is failing at the same time, the source can run out of its 600
  seconds first, and the hold's reason then says only that.
- **No release found** in the months tried holds the source.
- The usual checks: at least 350 rows, no more than 5% of the rows lost,
  and no group losing every member.

Past holds: none so far. No `source-alert` issue has named `uis`.

## Decisions and caveats

- **Only UNESCO's own groups**, by the allow-list `ALLOWED`, under the rule
  that the table does not copy other agencies' groupings that a source
  happens to repeat ([`docs/HANDOVER.md`](../HANDOVER.md), rule 4).
- **"World" is kept as a group.** It holds all 214 countries and areas, so
  it says nothing about membership. Other sources leave their totals out
  ([`unsd`](unsd.md), [`unctad`](unctad.md), [`bis`](bis.md)).
- **A former state.** The table lists "Sudan (pre-secession)" (`XDN`) in
  the Arab States and in "World", beside Sudan (`SDN`, Arab States) and
  South Sudan (`SSD`, Sub-Saharan Africa). `XDN` has no M49 code, so its
  `country_iso2` and `country_m49` are empty, and it is the one UIS name
  the name check does not match. Leave it out when counting current
  countries: the Arab States' 21 include it.
- **Terse names.** The classifications are named "UIS" and "UNESCO", and
  their ids are in lower case, unlike every other source's.
- **The release read is not recorded.** `provenance.json` keeps the
  address with `{month}` unfilled, so the published files do not say which
  release folder the rows came from.

## How to check it by hand

1. Open the versions endpoint,
   <https://api.uis.unesco.org/api/public/versions>, and take the first six
   digits of the newest `version` (for example `202612`). The run tries
   that month and older ones until a folder answers.
2. Download `https://download.uis.unesco.org/bdds/<month>/SCN-SDG.zip`
   with that month in place, and open the file ending `_REGION.csv`.
3. Keep the lines whose `REGION_ID` begins with the prefix `UIS` or
   `UNESCO`, and count the countries in each group.
4. Compare with `sources/uis.csv` on the `data` branch, by
   `native_aggregate_code` (the snapshot above has the counts).

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | data releases in February, September and November; how often the regions and the SIDS list change is not yet checked |
| licence or terms for reuse | not yet checked: UNESCO's terms of use did not answer a program, and the UIS pages read state no licence |
| terms of use | not yet checked |
| citation | UNESCO Institute for Statistics (2026). Bulk data download, SCN-SDG.zip: region table. https://download.uis.unesco.org/bdds/. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Revision.** Between 11 September 2024 and 8 December 2026 the versions
  endpoint names data releases in February, September and November. How
  often the regions and the SIDS list change is not yet checked.
- **Terms of use.** Not yet checked: the site does not answer a program.
  The UIS site's footer links to UNESCO's terms of use,
  <https://www.unesco.org/en/terms-use>, which reset the connection when
  read on 19 December 2026; the UIS pages read state no licence.
- **Citation.** Which release the published rows came from is not recorded
  (see above), so the record's citation names the download folder, not a
  release.

## Related sources

- **SIDS.** [`unsd`](unsd.md) (53) and [`unctad`](unctad.md) (57) carry
  the UN's lists; this source's 47 is UNESCO's. 45 countries and areas are
  in all three. Only this source lists Tokelau; with `unctad` it lists the
  Cayman Islands; and it leaves out American Samoa, French Polynesia, Guam,
  New Caledonia, the Northern Mariana Islands, Puerto Rico and the United
  States Virgin Islands, which both UN lists carry. The [`unsd`](unsd.md)
  sheet compares the lists in full.
- **Regions.** The UIS regions are UNESCO's own, and differ from the SDG
  and M49 regions in [`unsd`](unsd.md): for example "South and West Asia"
  and "North America and Western Europe".
- The other agencies' groupings the UIS file restates are read from the
  agencies themselves where this table has them: [`world_bank`](world_bank.md),
  [`unicef`](unicef.md) and [`unsd`](unsd.md).

## History

- Added on 9 December 2026 in the repository's first commits (762bb80),
  before the first pull request.
- PR #39, merged 18 December 2026: `country_id = "ISO3"` declared.
- PR #45, merged 19 December 2026: `read_from = "file (zip of CSV)"`
  declared.
- PR #69, 21 December 2026: the file is asked for as a whole zip file; an
  answer that is not one is tried again within the run, as the malaria
  report's annex is since #64.
