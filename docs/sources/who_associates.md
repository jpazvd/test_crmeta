# World Health Organization: WHO Associate Members (`who_associates`)

The Associate Members of the World Health Organization (WHO): territories
admitted to WHO that are not responsible for their own international
relations. There were three in December 2026: the Faroe Islands, Puerto Rico
and Tokelau. They are read from WHO's reference data API (xMart REFMART),
and the table carries them as a membership indicator beside the Member
States in [`who_members`](who_members.md).

## At a glance

<!-- facts: begin -->
_Written from [`sources.toml`](../../sources.toml) and the code by `python -m pipeline sources-doc`; do not edit between the markers._

| | |
| --- | --- |
| source id | `who_associates` |
| agency | World Health Organization (`WHO`, as the column `source_agency` gives it) |
| the agency's page | <https://www.who.int/countries> |
| contacted by | API: JSON ([the four ways](../SOURCES.md#the-four-ways)) |
| main address | <https://xmart-api-public.who.int/REFMART/REF_COUNTRY> |
| agency's country id | ISO3 |
| published as | `sources/who_associates.csv` on the `data` branch, and its rows in `country_groupings.csv` |
| read by | `pipeline/sources/who.py`, function `fetch_associates` |
| tested in | `tests/test_pipeline.py`, `tests/test_who.py` |
| checks | at least 1 row; no more than 5% of its published rows lost in one run, unless a person accepts the loss; each country in one group of each classification; for every group, a code and a column name of at most 32 characters in the codebook; an answer within 600 seconds, retries included (the default) |
| read daily | yes |
<!-- facts: end -->

## What the agency publishes

WHO's countries page says: "Territories which are not responsible for the
conduct of their international relations may be admitted as Associate
Members upon application made on their behalf by the Member or other
authority responsible for their international relations"
([Countries](https://www.who.int/countries), read on 19 December 2026).
Admissions come by resolution of the World Health Assembly: resolution
[WHA74.2](https://apps.who.int/gb/ebwha/pdf_files/WHA74/A74_R2-en.pdf) of 26
May 2021 admitted the Faroe Islands, and before it WHO's note A74/INF./5
named the Associate Members as Puerto Rico and Tokelau (pull request #18).

In WHO's reference data API, the country table `REF_COUNTRY` gives each
entry a legal status in WHO. Code `A`, "Associate Member", had three entries
on 18 December 2026; the other codes are `M` (Member State), `T` and `E`
(territories or areas) and `N` (not a Member State of WHO) (pull request
#29). The table is described more fully in
[`who_members`](who_members.md#what-the-agency-publishes).

## What this table carries

<!-- snapshot: begin -->
_Counted on the published file by `python -m pipeline --data data sources-doc --snapshot`. The data changes on its own schedule: the daily run's summary has today's counts._

3 rows: 1 group in 1 classification, covering 3 countries and areas. The rows last changed on 2026-12-18.

| classification | its name | groups | countries and areas | rows |
| --- | --- | ---: | ---: | ---: |
| `WHO_ASSOCIATE_MEMBERS` | WHO Associate Members | 1 | 3 | 3 |

Every group:

| classification | group code | group name | countries and areas |
| --- | --- | --- | ---: |
| `WHO_ASSOCIATE_MEMBERS` | `A` | Associate Member | 3 |
<!-- snapshot: end -->

The table carries status `A` only, as one classification,
`WHO_ASSOCIATE_MEMBERS`, with one group: code `A`, name "Associate Member",
both WHO's own. Member States (status `M`) are in
[`who_members`](who_members.md); statuses `T`, `E` and `N` are read by no
source.

## How it is read

All of it is read by
[`pipeline/sources/who.py`](../../pipeline/sources/who.py).

1. `fetch_associates` reads every page of `REF_COUNTRY` with
   `xmart_records`, which follows `@odata.nextLink` and refuses a payload
   with no `value` list or next-page links that go round in a loop.
2. `parse_status(records, "A")` refuses records that carry no
   `WHO_LEGAL_STATUS` at all, and checks that every record with code `A` is
   labelled "Associate Member".
3. Each record with status `A` becomes one row, with WHO's own ISO alpha-3
   and alpha-2 codes (`CODE_ISO_3`, `CODE_ISO_2`) and its name
   (`NAME_SHORT_EN`).
4. No name is matched; [`pipeline/names.py`](../../pipeline/names.py) is not
   used. The run stamps `country_m49` from the UN M49 list.

## Checks and holds

The list is short, so its thresholds are set for it in
[`sources.toml`](../../sources.toml): at least one row, and no more than 5%
lost. Losing any one of three rows is a third of the list, so any loss holds
the source. A real change, such as an Associate Member becoming a Member
State, goes through a run with `accept` naming this source.

Besides that:

- **WHO's label is checked.** If the code `A` ever comes with another label,
  the source is held.
- **Records with no legal status are refused.**
- **An answer with no Associate Member is never accepted.** It gives no
  rows, and an empty answer holds the source and cannot be accepted. If WHO
  ever had no Associate Members, the source would stay held until a person
  retired it.

**Past holds:** none so far. No `source-alert` issue has been opened for
`who_associates`. The change of group code in pull request #31 needed one
run with `accept` naming this source, as that pull request says.

## Decisions and caveats

- **A classification of its own,** apart from `WHO_MEMBERS`, so that each
  classification comes from one source (pull request #18).
- **Kept by hand until 18 December 2026.** The list was first a hand-kept
  file, `static/who_associates.csv`, read from Health Assembly documents:
  WHA74.2, the scale of assessments for 2022–2023 (WHA75.9) and the scale
  for 2026–2027 (WHA78.19). It moved to the reference data API under the
  rule "APIs first", which the repository's owner set on 18 December 2026;
  the API gave the same three codes, and the hand-kept file was removed
  (pull request #29).
- **The group code and label are WHO's:** `A`, "Associate Member". Until 18
  December 2026 the group was coded "Associate Members" (pull request #31).
- **Associate Members are territories,** not Member States. All three are in
  the WHO regions ([`who`](who.md)): the Faroe Islands in Europe (`EUR`),
  Puerto Rico in the Americas (`AMR`) and Tokelau in the Western Pacific
  (`WPR`).

## How to check it by hand

1. Open <https://xmart-api-public.who.int/REFMART/REF_COUNTRY> in a browser,
   following `@odata.nextLink` to each further page, and list the records
   whose `WHO_LEGAL_STATUS` is `A`.
2. Compare them with the three rows of
   <https://raw.githubusercontent.com/jpazvd/test_crmeta/data/sources/who_associates.csv>
   (`FRO`, `PRI`, `TKL`).
3. A check from WHO's governing-body documents, as pull request #18 made
   it: the entries of
   [WHA78.19](https://apps.who.int/gb/ebwha/pdf_files/WHA78/A78_R19-en.pdf),
   the scale of assessments for 2026–2027, matched to the 194 Member States,
   leave these three.

## Update cycle, terms of use and citation

<!-- about: begin -->
_Written from the `about` record of this source in [`sources.toml`](../../sources.toml); do not edit between the markers._

| | |
| --- | --- |
| update cycle | when the World Health Assembly admits an Associate Member, or one becomes a Member State; how often is not stated |
| licence or terms for reuse | no licence named; WHO's terms for its datasets allow use with attribution to WHO, need WHO's written authorization for any alteration, and exclude use promoting a commercial enterprise (whether they cover xMart REFMART is not yet checked) |
| terms of use | <https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions> |
| citation | WHO, WHO Associate Members (reference data, table REF_COUNTRY, legal status A), 2026. https://xmart-api-public.who.int/REFMART/REF_COUNTRY. |
| checked against the agency | 2026-12-19 |
<!-- about: end -->

**Update cycle.** The list changes when the World Health Assembly admits an
Associate Member, or one becomes a Member State. How often that happens is
not stated on the pages read: not yet checked.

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

- [`who_members`](who_members.md): the same table's status `M`, read the
  same way.
- [`who`](who.md): the WHO regions, which place all three Associate Members.

## History

- PR #18, merged 9 December 2026: added as a list kept by hand,
  `static/who_associates.csv`, from Health Assembly documents; three rows.
- PR #29, merged 18 December 2026: read from WHO's reference data API,
  status `A` of `REF_COUNTRY`, with WHO's label checked; the hand-kept file
  removed; `min_rows` set to 1. No row changed.
- PR #31, merged 18 December 2026: the group takes WHO's own code and label,
  `A` and "Associate Member".
