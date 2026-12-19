# Gavi, the Vaccine Alliance: eligibility for Gavi support, by phase (`gavi`)

The countries eligible for support from Gavi, the Vaccine Alliance, in the
current year, under the phase of Gavi's eligibility and transition policy
that each is in. Gavi has no member countries; the countries it supports by
national income are the nearest thing it publishes. The table carries them
as one classification, `GAVI_ELIGIBILITY`, read daily from Gavi's
eligibility policy page.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `gavi` |
| agency | Gavi, the Vaccine Alliance (`GAVI`, as the column `source_agency` gives it) |
| the agency's page | <https://www.gavi.org/partner-countries/programmatic-policies/eligibility-policy> |
| contacted by | HTML: web page ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://www.gavi.org/partner-countries/programmatic-policies/eligibility-policy> |
| other addresses | `m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| agency's country id | name |
| published as | `sources/gavi.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/gavi.py`, function `fetch` |
| tested in | `tests/test_gavi.py` |
| checks | at least 40 rows; no more than 20% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

Gavi's eligibility policy page says: "Eligibility for Gavi support is
determined by countries' national income." A country is eligible if its
latest gross national income (GNI) per capita is at or below Gavi's
threshold, US$ 2,300 for 2026, using "the latest World Bank data published
in July each year". The 2026 threshold followed "a decision by the Gavi
Board". The page gives the phases:

- **Initial self-financing:** GNI per capita below the World Bank's
  low-income threshold.
- **Preparatory transition phase:** above the World Bank's low-income
  threshold but "still below the Gavi eligibility threshold".
- **Accelerated transition phase:** countries "start to phase out of Gavi
  financial support over a period of eight years".
- **Fully self-financing:** countries that "can no longer access new
  financial support from Gavi".

It states: "In 2026, 56 countries are eligible to apply for new vaccine
support from Gavi", and lists them under the first three headings. It also
links to Gavi's catalytic phase, for which it lists no countries
([Eligibility policy](https://www.gavi.org/partner-countries/programmatic-policies/eligibility-policy),
"Last updated: 1 Jul 2026", read on 19 December 2026).

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

56 rows: 3 groups in 1 classification, covering 56 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `GAVI_ELIGIBILITY` | Gavi eligibility and transition phase | 3 | 56 | 56 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `GAVI_ELIGIBILITY` | `Accelerated transition phase` | Accelerated transition phase | 7 |
| `GAVI_ELIGIBILITY` | `Initial self-financing` | Initial self-financing | 26 |
| `GAVI_ELIGIBILITY` | `Preparatory transition phase` | Preparatory transition phase | 23 |
<!-- snapshot: end -->

The table carries the three phases in which Gavi lists eligible countries,
one group each, named as Gavi names them. Gavi gives them no code, so the
name is the code. Left out:

- **Fully self-financing countries,** and countries that were never
  eligible: the page does not list them. A country with no row is not
  eligible this year.
- **The catalytic phase.** Gavi publishes a rule for it, not a list. Under
  its 2026 funding guidelines (Part C, section 6), as the
  [README](../../README.md) records, a country qualifies if the World Bank
  classifies it as lower-middle income or it is eligible to borrow from the
  International Development Association, unless it is already in one of the
  three phases here. The table carries only lists an agency publishes, so it
  does not compute this one. The README shows how to apply the rule to the
  table.
- **Partner countries,** which include formerly eligible ones: they are a
  separate source, [`gavi_partners`](gavi_partners.md).

## How it is read

All of it is read by
[`pipeline/sources/gavi.py`](../../pipeline/sources/gavi.py).

1. `fetch` downloads the eligibility page (`url`) and the UN M49 list
   (`m49_url`).
2. `parse` finds each `<h4>` heading followed by a `<ul>` list, and keeps
   the three headings in `PHASES`: "Initial self-financing", "Preparatory
   transition phase", "Accelerated transition phase". Each `<li>` item under
   one of them is a country; `text` strips the HTML tags and entities.
3. Each name is matched to its ISO alpha-3 code by `names.resolve` in
   [`pipeline/names.py`](../../pipeline/names.py), which accepts only M49
   names and declared spellings. "UR Tanzania" is declared for this page.
4. The page's own statement "N countries are eligible" is read, and N must
   equal the number of countries read.
5. The run stamps the ISO alpha-2 and M49 codes from the M49 list.

## Checks and holds

Besides the checks in the table above:

- **The list is held to the number the page states.** If the page no longer
  says how many countries are eligible, or says a number other than the
  count read, the source is held (rule 8 in
  [`docs/HANDOVER.md`](../HANDOVER.md)).
- **A missing phase heading holds the source.**
- **A name that matches nothing** leaves the country code empty, which
  fails the checks and holds the source until a person declares the
  spelling.

**Past holds:** none so far. No `source-alert` issue has been opened for
`gavi`.

## Decisions and caveats

- **The catalytic phase is not computed.** That follows the rule, settled
  with the repository's owner, that the table carries only lists an agency
  publishes (rule 4 in [`docs/HANDOVER.md`](../HANDOVER.md); pull request
  #14).
- **Eligibility is not membership.** It changes as countries' incomes
  change, and the list is the current year's.
- **Gavi's phases and the World Bank's income levels can differ.** Gavi
  uses the World Bank data published in July each year; `WB_INCOME` in
  [`world_bank`](world_bank.md) is the World Bank's current classification,
  and the README notes that Gavi may apply another year's data or treat
  particular economies differently. On 19 December 2026 every eligible
  country was low income or lower-middle income in `WB_INCOME`, but Togo, in
  initial self-financing here, was lower-middle income there.
- **The Syrian Arab Republic is eligible but has no partner-country card**
  in [`gavi_partners`](gavi_partners.md) (pull request #12). Each list is
  published as Gavi shows it.
- **Names are Gavi's,** such as "UR Tanzania" for `TZA`.

## How to check it by hand

1. Open Gavi's
   [eligibility policy page](https://www.gavi.org/partner-countries/programmatic-policies/eligibility-policy).
2. Read the number it states ("In 2026, 56 countries are eligible") and
   count the countries under each of the three headings. Compare with the
   snapshot above.
3. Compare the names with
   <https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/gavi.csv>,
   by `native_aggregate_code` (the phase).

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | the income threshold is adjusted for inflation every year, and eligibility uses the World Bank data published each July |
| licence or terms for reuse | CC BY 4.0 for "Gavi country data" (whether this list counts as such is not yet checked); other content with acknowledgement of Gavi, for non-commercial use |
| terms of use | <https://www.gavi.org/terms-use> |
| citation | Gavi, the Vaccine Alliance. Eligibility policy. 2026 (last updated 1 July 2026). https://www.gavi.org/partner-countries/programmatic-policies/eligibility-policy. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

**Update cycle.** The page says the threshold has been "adjusted for
inflation on an annual basis" since 1 January 2011, and that eligibility
uses the World Bank data published in July each year. The page read was
last updated on 1 July 2026.

**Terms of use.** Gavi's [terms of use](https://www.gavi.org/terms-use)
(read on 19 December 2026) say: "The Gavi country data is made available
under the Creative Commons BY 4.0 license", and link that data to Gavi's
country hub. For other content, "Any use of information from the Gavi
website should be accompanied by an acknowledgment of Gavi as the source",
with the address of the content; copying or translating large portions, or
use beyond educational or other non-commercial purposes, needs Gavi's prior
written permission; use of Gavi's name or logo without authorisation is
forbidden. Whether the eligibility list counts as "Gavi country data" is not
stated: not yet checked.

## Related sources

- [`gavi_partners`](gavi_partners.md): Gavi's partner countries, by region.
  On 19 December 2026, 55 of the 56 eligible countries had a partner-country
  card; the Syrian Arab Republic did not. 22 partner countries were not
  eligible, among them China, India, Indonesia, Ukraine and Viet Nam.
- [`world_bank`](world_bank.md): the income levels (`WB_INCOME`) and lending
  categories (`WB_LENDING`) from which the README applies the catalytic
  phase's rule.

## History

- PR #10, merged 9 December 2026: added, read daily; 56 countries in three
  phases, held to the count the page states; "UR Tanzania" declared in
  `pipeline/names.py`.
- PR #14, merged 9 December 2026: the README explains why the catalytic
  phase is not carried.
