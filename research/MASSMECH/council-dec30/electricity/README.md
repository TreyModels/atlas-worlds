# Does electricity reach schools when it reaches more people?

In Eswatini, the World Bank put the share of the population with access to electricity at 73.5% in 2017 and 82.3% in 2022. The country reported that all its primary and secondary schools had electricity in 2017. Five years later the reported share was 93.2% for primary schools and 89.2% for both secondary levels. New schools without electricity could lower the percentage even if all the old schools kept their connections.

## How often did the two percentages move in opposite directions?

I matched five-year changes in the reported share of people with electricity and the reported share of schools with electricity. The main comparison uses only population figures the United Nations labels **country data** at both dates. The school reports had to retain the same source label, entry age and duration, with no estimate flag at either date. The same system can appear more than once. The first row, for example, describes 31 intervals in 16 systems.

| School level | Intervals | Both rose | Both fell | Both unchanged | Only one moved | Opposite directions | Both moved at least one point in opposite directions |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary | 31 | 18 | 0 | 4 | 5 | 4 | 2 |
| Lower secondary | 27 | 14 | 0 | 4 | 5 | 4 | 1 |
| Upper secondary | 25 | 6 | 0 | 5 | 5 | 9 | 1 |

All four cases in the last column come from two countries. Three refer to the same period in Eswatini. In the Philippines from 2012 to 2017, population access rose from 87.1% to 93.0% while the primary school share fell from 95.7% to 91.3%. This was the only case in the last column where both measures started below 100%.

Four of the 16 primary systems, three of the 14 lower-secondary systems and four of the 13 upper-secondary systems had at least one interval with opposite changes. Taking the earliest eligible interval per system at each level leaves three, one and two cases respectively. In each row, the national percentage rose four times while the school percentage stayed flat. In one interval at each level, the school percentage rose while the national figure held steady. There is no corresponding tertiary measure in these tables.

## Did the three levels move together?

For 23 intervals in 12 systems, all three levels met the rules and shared a source label. All school percentages rose in six intervals, fell in one and stayed flat in eight. The remaining eight had opposing signs within the school system. Six came from overlapping or repeated observations in Brazil, where the upper-secondary share fell by less than 0.2 percentage points each time. In the other two intervals, in Mexico and Peru, the declines were also below one point. The [individual changes](three_levels.csv) explain why counting signs alone would exaggerate the difference between levels.

## What happens if we use the wider series?

The UN reports country data (C), estimates (E) and modeled data (M). The [UN definition of country data](https://unstats.un.org/UNSDWebsite/statcom/session_57/documents/2026-13-SDG-SG-E.pdf#page=4) allows adjustments made by the country. The status can change within a country. Including all three while retaining the school filters gives the following comparison.

| Level | Systems | Five-year intervals | Both percentages unchanged | Opposite changes | Both moved at least one point in opposite directions |
|---|---:|---:|---:|---:|---:|
| Primary | 97 | 579 | 423 | 21 | 8 |
| Lower secondary | 93 | 548 | 426 | 16 | 9 |
| Upper secondary | 95 | 514 | 391 | 27 | 14 |

A large proportion of these comparisons therefore tell us little about change. The country mix changes too. The difference between tables cannot be attributed to modeling. The separate school-estimate check adds one lower and one upper secondary interval, both with gains on both measures. No pair of UIS estimates met the other rules.

The World Development Indicators download gives the same opposite signs on the same dates for every main comparison. It carries no observation status in the downloaded field. The two population series share a provider. Their [one discrepancy at matched school reports](linkage.txt) is Ecuador in 2020, 98.9% in the UN series and 98.8% in WDI. I kept the two values in their respective series. The zero for Jamaican lower-secondary schools in 2022 carries the unavailable flag and is excluded.

A population percentage cannot reliably give the direction of every school change. In the main comparison, sizeable exceptions were concentrated in very few systems. Even the country-data label leaves the dates of individual surveys uncertain. Schools can generate their own power. One school can offer two levels. These comparisons tell us neither how many schools obtained power nor whether electricity caused enrolment to rise.

## Evidence and reproduction

The [plan](PLAN.md) was frozen after checking coverage, before comparing changes. Its SHA-256 is `b96c0a77f18077023115d3b094d946d2650f19c68623f295e8a4fefff01420e3`. There are 20 possible start years from 2000 through 2019 per system and level. [Exclusions](exclusions.csv) give the first failed condition. Entry age and duration refer to the official values in the endpoint years. Source continuity means an identical published label. It cannot rule out changes in reporting coverage.

In [the counts](counts.csv), U, F and D mean up, flat and down. The first letter describes the national percentage. CC denotes country data at both endpoints. N and S indicate which series started at 100%, NS means both, and open means neither. Early takes the first eligible interval for each system. [All pairs](pairs.csv) include the original percentages, their changes in points and the WDI change. Signs use the published precision. The one-point comparison checks magnitude and does not estimate sampling error. The small, selected and overlapping samples preclude a population interpretation.

Run the following commands in this directory using Python 3 and the supplied aggregate extracts. The [independent verification](check.txt) recomputes the counts without using the main results.

```sh
python3 -B compare.py >results.txt
python3 -B linkage.py >linkage.txt
python3 -B check.py >check.txt
```

The following sources and commands rebuild the extracts. Live databases may change. The comparison script requires the original extract hashes.

* UNESCO Institute for Statistics, November 2026 [SDG](https://download.uis.unesco.org/bdds/202611/SDG.zip) and [OPRI](https://download.uis.unesco.org/bdds/202611/OPRI.zip) archives. See [SDG 4.a.1 metadata](https://unstats.un.org/sdgs/metadata/files/Metadata-04-0a-01.pdf). SCHBSP.1.WELEC, SCHBSP.2.WELEC and SCHBSP.3.WELEC count the percentage of schools offering the corresponding level with electricity. The selected and joined UIS data and tables derived from them are shared under [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/). The analysis is the author's.
* World Bank [WDI EG.ELC.ACCS.ZS](https://api.worldbank.org/v2/country/all/indicator/EG.ELC.ACCS.ZS?source=2&format=json&per_page=25000), updated 16 December 2026. The population column of panel.csv uses WDI only. [SDG 7.1.1 metadata](https://unstats.un.org/sdgs/metadata/files/Metadata-07-01-01.pdf) describe survey, census and modeling inputs.
* UN Statistics Division [Global SDG Database, World Bank EG_ACS_ELEC](https://unstats.un.org/SDGAPI/v1/sdg/Series/Data?seriesCode=EG_ACS_ELEC&dimensions=%5B%7B%22name%22%3A%22Location%22%2C%22values%22%3A%5B%22ALLAREA%22%5D%7D%5D&pageSize=8000), retrieved 30 December 2026 Shanghai time. Use all areas within each country and global reporting, then retain national codes from the roster. The extract uses the Nature attribute, separately from Reporting Type. The full JSON SHA-256 is `f23cf96d6cf50d11e4eb2c98b36907771738dbdcb309ff4e50ec127a0734852f`.
* UN DESA [World Population Prospects 2024](https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20%28Standard%29/CSV_FILES/WPP2024_Population1JanuaryBySingleAgeSex_Medium_1950-2023.csv.gz) supplies geographic codes only. Of 217 research systems, 216 mapped. CHI lacked a single mapped code, XKX lacked a UN series here, and ASM had only missing values. The resulting national file covers 214 systems.

```sh
python3 -B crosswalk.py WPP.csv.gz
python3 -B national.py un-total.json
python3 -B prepare.py WDI.json SDG.zip OPRI.zip >preflight.txt
```
