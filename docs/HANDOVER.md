# Handover

Where this project stands, the rules it keeps, what is still open, and what
to do next. Written 9 December 2026, at the end of the session that built it.
The [README](../README.md) is the reference for how the pipeline works; this
note is for whoever picks the work up next.

## Where things are

| what | where |
| --- | --- |
| code | branch `main` (pull requests only, admins included); `dev` is the integration branch |
| published data | branch `data`, written only by the daily workflow |
| the table | <https://raw.githubusercontent.com/jpazvd/test_crmeta/data/country_groupings.csv> |
| releases | one per day the data changes, tagged `data-YYYY-MM-DD`: the CSV, a SQLite file, `provenance.json`, `alerts.json` |
| daily run | `.github/workflows/daily.yml`, every day at 05:23 UTC, and by hand |
| a client that reads the table | the crmeta clients, `source="public"`: [jpazvd/crmeta-dev#10](https://github.com/jpazvd/crmeta-dev/pull/10), open, Python and R only |

On 9 December 2026 the table held **10,773 rows in 76 classifications**,
from 31 sources and the UN M49 list:

- **Read daily (22):** World Bank (API), WHO regions, WHO Member States
  and WHO Associate Members (WHO reference data API), UNSD SDG/M49/LDC/LLDC/SIDS (API), UNICEF (SDMX), OECD (SDMX), UIS (bulk
  file), BIS (SDMX), UNCTAD (file), African Union, FAO, World Bank Group,
  EBRD, IDB, CDB, IsDB, NDB, AIIB, Gavi eligibility, Gavi partner countries,
  WHO World malaria report.
- **Kept by hand (9), in `static/`:** ADB, AfDB, UNFPA, UNICEF vitamin A
  priority countries, ECA, ECE, ECLAC, ESCAP, ESCWA.
  Each has a `.md` note beside it: sources, date last checked, how to update.

## The rules this project keeps

These were settled with the owner; keep them when adding anything.

1. **Commit only on change.** Files are written byte-for-byte reproducibly; an
   unchanged source makes no commit.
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
   by case, and each note says so.
8. **Hold a list to the number its source states** wherever the source
   states one (World Bank Group, Gavi, WHO), and every hand-kept list states
   its row count in `sources.toml`.
9. **One source per page,** so one page changing shape holds one list.
10. **Workflow:** `feat/*` or `docs/*` from `dev`, pull request into `dev`,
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

## Loose ends

- **Hand-kept lists age.** None follows its source; each is as current as the
  date in its note. Check them against their sources from time to time.
- **Terms of use** of each agency have not been reviewed one by one.
- **GitHub pauses scheduled workflows** in a public repository after 60 days
  without activity; because the run commits only on change, a quiet stretch
  can trigger it. Watch for it, or re-enable the workflow when it happens.
- **Ids are this repository's choice** in places (`WB_LENDING`,
  `WB_ADMIN_REGION`, `WMR_ENDEMIC`, the hand-kept ones) and may need aligning
  with ids used elsewhere.
- **Sources looked at and not added:** Eurostat and IMF (memberships only in
  free text), WTO, UNDP and HDX (need a key), Gavi's catalytic phase (a rule,
  not a list).

## Next step

Merge crmeta-dev#10 and port the public route to the Stata client; then
review the agencies' terms of use before the transfer.

## Running it

Python 3.11 or later, standard library only.

```
git worktree add data data
python -m unittest discover -s tests
python -m pipeline check
python -m pipeline run --only "who gavi"   # space-separated source ids
```

To try a change against the published data without touching it, copy the
data branch to a scratch folder (`git -C data archive HEAD | tar -x -C DIR`)
and run with `--data DIR`; run twice to confirm the second run changes
nothing.
