# How each source is contacted

Written from [`sources.toml`](../sources.toml) by `python -m pipeline sources-doc`. Do not edit this page by hand: change `sources.toml` and run the command again. The offline tests fail when the page and `sources.toml` disagree.

`sources.toml` has 32 tables: 31 sources of groupings and the UN M49 country list, which stamps every row with its M49 code. By way of contact: API 9, HTML 10, static 9, other 4. Every address is public and needs no key.

The summary of each daily run has a shorter version of this table, for the sources that run read, with each source's main address (`url`) only. Each source's name links to its fact sheet, in [`sources/`](sources/): what the agency publishes, what this table carries, how it is read and checked, and how to check it by hand.

## The four ways

| contacted by | what it means | sources |
| --- | --- | ---: |
| API | a data service the agency runs for programs. The pipeline sends it a query and gets data back, as JSON, XML or CSV. | 9 |
| HTML | a web page written for people. The pipeline downloads the page and reads the list out of its HTML. A change to the page's layout can break the reading, and the source is then held. | 10 |
| static | not contacted during the run. The list is kept by hand in this repository, as `static/<source>.csv`, and `static/<source>.md` says where it was copied from and when. It changes only when a person edits it. | 9 |
| other | a file the agency publishes for download (CSV, Excel, a zip of CSV files) or the data file behind one of its web pages. The pipeline downloads the file and reads it. | 4 |

An API is used wherever the agency has one that gives the same information. A web page or a file is read only when the agency publishes the list no other way. A list is kept by hand only when a program cannot read it at all: a table in a report, or a site that answers a program with a browser check instead of the page.

A source that cannot be read, or whose answer fails a check, is held: its published rows stay as they were and an issue is opened. That holds for every way of contact.

**The addresses.** `url` is the main one. A source may read more than one address, and each is listed under the key `sources.toml` gives it. `m49_url` is the UN M49 country list (an API of the UN Statistics Division): a source that names countries, or codes them another way, reads it to match each country to its ISO code. For a list kept by hand, `url` is the page it was copied from; the run does not contact it.

## API

| source | agency | country id | format | addresses |
| --- | --- | --- | --- | --- |
| [bis](sources/bis.md) | BIS | ISO2 | SDMX, as JSON | `url`: <https://stats.bis.org/api/v2/structure/hierarchicalcodelist/BIS/WS_BS_CTPY_COUNTRY_HIERARCHY_COUNTRY/+><br>`labels_url`: <https://stats.bis.org/api/v2/structure/codelist/BIS/CL_BIS_IF_REF_AREA/+?detail=full><br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| [m49](sources/m49.md) | UNSD | M49 | JSON | `url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| [oecd](sources/oecd.md) | OECD | ISO3 | SDMX, as XML | `url`: <https://sdmx.oecd.org/dcd-public/rest/hierarchicalcodelist/OECD.DCD.FSD/HCL_DACRECIPIENTS/latest/><br>`names_url`: <https://sdmx.oecd.org/dcd-public/rest/codelist/OECD.DCD.FSD/CL_AREA_ORG/latest> |
| [unicef](sources/unicef.md) | UNICEF | ISO3 | SDMX, as CSV | `url`: <https://sdmx.data.unicef.org/sdmx/v2/data/dataflow/UNICEF/UNICEF_REGIONS_CLASSIFICATION/1.0/?format=sdmx-csv-1.0.0><br>`names_url`: <https://sdmx.data.unicef.org/ws/public/sdmxapi/rest/codelist/UNICEF/CL_COUNTRY/latest/> |
| [unsd](sources/unsd.md) | UNSD | M49 | JSON | `url`: <https://unstats.un.org/sdgs/UNSDGAPIV5/v1/sdg/GeoArea/Tree><br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| [who](sources/who.md) | WHO | M49 | JSON | `url`: <https://xmart-api-public.who.int/REFMART/REF_GROUPS_CURRENT><br>`countries_url`: <https://xmart-api-public.who.int/REFMART/REF_COUNTRY> |
| [who_associates](sources/who_associates.md) | WHO | ISO3 | JSON | `url`: <https://xmart-api-public.who.int/REFMART/REF_COUNTRY> |
| [who_members](sources/who_members.md) | WHO | ISO3 | JSON | `url`: <https://xmart-api-public.who.int/REFMART/REF_COUNTRY> |
| [world_bank](sources/world_bank.md) | WORLD_BANK | ISO3 | JSON | `url`: <https://api.worldbank.org/v2/country?format=json&per_page=1000><br>`groups_list_url`: <https://api.worldbank.org/v2/region?format=json&per_page=1000><br>`groups_url`: `https://api.worldbank.org/v2/region/{code}/country?format=json&per_page=1000` (the run fills in the part in braces) |

## HTML

| source | agency | country id | format | addresses |
| --- | --- | --- | --- | --- |
| [au](sources/au.md) | AU | name | web page | `url`: <https://au.int/en/member_states/countryprofiles2> |
| [cdb](sources/cdb.md) | CDB | name | web page | `url`: <https://www.caribank.org/countries-and-members/borrowing-members><br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49><br>`non_borrowing_url`: <https://www.caribank.org/countries-and-members/non-borrowing-members> |
| [ebrd](sources/ebrd.md) | EBRD | name | web page | `url`: <https://www.ebrd.com/home/who-we-are/our-organisation/shareholders.html><br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| [fao](sources/fao.md) | FAO | ISO3, else name | web page | `url`: <https://www.fao.org/countryprofiles/lifdc/en/><br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| [gavi](sources/gavi.md) | GAVI | name | web page | `url`: <https://www.gavi.org/partner-countries/programmatic-policies/eligibility-policy><br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| [gavi_partners](sources/gavi_partners.md) | GAVI | name | web page | `url`: <https://www.gavi.org/programmes-impact/country-hub><br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| [idb](sources/idb.md) | IDB | name | web page | `url`: <https://www.iadb.org/en/who-we-are/how-we-are-organized/borrowing-member-countries><br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49><br>`non_borrowing_url`: <https://www.iadb.org/en/who-we-are/how-we-are-organized/non-borrowing-member-countries> |
| [isdb](sources/isdb.md) | ISDB | name | web page | `url`: <https://www.isdb.org/isdb-member-countries><br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| [ndb](sources/ndb.md) | NDB | name | web page | `url`: <https://www.ndb.int/about-ndb/members/><br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| [wbg](sources/wbg.md) | WORLD_BANK | name | web page | `url`: <https://www.worldbank.org/en/about/leadership/members><br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |

## static

| source | agency | country id | file | its notes | copied from |
| --- | --- | --- | --- | --- | --- |
| [adb](sources/adb.md) | ADB | name, coded by hand | [`static/adb.csv`](../static/adb.csv) | [`static/adb.md`](../static/adb.md) | <https://www.adb.org/who-we-are/about#members> |
| [afdb](sources/afdb.md) | AFDB | name, coded by hand | [`static/afdb.csv`](../static/afdb.csv) | [`static/afdb.md`](../static/afdb.md) | <https://www.afdb.org/en/about-us/corporate-information/members> |
| [eca](sources/eca.md) | ECA | name, coded by hand | [`static/eca.csv`](../static/eca.csv) | [`static/eca.md`](../static/eca.md) | <https://www.uneca.org/our-work/subregional-offices> |
| [ece](sources/ece.md) | ECE | name, coded by hand | [`static/ece.csv`](../static/ece.csv) | [`static/ece.md`](../static/ece.md) | <https://unece.org/member-states> |
| [eclac](sources/eclac.md) | ECLAC | name, coded by hand | [`static/eclac.csv`](../static/eclac.csv) | [`static/eclac.md`](../static/eclac.md) | <https://www.cepal.org/en/about/member-states-and-associate-members> |
| [escap](sources/escap.md) | ESCAP | name, coded by hand | [`static/escap.csv`](../static/escap.csv) | [`static/escap.md`](../static/escap.md) | <https://www.unescap.org/about/member-states> |
| [escwa](sources/escwa.md) | ESCWA | name, coded by hand | [`static/escwa.csv`](../static/escwa.csv) | [`static/escwa.md`](../static/escwa.md) | <https://www.unescwa.org/about/member-states> |
| [unfpa](sources/unfpa.md) | UNFPA | name, coded by hand | [`static/unfpa.csv`](../static/unfpa.csv) | [`static/unfpa.md`](../static/unfpa.md) | <https://www.unfpa.org/worldwide> |
| [vas_priority](sources/vas_priority.md) | UNICEF | name, coded by hand | [`static/vas_priority.csv`](../static/vas_priority.csv) | [`static/vas_priority.md`](../static/vas_priority.md) | <https://data.unicef.org/topic/nutrition/vitamin-a-deficiency/> |

## other

| source | agency | country id | format | addresses |
| --- | --- | --- | --- | --- |
| [aiib](sources/aiib.md) | AIIB | name | JavaScript data file behind a web page | `url`: <https://www.aiib.org/en/about-aiib/governance/members-of-bank/.content/voting-power.js><br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| [uis](sources/uis.md) | UNESCO_UIS | ISO3 | zip of CSV files | `url`: `https://download.uis.unesco.org/bdds/{month}/SCN-SDG.zip` (the run fills in the part in braces)<br>`versions_url`: <https://api.uis.unesco.org/api/public/versions> |
| [unctad](sources/unctad.md) | UNCTAD | M49 | CSV file | `url`: <https://unctadstat.unctad.org/EN/Classifications/Dim_Countries_Hierarchy_UnctadStat_All_Flat.csv><br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
| [wmr](sources/wmr.md) | WHO | name | Excel file | `url`: `https://worldhealthorg.shinyapps.io/world-malaria-report-data-explorer/database/annexes/wmr{edition}_annex_3a.xlsx` (the run fills in the part in braces)<br>`m49_url`: <https://unstats.un.org/UNSDWebsiteAPI/Home/get-m49> |
