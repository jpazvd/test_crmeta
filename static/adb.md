# Asian Development Bank members (`static/adb.csv`)

Kept by hand. ADB's site answers a program with a browser check, so the
daily run cannot read it.

## Where the list comes from

- **ADB, "About ADB", section "Members"**:
  <https://www.adb.org/who-we-are/about#members>, read from the Internet
  Archive copy of 26 November 2026:
  <https://web.archive.org/web/20261126004349/https://www.adb.org/who-we-are/about>.
  The page states 69 members, 50 from the region and 19 from outside, and
  lists them in two tables, "Regional Members" and "Nonregional Members",
  with the year each joined.
- **Israel** is the one member not taken from that page. The page's
  "Nonregional Members" table lists 18 names while the page says 19. The UN
  Treaty Collection, which holds ADB's founding agreement, records Israel's
  participation on 27 September 2024:
  <https://treaties.un.org/Pages/ViewDetails.aspx?src=TREATY&mtdsg_no=X-4&chapter=10&clang=_en>.
  With Israel the list has the 69 members the page states.

## How it is written

- One classification, `ADB_MEMBERS`. Its two groups are ADB's two tables,
  named as ADB names them. ADB gives them no code, so the name is the code.
- `native_country_name` is ADB's spelling ("Taipei,China", "Naoero",
  "Hong Kong, China").
- `country_iso3` was written in by hand. Taipei,China is `TWN`; it has no
  M49 code, so its `country_m49` is empty.
- The year each member joined is on ADB's page and is not carried here.

## Keeping it current

Last checked against its origin: **9 December 2026**.

To update it, compare the list with ADB's page (in a browser), change the
CSV, change `rows` for `adb` in `sources.toml` to the new number of rows, and
update the date above, all in one pull request.
