# UNFPA regions (`static/unfpa.csv`)

Kept by hand. UNFPA publishes its regions as the "Where we work" pages of its
six regional offices, and two of them name a sub-regional office where the
countries it covers would be: those countries are written on other pages, in
running text. That is too loose to read every day, so the list is kept here.

## Where the list comes from

Read on 9 December 2026 from UNFPA's own pages:

| region (as UNFPA names it) | page | countries and territories |
| --- | --- | ---: |
| Arab States | <https://arabstates.unfpa.org/en/where-we-work> | 14 |
| Asia and the Pacific | <https://asiapacific.unfpa.org/en/where-we-work>, and for the Pacific Sub-Regional Office <https://asiapacific.unfpa.org/en/where-we-work-2> | 23 + 14 |
| Eastern Europe and Central Asia | <https://eeca.unfpa.org/en/where-we-work> | 16 |
| East and Southern Africa | <https://esaro.unfpa.org/en/where-we-work> | 22 |
| Latin America and the Caribbean | <https://lac.unfpa.org/en/where-we-work>, and for the Caribbean Sub-Regional Office <https://caribbean.unfpa.org/en/unfpa-caribbean> | 19 + 22 |
| West and Central Africa | <https://wcaro.unfpa.org/en/where-we-work> | 23 |

153 in all. A country is in a region when that region's page lists it, or
when the region's page lists a sub-regional office whose page names it.

## How the pages were read

- **Sub-regional offices.** "Pacific Sub-Regional office" stands for the 14
  Pacific island countries and territories its page names; "Caribbean SRO"
  for the 22 its page names.
- **Offices left out.** Three entries are offices that name no country of
  their own: "UNFPA Gulf Cooperation Council" (its page does not say which
  Gulf states it covers), "Seoul Representation Office" and "Addis Ababa
  Representational Office".
- **Kept as listed.** Japan is in the Asia and the Pacific list, and is kept.
  "UNFPA Seychelles" is in the East and Southern Africa list and is written as
  Seychelles.
- **Not included.** Chile is listed on an older UNFPA page
  (<https://www.unfpa.org/latin-america-caribbean>) but not on the current
  Latin America and the Caribbean page, and is left out.

## How it is written

- One classification, `UNFPA_REGIONS`. UNFPA gives its regions no code, so
  the region's name is the code too.
- `native_country_name` is UNFPA's spelling ("St. Lucia", "Tokelau Islands",
  "Kosovo (UNSCR 1244)"). `country_iso3` was written in by hand; Kosovo is
  `XKX`, as the World Bank codes it.

## Keeping it current

Last checked against its origin: **9 December 2026**.

To update it, compare the list with the pages above, change the CSV, change
`rows` for `unfpa` in `sources.toml` to the new number of rows, and update the
date above, all in one pull request.
