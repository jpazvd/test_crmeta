# Published data

These files are written by the daily run on the `main` branch. Do not edit
them by hand: a file that differs from what the pipeline writes fails its
integrity check.

| file | what it is |
| --- | --- |
| `country_groupings.csv` | every source in one table |
| `sources/<source>.csv` | the same rows, one file per source |
| `provenance.json` | per source: URL, row count, sha256, date it last changed |
| `alerts.json` | sources currently held, with the reason and the start date; `{}` when none |

A commit here means something changed. A source listed in `alerts.json` is
still published, with the rows from its last good run.

The groupings remain the work of the agency named in `source_agency`, under
that agency's own terms of use.
