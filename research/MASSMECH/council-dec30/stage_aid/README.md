# Can we follow aid, pupils and teachers at all four levels?

From 2020 onward, donors reported aid disbursements for primary, lower secondary, upper secondary and higher education in two consecutive years for 75 recipients. Only five recipients also had pupil and staff counts for all four levels on the four dates surrounding those payments. Requiring age populations brings the count to four. These are the systems that could enter a joint comparison before any check of school structures or changes in reporting.

## Why start in 2020?

The [OECD’s instructions for 2020 flows, pp. 5–6](https://one.oecd.org/document/DCD/DAC/STAT%282020%2939/en/pdf#page=5) moved lower secondary into 11260 and narrowed 11320 to upper secondary, incorporating 11322. Earlier 11320 included both levels. Earlier 11260 records in the extract do not establish comparable coverage. Primary aid includes materials and nonformal instruction. Higher education aid may finance study abroad. The [OECD extract](../first-round/aid_sources/README.md) separates student costs only for wider categories. Vocational aid, unspecified education and general budget support cannot be apportioned to levels from these rows.

## Common dates

I counted a period if donors reported both years, t and t+1, under the same purpose. I then checked whether the UNESCO Institute for Statistics (UIS) reported pupils and teachers at each level two years and one year before t and two and three years after t. The right column adds school-age population at those same four dates. Each cell counts **recipient dates / distinct systems** from t = 2020 onward.

| Stage and OECD purpose | Two aid years | With pupils and staff | Also age population |
|---|---:|---:|---:|
| Primary 11220 | 630 / 129 | 186 / 79 | 137 / 60 |
| Lower secondary 11260 | 247 / 76 | 31 / 18 | 17 / 13 |
| Upper secondary 11320 | 597 / 130 | 78 / 38 | 45 / 24 |
| Higher 11420 with tertiary counts | 676 / 136 | 87 / 42 | 56 / 28 |
| Primary and lower secondary | 247 / 76 | 28 / 17 | 15 / 12 |
| Primary and upper secondary | 577 / 124 | 67 / 31 | 37 / 19 |
| Lower and upper secondary | 238 / 75 | 18 / 11 | 10 / 8 |
| All four | 238 / 75 | 7 / 5 | 5 / 4 |

## What the missing reports cost

For primary and upper secondary together, 37 periods in 19 systems meet the age requirement. In 29 of the 37, the aid comparison began in 2020 or 2021. School closures and reopening could change the two enrolment series at different rates. I stopped at these counts. The dates refer to payments recorded by donors. We have no way to tell from these series when a school received money or supplies.

The older primary category allows a separate question. In 2002–16, 78 systems have at least one pair of primary payments with pupil, teacher and age counts at all four endpoints before 2020. Only 53 appear in the comparable 2020 onward sample. Those years cannot be joined as though the same group reported throughout.

## Reproduction

The [flags](flags.csv) record availability in each system and year from 2000 through 2026. A one denotes a usable report for this coverage check. A zero includes dates outside a series’ reporting span and tells us nothing about the size of a payment. P, L, U and T mark the four OECD purpose codes in table order. The numeric column names are UIS pupil and staff identifiers. SAP columns give availability of age counts. See the mapping in [the script](coverage.py). The frame contains 217 World Bank economies and their region codes. The [full counts](coverage.txt) include diagnostic dates before the change in secondary codes. The first year of aid is t. Multiple periods can overlap.

Using Python 3.10 and the standard library from this directory, repeat the tabulation from flags.csv.

```sh
python3 -B coverage.py > replay.txt
cmp replay.txt coverage.txt
```

To rebuild flags.csv, use the [November 2026 UIS OPRI archive](https://download.uis.unesco.org/bdds/202611/OPRI.zip) and the [collector](../first-round/aid_sources/README.md) directory containing crs.csv and sources/countries.json. Check the [source hashes](../first-round/aid_sources/sources.csv) if downloads have changed. The following commands require the same three input hashes and overwrite the local flags.csv on rebuild.

```sh
python3 -B coverage.py /path/to/OPRI.zip /path/to/aid_sources > rebuilt.txt
cmp rebuilt.txt coverage.txt
python3 -B check.py /path/to/OPRI.zip /path/to/aid_sources > verified.txt
cmp verified.txt check.txt
```

The [independent check](check.txt) counts the intersections using a separate encoding. Both scripts require all official donors, gross ODA disbursements, all modalities, normal status and nonblank amounts in constant 2024 US dollars. The UIS counts must be positive and unflagged. No aid changes or school outcomes were scored.

Sources include the OECD Creditor Reporting System, World Bank and UNESCO Institute for Statistics. The derived tables are available under [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/). The providers do not endorse this analysis.
