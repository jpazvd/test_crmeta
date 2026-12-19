# Food and Agriculture Organization of the United Nations: Low-Income Food-Deficit Countries (`fao`)

The Food and Agriculture Organization of the United Nations (FAO) classifies
some countries as Low-Income Food-Deficit Countries (LIFDCs), for analytical
purposes. This table carries FAO's current list as one membership indicator.
FAO's statistics API does not answer an ordinary program, so the pipeline
reads the list page FAO publishes for people, every day.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `fao` |
| agency | Food and Agriculture Organization of the United Nations (`FAO`, as the column `source_agency` gives it) |
| the agency's page | <https://www.fao.org/countryprofiles/lifdc/en/> |
| contacted by | HTML: web page ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://www.fao.org/countryprofiles/lifdc/en/> |
| other addresses | `m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| agency's country id | ISO3, else name |
| published as | `sources/fao.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/fao.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | at least 25 rows; no more than 25% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

FAO's page
[Low-Income Food-Deficit Countries (LIFDCs)](https://www.fao.org/countryprofiles/lifdc/en/)
(read on 19 December 2026) presents the list as "the classification of a
country as low-income food-deficit for analytical purposes by FAO". FAO
applies the criteria; the page names no other body. As the page gives them:

- **Income.** Gross national income (GNI) per person below a "historical"
  threshold, which the page ties to the World Bank's threshold for IDA
  eligibility and 20-year IBRD terms. The current list applies "the historical
  threshold of USD 2 155" to 2024 GNI estimates (Atlas method).
- **Net food trade.** The country's net food trade position, in calorie
  equivalents of a basket of basic foods, averaged over the latest three years
  with data, 2022 to 2024.
- **Self-exclusion.** A country that meets both criteria may formally ask to
  be excluded.
- **Persistence of position.** A country leaves the list only after its
  position has improved for three years in a row, so that a short-term change
  does not move it in and out.

The page lists 39 countries, each a link, under continent headings: Africa
(31), Americas (1) and Asia (7). Its main heading reads "List updated
February 2026" and its page header "List updated March 2026"; the page does
not explain the difference.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

39 rows: 1 group in 1 classification, covering 39 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `FAO_LIFDC` | Low Income Food Deficit Countries (LIFDCs) | 1 | 39 | 39 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `FAO_LIFDC` | `LIFDC` | Low Income Food Deficit Countries (LIFDCs) | 39 |
<!-- snapshot: end -->

One classification, `FAO_LIFDC`, with one group, `LIFDC`: a membership
indicator. A country has a row if it is on the list and no row if it is not.
FAO gives the group no code; `LIFDC` is the abbreviation the page uses.

Left out: the continent headings, which only arrange the list on the page,
and the figures behind the criteria. Only the current list is carried; when
FAO revises it, the run replaces the rows, and the history of the `data`
branch keeps the earlier ones.

## How it is read

1. `fetch` downloads two addresses with `get` from `pipeline/http.py`, which
   tries each up to five times when it times out, drops the connection or
   answers 429 or a 5xx error: the list page (`url`) and the UN M49 list
   (`m49_url`).
2. `names_to_iso3` turns the M49 list into a lookup from each English name,
   compared after `fold` (letters only, unaccented, lower case), to its ISO
   alpha-3 code.
3. `parse` reads the page as UTF-8 and finds each block that starts with an
   `<h4>` heading naming a continent in `CONTINENTS` (Africa, Americas, Asia,
   Europe, Oceania) and ends at the next `</div>`. Every link in such a block
   is a country, and its text is `native_country_name`.
4. The country code comes from the link's address where it carries `iso3=`,
   as most links do. Otherwise the name is looked up among the M49 names. The
   spellings declared in `pipeline/names.py` are not used here: only an M49
   name matches. A name that matches nothing is not guessed: its row gets an
   empty country code.
5. Every row gets the group `LIFDC`. The run then fills `country_iso2` and
   `country_m49` from the M49 list, as for every source.

In the published rows every `native_country_name` is the M49 name for its
code (`reference/country_names.csv` on the `data` branch).

## Checks and holds

- **The usual checks**, with the thresholds in "At a glance": at least 25
  rows, and no more than 25% of the published rows lost in one run. With 39
  rows published, a run that returns 29 or fewer is held. The 25% margin is
  wider than the 5% most sources have; `sources.toml` gives no reason for it.
- **An unmatched name holds the source.** A link with no `iso3=` and a name
  that is not an M49 name gives a row with an empty `country_iso3`, which
  fails the checks. The offline test
  `test_fao_takes_the_code_from_the_link_or_the_name_from_the_un_list` checks
  both ways of finding the code, and the empty code.
- **An empty answer is refused.** `parse` raises an error when it finds no
  country under a continent heading, so a page that has changed shape holds
  the source instead of publishing nothing.
- **The M49 list is needed.** If the M49 list cannot be fetched, `fetch` fails
  and the source is held.
- **Past holds:** none so far. No `source-alert` issue has named `fao` (the
  six issues to 19 December 2026, #22, #23, #24, #43, #44 and #47, concern
  `ebrd`, `wmr` and `world_bank`).

## Decisions and caveats

- **A web page, not an API.** FAO's statistics API refuses ordinary programs
  (PR #1, and the comment in `sources.toml`), so the public page is read.
- **Low-income food-deficit is not low income.** The list applies the
  "historical" income threshold above and adds a food-trade test, so it is not
  the World Bank's low-income group: 14 of the 39 are lower-middle income in
  the World Bank's classification as published here (see "Related sources").
- **Two dates on the page.** The page carries both "List updated February
  2026" and "List updated March 2026". The rows do not record either date.
- **Europe and Oceania.** The code reads those headings too, should FAO list
  a country under them; on 19 December 2026 the page had none.

## How to check it by hand

1. Open the
   [LIFDC page](https://www.fao.org/countryprofiles/lifdc/en/) and count the
   countries under each continent. On 19 December 2026: Africa 31, Americas 1,
   Asia 7.
2. Compare the total, 39, with the snapshot above, or with `sources/fao.csv`
   on the `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/fao.csv>).
3. Each name on the page should equal a `native_country_name`. Most links
   carry `iso3=` and the code in their address; it should equal
   `country_iso3`.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not stated by the agency; the current list is dated February 2026, and a country leaves it only after three years of improvement |
| licence or terms for reuse | no single licence named for the site; content may be copied for non-commercial use with acknowledgement of FAO as the source and copyright holder; commercial use, translation and adaptation need FAO's permission |
| terms of use | <https://www.fao.org/contact-us/terms/en/> |
| citation | © FAO 2026. Low-Income Food-Deficit Countries (LIFDCs) - List updated February 2026. https://www.fao.org/countryprofiles/lifdc/en/. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle.** The page states no fixed schedule (read on 19 December
  2026). The current list uses 2024 income estimates and trade data for 2022
  to 2024, and its headings date it February and March 2026. The
  persistence rule means a country leaves the list only after three years of
  improvement. The published rows last changed on 9 December 2026, the day the
  source was added.
- **Terms of use.** FAO's
  [Terms and Conditions](https://www.fao.org/contact-us/terms/en/) (read on
  19 December 2026) name no standard licence for the website as a whole.
  Publications fall under FAO's Open Access policy, and statistical databases
  under its Open Data Licensing Policy and its "Statistical Databases Terms of
  Use". Other content "is protected by copyright"; it may be copied, printed
  and downloaded for private study, research and teaching, and for
  non-commercial products or services, with "appropriate acknowledgement of
  FAO as the source and copyright holder" and without FAO's endorsement being
  "stated or implied in any way". Commercial use, translation and adaptation
  need FAO's permission. The terms page does not name the LIFDC page, and
  this sheet does not say which of these rules covers it.
- **Citation.** The terms page suggests the form "[© FAO] [Year] [Title]
  [Page] [Location] [Date accessed]"; the record's citation follows it.

## Related sources

- [`world_bank`](world_bank.md): every country in the income group Low income
  (`WB_INCOME` = `LIC`, 25 countries) is on FAO's list. The other 14 LIFDCs
  are Lower middle income (`LMC`): Benin, Cameroon, the Comoros, the Congo,
  Guinea, Haiti, Kenya, Kyrgyzstan, Lesotho, Mauritania, Nepal, Senegal,
  Tajikistan and Togo.
- [`unsd`](unsd.md): 32 of the 39 are on the UN list of least developed
  countries (`UNSD_LDC`, group `199`). Cameroon, the Congo, the Democratic
  People's Republic of Korea, Kenya, Kyrgyzstan, the Syrian Arab Republic and
  Tajikistan are LIFDCs and not LDCs; 11 LDCs are not LIFDCs.

## History

- PR #1, merged 9 December 2026: the source is added, read from FAO's public
  list page: 39 countries.
- PR #25, merged 18 December 2026: every source has a time budget, and is held
  if it runs past it.
- PR #39, merged 18 December 2026: `sources.toml` declares what FAO identifies
  a country by: the ISO code in the link, else the name.
- PR #45, merged 19 December 2026: `sources.toml` declares how it is read (a
  web page); the daily name check starts; `fold` reads "St" as "Saint".
- PR #48 and PR #50, merged 19 December 2026: each address is tried five
  times, with a pause that doubles each time; the default time budget becomes
  600 seconds.
- PR #51, merged 19 December 2026: the run summary and `docs/SOURCES.md` name
  its way of contact, HTML.
