# country-groupings

[![Daily refresh](https://github.com/jpazvd/test_crmeta/actions/workflows/daily.yml/badge.svg?branch=main)](https://github.com/jpazvd/test_crmeta/actions/workflows/daily.yml)

[![Status of the daily refresh: the latest check, the sources held, the latest release and what is tracked](https://raw.githubusercontent.com/jpazvd/test_crmeta/status/status.svg)](https://github.com/jpazvd/test_crmeta/blob/status/status.json)

The badge is GitHub's own and says whether the latest run passed. The card
is drawn again by every full daily run, from the data it has just published,
and gives the time of that check, the sources held, the latest release and
what is tracked. The same figures are in
[`status.json`](https://github.com/jpazvd/test_crmeta/blob/status/status.json).
A badge that says failing beside a card that is not from today means the
latest run stopped before it drew the card.

Which groupings each country belongs to, as the agencies that define them
publish it: World Bank income level and region, WHO region, SDG region, least
developed countries, UNICEF region and more. One long table, refreshed daily
from what the agencies publish: their APIs wherever they have one, otherwise
their web pages and data files, and a few lists kept by hand in this
repository ([how each source is contacted](docs/SOURCES.md)).

> **Prototype.** This is not an official product of any agency. Each grouping
> belongs to the agency that publishes it; this repository only collects them.

## What you get

The data is on the [`data`](../../tree/data) branch, which only the daily run
writes to.

| file on the `data` branch | what it is |
| --- | --- |
| `country_groupings.csv` | every source in one table |
| `sources/<source>.csv` | the same rows, one file per source |
| `provenance.json` | per published source (not the M49 list): URL, row count, sha256, date it last changed |
| `alerts.json` | sources currently held, with the reason and the start date |
| `reference/m49.csv` | the UN M49 country list the run stamps every row with |
| `reference/country_names.csv` | every published country name, with its code and how it matched the M49 list |
| `catalogue.json`, `catalogue.csv`, `catalogue_classifications.csv` | every source: the agency, the grouping, its licence, terms, update cycle and citation, how it is read, and what is published for it (see below) |
| `codebook.csv` | every published group: the column and value it has in the wide table, with its labels (see below) |
| `country_groupings_wide.csv` | the same groupings, one row per country and a column per classification or group, named and coded by the codebook (see below) |

The table can be read straight from its address, with no account or key:

```
https://raw.githubusercontent.com/jpazvd/test_crmeta/data/country_groupings.csv
```

Each release also carries the table as a SQLite file, built from the CSV.

**The catalogue is for programs.** A client in R, Stata or Python reads it
to show a grouping's licence and citation, or what a source carries, without
reading this README or the fact sheets. The same content comes in three
files, so that each language reads it with what it has built in:

| file | one row or entry per | read with |
| --- | --- | --- |
| `catalogue.json` | source, with every address and classification | Python `json`; R `jsonlite` |
| `catalogue.csv` | source; every value is text, with no line break inside it | Stata `import delimited`; R `read.csv`; Python `csv` |
| `catalogue_classifications.csv` | source and classification, with its groups and countries | the same |

Its columns and keys are fixed: a field may be added, never renamed or
removed, and `schema_version` in `catalogue.json` goes up when one is added.
A test pins them. It is written by every run from `sources.toml` and the
published files, so it changes only when one of those does.

**The codebook is for the wide table.** The table is long: one row per
classification, group and country. The wide table has one row per country
and a column per classification, and its column names and values must be
ones R, Stata and Python all accept. Many agencies give a group no code, so its name
is its code ("Non-Regional Members"). `codebook.csv` gives every published
group a code that serves, the column it goes in, and its labels, one row per
group:

| column | meaning |
| --- | --- |
| `column` | the column of the wide table the group goes in |
| `value` | what that column holds for a member of the group: its `code`, or `1` |
| `source`, `source_agency` | where the group comes from |
| `aggregate_type_id`, `aggregate_type` | the classification, as an id and as its label |
| `groups_per_country` | as the published rows show. `one`: each country is in one group, so the classification is one column, named by its id, that holds the group's code. `several`: some country is in more than one group, a hierarchy (M49's region, sub-region and intermediate region) or lists that overlap (UNCTAD's groups), so each group is a column of its own, `<id>_<code>`, that holds 1 for a member |
| `native_aggregate_code`, `native_aggregate_name` | the group, in the agency's own code and words: its label |
| `code` | the group's code: the agency's code with accents dropped, every run of other characters made `_`, and capitals (`LIC` and `002` stay; "Non-Regional Members" becomes `NON_REGIONAL_MEMBERS`), or a code declared in `sources.toml`. A code that is empty, is `NA` or `NULL`, or is another group's gets a fingerprint (below) |
| `code_from` | `rule` or `sources.toml` |
| `countries` | how many countries are in the group |

Every code and column name follows fixed rules (`pipeline/codebook.py`), so
the same published rows always give the same codebook, and no source is
held for it. No column name has more than 32 characters, Stata's limit: a
longer one keeps its first characters and ends with `_` and a fingerprint,
the first four hexadecimal digits of the SHA-256 of the whole name, in
capitals. No code is one that R or pandas reads as missing (`NA`, `NULL`).
Two classifications whose columns would have one name, in the same
capitals or not, each get their own fingerprint, and so does a column whose
name R or Stata reserves (`if`, `in`, `NA`, `TRUE`, `byte`, `str1` and the
like) or that is one of the wide table's own. The run summary notes every
name made this way, and every
classification whose shape has changed since the last codebook. Where the
rule's name is hard to read, a code, or a shorter start for the column
names, may be declared in `sources.toml`. The codebook's columns are fixed
like the catalogue's: one may be added, never renamed or removed.

**The wide table is for analysis.** `country_groupings_wide.csv` has one row
per country: every country in the UN M49 list, and every other code a source
publishes (Kosovo's `XKX`, for one), in the order of `country_iso3`. Its
first four columns are the country's own, and they are fixed:
`country_iso3`, `country_iso2`, `country_m49` and `country_name`. They come
from the M49 list, or for a code the list does not have, from the value the
published rows give most often. Every other column is one of
`codebook.csv`'s, in its order. A classification with one group per country
holds the group's `code` (`WB_INCOME` holds `LIC`, `LMC`, `UMC` or `HIC`);
the column of a group of a classification with several holds `1` for a
member. A cell is empty where the long table has no row. To label a column
or a value, look it up in `codebook.csv` by `column` and `value`. The table
is built from the published rows and the codebook alone, so it changes only
when they do, and its columns come and go with the groupings.

Read every value as text, as with the long table: otherwise Namibia's `NA`
becomes a missing value, and `004`, Afghanistan's M49 code, becomes `4`.

| language | read it with |
| --- | --- |
| R | `read.csv(url, colClasses = "character", na.strings = character(0), fileEncoding = "UTF-8")` |
| Stata | `import delimited using "url", stringcols(_all) case(preserve) varnames(1) encoding("utf-8") clear` |
| Python | `pandas.read_csv(url, dtype=str, keep_default_na=False)` |

Stata makes the names lower case without `case(preserve)`; they stay
different from one another either way.

The long table's columns, in `country_groupings.csv` and every
`sources/<source>.csv`:

| column | meaning |
| --- | --- |
| `source_agency` | who publishes the grouping |
| `aggregate_type_id`, `aggregate_type` | the classification, as an id and as a name |
| `native_aggregate_code`, `native_aggregate_name` | the group, in the agency's own code and words |
| `country_iso3` | the country's ISO alpha-3 code: the agency's own where it gives one, otherwise matched from the code or name it gives (see "agency's country id" on each source's fact sheet) |
| `country_iso2`, `country_m49` | its ISO alpha-2 and UN M49 codes, from the UN M49 list; empty for an area that list does not carry |
| `native_country_name` | the country's name as the agency writes it |

Every value is text. Read the file with type guessing switched off, or
Namibia's `NA` becomes a missing value.

### Every classification and every group has a code and a label

| | code | label |
| --- | --- | --- |
| the classification | `aggregate_type_id`, e.g. `WB_INCOME` | `aggregate_type`, e.g. `Income Level` |
| the group within it | `native_aggregate_code`, e.g. `UMC` | `native_aggregate_name`, e.g. `Upper middle income` |

None of the four is ever blank; a source that returns a group without a
label fails its checks and is held. Codes and labels are the agency's own.
Two cases to know:

- **An agency that names its groups and gives them no code** (UIS regions,
  African Union regions): the name is used as the code too.
- **UN groups** are coded with their M49 number, written with three digits
  (`002` Africa, `419` Latin America and the Caribbean).

### Membership indicators

Some classifications say only whether a country is in a group: the World
Bank's FCV situations, HIPC, the G20. These hold **one group each**, and a
country has a row if it is a member and no row if it is not. To turn one into
a 0/1 column, mark the countries that have a row. For the World Bank each
such group is its own classification (`WB_FCV`, `WB_HPC`, `WB_OED`); for
UNCTAD they are groups within `UNCTAD_GROUP`, picked by
`native_aggregate_code` (`3916` is the G20). The World malaria report's
endemic countries are one too: `WMR_ENDEMIC`.

Labels are kept exactly as the agency publishes them.

## How the daily run behaves

**It commits only when something changed.** Files are written in a fixed
column and row order with no timestamp inside, so an unchanged source gives
byte-identical files and no commit. The history of the `data` branch is
therefore the history of real changes, and each one is a readable diff. The
status card is the one file a run writes every day, since it gives the time of
the check, so it is kept apart: on the `status` branch, which each full run
replaces with a single commit.

**A source that does not answer is held, not removed.** If a source errors,
does not answer within its time budget (600 seconds, retries included, unless
`budget_seconds` in `sources.toml` says otherwise), returns nothing, or returns
something that fails a check, then:

1. the memberships it last published stay published (only the codes
   stamped from the M49 list are refreshed);
2. `alerts.json` records the source, the reason and the date;
3. an issue labelled `source-alert` is opened, and that day's run goes red.

The hold stays quiet after the first day. When the source passes its checks
again, the entry is removed and the issue closes by itself. No answer is an
alert about the source. It is never read as "these groupings no longer exist".

**Each address is tried up to five times** when it times out, drops the
connection, or answers 429 or a 5xx error, with a pause before each new try
that doubles the one before: 15, 30, 60, then 120 seconds. An address that
never answers so takes at most 525 seconds (five waits of 60 seconds and the
pauses), which every time budget allows for. Any other error, such as a 404,
is not tried again. An answer that is not the file a source asks for is
tried again the same way: the World malaria report's annex must be a whole
zip file, as an `.xlsx` file is, and a web page or a cut-off file in its
place is tried again. If every try fails, the hold's reason says how the
last answer began.

**One classification can be held while the rest of its source updates.** The
World Bank's analytical groups are read one query each. A group that fails
is held by itself, as `world_bank:WB_<code>`: its published rows stay, it
gets its own entry in `alerts.json` and its own issue, and the rest of the
World Bank source updates as usual. If the group list, which gives every
group its label, fails, the labels last published are used and the list is
held as `world_bank:WB_GROUP_LIST`. The source is held whole if its country
list fails, or if more than a quarter of the groups fail at once.

**The checks** a new extraction must pass before it replaces the published
file:

- it has rows, at least `min_rows` of them;
- no required column is blank, country codes are three characters, and no
  membership appears twice;
- it has not lost more than `max_shrink` of its rows;
- no classification, and no single group, has lost every member.

The last two can be real: an agency does retire a group. A person accepts
that by running the workflow by hand and naming the source in `accept`. An
empty answer can never be accepted. To retire a source, set `enabled = false`
in `sources.toml` and delete its file from the `data` branch.

**Each run's summary says what was read, how, and what came of it.** It is
on the run's page under Actions, and each release carries it as its notes.
In order:

1. one row per source: how the agency was contacted (API, HTML, static or
   other, as below), its status (new, changed, unchanged, held), what the
   agency identifies a country by, rows published, groups, unique country
   codes, countries with a group, blank fields, rows added and removed, and
   why a source was held;
2. which sources are held and which recovered;
3. **how each source is contacted**: the four ways explained, how many
   sources use each, and for each source its format and main address;
4. the same counts by agency, with the ways its sources are contacted;
5. every published country name checked against the UN M49 list.

## Sources

Every source is contacted in one of four ways. The table below names the way
for each; [`docs/SOURCES.md`](docs/SOURCES.md) lists every source with its
format and every address it reads.

**Each source has a fact sheet**, `docs/sources/<source>.md`, linked in the
table below: what the agency publishes, what this table carries of it, how
it is read and checked, the decisions taken for it, how to check it by hand,
the agency's update cycle, terms of use and citation, related sources here,
and its history. Its "At a glance" block is written from `sources.toml` by
`python -m pipeline sources-doc`, and a dated snapshot of the published
groups by the same command with `--snapshot`; the rest is written by hand.
The offline tests fail when a source has no sheet, a sheet has a section
still to write, or its "At a glance" block is out of date.

| contacted by | what it means |
| --- | --- |
| **API** | a data service the agency runs for programs. The pipeline sends a query and gets data back, as JSON, XML or CSV (SDMX for BIS, OECD and UNICEF). |
| **HTML** | a web page written for people. The pipeline reads the list out of the page's HTML. A change to the page's layout can break the reading; the source is then held, not emptied. |
| **static** | not contacted during the run: a list kept by hand in this repository, `static/<name>.csv`, with `static/<name>.md` saying where it was copied from and when. It changes only when a person edits it. |
| **other** | a file the agency publishes for download (CSV, Excel, a zip of CSV files), or the data file behind one of its web pages. The pipeline downloads and reads it. |

An API is used wherever the agency has one that gives the same information.
A web page or a file is read only when the agency publishes the list no
other way, and a list is kept by hand only when a program cannot read it at
all. The way of contact comes from `read_from` in `sources.toml`;
`docs/SOURCES.md` is written from that file by `python -m pipeline
sources-doc`, and the offline tests fail if the two disagree.

<!-- sources table: begin -->
_Written from the `about` records in [`sources.toml`](sources.toml) by `python -m pipeline sources-doc`; do not edit between the markers._

| agency | source | contacted by | groupings |
| --- | --- | --- | --- |
| African Development Bank | [afdb](docs/sources/afdb.md) | static (kept by hand) | regional and non-regional member countries |
| African Union | [au](docs/sources/au.md) | HTML | the five African Union regions |
| Asian Development Bank | [adb](docs/sources/adb.md) | static (kept by hand) | regional and nonregional members |
| Asian Infrastructure Investment Bank | [aiib](docs/sources/aiib.md) | other (JavaScript data file behind a web page) | regional, non-regional and prospective members |
| Bank for International Settlements | [bis](docs/sources/bis.md) | API (SDMX, as JSON) | advanced economies, emerging market and developing economies, offshore centres, and their regional sub-groups |
| Caribbean Development Bank | [cdb](docs/sources/cdb.md) | HTML | borrowing and non-borrowing members |
| Economic and Social Commission for Asia and the Pacific | [escap](docs/sources/escap.md) | static (kept by hand) | members and associate members, and the five subregions of ESCAP's subregional offices |
| Economic and Social Commission for Western Asia | [escwa](docs/sources/escwa.md) | static (kept by hand) | member States, and the Arab region and subregions of the Arab Sustainable Development Report 2024 |
| Economic Commission for Africa | [eca](docs/sources/eca.md) | static (kept by hand) | the subregions of ECA's subregional offices: Central, Eastern, North and Southern Africa (West Africa's list was not found) |
| Economic Commission for Europe | [ece](docs/sources/ece.md) | static (kept by hand) | member States |
| Economic Commission for Latin America and the Caribbean | [eclac](docs/sources/eclac.md) | static (kept by hand) | member States and associate members |
| European Bank for Reconstruction and Development | [ebrd](docs/sources/ebrd.md) | HTML | shareholders |
| Food and Agriculture Organization of the United Nations | [fao](docs/sources/fao.md) | HTML | Low-Income Food-Deficit Countries, as a membership indicator |
| Gavi, the Vaccine Alliance | [gavi](docs/sources/gavi.md) | HTML | countries eligible for Gavi support, by phase: initial self-financing, preparatory transition, accelerated transition |
| Gavi, the Vaccine Alliance | [gavi_partners](docs/sources/gavi_partners.md) | HTML | Gavi's partner countries (eligible now or formerly), by region |
| Inter-American Development Bank | [idb](docs/sources/idb.md) | HTML | borrowing and non-borrowing member countries |
| Islamic Development Bank | [isdb](docs/sources/isdb.md) | HTML | member countries |
| New Development Bank | [ndb](docs/sources/ndb.md) | HTML | founding, new and prospective members |
| Organisation for Economic Co-operation and Development | [oecd](docs/sources/oecd.md) | API (SDMX, as XML) | fragile contexts (contexts in high and extreme fragility), as a membership indicator |
| UNESCO Institute for Statistics | [uis](docs/sources/uis.md) | other (zip of CSV files) | UIS regions, and UNESCO's list of small island developing States |
| United Nations Children's Fund | [unicef](docs/sources/unicef.md) | API (SDMX, as CSV) | UNICEF reporting regions, programme regions and two Strategic Plan groups |
| United Nations Children's Fund | [vas_priority](docs/sources/vas_priority.md) | static (kept by hand) | vitamin A supplementation priority countries, as a membership indicator |
| United Nations Conference on Trade and Development | [unctad](docs/sources/unctad.md) | other (CSV file) | developing and developed economies by region, LDCs, LLDCs, SIDS, and the membership of the OECD, G20, G-77, European Union, BRICS, MERCOSUR and others |
| United Nations Population Fund | [unfpa](docs/sources/unfpa.md) | static (kept by hand) | the six UNFPA regions |
| United Nations Statistics Division | [unsd](docs/sources/unsd.md) | API (JSON) | SDG regions, continental (M49) regions, the older MDG regions, LDC, LLDC, SIDS and their sub-groups |
| World Bank | [world_bank](docs/sources/world_bank.md) | API (JSON) | region, income level, lending status (IBRD, Blend, IDA), administrative region, and analytical groups as membership indicators: FCV situations, HIPC, small states, OECD members, European Union, euro area, Arab World, demographic-dividend groups and others |
| World Bank Group | [wbg](docs/sources/wbg.md) | HTML | member countries of IBRD, IDA, IFC, MIGA and ICSID |
| World Health Organization | [who](docs/sources/who.md) | API (JSON) | the six WHO regions, coded AFR, AMR, EUR, EMR, SEAR and WPR, with every country, territory and area WHO places in one |
| World Health Organization | [who_associates](docs/sources/who_associates.md) | API (JSON) | WHO's Associate Members, as a membership indicator |
| World Health Organization | [who_members](docs/sources/who_members.md) | API (JSON) | WHO Member States, as a membership indicator |
| World Health Organization | [wmr](docs/sources/wmr.md) | other (Excel file) | malaria-endemic countries and areas, as a membership indicator |
<!-- sources table: end -->

One more query runs every day: the **UN M49 country list**
([m49](docs/sources/m49.md)). It is not a grouping. It stamps every row of every source with the country's M49 code,
and it is kept at `reference/m49.csv`.

**Every published country name is checked against that list each day.** The
last section of the run's summary counts, for each source, the distinct pairs
of country code and name whose name is the M49 name for the code, another
spelling `pipeline/names.py` gives the same code, another country's name (one
of the two is wrong), or not matched. It lists every name that is another
country's or not matched, with the closest M49 name as a hint for a person,
and any name that is given two codes. It is a report and holds nothing. The
same pairs are kept at `reference/country_names.csv`, so a list that has names
and no codes can be matched the same way.

Endpoints and thresholds are in [`sources.toml`](sources.toml), and every
address, by way of contact, in [`docs/SOURCES.md`](docs/SOURCES.md). Every one
is public and needs no key.

**The Asian Development Bank and the African Development Bank are kept by
hand.** Their sites answer a program with a browser check instead of the
page. Getting past that would mean pretending to be a browser, which this
pipeline does not do, so their member lists are hand-kept files (see below).

**Sources that give names, not codes.** The bank pages, the African Union,
FAO, Gavi and the World malaria report name countries without coding them.
Names are matched to ISO codes without guessing. The banks, Gavi and the
World malaria report use `pipeline/names.py`. The African Union uses its own
table of member names in `pipeline/sources/au.py`. FAO takes the code from
each country's link (`iso3=`), or else from the exact M49 name. A spelling
nobody has declared leaves the country code empty, the checks fail, and the
source is held until a person declares the spelling. One exception, for now:
on the IDB's pages a name that nobody has declared is skipped, not left
empty (see [its fact sheet](docs/sources/idb.md)). "Prospective members" are kept as their
own group, under the bank's own heading, and are not members.

**Not read from the UN tree:** its "Custom groupings of data providers" (DAC
members, WTO members, ILO regions and others). The API lists those by name
only, with no member countries.

**Not included: Gavi's catalytic phase.** Gavi publishes a rule for this
phase, not a list of countries. Under its 2026 funding guidelines (Part C,
section 6), a country qualifies if the World Bank classifies it as
lower-middle income or it is eligible to borrow from the International
Development Association, unless it is already in one of the three phases in
`GAVI_ELIGIBILITY`. This table carries only lists an agency publishes, so it
does not compute this one. Anyone can apply the rule to the table itself:
take the countries with `WB_INCOME` = `LMC` or `WB_LENDING` = `IDX` or
`IDB`, and drop those with a `GAVI_ELIGIBILITY` row. That gives the rule's
answer for the World Bank's current classification, which may differ from
the list Gavi uses (Gavi may apply another year's data or treat particular
economies differently).

**Lists kept by hand.** A grouping that a program cannot read from the agency
(a table in a report, a page behind a browser check) is kept as
`static/<name>.csv`, beside `static/<name>.md`, a note of where it was read,
on what date, and how to update it. Its country codes are written in by
hand. It changes only through a pull request and goes through the same checks
as a queried source. Its table in `sources.toml` states how many rows it has
(`rows`), so a line lost or doubled in an edit holds it instead of being
published. It does not follow the agency by itself: it is as current as the
date in its note.

| list | from | members | last checked |
| --- | --- | --- | --- |
| [`static/adb.csv`](static/adb.md) | ADB's members page (Internet Archive copy of 26 Nov 2026), plus Israel from the UN Treaty Collection | 69 | 9 Dec 2026 |
| [`static/afdb.csv`](static/afdb.md) | AfDB's member countries page (Internet Archive copy of 4 Nov 2026) | 81 | 9 Dec 2026 |
| [`static/unfpa.csv`](static/unfpa.md) | the "Where we work" pages of UNFPA's six regional offices and two sub-regional offices | 153 | 9 Dec 2026 |
| [`static/vas_priority.csv`](static/vas_priority.md) | UNICEF's vitamin A workbook on data.unicef.org (Internet Archive copy of 4 May 2026) | 64 | 9 Dec 2026 |
| [`static/eca.csv`](static/eca.md) | ECA's subregional office pages (two live, two archived); West Africa not found | 39 | 9 Dec 2026 |
| [`static/ece.csv`](static/ece.md) | UNECE's member States page (Internet Archive copy of 1 Oct 2025) | 56 | 9 Dec 2026 |
| [`static/eclac.csv`](static/eclac.md) | ECLAC's member States page (Internet Archive copy of 6 Oct 2026) | 60 | 9 Dec 2026 |
| [`static/escap.csv`](static/escap.md) | ESCAP's members page and its five subregional office pages | 119 | 9 Dec 2026 |
| [`static/escwa.csv`](static/escwa.md) | ESCWA's member States page (Internet Archive copy of 14 May 2026) and the Arab Sustainable Development Report 2024 | 68 | 9 Dec 2026 |

## Branches

| branch | holds | who writes to it |
| --- | --- | --- |
| `main` | the code; the daily run executes from here | pull requests only |
| `dev` | work in progress, merged into `main` by pull request | contributors |
| `data` | the published files and their history | the daily run only |
| `status` | the status card at the top of this page, `status.svg`, and its figures, `status.json`: one commit, replaced by every full run | the daily run only |

## Running it yourself

Python 3.11 or later; no packages to install.

```
git worktree add data data               # attach the data branch at ./data
python -m unittest discover -s tests     # offline, no network
python -m pipeline check                 # the published data is intact
python -m pipeline run                   # fetch and write what changed
python -m pipeline build-db build/country_groupings.db
python -m pipeline sources-doc           # rewrite docs/SOURCES.md and the sheets' At a glance
python -m pipeline sources-doc --snapshot   # also recount each sheet's snapshot from ./data
python -m pipeline status --out build/status  # draw the status card from ./data
```

`run` exits 3 on the day a hold starts and 0 otherwise. Without the first
line it starts from an empty `data/` folder and writes everything afresh.

## Adding a source

1. Add `pipeline/sources/<id>.py` with `parse(payload)` and `fetch(config)`,
   returning rows with the columns above.
2. Register it in `pipeline/sources/__init__.py`.
3. Add its table to `sources.toml` with `min_rows` and `max_shrink`, its
   `agency`, its `country_id` (what the agency identifies a country by) and
   its `read_from` (how it is read: one of the values in `READ_FROM` in
   `pipeline/run.py`, which also gives its way of contact). Prefer the
   agency's API whenever it has one.
4. Run `python -m pipeline sources-doc`. It rewrites `docs/SOURCES.md` and
   gives the source a fact sheet, `docs/sources/<id>.md`, with its "At a
   glance" block written and each other section marked to write. Write them,
   and add the source to the table under "Sources" with a link to its sheet;
   the tests fail until every section is written. Commit both pages.
5. Add a small recorded payload under `tests/fixtures/` and a test of `parse`.

Entries an agency lists that are not current countries are left out in one
of two ways, never by guessing from the shape of a code:

- **By name**, where the agency gives names: the banks declare them in
  `NOT_COUNTRIES` (`pipeline/sources/dev_banks.py`). A name nobody has
  declared leaves the country code empty, fails the checks and holds the
  source.
- **By the M49 list**, where the agency gives codes in a tree (UNSD, UNCTAD,
  BIS): an area the M49 list gives no ISO alpha-3 is left out, and the count
  of those is capped by `max_unmapped` in `sources.toml`. Beyond the cap the
  source is held, so a broken join cannot empty it quietly.

One entry is kept for now: UIS lists "Sudan (pre-secession)" (`XDN`) beside
Sudan and South Sudan (see [its fact sheet](docs/sources/uis.md)).

## Layout

```
sources.toml                 the sources, their endpoints and thresholds
docs/SOURCES.md              how each source is contacted, written from sources.toml
docs/sources/                one fact sheet per source
docs/HANDOVER.md             where the project stands, its rules and open decisions
pipeline/cli.py              the commands: run, check, build-db, alerts, sources-doc, status
pipeline/run.py              one run: fetch, check, hold or write, and its summary
pipeline/http.py             every request: five attempts, doubling pauses
pipeline/validate.py         the checks
pipeline/schema.py           the columns every source is written in
pipeline/store.py            deterministic CSV and JSON
pipeline/sdmx.py             names from an SDMX codelist
pipeline/sources/            one module per source, plus the M49 list and hand-kept lists
static/                      the hand-kept lists, each with a note of its origin
pipeline/names.py            country names to ISO codes, by declared spellings only
pipeline/name_check.py       every published name against the M49 list
pipeline/catalogue.py        the catalogue: catalogue.json and its two CSV files
pipeline/codebook.py         codebook.csv: a code, a column and labels for every group
pipeline/wide.py             country_groupings_wide.csv, from the codebook
pipeline/alerts.py           holds as GitHub issues
pipeline/sqlite_build.py     the SQLite file, built from the CSV
pipeline/sources_doc.py      writes docs/SOURCES.md
pipeline/fact_sheets.py      writes and checks the generated blocks of docs/sources/
pipeline/status.py           the status card at the top of this page, from the published data
tests/                       offline tests and recorded payloads
.github/workflows/daily.yml  the daily run
```

## Licence and citation

The code is under the [MIT licence](LICENSE). To cite it, use
[`CITATION.cff`](CITATION.cff), or the "Cite this repository" button on
GitHub.

The licence covers the code only. The groupings on the `data` branch remain
the work of the agency named in `source_agency`, under that agency's own
terms of use. Cite the agency for any grouping you use.

## Open points

- **Each agency's terms of use** are recorded in its `about` record and its
  fact sheet, as read on 19 December 2026. For 12 sources they are not yet
  checked, and some agencies allow only personal or non-commercial use (see
  [`docs/HANDOVER.md`](docs/HANDOVER.md)).
- **Names of ids.** `WB_LENDING` and `WB_ADMIN_REGION` are this repository's
  choice and may need aligning with ids used elsewhere.
- **Schedules pause on quiet repositories.** GitHub disables a scheduled
  workflow in a public repository after 60 days without repository activity.
  Since this one commits only on change, a long quiet stretch can trigger it.
