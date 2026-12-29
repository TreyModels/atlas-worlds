# Which birth years should we compare with a school-age population?

A child who turned six in 2019 was born in 2013. A child who was already six on 1 January 2019 was generally born in 2012. The distinction matters for [Study 04](../../eight-studies/Studies.md). I used the first convention to approximate the number reaching school age, then compared it with the number of residents of school age. The UN population estimates in many of those comparisons refer to 1 January.

I checked which date reproduced the reported populations, then recalculated the birth totals. **At the 5% threshold, the first year of decline changed or disappeared in 50 of 157 verified histories, spanning 28 systems.** The counts of resident children did not change. The finding that the primary-age population grew in 57 of 97 systems where fertility fell depends on those resident counts alone.

## What changed in Jamaica?

For each level I asked when the number first fell more than 5% below its 2000 value and remained below that threshold the following year. I applied the same rule to births and residents. The birth total sums all the birth years corresponding to a level’s official ages. Moving that range back by one year also changes the birth total used as the baseline in 2000.

| Jamaica | Births, original years | Births for ages on 1 January | Reported resident population |
|---|---:|---:|---:|
| Primary | 2005 | 2006 | 2007 |
| Lower secondary | 2010 | 2011 | 2012 |
| Upper secondary | 2012 | 2013 | 2015 |

The upper-secondary dates in Jamaica came within two years of one another after the adjustment. Across the other systems, changing the reference date brought some comparisons closer together and pulled others apart.

## How often did the two dates agree within two years?

I checked the February 2026 UIS age populations against UN estimates summed over the same ages on 1 January of the preceding year, the same year and the following year. A verified history needed a UN source and a single consistent calendar match for all 20 years. The same January year matched in each of the 157 histories that passed, across 60 systems. Each history concerns one system at one school level. I counted agreement only where the decline appeared on both measures.

| Level | Verified histories | First decline in birth total changed | Dates within two years, original | Dates within two years, January | Gained agreement | Lost agreement |
|---|---:|---:|---:|---:|---:|---:|
| Primary | 59 | 17 | 19 of 23 | 17 of 23 | 1 | 3 |
| Lower secondary | 50 | 15 | 8 of 17 | 6 of 17 | 1 | 3 |
| Upper secondary | 48 | 18 | 4 of 14 | 8 of 13 | 4 | 0 |

At upper secondary one previously observed birth decline no longer qualified by the end of the study. The [summary](summary.csv) keeps the histories in which only one measure crossed the threshold, or neither did. With the alternative rule of any sustained decline below the 2000 level, verified close dates went from 20 of 28 to 22 of 27 at primary, 12 of 20 to 12 of 19 at lower secondary, and 13 of 18 to 11 of 18 at upper secondary.

## What happens if we extend the assumption?

Of 226 original histories, 51 used national or Eurostat population series and 18 more carried UN labels without matching one January convention throughout. The latter six systems were Aruba, Bolivia, Côte d’Ivoire, Ecuador, the United Kingdom and Niger, each at all three levels. I left their dates unverified.

| All original histories at the 5% threshold | Original comparison | Assume 1 January throughout |
|---|---:|---:|
| Primary, 83 systems | 28 of 33 | 26 of 33 |
| Lower secondary, 72 systems | 11 of 25 | 14 of 25 |
| Upper secondary, 71 systems | 8 of 19 | 13 of 19 |

The lower-secondary result changes direction when I extend the assumption to the unverified histories. The verified comparison should therefore accompany any account of the original dates. For a study of actual school entry, the date on which a school or ministry determines a child's eligibility is a separate fact. Deaths, migration and revisions also affect the comparison. Birth and resident estimates can share the same demographic reconstruction.

## Reproduction and checks

I reproduced all 452 archived comparisons, two thresholds for each of 226 histories. The [plan](PLAN.md) specifies the tolerance, one person per age in the sum, and the rule for ties. Each series starts in 2000 and ends in 2019. The last possible first crossing is 2018. In the files, 2020 means that no crossing was confirmed. The code checks complete birth-year coverage and recomputes the 2000 total under each calendar. The displayed baseline birth totals are rounded to three decimal places after calculation.

Use the [sources and download commands](SOURCES.md) and [file hashes](INPUTS.sha256). Run from this directory with Python 3.10 or later.

```sh
python3 -B preflight.py OPRI.zip january.csv.gz ../../eight-studies/04/data/annual.csv >preflight.txt
python3 -B auditor.py OPRI.zip january.csv.gz ../../eight-studies/04 >results.txt
python3 -B check.py OPRI.zip january.csv.gz ../../eight-studies/04 >check.txt
```

[Original dates](replication.csv) · [Annual matches](calendar.csv) · [Eligible histories](histories.csv) · [Revised dates and misses](dates.csv) · [Independent calculation](check.txt)

Sources include the UNESCO Institute for Statistics [education data](https://download.uis.unesco.org/bdds/202602/OPRI.zip) and United Nations, Department of Economic and Social Affairs, Population Division, [World Population Prospects 2024](https://population.un.org/wpp/). The UIS data are used under [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/). The calculations are the research team's own.
