# WHO Associate Members (`static/who_associates.csv`)

Kept by hand. WHO's countries page, which the `who_members` source reads
every day, lists only its Member States. WHO names its Associate Members in
Health Assembly documents, not on a page a program could read.

Under Article 8 of the WHO Constitution, territories that are not responsible
for their own international relations may be admitted as Associate Members.
They take part in the Health Assembly without a vote.

## Where the list comes from

All from WHO's governing-body documents, read on 9 December 2026:

- **Scale of assessments 2022–2023**, resolution WHA75.9 (27 May 2022):
  <https://apps.who.int/gb/ebwha/pdf_files/WHA75/A75_R9-en.pdf>. It marks
  three entries "(Associate Member)": Faroe Islands, Puerto Rico, Tokelau.
- **Admission of the Faroe Islands as an Associate Member**, resolution
  WHA74.2 (26 May 2021):
  <https://apps.who.int/gb/ebwha/pdf_files/WHA74/A74_R2-en.pdf>. Before it,
  WHO's information note A74/INF./5 gave the Associate Members as Puerto Rico
  and Tokelau, the two that WHO's Basic Documents (Annex 1) list with their
  dates of admission: Tokelau 8 May 1991, Puerto Rico 7 May 1992.
- **Check that the list is current**: the scale of assessments for 2026–2027,
  resolution WHA78.19 (27 May 2025):
  <https://apps.who.int/gb/ebwha/pdf_files/WHA78/A78_R19-en.pdf>. It lists
  197 Members and Associate Members. Matched to the 194 Member States that
  WHO's countries page lists, the three left over are the Faroe Islands,
  Puerto Rico and Tokelau. (This edition marks them "not a member of the
  United Nations" rather than "Associate Member", as it does the Cook Islands
  and Niue, which are Member States.)

## How it is written

- One classification, `WHO_ASSOCIATE_MEMBERS`, with one group, `Associate
  Members`: a membership indicator. It is kept apart from `WHO_MEMBERS`,
  which the daily source owns.
- `country_iso3` was written in by hand.

## Keeping it current

Last checked against its origin: **9 December 2026**.

WHO admits Associate Members by Health Assembly resolution. To update the
list, check the Assembly's resolutions on "Admission of new Members and
Associate Members" and the latest scale of assessments, change the CSV,
change `rows` for `who_associates` in `sources.toml`, and update the date
above, all in one pull request.
