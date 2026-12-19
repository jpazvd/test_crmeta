# Economic Commission for Latin America and the Caribbean: member States and associate members (`eclac`)

The Economic Commission for Latin America and the Caribbean (ECLAC), one of
the five UN regional commissions, states 46 member States and 14 associate
members. This table carries both, as two groups of one classification.
cepal.org answers a program with a browser check, so the list is kept by hand
in [`static/eclac.csv`](../../static/eclac.csv), copied from an Internet
Archive copy of ECLAC's page.

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `eclac` |
| agency | Economic Commission for Latin America and the Caribbean (`ECLAC`, as the column `source_agency` gives it) |
| the agency's page | <https://www.cepal.org/en/about/member-states-and-associate-members> |
| contacted by | static: CSV file in this repository ([the four ways](../SOURCES.md#the-four-ways)) |
| copied from | <https://www.cepal.org/en/about/member-states-and-associate-members> |
| hand-kept list | [`static/eclac.csv`](../../static/eclac.csv), with its notes in [`static/eclac.md`](../../static/eclac.md) |
| agency's country id | name, coded by hand |
| published as | `sources/eclac.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/static.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | exactly 60 rows, the number its table states; at least 60 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

Not yet checked: the site does not answer a program. On 19 December 2026
<https://www.cepal.org/en/about/member-states-and-associate-members> answered
a request for this sheet with HTTP 403.

What the repository's note records, from ECLAC's page
["Member States and associate members"](https://www.cepal.org/en/about/member-states-and-associate-members)
as the Internet Archive copied it on 6 October 2026
(<https://web.archive.org/web/20261006175046/https://www.cepal.org/en/about/member-states-and-associate-members>):
the page states 46 member States and 14 associate members, the associate
members being non-independent territories in the Caribbean, and lists them
in two tables. It lists the United States among the member States with a
note: "By diplomatic note dated 30 January 2026, the United States notified
the Executive Secretary of ECLAC of its decision to withdraw from the
Commission." ECLAC publishes no list of its own that splits Latin America
from the Caribbean ([`static/eclac.md`](../../static/eclac.md)).

How ECLAC's membership is decided: not yet checked.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

60 rows: 2 groups in 1 classification, covering 60 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `ECLAC_MEMBERS` | ECLAC member States and associate members | 2 | 60 | 60 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `ECLAC_MEMBERS` | `Associate members` | Associate members | 14 |
| `ECLAC_MEMBERS` | `Member States` | Member States | 46 |
<!-- snapshot: end -->

One classification, `ECLAC_MEMBERS`, with two groups named as ECLAC names
them: `Member States` (46) and `Associate members` (14). ECLAC gives them no
code, so the name is the code too.

How the commission's membership is carried:

- **Member States and associate members:** one row each, in the group that
  says which it is. To take the member States alone, keep the rows whose
  `native_aggregate_code` is `Member States`.
- **Subregions:** none. ECLAC publishes no list of its own splitting Latin
  America from the Caribbean.

The commissions' analytical groups that repeat another agency's grouping are
not added (PR #8): the table carries those from the agencies that define
them.

## How it is read

The list is kept by hand, so the run contacts no ECLAC page.

1. `fetch` in [`static.py`](../../pipeline/sources/static.py) reads
   `static/eclac.csv` from the repository.
2. `parse` checks that the file has the columns every source uses and exactly
   the number of rows `rows` states in `sources.toml` (60); a file with any
   other number is refused.
3. The ISO alpha-3 code of each member State and associate member was written
   into the file by hand, from the name ECLAC gives. Nothing is resolved from
   the name during the run.
4. The run fills `country_iso2` and `country_m49` from the UN M49 list, as for
   every source.

The daily name check matches every name: 58 are the M49 name and 2 are
another spelling that `pipeline/names.py` gives the same code ("Netherlands",
"Sint Maarten").

## Checks and holds

- **The stated count.** The file must have exactly 60 rows, the number in
  `sources.toml`, so a line lost or doubled in an edit holds the source.
  Whoever changes the list changes that number in the same pull request.
- **The usual checks**, with the thresholds in "At a glance": at least 60
  rows, and no more than 5% of the published rows lost in one run.
- **The offline tests** read every hand-kept list in `sources.toml` through
  the checks and require its `.md` note
  (`test_every_hand_kept_list_in_sources_toml_reads_and_passes_the_checks`).
- **Only an edit changes it.** The file changes only through a pull request,
  so the daily run cannot hold it for an agency's answer.
- **Past holds:** none so far. No `source-alert` issue has named `eclac`.

## Decisions and caveats

- **The United States is kept** among the member States, because the page
  still lists it as one, with its notice of withdrawal. When ECLAC's page
  drops it, so should this list. `docs/HANDOVER.md` lists this among the open
  decisions.
- **Copied from an archived page.** The list comes from the Internet Archive
  copy of 6 October 2026, last checked on 9 December 2026. Copies from the
  Internet Archive are used only where the repository's owner approved it,
  case by case (rule 7 in [`HANDOVER.md`](../HANDOVER.md)).
- **Associate members are territories:** Anguilla, Aruba, Bermuda, the
  British Virgin Islands, the Cayman Islands, Curaçao, French Guiana,
  Guadeloupe, Martinique, Montserrat, Puerto Rico, Sint Maarten, the Turks and
  Caicos Islands and the United States Virgin Islands.
- **Members from outside the region.** 13 member States are outside the UN
  M49 region Latin America and the Caribbean: Canada, France, Germany, Italy,
  Japan, the Netherlands, Norway, Portugal, the Republic of Korea, Spain,
  Türkiye, the United Kingdom and the United States.

## How to check it by hand

1. Open the archived page,
   <https://web.archive.org/web/20261006175046/https://www.cepal.org/en/about/member-states-and-associate-members>,
   or the live page in a browser.
2. Count the two tables: 46 member States and 14 associate members in the
   copy of 6 October 2026.
3. Compare the counts with the snapshot above, and the names with
   `static/eclac.csv`, or with `sources/eclac.csv` on the `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/eclac.csv>),
   grouped by `native_aggregate_code`.
4. Check whether the live page still lists the United States.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not yet checked: the site does not answer a program |
| licence or terms for reuse | not yet checked: the site does not answer a program |
| terms of use | not yet checked |
| citation | Economic Commission for Latin America and the Caribbean. Member States and associate members. https://www.cepal.org/en/about/member-states-and-associate-members. Internet Archive copy of 6 October 2026: https://web.archive.org/web/20261006175046/https://www.cepal.org/en/about/member-states-and-associate-members. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle.** Not yet checked: the site does not answer a program. The
  list here was last checked against its origin on 9 December 2026;
  `static/eclac.md` says how to update it.

## Related sources

- [`unsd`](unsd.md): the M49 region Latin America and the Caribbean (`419`)
  holds 33 of ECLAC's member States and 13 of its associate members (all but
  Bermuda, which M49 places in Northern America). It also holds six areas
  that are not ECLAC members: Bonaire, Sint Eustatius and Saba; Bouvet
  Island; the Falkland Islands (Malvinas); Saint Barthélemy; Saint Martin
  (French Part); and South Georgia and the South Sandwich Islands.
- [`unfpa`](unfpa.md): UNFPA's Latin America and the Caribbean region (41) is
  a region of its offices, not a membership.

## History

- PR #8, merged 9 December 2026: the source is added, kept by hand: 46
  member States and 14 associate members.
- PR #39, merged 18 December 2026: `sources.toml` declares what ECLAC
  identifies a country by: its name, coded by hand.
- PR #45, merged 19 December 2026: `sources.toml` declares how it is read (a
  list kept by hand); the daily name check starts.
- PR #51, merged 19 December 2026: the run summary and `docs/SOURCES.md` name
  its way of contact, static, with the page it was copied from.
