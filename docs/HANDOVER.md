# Handover

Where this project stands, the rules it keeps, what is still open, and what
to do next. Written 9 December 2026, at the end of the session that built it,
and brought up to date on 18, 19 and 20 December 2026. The [README](../README.md) is the
reference for how the pipeline works; this note is for whoever picks the work
up next.

## Where things are

| what | where |
| --- | --- |
| code | branch `main` (pull requests only, admins included); `dev` is the integration branch |
| published data | branch `data`, written only by the daily workflow |
| the table | <https://raw.githubusercontent.com/jpazvd/test_crmeta/data/country_groupings.csv> |
| the wide table | <https://raw.githubusercontent.com/jpazvd/test_crmeta/data/country_groupings_wide.csv>, one row per country, built from `codebook.csv` beside it |
| releases | one per day the data changes, tagged `data-YYYY-MM-DD`: the table, the wide table, a SQLite file, the codebook, the catalogue, `provenance.json`, `alerts.json` |
| daily run | `.github/workflows/daily.yml`, every day at 05:23 UTC, and by hand |
| status card | the top of the README: GitHub's badge for the run, and `status.svg` from branch `status`, with its figures in `status.json`; one commit, replaced by every full run |
| how each source is contacted | [`SOURCES.md`](SOURCES.md): API, HTML, static or other, with every address; written from `sources.toml` by `python -m pipeline sources-doc` |
| one fact sheet per source | [`sources/`](sources/): what the agency publishes, what is carried, how it is read and checked, decisions, how to check by hand, terms and citation, history |
| a client that reads the table | the crmeta clients, `source="public"`: [jpazvd/crmeta-dev#10](https://github.com/jpazvd/crmeta-dev/pull/10), open, Python and R only |

On 20 December 2026 the table held **10,786 rows in 76 classifications**
(four more than on 19 December: AIIB's prospective members), from 31
sources and the UN M49 list. By the way each is contacted
([`SOURCES.md`](SOURCES.md)):

- **API (8, and the M49 list):** World Bank; WHO regions, WHO Member States
  and WHO Associate Members (WHO's reference data API); UNSD; UNICEF, OECD
  and BIS (SDMX).
- **HTML (10):** African Union, FAO, World Bank Group, EBRD, IDB, CDB, IsDB,
  NDB, Gavi eligibility, Gavi partner countries.
- **Other (4):** the World malaria report (an Excel file), UIS (a zip of
  CSV files), UNCTAD (a CSV file), AIIB (the data file behind its page).
- **Static, kept by hand (9), in `static/`:** ADB, AfDB, UNFPA, UNICEF
  vitamin A priority countries, ECA, ECE, ECLAC, ESCAP, ESCWA. Each has a
  `.md` note beside it: sources, date last checked, how to update.

## What changed on 18 December 2026

Five releases (pull requests #25 to #34), each confirmed by a run by hand.
The README describes how each piece works.

- **The daily run no longer runs out of time.** The scheduled runs of 11 and
  18 December were cancelled at the 15-minute job limit: the World Bank's 33
  queries, one after another against a slow API. Each source now has a time
  budget (300 seconds unless `budget_seconds` says otherwise) and is held if
  it runs over; the World Bank's groups are fetched six at a time; the job
  limit is 30 minutes; the log gives one line per source with its status
  and time. The red runs of 16 and 17 December were holds starting (EBRD
  dropped a connection, the malaria report's file came back broken, the
  World Bank's group list timed out); they cleared on the next good run.
- **The World Bank is held one group at a time** (rule 2). If its group
  list fails, the labels last published are used; the source is held whole
  only if its country list fails or more than a quarter of its groups fail
  at once. Before this, one failed query held the whole source: the group
  list on 17 December, the LDC group on 18 December (issue #24). The next
  run, with this change, read it in full.
- **WHO's membership comes from WHO's reference data API** (xMart REFMART,
  table `REF_COUNTRY`), not from WHO's countries page and a hand-kept list
  of Associate Members. Each group now has WHO's own code and label: `M`
  "Member State", `A` "Associate Member". The classification ids
  (`WHO_MEMBERS`, `WHO_ASSOCIATE_MEMBERS`) and the countries (194 and 3) did
  not change.
- **WHO's regions come from the same API** (table `REF_GROUPS_CURRENT`,
  groups of type `WHO_REGION`), not from the Global Health Observatory. All
  227 areas published before kept their region; 11 territories and areas
  were added (238 in all); six country names now follow WHO's reference
  spelling. The regions keep the codes AFR, AMR, EUR, EMR, SEAR and WPR,
  which the API gives as each region's legacy code; its numeric codes (953
  to 960) are not used.
- **`provenance.json` follows a source's address** even when its rows do not
  change, so it always names where each list is read from.
- **EBRD's `shareholders.table.html`** was checked: it serves the same list
  as `shareholders.html`, the page read, so nothing changed.

## What changed on 19 December 2026

Seven pull requests into `dev` (the first two late on 18 December, after the
section above was written), each released to `main` and confirmed by a run
by hand, and one more that adds the fact sheets.

- **The run summary counts and checks every source** (#37 and #39, late on
  18 December): per source, its groups, unique country codes, countries with
  a group, what the agency identifies a country by (`country_id` in
  `sources.toml`) and any blank field.
- **A table by agency** (#41): the same counts once per agency, over all of
  its sources, and for the whole table.
- **Every published country name is checked against the UN M49 list**
  (#45): each pair of code and name is the M49 name, another spelling,
  another country's name, or not matched; the unmatched are listed with the
  closest M49 name as a hint. 39 spellings were declared in
  `pipeline/names.py`. Every pair is kept at `reference/country_names.csv`.
  It reports and holds nothing. Four names remain unmatched (see below).
- **Each address is tried five times, with doubling pauses** (#48, #50):
  15, 30, 60 and 120 seconds, so at most 525 seconds for an address that
  never answers. The default time budget is 600 seconds, the World Bank's
  720, and the job limit 60 minutes.
- **The summary says how each agency is contacted** (#51): API, HTML,
  static or other, with a section that explains the four and gives each
  source's format and address. [`SOURCES.md`](SOURCES.md) is written from
  `sources.toml` by `python -m pipeline sources-doc`.
- **One fact sheet per source**, in [`sources/`](sources/). Its "At a
  glance" block is written from `sources.toml`, its snapshot of the published
  groups from the data branch, and the rest by hand. The offline tests check
  the sheets; in the daily run that check only warns, so documentation never
  stops the data.
- **An `about` record per source, and a catalogue for programs.** Each
  table in `sources.toml` has an `[<source>.about]` table: the agency's
  name, the grouping, its page, licence, terms, update cycle and citation,
  and the date they were checked (19 December 2026 for all). The run
  publishes them, with how each source is read and what is published for
  it, as `catalogue.json`, `catalogue.csv` and
  `catalogue_classifications.csv` on the data branch, for R, Stata and
  Python to read with what they have built in. The README's table of
  sources is written from the same records.
- **Holds that day, all cleared by the next run:** EBRD (it dropped the
  connection, #43) and the World malaria report (its file came back broken,
  #44), then the World Bank's South Asia group (`world_bank:WB_CSA`, timed
  out, #47). No published row was lost.

## What changed on 20 December 2026

Five pull requests into `dev` (#56, #57, #60, #61 and #64), released to
`main` three times (#59, #62 and #65), each release followed by a run by
hand. Then #66, which adds a status card to the README.

- **AIIB's prospective members are all read** (#56). Its reader took only
  the first column of the prospective members' table, so four countries
  were missing (BOL, COL, NGA and VEN). It now reads both columns, and
  the list has 111 rows, as AIIB states. The fact sheet's snapshot was
  recounted (#60).
- **A codebook for a wide table** (#57). `codebook.csv` on the data branch gives
  every published group a code and a column name that R, Stata and Python
  all accept (at most 32 characters, Stata's limit), with its labels, and
  says whether its classification puts each country in one group (one
  column, holding the code) or some country in several (a column per group,
  holding 1), as the published rows show. `pipeline/codebook.py` makes
  every code and column name by fixed rules, so the same rows always give
  the same codebook and no source is held for it: where the plain rule's
  name does not serve (over 32 characters, `NA`, empty, or another's), a
  fallback cuts it or adds a fingerprint from its SHA-256, and the run
  summary notes it. For names easier to read, the codes of ESCWA's
  subregions and of six UIS regions are declared in `sources.toml`, and
  UNICEF's reporting regions have a shorter start for their columns
  (`UNICEF_REP_REG`); without them, 13 column names would end with a
  fingerprint. On the published data of 19 December: 336 groups, 275
  columns (64 classifications with one group per country, 211 columns for
  the 12 with several), and nothing to note.
- **The wide table** (#61). `country_groupings_wide.csv` on the data branch has
  one row per country (every country in the M49 list and every other
  published code: 252 rows, with CHI, TWN, XDN and XKX), then the country's
  own columns (`country_iso3`, `country_iso2`, `country_m49`,
  `country_name`), then the codebook's 275 columns in its order. A cell
  holds the group's code, or 1 for a column per group, where the long
  table has the row, and is empty where it has none; every row of the long
  table is a filled cell, and every filled cell a row (10,786 on the data
  of 20 December). `pipeline/wide.py` builds it from the codebook the run
  has just written, and the daily release attaches it. For it, the
  codebook now also keeps column names off the wide table's own, off names
  R or Stata reserves (`in`, `NA`, `byte`, `str1`), and apart when capitals
  are ignored, since Stata's `import delimited` makes names lower case by
  default. None of these applied to the published data, so the codebook
  did not change. Read in R (`read.csv`), Stata (`import delimited`) and
  Python (pandas) as the README says: 252 rows and 279 columns in each,
  names unchanged, `NA` and `004` kept.
- **Held that day:** the World malaria report, twice, each time because
  its file was not a zip file: #58, from the scheduled run until the run
  after the first release (#59), and #63, from the run after the second
  release (#62, 14:35 UTC) until the run after the third (#65, 15:11
  UTC). No published row was lost.
- **The malaria report's annex is tried again when it is not a zip file**
  (#64).
  `http.get` takes a check of the body (`valid`); a body it refuses is
  tried again like a server error, with the same attempts and pauses, and
  if every try fails the hold's reason gives the body's size and how it
  began. The malaria report asks for a whole zip file (`http.is_zip`).
  The cause of the bad answers is still unknown: the address served the
  real file on the tries made by hand, and at the first try in the run
  after the release, which closed #63.
- **A status card at the top of the README** (#66). GitHub's own badge
  says whether the latest run passed. Below it, a card drawn by
  `pipeline/status.py` from the data just published gives the time of the
  latest full check, the sources held, the latest release, and the
  institutions, sources, classifications, groups, and countries and
  territories tracked. Since it gives the time, it changes every run, so it
  is not kept on the data branch (rule 1) but on the `status` branch,
  which each full run replaces with one commit that has no parent. A run
  with `only` leaves it alone. The owner chose this branch and this layout
  on 20 December.

## The rules this project keeps

These were settled with the owner; keep them when adding anything.

1. **Commit only on change.** Files are written byte-for-byte reproducibly; an
   unchanged source makes no commit. The README's status card, which gives
   the time of each check, is kept apart for this reason, on the `status`
   branch.
2. **Hold, never delete.** A source that fails, returns nothing or fails a
   check keeps its last published rows; the hold goes to `alerts.json` and a
   `source-alert` issue. No answer never means "the grouping is gone". A
   source made of separate queries (the World Bank's groups) holds only the
   classification that failed, as `<source>:<classification>`, and updates
   the rest.
3. **Every classification and every group has a code and a label.** Where an
   agency gives a group no code, its name is the code.
4. **Only lists an agency publishes.** The table does not compute groupings
   from rules (see the README note on Gavi's catalytic phase), and it does not
   copy other agencies' groupings that a source happens to repeat.
5. **Only the agency's own public publications.** A hand-kept list is read
   from the agency's own page or document, never from a copy held elsewhere
   that is not public.
6. **No guessing of names.** `pipeline/names.py` resolves only declared
   spellings; an unknown one empties the code and holds the source. Where a
   source carries codes, use them.
7. **No getting past bot checks.** A site that answers a program with a
   browser check is not read by the pipeline; its list is kept by hand. Copies
   from the Internet Archive were used only where the owner approved it, case
   by case. Each note names the archive copy it was read from, and its date;
   the approvals themselves are not recorded in the notes.
8. **Hold a list to the number its source states** wherever the source
   states one (World Bank Group, Gavi), and every hand-kept list states
   its row count in `sources.toml`. WHO's reference data API states no
   count, so WHO's lists are held by the usual checks.
9. **One source per page,** so one page changing shape holds one list.
10. **APIs first.** Where an agency gives the same list through an API and
    on a web page, the API is read; a page is read only when no API gives
    the same information. (Set by the owner on 18 December 2026.)
11. **Workflow:** `feat/*` or `docs/*` from `dev`, pull request into `dev`,
    release by a `dev` to `main` pull request merged with a merge commit, then
    fast-forward `dev` to `main` (`git push origin origin/main:dev`) and run
    the workflow once by hand. The owner merges; merged branches are deleted
    only when the owner asks.

## Open decisions

- **ECLAC still lists the United States** as a member State, with its January
  2026 withdrawal notice. Kept as listed; drop it when ECLAC's page does.
- **WHO still lists the United States** among its 194 Member States, its
  withdrawal pending before WHO's governing bodies. The daily run follows
  WHO's reference data API, which lists it as a Member State.
- **ECA is incomplete:** West Africa's countries and ECA's list of its 54
  member States were not found published anywhere. North Africa comes from a
  2020 page; Southern Africa's wording is old.
- **The crmeta public route** (crmeta-dev#10) is open; the Stata client does
  not have it yet.
- **Transfer** of this repository to the organisation that will own it is
  planned, not done.
- **Four country names the M49 list does not match:** ADB's "Taipei,China"
  (`TWN`), the African Union's "Sahrawi Arab Democratic Republic" (`ESH`),
  UIS's "Sudan (pre-secession)" (`XDN`) and the World Bank's "Channel
  Islands" (`CHI`). None is in the M49 list, so matching them would need
  declared additions to the master list. Not yet decided.
- **The malaria report's file sometimes comes back broken** (#23, #44, #58,
  #63). Since 20 December such an answer is tried again within the run, and
  a hold that still happens says what came back. If the holds go on, that
  reason shows whether the host sends a web page in place of the file.
- **Some agencies' terms restrict reuse.** The terms read on 19 December
  allow only personal or non-commercial use, or no redistribution, for AIIB,
  the AU, the EBRD, ECA (the UN site terms), FAO, the IsDB, UNFPA, UNICEF and
  the World Bank Group. This repository republishes their member lists, and
  whether a list of members falls under those terms is for the owner to
  decide. Each source's terms are in its `about` record and fact sheet.
- **Groupings that restate other agencies' groupings.** The World Bank
  `groups` include its copies of LDC, OECD members, European Union, euro area
  and Arab World, which rule 4 would leave to the agency that decides them.
  Kept for now; not decided.
- **Labels the agency does not write that way.** FAO's title is
  "Low-Income Food-Deficit Countries"; `pipeline/sources/fao.py` drops the
  hyphens. UIS's classifications are labelled "UIS" and "UNESCO", and its
  "World" group (every country) is kept, while UNSD, UNCTAD and BIS leave
  their totals out. The OECD's group falls back to this repository's own
  label when the names query fails. Changing any of these changes published
  rows.

## Loose ends

- **Hand-kept lists age.** None follows its source; each is as current as the
  date in its note. Check them against their sources from time to time.
- **Terms of use not yet checked** for 12 sources: ADB, AfDB, ECE, ECLAC,
  ESCWA, IDB, the OECD, M49 and UNSD (un.org) and UIS (unesco.org) refuse a
  program; ESCAP and NDB link no terms. The licence of the World malaria
  report is not checked either. They need a person with a browser.
- **Faults found while writing the fact sheets,** each recorded in its sheet.
  AIIB's was fixed in PR #56 (its reader now takes both columns of the
  prospective members' table: 111 rows, as AIIB states). Not fixed yet:
  - IDB: a name nobody has declared is skipped, not left empty, so up to two
    members could vanish within its 5% limit without a hold.
  - World Bank Group: the check against the number the page states is
    skipped, without a word, if the page stops stating it.
  - `provenance.json` keeps the address templates of `uis` (`{month}`) and
    `wmr` (`{edition}`) unfilled, so it does not record which release was
    read; the M49 list has no entry.
  - UNICEF: if the codelist query fails, every group name is empty and the
    source is held. The code's comment said the names were a courtesy; it now
    says what happens.
- **The data branch's README is out of date.** It describes four of the
  files there (the table, the files per source, `provenance.json` and
  `alerts.json`), not the catalogue, the codebook, the wide table or
  `reference/`. The pipeline does not write it, and the data branch is
  written only by the daily workflow, so bringing it up to date means
  either the pipeline writing it or one commit to the data branch by hand.
  Not decided.
- **UIS also reads a zip file,** and could ask for a whole one in the same
  way (`valid=http.is_zip`), as the malaria report does since #64. Not
  done.
- **Loss limits with no reason recorded:** `max_shrink` is 10% for CDB, 30%
  for NDB, and 25% for FAO and the OECD, against 5% for most sources.
- **GitHub pauses scheduled workflows** in a public repository after 60 days
  without activity; because the run commits only on change, a quiet stretch
  can trigger it. Watch for it, or re-enable the workflow when it happens.
- **Ids are this repository's choice** in places (`WB_LENDING`,
  `WB_ADMIN_REGION`, `WMR_ENDEMIC`, the hand-kept ones) and may need aligning
  with ids used elsewhere. So are the codebook's declared codes: `ARAB` and
  `CONFLICT` for ESCWA, and `CEE`, `EAP`, `LAC`, `NAWE`, `SWA` and `SSA` for
  UIS's regions.
- **Sources looked at and not added:** Eurostat and IMF (memberships only in
  free text), WTO, UNDP and HDX (need a key), Gavi's catalytic phase (a rule,
  not a list), and the other groupings in WHO's reference data (its
  `REF_GROUPS_CURRENT` table repeats UNSD and World Bank groupings; rule 4).
- **The World Bank API is the least steady source.** It timed out on 17
  and 18 December, and on the afternoon of 18 December answered HTTP 502
  for most of its groups. Its holds clear by themselves; if one lasts,
  check the API before the code.

## Next step

Decide the four unmatched names. Merge crmeta-dev#10 and port the public
route to the Stata client. Fix the faults the fact sheets found (AIIB's is
fixed; the others remain). Check the 12 sources
whose terms are not yet checked, and decide on the terms that restrict
reuse, before the transfer.

Then decide two things about the wide table: whether a non-member's cell
of a column per group should read 0 rather than be empty (an empty cell
says only that the long table has no row), and whether the SQLite file
should carry the wide table too.

## Running it

Python 3.11 or later, standard library only.

```
git worktree add data data
python -m unittest discover -s tests
python -m pipeline check
python -m pipeline run --only "who gavi"   # space-separated source ids
python -m pipeline sources-doc             # docs/SOURCES.md and the fact sheets' At a glance
```

To try a change against the published data without touching it, copy the
data branch to a scratch folder (`git -C data archive HEAD | tar -x -C DIR`)
and run with `--data DIR`; run twice to confirm the second run changes
nothing.
