> **Measurement correction (24 December 2026):** The modern UIS primary, lower-secondary and upper-secondary sex-specific net series used in this report are total net enrolment rates: enrolment at any level among children in the official age group. The OWID chart descriptions incorrectly identify them as enrolment in the named level. Read modern milestone, stage and age-for-grade claims accordingly; level-specific sequence and universalization claims based on these series are withdrawn. Tertiary remains a gross ratio. The historical Lee–Lee measure is a separate adjusted gross measure. The source audit and verified examples are in [astra-review/universal](../../astra-review/universal/README.md).

# Nonlinear enrolment growth and the remaining gap

## What happens near universal enrolment?

Use female primary net enrolment from UNESCO UIS, with all available nonaggregate countries in the existing metadata and observations ten years apart, starting in 1995–2015. For each starting band calculate the share of the remaining gap to 100% closed over ten years, (end − start)/(100 − start). This quantity can be negative. Give each country equal weight by taking its median across the available windows in each band. These are national ratios for successive populations, not the same children. Changes can reflect enrolment, age-for-grade mismatch, revisions, changes in age definitions and population denominators.

| Initial net enrolment | Countries | Median gain, percentage points | Median fraction closed | Countries with negative median gain |
|---|---:|---:|---:|---:|
| 50 to under 80 | 39 | 14.34 | 0.521 | 6 |
| 80 to under 90 | 49 | 6.23 | 0.498 | 9 |
| 90 to under 95 | 66 | 1.74 | 0.225 | 27 |

The paired comparison is more informative than different samples across bands. In 26 of 30 countries with observations in both upper bands the fraction closed was smaller after reaching the higher band. The median paired difference was −0.455, or 45.5 percentage points of the original remaining gap. In the complete-case forecast sample the direction was the same in 15 of 16 countries, with a median difference of −0.320. The reconstructed Lee–Lee adjusted enrolment series gives the opposite median difference (+0.179 in 16 countries), with six of 16 showing a slowdown. The source, calendar and measure differ. Selection on the starting rate, regression to the mean and overlapping windows limit interpretation. This is neither proof of a structural break at 90% nor a direct measure of exclusion from school.

## Nonlinear prediction

Fit regularized piecewise-linear models of ten-year enrolment gains using current enrolment, its previous five-year change, hinges at 20, 50 and 80 points and a level-by-change interaction. The simpler benchmark has just level and change. In each fold standardize using training data and apply ridge penalty one. Restrict predictions to the feasible range for rates bounded by 100. Five country-hash folds and rolling origins ensure no test country appears in fitting and training outcomes end by each origin. Compare models on identical rows within each level and dataset. Country-average squared losses are used for RMSE and paired differences. A 10,000-draw country multiplier bootstrap gives simultaneous 95% bands for 18 historical and 15 modern comparisons, separately by source. These bands condition on fitted models, do not account for training uncertainty or common shocks, and are exploratory.

Historical forecasts use female adjusted enrolment, 1980, 1990 and 2000 origins, 104 countries. The nonlinear model improved primary RMSE from 10.88 to 10.19 points, with a simultaneous mean squared-error gain band of 4.09 to 24.91 points squared. Secondary changed from 12.50 to 12.04 and tertiary from 11.12 to 14.79. Adding income to the curve worsened primary prediction. The joint demographic, income, gender-gap and school-level predictors did not improve the curve reliably.

Modern forecasts use the UNESCO net primary and lower-secondary ratios and tertiary gross enrolment, 1995–2015 annual origins. The first all-level run had missing targets due to the outer join. It was discarded, and the code now requires complete inputs and finite errors. Requiring all levels left only one primary and one tertiary country, so the modern check omits the other-level block and uses all annual origins. Primary RMSE improved from 7.72 to 7.38 across 92 countries, but the simultaneous gain band includes zero. Lower secondary has 44 countries and tertiary 114. The combined additional predictors worsened primary and lower-secondary accuracy versus the curve alone. Changes in source definitions mean this is a robustness comparison, not independent replication of the same estimand.

## Reproduction

Use the sources and local input layout in the historical onset and education-sequence reports. Population aged 0–14 is from the archived World Bank panel_snapshot.csv. Run run.py and then gap.py using Python, NumPy and pandas. See comparison.csv, folds.csv, stage_gaps.csv, per-country errors and paired differences. The forecast designs use the local Forecasting: Principles and Practice §§5.8 and 5.10, and the comparison family follows the specification sensitivity and multiplicity principles in Specification Curve Analysis and Modern Statistics with R §3.7. The data are revised historical series, not real-time vintages.
