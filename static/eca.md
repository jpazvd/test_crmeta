# ECA subregions (`static/eca.csv`)

Kept by hand. ECA names the countries of its subregional offices in running
text, and not on every office's page.

## Where the list comes from

| subregion | source | countries |
| --- | --- | ---: |
| Central Africa | <https://www.uneca.org/our-work/subregional-offices/central-africa>, read on 9 December 2026 | 7 |
| Eastern Africa | <https://www.uneca.org/our-work/subregional-offices/eastern-africa>, read on 9 December 2026 | 14 |
| Southern Africa | <https://uneca.org/southern-africa>, Internet Archive copy of 22 October 2026: <https://web.archive.org/web/20261022011759/https://uneca.org/southern-africa> | 11 |
| North Africa | <https://www.uneca.org/sro-na/pages/about-office>, Internet Archive copy of 29 October 2020: <https://web.archive.org/web/20201029025552/https://www.uneca.org/sro-na/pages/about-office> | 7 |

## What is missing, and why

- **West Africa** is not carried. Neither the current page of the
  Subregional Office for West Africa nor any copy found names the countries
  it covers.
- **ECA's member States** are not carried as a list. ECA says it is "made up
  of 54 member States" and publishes no list of them that could be found.
- The Southern Africa text is older than the copy that carries it (it names
  "Swaziland" and the Millennium Development Goals); the North Africa text is
  from 2020. Both are the newest ECA wording found.

## How it is written

- One classification, `ECA_SUBREGIONS`, one group per subregional office,
  named as ECA names it. ECA gives them no code, so the name is the code.
- `native_country_name` is ECA's spelling ("Democratic Republic of Congo",
  "Swaziland", "Tanzania"). `country_iso3` was written in by hand.

## Keeping it current

Last checked against its origin: **9 December 2026**.

To update it, compare the lists with ECA's office pages, change the CSV,
change `rows` for `eca` in `sources.toml`, and update the date above, all in
one pull request. If ECA publishes West Africa's countries, add them here.
