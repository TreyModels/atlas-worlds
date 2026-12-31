# Education payroll, teachers and capital during public spending cuts

The annual accounts show that education and health payrolls often gained budget share together. That gain did not reliably identify which primary school systems added teachers. The direct school comparison covered 35 cuts in 26 countries. There were only six cuts in which primary payroll lost budget share, so the useful contrast is what happened when its real value rose or fell.

## Primary school capacity

| Change in real primary payroll | Budget cuts | Teachers grew | Pupils grew | Both grew | Teachers per pupil rose |
|---|---:|---:|---:|---:|---:|
| Rose | 20 | 14 | 14 | 12 | 15 |
| Fell | 15 | 10 | 8 | 6 | 8 |

Six of the 20 cuts with wage growth had fewer teachers. Ten of 15 cuts with falling real payroll had more teachers. Primary education payroll gained budget share in 29 of 35 cuts. Teachers grew in 21 of those 29. The six cases with a falling share split evenly between rising and falling staff. Over 12 secondary budget cuts, there were only four cases of payroll growth. Two had more teachers and none had more pupils. The administrative payroll includes nonteachers and covers public spending. Teacher counts come from national education statistics and can include private schools.

The primary comparison retained 219 intervals across 42 countries, including cuts and periods of growth. A few large changes in the reported wage amounts, including a 513-log-point fall in Lesotho in 2020, made the main comparison too sensitive for reliable inference. Removing changes greater than a doubling or halving in either payroll or teacher counts left 211 intervals. A ten-log-point rise in real payroll relative to the rest of the government budget was associated with −0.30 log points of teacher growth (95% interval −1.31 to +0.70) and +0.01 of pupil growth (−0.46 to +0.49). The share contrast uses calendar years and government budget growth as controls. The budget-cut subset is too small to isolate the staffing response.

The corrected primary Grade 1 loss proxy fell in two of seven episodes with payroll growth, and five of six with payroll declines. These 13 intervals are too sparse to distinguish effects on progression. The proxy uses following-year data and includes transfers and changes of reporting.

## The two payrolls often gained share together

| Period | Government cuts | Both real payrolls per resident rose | Both payroll shares rose | Capital spending fell in both sectors |
|---|---:|---:|---:|---:|
| One year | 155 | 42 | 102 | 67 |
| Three years | 108 | 31 | 68 | 55 |
| Three years, declining every year | 37 | 10 | 23 | 21 |

The annual comparison with plausible reporting and comparable calendar years had 137 cuts and 143 stable years. Both payroll shares rose in 98 cuts and 58 stable years. The difference after accounting for calendar year and weighting countries equally was +38.53 percentage points (24.16 to 52.90, Holm p=.00064). With a common prior year and the earlier gap subtracted it was +44.44 points (24.60 to 64.28, Holm p=.017). The absolute payrolls rose together in 40 of 137 cuts and 61 of 143 stable years.

The three-year cuts overlap. Among the first 42 cuts in different countries, both wage shares rose in 31 and both wage bills per resident rose in 14. Of 33 cuts in 17 systems with an equally long interval observable before and after the cut, only five had recovered their initial real government spending per resident three years later. Fifteen had recovered their initial education wage spending and 19 their health wage spending.

## Did capital spending take the hit?

In 85 of the 108 three-year cuts, total education and health spending also shrank. The two capital accounts absorbed at least half that combined loss in 21 cases. Both real payrolls grew in nine of those 21, compared with seven of the other 64. Using the first qualifying cut per country gives six of 15 compared with four of 23. The two capital accounts were large enough to account for half the decline in the entire government budget in only two of the 108 three-year periods.

The observed capital fraction depends on the realized sector loss. Higher wages can make the denominator smaller. To check the mechanism we compared systems using the capital shares measured before the cut. A ten-point larger initial share was associated with a −5.14-point difference in the probability that both real payrolls grew in annual cuts relative to stable years (−24.07 to +13.79). The three-year estimate was +5.52 points (−28.12 to +39.17). The initial amounts leave the proposed protection mechanism unresolved.

## Reproduction

The prior smoothing study supplies annual.csv and windows.csv under the sibling directory smoothing. The remaining inputs are did-fifteen/national.csv.gz, did-economy/structure.csv and council-dec31/alignment/grade-series.csv.gz from the MASSMECH root and the [Education Finance Watch 2024 archive](https://world-education-blog.org/wp-content/uploads/2024/10/EFW2024_Data_1021.zip). The archive checksum is verified in prepare.py. Run from this directory with python, pandas, numpy, R and clubSandwich.

```sh
python3 prepare.py /path/to/MASSMECH /path/to/efw.zip > coverage.txt
Rscript paths.R > run.log
Rscript capital.R
python3 verify.py
```

The initial plan and additional capital protocol are PLAN.md and capital-plan.md. The initial family contains 327 inferential tests, with 48 added in the follow-up. Only four of 375 tests passed joint Holm adjustment. All four involve annual gains in budget share. The estimates are in joint.csv and capital.csv. staff.csv and accounts.csv contain the underlying aggregate comparison windows. staff-counts.csv and account-counts.csv give the direction counts. The independent check in verify.py reproduces primary staffing and payroll changes, confirms the three-year capital loss calculation, and produces capital-accounting.csv and recovery.csv. The payroll residual is a ratio of aggregate spending to the reported teacher count. It cannot be interpreted as an individual teacher's salary.
