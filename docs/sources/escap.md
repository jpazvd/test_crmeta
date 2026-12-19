# Economic and Social Commission for Asia and the Pacific: members, associate members and subregions (`escap`)

The Economic and Social Commission for Asia and the Pacific (ESCAP), one of
the five UN regional commissions, states 52 members and 9 associate members
and works through five subregional offices. This table carries both its
membership and the subregion of each member and associate member. ESCAP's
pages answer a program, but the subregions are written in running text on
five office pages, too loose to read every day, so the list is kept by hand
in [`static/escap.csv`](../../static/escap.csv).

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `escap` |
| agency | Economic and Social Commission for Asia and the Pacific (`ESCAP`, as the column `source_agency` gives it) |
| the agency's page | <https://www.unescap.org/about/member-states> |
| contacted by | static: CSV file in this repository ([the four ways](../SOURCES.md#the-four-ways)) |
| copied from | <https://www.unescap.org/about/member-states> |
| hand-kept list | [`static/escap.csv`](../../static/escap.csv), with its notes in [`static/escap.md`](../../static/escap.md) |
| agency's country id | name, coded by hand |
| published as | `sources/escap.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/static.py`, function `fetch` |
| tested in | `tests/test_pipeline.py` |
| checks | exactly 119 rows, the number its table states; at least 119 rows; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

ESCAP's [member States page](https://www.unescap.org/about/member-states)
(read on 19 December 2026) says ESCAP "has grown to 52 members and 9
associate members", and lists each. Its footnotes mark the members that are
not members of the United Nations and the least developed countries, give
the Russian Federation's membership as the "Continuation of membership of
former Union of Soviet Socialist Republics", and record changes of name:
Hong Kong, China (1 July 1997), Macao, China (4 February 2000) and Nauru to
Naoero (26 June 2026). The page does not say how membership is decided: not
yet checked.

ESCAP has five subregional offices, one page each, and each page names the
members and associate members it covers (read on 9 December 2026; the pages
are listed in [`static/escap.md`](../../static/escap.md)): East and
North-East Asia, North and Central Asia, Pacific, South and South-West Asia,
and South-East Asia. The five cover every member except France, the
Netherlands and the United Kingdom, members from outside the region.

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

119 rows: 7 groups in 2 classifications, covering 61 countries and areas. The rows last changed on 2026-12-09.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `ESCAP_MEMBERS` | ESCAP members and associate members | 2 | 61 | 61 |
| `ESCAP_SUBREGIONS` | ESCAP subregions (subregional offices) | 5 | 58 | 58 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `ESCAP_MEMBERS` | `Associate Members` | Associate Members | 9 |
| `ESCAP_MEMBERS` | `Members` | Members | 52 |
| `ESCAP_SUBREGIONS` | `East and North-East Asia` | East and North-East Asia | 7 |
| `ESCAP_SUBREGIONS` | `North and Central Asia` | North and Central Asia | 9 |
| `ESCAP_SUBREGIONS` | `Pacific` | Pacific | 21 |
| `ESCAP_SUBREGIONS` | `South and South-West Asia` | South and South-West Asia | 10 |
| `ESCAP_SUBREGIONS` | `South-East Asia` | South-East Asia | 11 |
<!-- snapshot: end -->

Two classifications. ESCAP gives their groups no code, so each group's name
is its code too.

How the commission's membership is carried:

- **Members and associate members:** `ESCAP_MEMBERS`, with the groups
  `Members` (52) and `Associate Members` (9). Each has one row, in the group
  that says which it is.
- **Subregions:** `ESCAP_SUBREGIONS`, one group per subregional office, 58
  rows. Each member and associate member has one row, in its subregion,
  except France, the Netherlands and the United Kingdom, which have none.

Left out: the date each member joined, and the footnote marks on the members
page. The least developed countries it marks are the UN's list, which the
table carries from the UN Statistics Division (`unsd`); the commissions'
groups that repeat another agency's grouping are not added (PR #8).

## How it is read

The list is kept by hand, so the run contacts no ESCAP page.

1. `fetch` in [`static.py`](../../pipeline/sources/static.py) reads
   `static/escap.csv` from the repository.
2. `parse` checks that the file has the columns every source uses and exactly
   the number of rows `rows` states in `sources.toml` (119); a file with any
   other number is refused.
3. The ISO alpha-3 code of each member and associate member was written into
   the file by hand, from the name ESCAP gives. Nothing is resolved from the
   name during the run.
4. The run fills `country_iso2` and `country_m49` from the UN M49 list, as for
   every source.

`native_country_name` is the spelling of the page each row comes from, so a
country can be spelt one way in `ESCAP_MEMBERS` and another in
`ESCAP_SUBREGIONS` ("Iran (Islamic Republic of)" and "Islamic Republic of
Iran"; "Philippines (the)" and "Philippines"). The daily name check matches
every one of the 70 spellings: 58 are the M49 name and 12 another spelling
that `pipeline/names.py` gives the same code, such as "Naoero", "Lao PDR" and
"Hong Kong, China".

## Checks and holds

- **The stated count.** The file must have exactly 119 rows, the number in
  `sources.toml`, so a line lost or doubled in an edit holds the source.
  Whoever changes the list changes that number in the same pull request.
- **The usual checks**, with the thresholds in "At a glance": at least 119
  rows, and no more than 5% of the published rows lost in one run.
- **The offline tests** read every hand-kept list in `sources.toml` through
  the checks and require its `.md` note
  (`test_every_hand_kept_list_in_sources_toml_reads_and_passes_the_checks`).
- **Only an edit changes it.** The file changes only through a pull request,
  so the daily run cannot hold it for an agency's answer.
- **Past holds:** none so far. No `source-alert` issue has named `escap`.

## Decisions and caveats

- **Read from ESCAP's current pages** on 9 December 2026, not from archived
  copies. The list does not follow them by itself: it is as current as the
  date in `static/escap.md`.
- **Naoero.** ESCAP writes Nauru as "Naoero", the name it records from
  26 June 2026. The M49 list still names NRU "Nauru"; `pipeline/names.py`
  declares "Naoero".
- **The United States** is not among the 52 members on the page read on
  19 December 2026, and the page has no note about it. The table follows the
  page.
- **Associate members are territories:** American Samoa, the Cook Islands,
  French Polynesia, Guam, Hong Kong, China, Macao, China, New Caledonia, Niue
  and the Northern Mariana Islands.
- **The subregions are ESCAP's own** and differ from the UN M49 regions: for
  example, Türkiye is in South and South-West Asia, and the Russian
  Federation in North and Central Asia.

## How to check it by hand

1. Open the [member States page](https://www.unescap.org/about/member-states)
   and count the members (52) and associate members (9). Compare them with
   the `ESCAP_MEMBERS` rows of the snapshot above.
2. Open the five subregional office pages listed in
   [`static/escap.md`](../../static/escap.md) and count the members and
   associate members each names. On 9 December 2026: East and North-East Asia
   7, North and Central Asia 9, Pacific 21, South and South-West Asia 10,
   South-East Asia 11.
3. Compare the names with `static/escap.csv`, or with `sources/escap.csv` on
   the `data` branch
   (<https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/escap.csv>),
   grouped by `aggregate_type_id` and `native_aggregate_code`.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | not yet checked |
| licence or terms for reuse | not yet checked: the pages read link no terms of use |
| terms of use | not yet checked |
| citation | Economic and Social Commission for Asia and the Pacific (2026). [ESCAP members and associate members]. https://www.unescap.org/about/member-states, and the five subregional office pages listed in static/escap.md. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

- **Update cycle.** Not yet checked: the pages read do not say how often the
  membership or the offices' coverage change. The members page records each
  change of name with its date. The list here was last checked against its
  origin on 9 December 2026; `static/escap.md` says how to update it.
- **Terms of use.** Not yet checked: the pages read on 19 December 2026 (the
  members page and the home page) showed no link to ESCAP's terms of use.

## Related sources

- [`ece`](ece.md): 13 countries are members of both commissions: Armenia,
  Azerbaijan, France, Georgia, Kazakhstan, Kyrgyzstan, the Netherlands, the
  Russian Federation, Tajikistan, Türkiye, Turkmenistan, the United Kingdom
  and Uzbekistan.
- [`unsd`](unsd.md): every member and associate member except France, the
  Netherlands, the Russian Federation and the United Kingdom is in the M49
  regions Asia (`142`) or Oceania (`009`).
- [`unfpa`](unfpa.md): UNFPA's Asia and the Pacific region (37) is a region
  of its offices, not a membership.

## History

- PR #8, merged 9 December 2026: the source is added, kept by hand: 52
  members, 9 associate members and five subregions.
- PR #39, merged 18 December 2026: `sources.toml` declares what ESCAP
  identifies a country by: its name, coded by hand.
- PR #45, merged 19 December 2026: `sources.toml` declares how it is read (a
  list kept by hand); the daily name check starts.
- PR #51, merged 19 December 2026: the run summary and `docs/SOURCES.md` name
  its way of contact, static, with the page it was copied from.
