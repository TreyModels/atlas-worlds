# Did more people enter upper secondary? A test outside the original 29 systems

The cohort rule gave a direction for 89 of 160 eligible systems. In all 89, the number who reached upper secondary moved in the same direction as the size of the resident cohort. Separately collected admissions registers agreed with 11 of 12 calls that could be checked. Predicting the direction from cohort size alone gave the same 11 agreements and the same miss. The available registers tell us much more about falling entry in Europe than about rising entry elsewhere.

## The frozen test

I published the rule and the scoring plan before calculating the results outside the original 29. The Wittgenstein Centre file lists 200 systems, including 27 of the original 29. Dominica and St. Kitts and Nevis were already outside the file. Of the remaining 173, thirteen supplied only the 2020 endpoint. All 160 with both dates entered the test. Countries previously appeared in the wider Atlas project. This test applies an existing rule to other systems retrospectively. [Protocol at the freeze](https://github.com/TreyModels/atlas-worlds/blob/c3d8e66c/research/overnight-research-2026-12-23/mass-schooling-figures/entry-validation/PROTOCOL.md) · [Universe and exclusions](universe.csv) · [Every test system](systems.csv)

The rule compares residents aged 20–24 in 2005 with residents of the same age in 2020. A person who completed upper secondary must have entered it. Under the usual credential sequence, completing lower secondary sets the upper limit on who could have entered. If the later group's upper-secondary graduates outnumber everyone in the earlier group who could have entered, the number reaching the level must have risen. The reverse inequality establishes a fall. I kept the allowance for rounding and repeated each comparison after moving both endpoint shares two percentage points against the result. These allowances describe sensitivity to measurement error. Migration, study abroad and routes that bypass the usual credentials affect interpretation. [Wittgenstein Centre source and units](https://guyabel.github.io/wcde/reference/past_epop.html)

| Region | Eligible systems | Rise | Fall | Either direction possible |
|---|---:|---:|---:|---:|
| Africa | 47 | 23 | 0 | 24 |
| Americas | 28 | 12 | 1 | 15 |
| Asia | 42 | 23 | 7 | 12 |
| Europe | 33 | 1 | 17 | 15 |
| Oceania | 10 | 5 | 0 | 5 |
| All | 160 | 64 | 25 | 71 |

After the two-point allowance, 52 rises and 23 falls remained. Eighty-five systems allowed either direction. The regional rows count systems equally. Cyprus is in Western Asia. Taiwan is in Eastern Asia.

## What did the admissions registers show?

Nineteen systems had national entrant counts for at least one pair of years exactly 15 years apart in the specified windows. I averaged the available matched years from 1998–2000 and 2013–15. Eurostat collects the number entering upper secondary during a school year. These annual flows give an approximate comparison for the two resident cohorts. The source switched from ISCED 1997 to ISCED 2011 between the windows in every system. There were zero full-window checks under one classification and no direct link to the later residents. [All 19 results with years and counts](matched_registers.csv) · [Annual returns and source flags](annual_registers.csv) · [Eurostat methods](https://ec.europa.eu/eurostat/web/education-and-training/information-data)

| Measure | Systems | Agreements | Disagreements | Rule left direction open |
|---|---:|---:|---:|---:|
| At least one matched pair of years | 19 | 11 | 1 | 7 |
| All three pairs of years | 11 | 8 | 0 | 3 |
| At least one pair, two-point allowance | 19 | 11 | 0 | 8 |

Bulgaria, Cyprus, Czechia, Estonia, Hungary, Latvia, Poland, Romania, Slovakia and Slovenia agreed on a fall. Luxembourg agreed on a rise. Ireland supplied the disagreement. Its attainment estimates implied at least 2,800 fewer residents had reached upper secondary. Mean annual admissions rose by 919, from 62,512.5 to 63,431.5. These counts have different time units. Only their directions enter the score. Ireland's cohort result became inconclusive under the two-point allowance. The original disagreement remains in the score.

Always predicting a fall gives 10 of 12 on the same scored systems. In the complete three-pair subset all eight scored systems recorded a fall. After the two-point allowance ten of the eleven scored systems recorded a fall. Eighteen of the nineteen register comparisons are in Europe, plus Cyprus. Luxembourg supplies the only check of the 64 predicted increases. Of 160 eligible systems, 141 have no main register comparison. Seven more have registers but no directional call.

Shorter comparisons within a single classification help show how much a change of dates matters. Of 49 system-periods in 29 systems, 21 agreed, six disagreed, and 22 had no directional call. During the older classification the disagreements were Cyprus, Ireland and Slovakia. During the newer classification they were Czechia, Hungary and Ireland. Among scored periods, always predicting a fall gives 19 of 27. Some systems appear in both periods. These first-to-last changes cover at least five years in 2000–19. They answer a different timing question from the main 15-year comparison. [All periods, including six disagreements](timing_diagnostic.csv)

## Did participation rise beyond the change in cohort size?

Two additional comparisons were made after the freeze. First, every one of the 64 required headcount increases occurred in a growing resident cohort. All 25 required decreases occurred in shrinking cohorts. This accounts for the signs of all 89 calls. It does not establish that population change explains the size of the entry changes.

Second, I divided each attainment bound by its own cohort population, using the original study's conservative allowance for source rounding. The fraction who had ever reached upper secondary had to rise in 26 systems, including 13 in Asia, eight in Africa and five in the Americas. Nine remained after moving each endpoint share two percentage points against a rise. They were Afghanistan, Colombia, Egypt, India, Nepal, Oman, South Sudan, Timor-Leste and Yemen. None of the 160 required a fall in the participation share. Admission registers in the matched windows covered none of the 26. These results assume the usual credential sequence and comparable resident populations and qualifications. They do not distinguish the effects of fees, places, admissions rules or family preferences. [All participation bounds and demographic comparisons](participation.csv)

## Sources and replication

I screened the February and November 2026 UIS policy indicator catalogues, the November 2026 UIS SDG catalogue and the World Bank EdStats catalogue. Their English labels yielded no candidate for a direct national count of new entrants to upper secondary. Three OECD UOE queries for the number of new entrants at ISCED 3 returned no records. The older World Education Indicators publication provides entry rates. Such rates cannot substitute for register counts in the frozen score. Eurostat's old and new national series supplied the paired admissions data. I counted each national return once. The residence estimates and school registers come from separate series. I could not establish fully independent upstream inputs for every country. [Catalogue searches, source URLs and file hashes](source_audit.json) · [Historical World Education Indicators table](https://www.oecd.org/content/dam/oecd/en/publications/reports/2003/02/world-education-indicators-2002_g1gh2ffe/wei-2002-en.pdf#page=197)

From this directory in the repository, run the following commands with Python, pandas and NumPy. The scoring script checks all four numerical endpoints against the archived results for the original sample before excluding those systems.

```sh
python3 score.py
python3 participation.py
```

The committed inputs are the WIC attainment cells, the country roster and the Eurostat national counts. To rebuild them, obtain the WIC R file, ISO crosswalk and both Eurostat files listed in the source audit. Put the R file and register files in one directory and iso.csv in a second directory. Run the following commands, substituting the two paths. The WIC volume unit and all headcount bounds in systems.csv are thousands of residents. Register counts are people per year. Participation bounds are percentage points.

```sh
Rscript extract.R SOURCE_DIRECTORY WORK_DIRECTORY
python3 prepare.py WORK_DIRECTORY SOURCE_DIRECTORY
python3 score.py
python3 participation.py
```
