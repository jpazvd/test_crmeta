# World Health Organization: WHO Member States (`who_members`)

The Member States of the World Health Organization (WHO), 194 in December
2026, read from WHO's reference data API (xMart REFMART), which gives every
country, territory and area WHO lists a legal status in WHO. The table
carries the list as a membership indicator: a country has a row if WHO gives
it the status of Member State. It is what tells the Member States apart from
the territories and areas the WHO regions ([`who`](who.md)) also cover.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `who_members` |
| agency | World Health Organization (`WHO`, as the column `source_agency` gives it) |
| the agency's page | <https://www.who.int/countries> |
| contacted by | API: JSON ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://xmart-api-public.who.int/REFMART/REF_COUNTRY> |
| agency's country id | ISO3 |
| published as | `sources/who_members.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/who.py`, function `fetch_members` |
| tested in | `tests/test_pipeline.py`, `tests/test_who.py` |
| checks | at least 190 rows; no more than 2% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

WHO's countries page says: "All countries which are Members of the United
Nations may become members of WHO by accepting its Constitution", and "Other
countries may be admitted as members when their application has been
approved by a simple majority vote" of the World Health Assembly. It adds:
"Members of WHO are grouped according to regional distribution (194 Member
States)." A note on the page says that the UN Secretary-General circulated a
notification of the United States' intention to withdraw from WHO, "with a
stated effective date of 22 January 2026", which "is pending consideration
by WHO's governing bodies"
([Countries](https://www.who.int/countries), read on 19 December 2026).

In WHO's reference data API, the country table `REF_COUNTRY` gives each
entry a status code, `WHO_LEGAL_STATUS`, and its label,
`WHO_LEGAL_STATUS_TITLE`. On 18 December 2026 it listed 249 entries (pull
request #29):

| code | label | entries |
| --- | --- | ---: |
| `M` | Member State | 194 |
| `A` | Associate Member | 3 |
| `T` | Territory or Area | 48 |
| `E` | Territory or Area (Excluded from WHO publications) | 2 |
| `N` | Not a Member State of WHO | 2 |

A second table, `REF_MEMBER_STATES`, gave the same 194 Member States that
day (pull request #29).

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

194 rows: 1 group in 1 classification, covering 194 countries and areas. The rows last changed on 2026-12-18.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `WHO_MEMBERS` | WHO Member States | 1 | 194 | 194 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `WHO_MEMBERS` | `M` | Member State | 194 |
<!-- snapshot: end -->

The table carries status `M` only, as one classification, `WHO_MEMBERS`,
with one group: code `M`, name "Member State", both WHO's own. Status `A` is
carried by [`who_associates`](who_associates.md). Statuses `T`, `E` and `N`
are read by no source; the areas among them that WHO places in a region are
in [`who`](who.md).

## How it is read

All of it is read by
[`pipeline/sources/who.py`](../../pipeline/sources/who.py).

1. `fetch_members` reads every page of `REF_COUNTRY` with `xmart_records`,
   which follows `@odata.nextLink` and refuses a payload with no `value`
   list or next-page links that go round in a loop.
2. `parse_status(records, "M")` refuses records that carry no
   `WHO_LEGAL_STATUS` at all, and checks that every record with code `M` is
   labelled "Member State" (the `STATUS` table in the module).
3. Each record with status `M` becomes one row. The ISO alpha-3 and alpha-2
   codes are WHO's own (`CODE_ISO_3`, `CODE_ISO_2`), and the name is
   `NAME_SHORT_EN`.
4. No name is matched; [`pipeline/names.py`](../../pipeline/names.py) is not
   used. The run stamps `country_m49` from the UN M49 list.

The same table is read separately by `who`, `who_members` and
`who_associates` in each run.

## Checks and holds

Besides the checks in the table above:

- **WHO's label is checked.** If the code `M` ever comes with another label,
  the source is held and a person looks.
- **Records with no legal status are refused.**
- **An answer with no Member State is never accepted:** it gives no rows,
  and an empty answer holds the source.

With at least 190 rows and no more than 2% lost, a run with up to three
fewer rows than the 194 published passes; four or more fewer hold the
source until a person accepts the change. WHO's reference data API states
no count; until 18 December 2026 the list was held to the "194 Member
States" WHO's countries page states (pull request #16).

**Past holds:** none so far. No `source-alert` issue has been opened for
`who_members`. The change of group code in pull request #31 needed one run
with `accept` naming this source, as that pull request says.

## Decisions and caveats

- **The United States is kept** while WHO lists it as a Member State, its
  withdrawal notice pending before WHO's governing bodies. The daily run
  follows WHO's reference data API, which lists it with status `M`
  ([`docs/HANDOVER.md`](../HANDOVER.md), open decisions).
- **The group code and label are WHO's:** `M`, "Member State". Until 18
  December 2026 the group was coded "Member States", a name read from WHO's
  countries page before the API was found (pull request #31).
- **The API, not the page.** The list moved from WHO's countries page to the
  reference data API under the rule "APIs first", which the repository's
  owner set on 18 December 2026 (rule 10 in
  [`docs/HANDOVER.md`](../HANDOVER.md)). The move published byte-identical
  rows (pull request #29).
- **Associate Members are a separate source**, so that each classification
  comes from one source (pull request #18), with thresholds of its own: any
  loss among the three holds it ([`sources.toml`](../../sources.toml)).
- **Names are WHO's short names.** Nauru is "Naoero"; the daily name check
  counts it as another spelling of `NRU`.

## How to check it by hand

1. Open WHO's [countries page](https://www.who.int/countries) and read the
   stated number of Member States (194 on 19 December 2026). Compare with
   the snapshot above.
2. Open <https://xmart-api-public.who.int/REFMART/REF_COUNTRY> in a browser,
   following `@odata.nextLink` to each further page, and count the records
   whose `WHO_LEGAL_STATUS` is `M`.
3. Compare their `CODE_ISO_3` codes with `country_iso3` in
   <https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/who_members.csv>.
4. Every Member State should also have a row in `sources/who.csv` (all 194
   did on 19 December 2026).

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | when a State joins or leaves WHO; how often is not stated |
| licence or terms for reuse | no licence named; WHO's terms for its datasets allow use with attribution to WHO, need WHO's written authorization for any alteration, and exclude use promoting a commercial enterprise (whether they cover xMart REFMART is not yet checked) |
| terms of use | <https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions> |
| citation | WHO, WHO Member States (reference data, table REF_COUNTRY, legal status M), 2026. https://xmart-api-public.who.int/REFMART/REF_COUNTRY. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

**Update cycle.** The list changes when a State joins or leaves WHO. WHO's
countries page makes no statement on how the list is kept up to date: not
yet checked.

**Terms of use.** The same as for [`who`](who.md#update-cycle-terms-of-use-and-citation):
WHO's
[terms and conditions for its datasets](https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions)
(read on 19 December 2026) grant "the royalty-free, worldwide, non-exclusive
right to use, reproduce, extract, download" the datasets, require
attribution to WHO, need WHO's prior written authorization for "any other
alteration or modification of the Datasets", and exclude use "for or in
conjunction with the promotion of a commercial enterprise". The page names
no licence and does not name the reference data API: whether it covers
xMart REFMART is not yet checked.

**Citation.** In the form WHO's terms ask for (see
[`who`](who.md#update-cycle-terms-of-use-and-citation)).

## Related sources

- [`who_associates`](who_associates.md): the same table's status `A`, read
  the same way.
- [`who`](who.md): the WHO regions, which cover the 194 Member States, the
  three Associate Members and 41 other territories and areas.
- [`eclac`](eclac.md): ECLAC likewise still lists the United States as a
  member State, with its January 2026 withdrawal notice
  ([`docs/HANDOVER.md`](../HANDOVER.md)).

## History

- PR #16, merged 9 December 2026: added, read from WHO's countries page,
  with the ISO code taken from each Member State's link and the list held
  to the count the page states; one group, "Member States".
- PR #29, merged 18 December 2026: read from WHO's reference data API,
  status `M` of `REF_COUNTRY`, with WHO's label checked; `provenance.json`
  follows the new address. No row changed.
- PR #31, merged 18 December 2026: the group takes WHO's own code and label,
  `M` and "Member State".
