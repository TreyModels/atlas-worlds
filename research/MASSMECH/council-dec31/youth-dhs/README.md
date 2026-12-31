# Completion after exposure to youth unemployment

The positive association in the full UIS panel is recoverable. Restricting the comparison to direct DHS and MICS observations leaves a positive point estimate for upper secondary, with an interval wide enough to include sizable effects either way. Out-of-country prediction gets slightly worse when the unemployment change is included. This matters for the claim that youth unemployment predicts more completed schooling in countries where mass schooling is still expanding.

## What we measured

The [UNESCO WIDE upper-secondary](https://www.education-inequalities.org/indicators/comp_upsec_v2) and [lower-secondary](https://www.education-inequalities.org/indicators/comp_lowsec_v2) completion indicators have separate age definitions. We use `comp_upsec_v2_m` and `comp_lowsec_v2_m`, the rates for people three to five years beyond the official graduation age. We match the same programme in the same country, using the earliest later survey three to six years away. The April 2026 WIDE release provides 148 DHS observations across 64 countries and 100 MICS observations across 62 for each stage. We apply the existing 50-observation minimum. For each stage, 79 pairs pass the survey-date requirement. The main specification retains 66 upper and 69 lower pairs with stable endpoint age rules and complete youth unemployment and GDP exposure. The WIDE series includes earlier surveys starting in 2000 and does not require a modelled completion estimate. Our DHS and MICS observations also appear in UIS in many cases. The replication checks source dependence.

For each survey year s, we use the official years of schooling ending at s−3, s−4 and s−5. For a three-year programme the weights are 1, 2, 3, 2, 1 over s−7 to s−3. Each exposure is an average of the national [ILO-modelled WDI youth unemployment rate](https://data.worldbank.org/indicator/SL.UEM.1524.ZS) at ages 15–24. A ten-year age range may include workers many years older than the school cohort. This measure does not reveal what the children themselves could earn or whether their families had enough income to keep them in school.

The main estimate is the completion change per five-point increase in exposure. It controls for starting completion, starting exposure, beginning and change in GDP per capita over the same window, survey gap and starting-year indicators. Each country has equal total weight. Intervals use country-clustered standard errors and t critical values. The compact specification uses linear time and a programme indicator in lieu of separate year effects. Diagnostics with fewer than ten countries are reported only in `checks.csv` for tracing influence. All comparisons use observed survey dates. Grade duration and entry age must be unchanged at both endpoints, though actual individual trajectories can differ.

## Results

| Upper-secondary sample | Countries | Pairs | Points per +5 exposure | 95% interval |
|---|---:|---:|---:|---:|
| All UIS, parent specification | 122 | 1,027 | +1.47 | +0.81 to +2.13 |
| UIS, same programme | 86 | 591 | +1.07 | +0.58 to +1.56 |
| UIS, same labour-force survey family | 46 | 389 | +1.13 | +0.61 to +1.66 |
| UIS, EU-LFS only | 25 | 307 | +0.38 | −0.09 to +0.85 |
| UIS, same DHS or MICS | 33 | 57 | +1.79 | −1.43 to +5.02 |
| WIDE, same DHS or MICS | 39 | 66 | +1.03 | −2.91 to +4.97 |
| WIDE, separate exposure years | 31 | 48 | −0.99 | −4.68 to +2.69 |
| WIDE, DHS | 24 | 44 | +3.75 | −0.06 to +7.55 |
| WIDE, MICS | 18 | 22 | −10.99 | −31.17 to +9.20 |

The full WIDE lower-secondary estimate is −1.51 [−8.38, +5.36]. Both stage tests have Holm-adjusted p=1. The compact upper estimate is −0.18 [−4.74, +4.38], and the unadjusted one is +0.47 [−4.43, +5.37]. The 38-country low- and middle-income upper sample returns +0.83 [−3.45, +5.12]. The low-income compact estimate of +10.63 is sensitive to Madagascar in 2004–09, where completion fell 6.28 points and exposure fell 3.65. Omitting that pair leaves +1.48 [−18.42,+21.38]. The small MICS sample has only nine residual degrees of freedom in the full model. In the compact model its −7.87 estimate falls in magnitude to −2.03 without São Tomé and Príncipe in 2014–19, where completion rose 23.79 points and exposure fell 6.52. The sample has few large exposure shifts.

For each subgroup contrast, both endpoints need all included groups. The upper-secondary female-minus-male estimate is +0.70 [−1.47,+2.87], rural-minus-urban −0.94 [−4.20,+2.32] and poorest-minus-richest quintile +1.31 [−6.24,+8.85]. Holm-adjusted p=1 for all three contrasts. These are relative wealth ranks and do not follow the same households. Matching sex-specific unemployment separately yields +1.44 for males and −0.03 for females, both imprecise.

Only 19 upper-secondary pairs in 14 countries have identical dates, programme and eligibility in both the parent UIS analysis and WIDE. Their youth exposures match exactly to rounding. The compact estimate is +6.41 on WIDE and +5.99 on UIS, with intervals spanning zero. Timing and eligibility change the sample substantially. The published outcomes can also differ by vintage. On 36 WIDE pairs where both endpoints agree with the UIS survey programme and completion is within 0.1 point, the full model gives +2.39 [−2.93,+7.71] and the compact model −0.42 [−2.97,+2.13].

## Timing and prediction

Holding 50 pairs in 35 countries fixed, the full estimate is −0.61 for the earlier exposure, +0.67 during the school years, +2.91 for the later exposure and +2.92 for the survey-year rate. All four intervals include zero. Adjacent timing checks shift the nominal exposure window by duration plus two years. The later window can include dates after graduation and in some cases after the survey. These are diagnostics for shared trends.

Leave one whole country out, fit on the rest and evaluate on the withheld pairs. The compact baseline retains starting unemployment and adds only its change in the full prediction. Mean absolute error for upper secondary rose from 7.36 to 7.55, with improvement in 14 of 39 countries. The root mean squared error rose from 9.80 to 10.06. The simpler baseline and the pre-2020 sample give the same direction. This is retrospective out-of-country prediction with the exposure and GDP changes known. It does not show what could have been predicted before the school years began.

## Reproduction

Run `python3 data.py`, `python3 estimate.py`, `python3 audit.py` and `python3 forecast.py` in that order. The scripts use pandas, NumPy and SciPy. They read the April 2026 WIDE file at the location used in the existing completion study, with a SHA-256 check. The sibling directories `completion`, `joint` and `youth-global` provide the previously constructed inputs. `pairs.csv` contains all direct eligible survey pairs. `upper_sample.csv` and `lower_sample.csv` list the main observations. `results.csv` contains aggregate and group estimates. `checks.csv` compares source and sample restrictions, `influence.csv` omits each country in turn, `timing.csv` uses common rows and `forecast.csv` and `forecasts.csv` record predictive comparisons. No individual data are used.
