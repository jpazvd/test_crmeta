# ESCWA member States and Arab subregions (`static/escwa.csv`)

Kept by hand. unescwa.org answers a program with a browser check, and the
subregions are defined in a report, not a list.

## Where the list comes from

- **ESCWA, "Our Member States"**: <https://www.unescwa.org/about/member-states>,
  read from the Internet Archive copy of 14 May 2026:
  <https://web.archive.org/web/20260514033704/https://unescwa.org/about/member-states>.
  21 member States, each with the year it joined.
- **Subregions**: the Arab Sustainable Development Report 2024, "Note to the
  reader", section "Composition of subregions":
  <https://asdr-2024.unescwa.org/reports/NOTE%20TO%20THE%20READER.pdf>, read on
  9 December 2026. It defines the Arab region as the 22 member States of the
  League of Arab States, and four subregions "used in most chapters of the
  report": the Gulf Cooperation Council (6), middle-income countries (6),
  least developed countries (6) and countries in conflict (7). Somalia, the
  Sudan and Yemen are in both of the last two, as the report says. The
  report notes that some chapters use other groupings; those are not carried.

## How it is written

- Two classifications. `ESCWA_MEMBERS`: one group, `Member States`.
  `ESCWA_ASDR_SUBREGIONS`: the Arab region and the four subregions, named as
  the report names them. Neither gives codes, so the name is the code.
- The region (22) is not ESCWA's membership (21): the Comoros is in the
  League of Arab States and not an ESCWA member.
- `native_country_name` is the spelling of each source: the formal names on
  the members page ("Hashemite Kingdom of Jordan"), the short names in the
  report. `country_iso3` was written in by hand.

## Keeping it current

Last checked against its origin: **9 December 2026**.

To update it, compare the lists with the sources above, change the CSV,
change `rows` for `escwa` in `sources.toml`, and update the date above, all
in one pull request.
