# UNICEF vitamin A supplementation priority countries (`static/vas_priority.csv`)

Kept by hand. UNICEF publishes the list in a workbook on data.unicef.org,
which answers a program with a browser check, so the daily run cannot read
it.

## Where the list comes from

- **UNICEF, "Vitamin A supplementation coverage and priority country lists"**,
  the workbook linked from <https://data.unicef.org/topic/nutrition/vitamin-a-deficiency/>
  under "Access the data":
  <https://data.unicef.org/wp-content/uploads/2019/02/Vitamin-A-supplementation-2000-2023-with-priority-country-lists.xlsx>.
  Read from the Internet Archive copy of 4 May 2026:
  <https://web.archive.org/web/20260504100037/https://data.unicef.org/wp-content/uploads/2019/02/Vitamin-A-supplementation-2000-2023-with-priority-country-lists.xlsx>.
- The list is its sheet "current PC list 2000-present", headed "Current
  vitamin A supplementation priority countries for database": 64 countries.
- What the list means, from the topic page (Internet Archive copy of 5 Dec
  2026): the countries "identified as 'priority' for current national VAS
  programming". The list had 82 countries for 2000-2017 and was reduced to 64
  as of the 2018 reporting year. Countries that need only sub-national
  programmes are not included. The older 82-country list is in the same
  workbook and is not carried here.

## How it is written

- One classification, `VAS_PRIORITY`, with one group, `PRIORITY`: a
  membership indicator. A row means the country is a priority country.
- `native_country_name` is UNICEF's spelling in the workbook ("Congo DR",
  "Lao PDR"). `country_iso3` was written in by hand.

## Keeping it current

Last checked against its origin: **9 December 2026**.

To update it, compare the list with the workbook's current sheet, change the
CSV, change `rows` for `vas_priority` in `sources.toml` to the new number of
rows, and update the date above, all in one pull request.
