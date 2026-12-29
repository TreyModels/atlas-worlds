# Do interactions between household funding, pay and public spending help predict enrolment?

Using records through 2014, I forecast an increase of 20.30 percentage points in Italy’s upper-secondary gross enrolment ratio over the next three years. I had allowed for the level and recent growth of enrolment, the school-age population and income. Adding information on private institutions, regional trends, household education spending, relative pay and government spending raised the forecast to 48.50 points. Allowing the last three measures to interact brought it down to 44.96. The recorded increase was 0.44 points.

Italy illustrates a difficulty in judging the result. An interaction can improve a poor forecast. Across 48 systems, allowing the three measures to interact reduced the mean absolute error of the upper-secondary forecast by 0.055 points. It still missed by 12.52 points, on average. Had I simply assumed that each system’s enrolment ratio would remain where it was, the error would have been 6.37 points.

## What each forecast missed

The gross ratio divides everyone enrolled at a given level, whatever their age, by the population of official age for that level and multiplies by 100. It can exceed 100. I used records dated through each year from 2013 to 2021 to predict the change three years later. This retrospective test uses revised series. I cannot establish what each agency had released at the time.

The countries in each test were absent from the training sample at every date. For a 2014 forecast, for instance, the last change used to fit the model ran from 2011 to 2014. I averaged absolute errors within each country and then gave each country equal weight. The units throughout this table are percentage points of the gross enrolment ratio.

| Forecast | Primary | Upper secondary | Tertiary |
|---|---:|---:|---:|
| Countries or reporting systems | 34 | 48 | 50 |
| Forecasts | 157 | 290 | 271 |
| No change | 3.91 | 6.37 | 5.05 |
| Repeat the preceding three-year change | 4.65 | 10.15 | 4.82 |
| B. Enrolment level and trend, demography and income | 4.15 | 9.60 | 4.07 |
| B plus household funding | 4.27 | 9.61 | 4.28 |
| B plus relative pay | 4.36 | 9.72 | 4.12 |
| B plus government spending | 4.22 | 9.62 | 4.14 |
| B plus private enrolment share | 4.12 | 9.50 | 4.14 |
| B plus regional enrolment and trend | 4.19 | 12.22 | 4.12 |
| A. All five additions together | 4.65 | 12.57 | 4.58 |
| A plus separate squared terms for funding, pay and public spending | 5.05 | 12.80 | 4.56 |
| M. A plus interactions between funding, pay and public spending | 4.50 | 12.52 | 4.85 |

For primary and upper secondary, I obtained the smallest average error by carrying forward the starting ratio. For tertiary education the demographic and income model did best. Adding the share of students in private institutions to that model reduced the error a little at primary and upper secondary. This measure tells us where students enrolled. A government can pay for a place in a private school.

The interactions improved on the additive model in 23 of 34 systems at primary, 32 of 48 at upper secondary and 17 of 50 at tertiary. Once I accounted for the size of the misses, the gains over the additive model amounted to 3.08%, 0.44% and −5.89% of its error. Compared with the simpler model B, the error **rose** by 8.43%, 30.44% and 19.03%.

| Reduction in absolute error from using M | Primary | Upper secondary | Tertiary |
|---|---:|---:|---:|
| Relative to B | −0.35 [−1.11, 0.48] | −2.92 [−5.53, −0.54] | −0.78 [−1.33, −0.27] |
| Relative to A | 0.14 [−0.30, 0.70] | 0.06 [−2.90, 2.40] | −0.27 [−0.67, 0.04] |

Brackets give approximate intervals from 20,000 resamples of whole countries with a Bonferroni adjustment for the six comparisons. They describe the variation in paired losses conditional on the fitted forecasts. Training samples overlap, countries share shocks and the published series can undergo revisions. The intervals cannot cover the earlier search through this archive. No level met the [advance criteria](PROTOCOL.md) for a predictive gain.

## Which countries enter?

At primary I could follow the gross ratio, demographic and income series through 1,152 three-year forecasts across 168 systems. All four additional national measures were available for 162 forecasts across 36 systems. Five of these forecasts belonged to a 2013 fold with only 37 training rows, below the minimum of 40. At upper secondary 290 of 926 forecasts had the additional measures, and at tertiary 271 of 909 did.

Europe and Central Asia accounted for 210 of the 290 upper-secondary forecasts and 209 of the 271 tertiary forecasts. Only that region and Latin America and the Caribbean qualified for separate regional comparisons. The interaction model had larger errors than B at each level in both regions and in both income bands. The ordering held when I omitted each region or each successive block of three forecast years from the score. At upper secondary the interactions improved on A for forecasts made in 2013–15 and lost to A in each of the two later blocks.

## What changes with the data available to the forecaster?

| Alternate comparison | Primary | Upper secondary | Tertiary |
|---|---:|---:|---:|
| Earlier records from the forecast country allowed | 3.95 → 4.10 | 9.39 → 11.46 | 4.09 → 4.43 |
| Prior changes in funding, pay and public spending replace their levels | 2.39 → 2.84 | 7.96 → 9.41 | 4.60 → 4.95 |
| One missing measure allowed, with 30 draws from training records | 3.26 → 3.39 | 6.88 → 6.90 | 4.05 → 4.23 |

Each pair gives the error of B followed by M on the same rows. The rows differ across comparisons. Requiring earlier observations and comparable pay records left 19, 39 and 36 test systems. The last comparison extended coverage to 101, 96 and 82 systems. When I hid one known value at a time, only 44% to 73% of the values fell between the 5th and 95th percentiles of the donor draws. Those ranges understate the uncertainty even where reporting allows a check.

I also asked whether the enrolment ratio and its recent change improved forecasts of subsequent household funding, relative pay or government spending. The two gains in nine comparisons were for household funding at upper secondary and tertiary, where the errors fell by 0.35% and 0.02%. Both comparisons use the same all-level household account on partly overlapping samples. In each of the other seven comparisons the error increased.

## Why the large upper-secondary errors?

I investigated this after seeing the results. In Finland the upper-secondary roll rose from 233,458 in 2012 to 361,678 in 2015 while the estimated official school-age population fell from 197,244 to 182,232. Holding the 2012 denominator fixed, the larger roll added 65.01 percentage points to the gross ratio. Applying the 2015 denominator added another 15.11. In Ireland the ratio rose 65.29 points between 2015 and 2018 and fell 28.43 over the next three years. The archive does not establish how much of either movement reflects changes in statistical coverage.

Of the 446 complete upper-secondary observations across training and test dates, 25 recorded a three-year movement greater than 20 points in either direction. I limited changes to ±20 points in the training responses alone and substituted regional medians for means. The same 290 test observations retained their original values. The upper-secondary errors fell to 7.73 for B, 8.32 for A and 8.96 for M. Omitting both regional and private enrolment measures from the original regressions gave 9.60, 9.65 and 10.07. The [four follow-up comparisons](stress_scores.csv) each put M behind B at every level.

A household’s contribution to education as a share of GDP says little about what that household expects its children to earn. The pay comparison covers employees who have already found work. The government account records expenditure already made. What failed here was a specific prediction about how these three national measures would help forecast changes in gross enrolment over three years. The accounts leave employers’ recruitment decisions and households’ reasons for seeking another year of schooling unobserved.

[Data, equations and replication](METHODS.md) · [Frozen plan](PROTOCOL.md) · [Forecasts by country and date](predictions.csv) · [Paired comparisons](paired.csv)
