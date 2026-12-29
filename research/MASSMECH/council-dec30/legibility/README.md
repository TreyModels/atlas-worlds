# Civil registration and schooling · coverage only

A parent can report that a child’s birth is registered without having a certificate to show a school. The [World Bank definition](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SP.REG.BRTH.ZS) counts either sight of the certificate or a caregiver’s report of registration. [UNICEF](https://data.unicef.org/topic/child-protection/birth-registration/) also describes confusion between registration and other documents. We stopped at coverage. These figures cannot tell us whether obtaining a certificate helped a child enter school.

Timing poses a second problem. Successive national surveys can observe different groups of children under five. A record for 2014 can describe births several years earlier. A rise can reflect late registration, changing composition, questionnaire revisions or reporting. Schools can themselves encourage registration. National results cannot show whether a registered child enrolled.

## Earlier work

The [earlier eight studies](https://github.com/TreyModels/atlas-worlds/tree/3e609ddefc7de3d318f4d0ade20e40c9b410f544/research/MASSMECH/eight-studies) include a local civil-registration proposal and descriptive certificate counts in study 07. The Philippines drafts use legibility for qualifications recognised in foreign labour markets. Neither establishes a national lead or lag between civil records and education. The national school series were used in earlier analyses and would be reused here.

## National support

World Bank WDI API, source 2, updated 16 December 2026. The first two numeric columns give nonmissing economy-years / systems, then systems with at least two records. Final columns count report pairs / distinct systems. For birth and death records I checked consecutive available reports 3–7 years apart. For statistical coverage I checked successive calendar years. If reports are at a and b, require positive unflagged enrolment, teacher and school-age counts in the [217-system school panel](https://github.com/TreyModels/atlas-worlds/blob/3e609ddefc7de3d318f4d0ade20e40c9b410f544/research/MASSMECH/trajectories/data/panel.csv.gz) at a−2, a−1, b+1 and b+2. This is a check of dates only. No direction was calculated.

| National measure | Observed dates | Records / systems | Repeated | Primary | Lower | Upper | Tertiary | Joint four |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [Births registered](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SP.REG.BRTH.ZS) | 2000–22 | 591 / 180 | 158 | 90 / 53 | 37 / 24 | 28 / 18 | 43 / 29 | 11 / 8 |
| [Deaths registered with cause](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SP.REG.DTHS.ZS) | 1992–2017 | 604 / 122 | 119 | 56 / 37 | 22 / 13 | 21 / 15 | 35 / 25 | 6 / 5 |
| [Statistical performance, pillar 4](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/IQ.SPI.PIL4) | 2015–24 | 1,749 / 189 | 188 | 409 / 91 | 209 / 54 | 171 / 49 | 250 / 60 | 99 / 30 |

* Registration reported by a caregiver qualifies even without sight of a certificate. Restricting the birth comparison to annual pairs would leave nine primary dates across five systems. Requiring both school intervals to end by 2019 retains 66 primary pairs across 47 systems among the 3–7 year intervals.
* Cause-coded deaths use estimated deaths as denominator and mostly concern different ages. The available dates cluster in particular years. Check reporting periods before interpreting a change.
* Statistical coverage combines multiple sources. Its [original methodology, p. 40](https://documents1.worldbank.org/curated/en/440191616164007723/pdf/Statistical-Performance-Indicators-and-Index-A-New-Tool-to-Measure-Country-Statistical-Capacity.pdf#page=40) already includes a civil registration component. It cannot provide independent replication. Better reporting could also raise counts of existing pupils and teachers.
* [ID4D](https://id4d.worldbank.org/global-dataset) documents adult identity data for 2021 and 2024, with older editions using different sources. The school panel stops in 2024, leaving no subsequent window for that pair. I did not pull those values. A request for the older IQ.SCI.OVRL from current WDI source 2 returned an invalid-parameter message.

## What remains after checking sources?

In a separate coverage check, I took the [November 2026 national files](https://download.uis.unesco.org/bdds/202611/OPRI.zip) from the UNESCO Institute for Statistics. I kept histories in which the official primary entry age and duration stayed constant and the source labels for primary enrolment, staff and the school-age population stayed the same at the four endpoints. I required unflagged counts for staff and pupils. The wider population rule allows a national estimate where its status is the same at all four endpoints. Estimates can also carry a blank flag.

For example, take reports in 2008 and 2013. A three-year interval on each side uses school records from 2004 to 2007 and from 2014 to 2017. With the wider rule, 42 pairs in 34 systems had all required reports before 2020. Allowing just three or four years between surveys can draw children of the same birth year into both national estimates. Leaving at least five years between surveys reduced support to **12 systems**. Allowing school observations through 2025 raised that to 18. Even this restriction cannot establish that the surveys followed distinct groups of children or that the schools reached them. I did not fit an effect of registration on schooling or of schooling on registration.

## Repeat the coverage checks

The [date inventory](dates.csv) retains only availability by system and year. The [original run](support.txt) records the World Development Indicators version and response hashes. World Bank source 2, 16 December 2026. [World Bank public licences](https://datacatalog.worldbank.org/public-licenses#cc-by). The [paired comparison](paired_support.txt) uses the same [system list](../guarantees/systems.txt) and a separate extraction from UIS. The derived coverage tables are available under [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/). No provider has endorsed this analysis.

Use Python 3.10 in this directory. The first command independently checks the 15 intersections above against the saved report. The second reproduces the source and timing checks. The last two commands are optional if the World Bank has revised the underlying data. The date extractor checks the original response hashes before writing.

```sh
python3 -B replay.py ../../trajectories/data/panel.csv.gz
python3 -B paired_support.py /path/to/OPRI.zip
python3 -B dates.py
python3 -B support.py ../../trajectories/data/panel.csv.gz
```

A second extraction checks every one of the 16 combinations of dates, interval widths and age flags in the [paired inventory](paired_support.txt). Run `python3 -B check.py dates.csv /path/to/OPRI.zip` and compare with [these counts](check.txt). Among the 42 pairs in the example, 14 had a gap of at least five years. Those 14 came from 12 systems. The metadata checks apply to the dates in the national files, not to any particular child.
