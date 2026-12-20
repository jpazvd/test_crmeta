# World Health Organization: malaria-endemic countries and areas, World malaria report Annex 3A (`wmr`)

The countries and areas that the World Health Organization's (WHO) World
malaria report counts as malaria-endemic, as Annex 3A of the latest edition
lists them. The annex is a small Excel file at a fixed address that carries
the edition's year, read every day. The table carries the list as a
membership indicator, `WMR_ENDEMIC`: a row means the country or area is
endemic in that edition.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `wmr` |
| agency | World Health Organization (`WHO`, as the column `source_agency` gives it) |
| the agency's page | <https://www.who.int/teams/global-malaria-programme/reports/world-malaria-report-2026> |
| contacted by | other: Excel file ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | `https://worldhealthorg.shinyapps.io/world-malaria-report-data-explorer/database/annexes/wmr{edition}_annex_3a.xlsx` (the run fills in the part in braces) |
| other addresses | `m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| agency's country id | name |
| published as | `sources/wmr.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/wmr.py`, function `fetch` |
| tested in | `tests/test_wmr.py` |
| checks | at least 60 rows; no more than 15% of its published rows lost in one run, unless a person accepts the loss; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

WHO publishes the World malaria report in editions named by year. The
current one is "World malaria report 2026: ten years of progress and
challenges towards the targets of the global technical strategy", dated 9
December 2026. Its page
says the report "draws on 2025 data from 80 malaria-endemic countries and
areas", and offers the annexes "(in Excel)" and an interactive data explorer
covering 2000–2025
([World malaria report 2026](https://www.who.int/teams/global-malaria-programme/reports/world-malaria-report-2026),
read on 19 December 2026). The page does not define "malaria-endemic".

Annex 3A, "Malaria endemic countries and areas", lists them by name under
WHO region headings. It counts a country or area as endemic if it has had
at least one indigenous case since a year the annex states
([`pipeline/sources/wmr.py`](../../pipeline/sources/wmr.py)). WHO compiles
the list for the report; who decides each entry, beyond that rule, is not
yet checked.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

80 rows: 1 group in 1 classification, covering 80 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `WMR_ENDEMIC` | World malaria report: malaria-endemic countries and areas | 1 | 80 | 80 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `WMR_ENDEMIC` | `ENDEMIC` | Malaria endemic countries and areas | 80 |
<!-- snapshot: end -->

The table carries the names in Annex 3A, as one classification with one
group, `ENDEMIC`. Left out:

- **The WHO region headings.** The region is not carried here, since
  [`who`](who.md) gives it.
- **The footnotes and abbreviations** below the list.
- **The report's other annexes and figures:** the table holds groupings
  only.
- **The edition.** Neither the rows nor `provenance.json` say which edition
  they come from: `provenance.json` records the address with `{edition}`
  unfilled. The 80 rows published on 9 December 2026 are from the 2026
  edition (pull request #8).

## How it is read

All of it is read by
[`pipeline/sources/wmr.py`](../../pipeline/sources/wmr.py).

1. `fetch` reads the UN M49 list (`m49_url`) and builds the index of names
   that [`pipeline/names.py`](../../pipeline/names.py) matches.
2. It fills `{edition}` in the address with this year, then with last year.
   An address that answers 404 is passed over; if neither edition is found,
   the source is held. A report comes out in December, so until then last
   year's edition is current.
3. The annex is asked for as a whole zip file (`http.is_zip`; an `.xlsx`
   file is a zip of XML parts). An answer that is not one, such as a web
   page, is tried again like a server error: up to five tries, with pauses
   of 15, 30, 60 and 120 seconds. `cells` then opens the Excel file with the
   standard library and takes, from the first worksheet, the first filled
   cell of each row.
4. `parse` checks that the first line is the annex's title, "Malaria endemic
   countries and areas". It then reads each line: a line that begins "WHO"
   and contains "REGION" is a region heading; the list stops at the first
   line that begins "WHO:" or a number and a space (the abbreviations and
   footnotes). A footnote mark glued to a name is removed ("South Sudan2"
   becomes "South Sudan").
5. Each name is matched to its ISO alpha-3 code by `names.resolve`, which
   accepts only M49 names and declared spellings. A curly apostrophe is read
   as a straight one for the match; `native_country_name` keeps WHO's
   spelling. The run stamps the ISO alpha-2 and M49 codes from the M49 list.

## Checks and holds

Besides the checks in the table above, the source is refused if the file
does not open with the annex's title, if a name sits above the first region
heading, or if the annex lists no countries. A name that matches nothing
leaves the country code empty, which fails the checks and holds the source
until a person declares the spelling. With 80 rows published and 15% the
largest drop allowed, up to 12 fewer rows pass; 13 or more fewer hold the
source.

**Past holds:**

| issue | opened | closed | reason |
| --- | --- | --- | --- |
| #23 | 16 December 2026 | 17 December 2026 | `BadZipFile: File is not a zip file` |
| #44 | 19 December 2026 | 19 December 2026 | `BadZipFile: File is not a zip file` |
| #58 | 20 December 2026 | 20 December 2026 | `BadZipFile: File is not a zip file` |
| #63 | 20 December 2026 | open on 20 December 2026 | `BadZipFile: File is not a zip file` |

Each time the address answered, but with something that was not a valid
Excel file, and a later run read it. On 19 December a test run hit the same
error, and the address returned the real file on three tries straight
afterwards (pull request #51). On 20 December, after #63, two tries each
returned the real file of the 2026 edition (19,582 bytes) and a 404 for the
2025 edition. What the address sent instead was not recorded, so the cause
is not known. Since pull request #64, such an answer is tried again within
the run, like a server error, and if every try fails, the hold's reason
gives its size and how it began.

## Decisions and caveats

- **The edition rolls over by itself.** When the new year's file is at its
  address, it replaces last year's list. Only a 404 sends the fetcher to
  last year's edition; any other failure for this year's address holds the
  source.
- **Countries and areas.** The list includes French Guiana, which is not a
  WHO Member State: it is in [`who`](who.md) (Americas) and not in
  [`who_members`](who_members.md).
- **Names are WHO's,** curly apostrophes included ("Côte d’Ivoire", "Lao
  People’s Democratic Republic"). All 80 match the M49 names in the daily
  name check.
- **Endemic, by the annex's rule.** A row says only that the annex lists the
  country or area; it says nothing about the size of the malaria burden.

## How to check it by hand

1. Open the report's page,
   [World malaria report 2026](https://www.who.int/teams/global-malaria-programme/reports/world-malaria-report-2026),
   which gives the number of endemic countries and areas (80).
2. Download the annex from the address in the table above with the year
   filled in:
   <https://worldhealthorg.shinyapps.io/world-malaria-report-data-explorer/database/annexes/wmr2026_annex_3a.xlsx>.
3. In its first sheet, count the names between the first region heading and
   the footnotes. Compare with the snapshot above and with
   <https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/wmr.csv>.
4. To compare region by region, join the published rows with
   `sources/who.csv` on `country_iso3`: on 19 December 2026 that gave Africa
   42, the Americas 16, the Eastern Mediterranean 7, South-East Asia 6 and
   the Western Pacific 9. Compare with the names under each heading.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not stated by the agency on the report page; the code expects a new edition each December |
| licence or terms for reuse | not yet checked for this report; WHO publications are generally under CC BY-NC-SA 3.0 IGO |
| terms of use | <https://www.who.int/about/policies/publishing/copyright> |
| citation | World malaria report 2026: ten years of progress and challenges towards the targets of the global technical strategy. World Health Organization; 2026. Annex 3A, Malaria endemic countries and areas. https://www.who.int/teams/global-malaria-programme/reports/world-malaria-report-2026. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

**Update cycle.** The report page does not say how often the report comes
out; it refers to "Previous issues" of the report. The code assumes a new
edition each December
([`pipeline/sources/wmr.py`](../../pipeline/sources/wmr.py)).

**Terms of use.** The report page shows no licence statement; it links to
"Permissions and licensing", which was not read. WHO's
[copyright page](https://www.who.int/about/policies/publishing/copyright)
(read on 19 December 2026) says WHO publications are generally under the
CC BY-NC-SA 3.0 IGO licence, which "allows users to freely copy, reproduce,
reprint, distribute, translate and adapt the work for non-commercial
purposes"; "Permission is required for commercial uses and licensing of WHO
materials". Whether this report and its annexes carry that licence is not
yet checked. WHO's
[terms and conditions for its datasets](https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions)
are summarised on the sheet for [`who`](who.md#update-cycle-terms-of-use-and-citation).

**Citation.** WHO's copyright page suggests "[Title]. [Place of
publication]: World Health Organization; [Year]. Licence: CC BY-NC-SA 3.0
IGO." The place of publication and the licence are not yet checked for this
report, so the record's citation leaves them out.

## Related sources

- [`who`](who.md): the WHO regions. Every country and area in Annex 3A has a
  region there.
- [`who_members`](who_members.md): tells the Member States in the list
  (79 of the 80) from the areas (French Guiana).

## History

- PR #8, merged 9 December 2026: added, read daily; 80 countries and areas
  from the 2026 edition.
- PR #64, 20 December 2026: an answer that is not a whole zip file is tried
  again within the run, and a hold says how the last answer began.
