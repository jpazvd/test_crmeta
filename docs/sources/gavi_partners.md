# Gavi, the Vaccine Alliance: partner countries, by region (`gavi_partners`)

The countries that Gavi, the Vaccine Alliance, shows as its partner
countries on its country hub page, under six regions. They include countries
Gavi supports now and countries it has supported before. The table carries
them as one classification, `GAVI_PARTNER_COUNTRIES`, read daily, apart from
the current year's eligibility list in [`gavi`](gavi.md).

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `gavi_partners` |
| agency | Gavi, the Vaccine Alliance (`GAVI`, as the column `source_agency` gives it) |
| the agency's page | <https://www.gavi.org/programmes-impact/country-hub> |
| contacted by | HTML: web page ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://www.gavi.org/programmes-impact/country-hub> |
| other addresses | `m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| agency's country id | name |
| published as | `sources/gavi_partners.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/gavi.py`, function `fetch_partners` |
| tested in | `tests/test_gavi.py` |
| checks | at least 60 rows; no more than 10% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

Gavi's country hub page shows a card for each partner country, under six
region headings: Africa, Americas, Eastern Mediterranean, Europe,
South-East Asia and Western Pacific. On 19 December 2026 it showed 77 cards
(37, 6, 6, 11, 8 and 9). Its opening text says Gavi has helped "to halve
child mortality in 78 lower‑income countries". The page gives no other
definition of a partner country, and does not say who decides the list or
how it is updated
([Country hub](https://www.gavi.org/programmes-impact/country-hub),
"Last updated: 4 Nov 2026", read on 19 December 2026).

Which countries Gavi supports now, and in which phase, is on its eligibility
policy page, read by [`gavi`](gavi.md).

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

77 rows: 6 groups in 1 classification, covering 77 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `GAVI_PARTNER_COUNTRIES` | Gavi partner countries, by region | 6 | 77 | 77 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `GAVI_PARTNER_COUNTRIES` | `Africa` | Africa | 37 |
| `GAVI_PARTNER_COUNTRIES` | `Americas` | Americas | 6 |
| `GAVI_PARTNER_COUNTRIES` | `Eastern Mediterranean` | Eastern Mediterranean | 6 |
| `GAVI_PARTNER_COUNTRIES` | `Europe` | Europe | 11 |
| `GAVI_PARTNER_COUNTRIES` | `South-East Asia` | South-East Asia | 8 |
| `GAVI_PARTNER_COUNTRIES` | `Western Pacific` | Western Pacific | 9 |
<!-- snapshot: end -->

The table carries every country card, one group per region, named as the
page names it; Gavi gives the regions no code, so the name is the code.
Left out:

- **The page's table of every country in the world,** which the page also
  embeds: only the cards are read
  ([`pipeline/sources/gavi.py`](../../pipeline/sources/gavi.py)).
- **Whether Gavi supports a partner country now.** The cards are read for
  the name only; current eligibility is in [`gavi`](gavi.md).

## How it is read

All of it is read by
[`pipeline/sources/gavi.py`](../../pipeline/sources/gavi.py).

1. `fetch_partners` downloads the country hub page (`url`) and the UN M49
   list (`m49_url`).
2. `parse_partners` finds each block of cards: a `<div class="content-feed">`
   whose `data-categories-name` is the region, up to the end of its
   `<section>`.
3. In each block, each card is a link to `/partner-countries/...` with the
   country's name in its text; `text` strips the HTML tags and entities.
4. Each name is matched to its ISO alpha-3 code by `names.resolve` in
   [`pipeline/names.py`](../../pipeline/names.py), which accepts only M49
   names and declared spellings. Four were declared for this page: "Congo,
   DR", "Tanzania, UR", "Korea, DPR" and "Bosnia & Herzegovina". A test
   checks that "Congo, DR" never resolves to the Republic of the Congo.
5. The run stamps the ISO alpha-2 and M49 codes from the M49 list.

## Checks and holds

Besides the checks in the table above:

- **A page with no cards is refused.**
- **A name that matches nothing** leaves the country code empty, which
  fails the checks and holds the source until a person declares the
  spelling.
- **A region that loses every card** holds the source, like any group that
  loses every member, unless a person accepts it.

With 77 rows published and 10% the largest drop allowed, up to 7 fewer rows
pass; 8 or more fewer hold the source. The list is not held to a stated
count (see below).

**Past holds:** none so far. No `source-alert` issue has been opened for
`gavi_partners`.

## Decisions and caveats

- **Not held to the page's "78".** That figure is a claim about Gavi's
  history, not a count of the list, so the list is not held to it (pull
  request #12). On 19 December 2026 the page still said 78 and showed 77
  cards.
- **Partner countries are not the eligible countries.** On 19 December 2026,
  22 partner countries were not eligible in 2026, among them China, India,
  Indonesia, Ukraine and Viet Nam: countries Gavi formerly supported (pull
  request #12).
- **The Syrian Arab Republic is eligible but has no card.** The list is
  published as the page shows it (pull request #12).
- **The regions carry WHO's region names.** For each of the 77 countries,
  the Gavi region on 19 December 2026 was the WHO region that
  [`who`](who.md) gives it.
- **Names are Gavi's:** "Congo, DR", "Tanzania, UR", "Korea, DPR", "Bosnia &
  Herzegovina", "Lao PDR", "Moldova", "Bolivia". The daily name check counts
  these seven as other spellings of their codes.
- **A separate source from [`gavi`](gavi.md),** so that one page changing
  shape holds one list (rule 9 in [`docs/HANDOVER.md`](../HANDOVER.md)).

## How to check it by hand

1. Open Gavi's
   [country hub page](https://www.gavi.org/programmes-impact/country-hub).
2. Count the country cards under each region heading. Do not count the
   page's list of every country in the world. Compare with the snapshot
   above.
3. Compare the names with
   <https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/gavi_partners.csv>,
   by `native_aggregate_code` (the region).

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not stated by the agency |
| licence or terms for reuse | CC BY 4.0 ("Gavi country data", which the terms link to the country hub) |
| terms of use | <https://www.gavi.org/terms-use> |
| citation | Gavi, the Vaccine Alliance. Country hub. 2026 (last updated 4 November 2026). https://www.gavi.org/programmes-impact/country-hub. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

**Update cycle.** The page does not say how often the list changes. The
page read was last updated on 4 November 2026.

**Terms of use.** Gavi's [terms of use](https://www.gavi.org/terms-use)
(read on 19 December 2026) say: "The Gavi country data is made available
under the Creative Commons BY 4.0 license", and link that data to this
country hub. For other content, "Any use of information from the Gavi
website should be accompanied by an acknowledgment of Gavi as the source",
with the address of the content; copying or translating large portions, or
use beyond educational or other non-commercial purposes, needs Gavi's prior
written permission; use of Gavi's name or logo without authorisation is
forbidden.

## Related sources

- [`gavi`](gavi.md): the countries eligible for Gavi support in the current
  year, by phase. 55 of its 56 countries have a card here; 22 cards here are
  for countries not eligible this year.
- [`who`](who.md): the WHO regions, whose names Gavi's regions use, and with
  which they agreed for every partner country on 19 December 2026.

## History

- PR #12, merged 9 December 2026: added, read daily; 77 countries in six
  regions; four spellings declared in `pipeline/names.py`.
