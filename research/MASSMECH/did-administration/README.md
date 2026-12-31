# Did administrative employment precede schooling growth?

[Workbook](MASSMECH-administration.xlsx) · [Country-year data](country_year.csv.gz) · [Source-specific observations](survey_jobs.csv.gz) · [All tests](admin_tests.csv) · [Coverage](data_coverage.csv)

We have three different ways of asking the question. Public administration is an industry. Clerical work is an occupation. Public employment describes the employer. An administrator may work in a private company. A teacher may work for the state. The distinction matters when we ask whether the expansion of the state generated demand for qualifications.

The ILO modelled series for public administration, defence and compulsory social security (ISIC Rev. 4, section O) covers 4,001 country-years in 166 countries. The clerical support series (ISCO-08, major group 4) covers 3,582 in 178. The survey series covers 1,446 country-years in 164 countries for the administrative share, 1,358 in 159 for the clerical share and 1,504 in 161 for the public share. Counts represent thousands of workers. The 1998–2024 range is the panel range. Coverage differs by country and date.

## A comparison of countries at the same starting level

I compared countries where the administrative share of employment rose with countries where it was flat or fell. The matching rule used the same year, income per person within 0.40 natural log units and completion within ten percentage points. The estimates compare the gap in completion growth in the three years after a three-year change with the gap in the three years before it.

| Upper-secondary completion | Countries with rising share / controls | Earlier gap | Later gap | Difference in differences | 95% interval |
|---|---:|---:|---:|---:|---:|
| Low income | 14 / 12 | −0.40 | −0.15 | +0.24 | −0.10 to +0.59 |
| Middle income | 69 / 64 | +0.12 | −0.12 | −0.25 | −0.65 to +0.15 |
| Lower middle income | 33 / 34 | −0.28 | −0.37 | −0.09 | −0.82 to +0.65 |

The low-income comparison shows a narrowing of an earlier deficit. The middle-income comparison moves in the opposite direction. In the survey series the middle-income estimate is +0.46 points (−1.33 to +2.25) with nine countries and eleven controls. For the broader public sector it is +0.39 (−0.92 to +1.70). The clerical share estimate from the modelled series is close to zero in middle-income countries. Using the administrative count rather than the share gives −0.28 points in low-income countries and −0.27 in middle-income countries. The wider test family includes 1,466 comparisons with 842 usable tests. None passes Holm correction.

## The weak positive comparison

The [matched study](../did-matched/README.md) found a +0.87 point estimate for lower-middle-income countries where the farm share fell and the wage share rose. I used the specification-search skill and the library's Kane diagnostic checklist to examine the prior gap, measurement, remaining range and sensitivity to which histories are included.

Requiring the number of farm workers to fall and the number of wage workers to rise as well gave +1.18 points (0.14 to 2.23). Those 107 matched sets cover 22 countries with the shift and 20 comparison countries. The groups started at 24.83% and 21.63% upper-secondary completion. The shift group had an earlier GDP-per-person growth advantage of 7.64 log points. Its earlier completion gain was 2.75 points, compared with 2.84 in the other group. Later, the gains were 3.38 and 2.29. These are weighted three-year changes.

| Check | Change in completion growth gap, points | 95% interval |
|---|---:|---:|
| Baseline | +1.18 | +0.14 to +2.23 |
| Match on prior income and completion growth | +0.55 | −0.35 to +1.45 |
| Match on prior farm and wage shares | +0.87 | −0.15 to +1.89 |
| Prohibit reused controls | +0.88 | −0.19 to +1.95 |
| Tighter starting-level match | +0.49 | −0.80 to +1.78 |
| Wider match | +0.22 | −0.63 to +1.08 |

The estimate remained positive when I excluded one country at a time, ranging from +0.87 to +1.42. When I excluded sub-Saharan Africa it fell to +0.05. The three calendars with non-overlapping exposure windows gave −0.02, +1.27 and +1.56. Only three sets had comparable gross enrolment data and none had complete survey completion observations on all required dates. The original comparison was selected after looking across many alternatives. The pointwise interval for the stronger definition excludes zero, but its adjusted p value was one in the original timing family. The difference remains a lead for further work, especially in sub-Saharan Africa. [Sensitivity results](signal.csv) · [Matched cases](signal_cases.csv)

## Sources and reproduction

The employment data are from the local ILOSTAT annual series. Modelled industry counts use EMP_2EMP_SEX_ECO_NB, and clerical counts use EMP_2EMP_SEX_OCU_NB. Survey observations use EMP_TEMP_SEX_ECO_NB, EMP_TEMP_SEX_OCU_NB, EMP_TEMP_SEX_INS_NB and EMP_PUBL_SEX_EDU_NB. Public-sector workers with advanced education can be investigated separately using the last file. The employment shares use denominators from the same classification and source. I kept source identity fixed over each survey interval. Published job categories do not establish actual hiring qualifications or whether a particular occupation required a diploma.

The original estimates and controls come from the sibling did-economy and did-matched directories. Run admin.py, weak.py and admin_export.py with the annual economy inputs, the earlier matched timing results and the local ILOSTAT files. The scripts use the same matching and country score routines as the earlier comparisons. The workbook has national country-year values, source-specific observations and the matched results. All sensitivity estimates are exploratory. The direct survey test needs more complete histories.
