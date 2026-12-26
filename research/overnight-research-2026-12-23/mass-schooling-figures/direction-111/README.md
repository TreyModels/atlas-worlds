# Which level expanded first?

Across 111 school systems, growth in the number of pupils entering the last primary grade preceded growth in lower-secondary enrolment. Running the comparison in reverse gives a smaller estimate. Staffing shows the same order in the systems that report teachers. The enrolment result is strongest in the years when a larger primary cohort could move through to secondary school. These results describe how established systems expanded. They leave open who made the decision to expand them.

## The two directions

Each row compares two three-year intervals in the same systems and years. The effect is the percentage difference in the later growth factor associated with a 10% difference in the earlier growth factor. For example, increases of 10% and 21% in primary intake have growth factors of 1.10 and 1.21. That contrast is associated with a 3.97% difference in subsequent lower-secondary enrolment growth factors. Intervals below give 95% confidence limits.

| Earlier change | Later change | Systems | Windows | Effect (95% interval) |
|---|---|---:|---:|---:|
| Entry to final primary grade | Lower-secondary pupils | 111 | 1,275 | +3.97% (+2.73 to +5.23) |
| Lower-secondary pupils | Entry to final primary grade | 111 | 1,275 | +0.98% (−0.20 to +2.17) |
| Entry to final primary grade | Lower-secondary teachers | 52 | 413 | +6.66% (+1.71 to +11.85) |
| Lower-secondary teachers | Entry to final primary grade | 52 | 413 | −0.23% (−0.89 to +0.42) |

A direct test compares the two directions on a common scale. For pupils, the partial correlations are +0.38 with primary first and +0.08 with secondary first. Their paired difference is +0.30 (+0.16 to +0.44). For teachers the corresponding difference is +0.39 (+0.13 to +0.65). Both pass a 5% Holm correction across the two direction tests (adjusted p = 0.00014 and 0.0042). This correction covers these two comparisons in an exploratory research programme.

For the intake measure I retained the 100 imputations from the previous audit. Of the 1,275 windows, 370 use at least one imputed intake endpoint. Repeating the pupil comparison using only reported intake gives +4.23% forward and +0.68% in reverse across 99 systems. A new intake imputation using age populations and time, with secondary enrolment omitted from its predictors, gives +3.96% and +1.00% across all 111. Omitting prior outcome growth from the regression reduces the forward estimate to +2.11% (+0.78 to +3.46).

Teacher counts at the three dates are available for 52 of the original 111 systems. Imputing staffing between reported counts at most ten years apart extends this comparison to 74 systems and 701 windows. The estimates are +4.01% (+0.53 to +7.60) with primary first and −0.12% (−0.54 to +0.29) with staffing first. Of the 701 windows, 283 use an imputed staffing endpoint. The 52-system comparison uses reported teacher counts in every window. On exactly those 413 teacher windows the pupil estimates are +4.89% and +2.40%, respectively.

## When the years are separated

In the main comparison the earlier change ends at year t and the later change begins at year t. I then moved the start of the later three-year period by one and two years. An additional check holds membership and anchor years fixed across all three start dates.

| Later interval starts | Final primary intake → secondary pupils | Secondary pupils → final primary intake |
|---|---:|---:|
| Year t, shared endpoint | +4.37% (+2.87 to +5.88) | +1.62% (+0.28 to +2.97) |
| Year t + 1, separate endpoints | +2.71% (+1.18 to +4.27) | +0.36% (−0.81 to +1.54) |
| Year t + 2, one whole year between periods | +1.27% (−0.26 to +2.82) | −0.56% (−1.84 to +0.73) |

[Figure comparing pupils and teachers across all three start dates](direction-by-timing.pdf)

All six estimates use the same 879 anchor windows in 90 systems. The forward association survives removing the shared observation year. It weakens as the two periods move farther apart. Across the 96 systems eligible for the direct comparison of t with t + 2, the forward partial correlation falls by 0.30 (0.17 to 0.44). The fall in the difference *between directions* is less precise, +0.12 (−0.07 to +0.32). In the 35 systems and 252 windows with staffing records at all three start dates, the primary-first staffing estimates are +7.46%, +7.32% and +8.13%, with wide intervals. A prompt cohort transition, planning for an incoming cohort and changes in national reporting can all affect the timing.

## Did more children actually finish primary?

Entry to the final grade counts pupils. The primary completion rate measures the share of young people who finished. For this separate test I assigned the survey estimate, measured three to five years after the normal completion age, to the approximate cohort year four years earlier.

| Earlier growth factor 10% larger | Subsequent difference in primary completion | Systems | Windows |
|---|---:|---:|---:|
| Lower-secondary pupils | +0.40 percentage points (−0.80 to +1.61) | 61 | 528 |
| Lower-secondary teachers | +0.16 percentage points (−1.11 to +1.43) | 20 | 170 |

Running completion first also gives wide intervals. A ten-point greater gain in completion precedes +0.27% lower-secondary enrolment growth (−2.56 to +3.19) and +4.40% teacher growth (−12.26 to +24.23). With survey observations at every required completion endpoint the samples fall to 18 and five systems. The national series give little basis for a claim that extra secondary provision raised the primary completion rate.

Enrolment counts places occupied. The two UIS releases used here provide no comparable national series on seats opened, vacant seats or rejected applicants for these 111 systems. Teacher counts give a separate indication of resources. National totals can hide an opening in one district and a closure in another. A government that sees a large primary cohort coming can add teachers before those pupils apply. The observed order remains consistent with that explanation.

## What the original matrix contributes

Keep the all-variable matrix as a record of the search. Its separate 20-imputation archive already covers 17 indicators, 272 ordered pairs, two trend specifications and timing placebos. It shows which associations change with the treatment of gaps and trends. Another pass across all pairs would answer little about this mechanism. The distinction here came from measuring a specific transition, reversing time on the same records, and then moving the observation windows. The applications, offers and funded capacity needed to distinguish family demand from school supply do not appear through matrix multiplication. [Archived matrix with available-cell and imputed estimates](../observed-audit/legacy_observed_imputed.csv)

## Methods and replication

The [design](DESIGN.md) fixes the original roster and the two main comparisons. Anchor years range from 1988 to 2021. Both directions condition on system and anchor-year fixed effects, both initial levels, the earlier change in the later outcome, and the changes in the two age populations over the early and late periods. Each system needs at least two windows. Window counts include overlapping years. Uncertainty is clustered by system. Time-varying national policies, local openings, common shocks, measurement error and short-panel bias can still affect the estimates.

For each imputation I fit both directions. I combined slopes and Fisher-transformed correlations using Rubin’s variance formula and finite degrees of freedom. The test of direction uses the within-draw difference in partial correlations with a paired country-clustered covariance. The test of delay uses the same approach across the two timing choices. The models condition on retrospective information, including later measurements. They describe past timing and do not evaluate a real-time forecast.

New imputations reuse the archived longitudinal model. Each path keeps reported observations, and the analysis accepts an internal gap only when its anchors lie at most ten years apart. The secondary-conditioned completion model uses the roll, staff and age series aligned to the approximate cohort year. An alternate specification uses the archived survey-only paths. The staff sensitivity conditions on reported primary intake, secondary rolls and age populations. Its missing teacher and intake values use separate conditional draws. The directly reported staffing test avoids reliance on their joint extrapolation. In five country-held-out folds, nominal 90% completion intervals cover 91% of 164 masked observations in spans of 6–10 years. The mean absolute error is 1.55 percentage points, against 1.39 for straight-line interpolation. The comparable staffing intervals cover 97% of 257 held-out values, with a median absolute relative error of 5.1%. These checks cannot establish the accuracy of an unreported structural break.

[All estimates](estimates.csv) · [Paired changes with delay](gap_contrasts.csv) · [Windows by country](country_support.csv) · [Full support and imputation flags](support.csv.gz) · [Validation](validation_summary.csv)

Run the following commands in this directory using Python, NumPy, pandas and SciPy. The committed country aggregate input is sufficient to fit the models. The adjacent observed-audit directory holds the two previously published draw files and the shared imputation routine. The source option of prepare.py selects a UIS panel built in the earlier audit. The verifier separately fits both directions, computes system-clustered slope variances and checks the pooled intervals over all 100 draws.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 prepare.py --source source.csv.gz
python3 analyze.py
python3 verify.py
Rscript timing_figure.R
```
