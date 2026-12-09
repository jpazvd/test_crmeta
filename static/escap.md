# ESCAP members, associate members and subregions (`static/escap.csv`)

Kept by hand. ESCAP's pages answer a program, but its subregions are written
in running text on five separate office pages, too loose to read every day.

## Where the list comes from

Read on 9 December 2026 from ESCAP's own pages:

- **Members and associate members**: <https://www.unescap.org/about/member-states>.
  The page states 52 members and 9 associate members, each with the date it
  joined. Its note says Nauru's name changed to Naoero on 26 June 2026.
- **Subregions**, one subregional office page each; each names the members
  and associate members it covers:

| subregion | page | countries |
| --- | --- | ---: |
| East and North-East Asia | <https://www.unescap.org/subregional-office/east-north-east-asia> | 7 (5 members, 2 associate members) |
| North and Central Asia | <https://www.unescap.org/subregional-office/north-central-asia> | 9 |
| Pacific | <https://www.unescap.org/subregional-office/pacific> | 21 (14 members, 7 associate members) |
| South and South-West Asia | <https://www.unescap.org/subregional-office/south-south-west-asia> | 10 |
| South-East Asia | <https://www.unescap.org/subregional-office/south-east-asia> | 11 |

The five subregions cover every member except France, the Netherlands and the
United Kingdom, which are members from outside the region.

## How it is written

- Two classifications. `ESCAP_MEMBERS`: groups `Members` and `Associate
  Members`. `ESCAP_SUBREGIONS`: one group per subregional office. ESCAP gives
  them no code, so the name is the code.
- `native_country_name` is ESCAP's spelling on each page ("Philippines (the)",
  "Naoero", "Lao PDR"). `country_iso3` was written in by hand.

## Keeping it current

Last checked against its origin: **9 December 2026**.

To update it, compare the list with the pages above, change the CSV, change
`rows` for `escap` in `sources.toml`, and update the date above, all in one
pull request.
