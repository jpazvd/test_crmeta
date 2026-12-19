# European Bank for Reconstruction and Development: shareholders (`ebrd`)

The European Bank for Reconstruction and Development (EBRD) is owned by its
shareholders: countries, the European Union and the European Investment
Bank. The table carries the countries among them as one classification,
`EBRD_MEMBERS`, so that a user can see which countries and areas are EBRD
shareholders. The list is read every day from the EBRD's own page.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `ebrd` |
| agency | European Bank for Reconstruction and Development (`EBRD`, as the column `source_agency` gives it) |
| the agency's page | <https://www.ebrd.com/home/who-we-are/our-organisation/shareholders.html> |
| contacted by | HTML: web page ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://www.ebrd.com/home/who-we-are/our-organisation/shareholders.html> |
| other addresses | `m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| agency's country id | name |
| published as | `sources/ebrd.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/dev_banks.py`, function `fetch_ebrd` |
| tested in | `tests/test_dev_banks.py`, `tests/test_pipeline.py` |
| checks | at least 70 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

The EBRD's page "Shareholders and Board of Governors"
(<https://www.ebrd.com/home/who-we-are/our-organisation/shareholders.html>,
read on 19 December 2026) says: "The EBRD is owned by 77 countries from five
continents, as well as the European Union and the European Investment
Bank." It adds that "these shareholders have each made a capital
contribution, which forms our core funding". The page lists the 79
shareholders, one expandable entry each.

On membership, the same page says the Board of Governors has delegated the
exercise of most of its powers to the Board of Directors, but "remains
solely responsible for determining membership of the Bank". The page
carries no date.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

77 rows: 1 group in 1 classification, covering 77 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `EBRD_MEMBERS` | EBRD shareholders | 1 | 77 | 77 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `EBRD_MEMBERS` | `Shareholders` | Shareholders | 77 |
<!-- snapshot: end -->

**Carried:** the 77 countries, as one group, `Shareholders`. The page gives
one list, so the row is a plain membership indicator: a country has a row
if it is a shareholder.

**Left out:**

- the European Union and the European Investment Bank, which are
  shareholders but not countries (`NOT_COUNTRIES` in
  [`pipeline/sources/dev_banks.py`](../../pipeline/sources/dev_banks.py));
- anything else the page says about a shareholder: only the title of each
  entry, the shareholder's name, is read.

## How it is read

1. `fetch_ebrd` in
   [`pipeline/sources/dev_banks.py`](../../pipeline/sources/dev_banks.py)
   downloads the shareholders page (`url`) and the UN M49 list (`m49_url`).
   `names.index` builds the known spellings from the M49 list and the
   spellings declared in [`pipeline/names.py`](../../pipeline/names.py).
2. `parse_ebrd` reads the title of each expandable entry from the data the
   page carries: the text after `accordion-v2/item","dc:title":"`
   (`EBRD_ITEM`). A name found twice is kept once.
3. `rows_for` leaves out the names in `NOT_COUNTRIES` ("European Union",
   "European Investment Bank", "European Community") and writes one row per
   remaining name. `names.resolve` gives the ISO alpha-3 code; it never
   guesses, so a spelling it does not know leaves the code empty, which
   fails the checks and holds the source.
4. The run stamps every row with its M49 code and ISO alpha-2 code from the
   M49 list. Kosovo (`XKX`) is not in that list, so its `country_m49` and
   `country_iso2` are empty.

## Checks and holds

- **No empty page.** `parse_ebrd` fails if it finds no shareholder entry.
- **Unknown names hold the source,** as above.
- **The usual checks:** at least 70 rows, no blank code or label, no
  membership listed twice, no more than 5% of the published rows lost (77
  rows today, so three may go and four are held), and no group that loses
  every member.

**Past holds:** two, both the EBRD's server closing the connection, and
both cleared by the next run. No published row was lost.

- Issue #22: held on 2026-12-16, cleared on 2026-12-17. The page "failed
  after 3 attempts (RemoteDisconnected: Remote end closed connection without
  response)".
- Issue #43: held and cleared on 2026-12-19, the same error.

Since PR #48 and PR #50 (19 December 2026), each address is tried five
times, with pauses of 15, 30, 60 and 120 seconds.

## Decisions and caveats

- **Institutional shareholders are left out.** The European Union and the
  European Investment Bank own part of the EBRD but are not countries.
  They are declared in `NOT_COUNTRIES` and have no row.
- **Kosovo** is listed by the EBRD as "Kosovo" and coded `XKX` through a
  spelling declared in `pipeline/names.py`. `XKX` is not in the M49 list, so
  the row has no M49 code and no ISO alpha-2 code.
- **The address.** The page also answers at `shareholders.table.html`. On
  18 December 2026 that address was found to serve the same list, so the
  address read did not change (PR #25, [`docs/HANDOVER.md`](../HANDOVER.md)).
- **Names are the EBRD's own** and differ from M49 in places: "Korea,
  Republic of", "Kyrgyz Republic", "Slovak Republic", "Moldova",
  "Netherlands". Join on the codes, not the names.

## How to check it by hand

1. Open
   <https://www.ebrd.com/home/who-we-are/our-organisation/shareholders.html>
   in a browser. Note the number of countries the page states, and count the
   entries in the list of shareholders.
2. Open `sources/ebrd.csv` on the `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/ebrd.csv>).
   Count its rows; the snapshot above gives 77.
3. Compare the names. The page's list should have two more entries than the
   file: the European Union and the European Investment Bank.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not stated by the agency |
| licence or terms for reuse | no licence named; personal, non-commercial use, without any right to resell, redistribute or create derivative works |
| terms of use | <https://www.ebrd.com/home/terms-and-conditions.html> |
| citation | European Bank for Reconstruction and Development. Shareholders and Board of Governors (web page, undated). https://www.ebrd.com/home/who-we-are/our-organisation/shareholders.html. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle:** Not yet checked: the page states none and carries no
  date.
- **Terms of use:** the EBRD's "Terms and conditions"
  (<https://www.ebrd.com/home/terms-and-conditions.html>, read on
  19 December 2026) name no licence. They allow the materials "for your
  personal, non-commercial use", "without any right to resell, redistribute
  or create derivative works therefrom" (section 4.1). Copyright in the
  materials belongs to, or is licensed to, the EBRD (section 10.1). Links to
  the site "must clearly identify the EBRD as the source of information"
  (section 4.6). The EBRD may change or remove any material (section 4.4).

## Related sources

- [`ece`](ece.md): 54 of the 56 member States of the Economic Commission
  for Europe are EBRD shareholders; Andorra and Monaco are not. 23 EBRD
  shareholders are not UNECE member States, among them Australia, China,
  Japan, Mexico and Kosovo.
- [`world_bank`](world_bank.md) and [`unctad`](unctad.md) carry the
  membership of the European Union. All 27 countries in the World Bank's
  group `WB_EUU` are EBRD shareholders. The Union itself, a shareholder, has
  no row here.
- [`wbg`](wbg.md): membership of the five World Bank Group institutions.
  Liechtenstein is the one EBRD shareholder with no IBRD row there.
- The other development banks: [`adb`](adb.md), [`afdb`](afdb.md),
  [`aiib`](aiib.md), [`cdb`](cdb.md), [`idb`](idb.md), [`isdb`](isdb.md),
  [`ndb`](ndb.md).

## History

- PR #4, merged 2026-12-09: added, read from the shareholders page by
  `fetch_ebrd`: 77 rows. The institutional shareholders are left out by a
  declared list.
- PR #25, merged 2026-12-18: every source has a time budget, retries
  included (300 seconds at first), and is held if it runs over. The
  address `shareholders.table.html` was checked and serves the same list.
- PR #39, merged 2026-12-18: `country_id` declared as "name" and shown in
  the run summary.
- PR #45, merged 2026-12-19: `read_from` declared as "web page (HTML)", and
  every published name checked against the M49 list.
- PR #48, merged 2026-12-19: each address is tried five times, not three.
- PR #50, merged 2026-12-19: the pause between attempts doubles (15, 30, 60
  and 120 seconds); the default time budget is 600 seconds.
- PR #51, merged 2026-12-19: the run summary and
  [`docs/SOURCES.md`](../SOURCES.md) show the source as HTML, a web page.

The published rows have not changed since they were first published on
9 December 2026.
