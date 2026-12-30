# MASSMECH · Schooling competition and catch-up

Exploratory follow-ups, 30 December 2026. Start with odds_results.csv and odds_windows.csv. These are descriptive comparisons of completion, not observations of household expenditure or motives. No new manuscript revision.

## What changed on the odds scale?

For each triple of common DHS survey dates, calculate annual change in log completion odds for each wealth fifth. Catch-up is the average change across Q1–Q3 minus Q5 at the earlier level in the first interval. The outcome is the difference between second and first interval annual log-odds gains at the next level, separately for every fifth. The slope is the change in that acceleration per unit of catch-up. The primary calculation adds half a success and half a failure to each published base, using the published rate times the base as a pseudo-count. This is a boundary sensitivity convention, not a survey likelihood. Alternatives use finite odds only or clip rates to 0.5–99.5%. The points exposure keeps the original annual percentage-point gap closure. Adjusted comparisons keep the earlier starting percentages, year and durations. Country-clustered pointwise intervals and Holm adjustment within each family of 20 tests. Survey sampling error is not included.

Q5 primary to lower secondary: +0.797 [0.231, 1.363], Holm p=.157. Q5 upper secondary to two years of higher education: +0.385 [0.071, 0.700], Holm p=.358. Neither survived adjustment. The former remains positive in both boundary checks. The latter interval includes zero with clipping. With the original point-gap exposure both slopes are near zero. Neither result establishes an elite response. The first comparison has 31 windows in 24 countries, the second 28 in 21. The two higher education measures overlap.

## Files and reproduction

Run with Python 3, numpy, pandas and scipy. The CSVs are aggregate outputs. Scripts use the local Atlas worktree and the April 2026 UNESCO WIDE CSV, checked by SHA-256 in gradients.py and odds.py. WIDE source https://www.datocms-assets.com/41369/1779962350-wide_2026_apr_v2.csv

- gate.py and forecasts.csv: Subic vacancy proxy and national employment gap, a separate exploratory exercise.
- massification.py and massification.csv: international enrolment forecasts and country resampling.
- rich.py and crossing.py: earlier two-date and three-date comparisons using existing Atlas extracts.
- gradients.py: rebuild intervals, thresholds and continuous comparisons. Five complete quintiles with published bases of at least 50, separate programmes, ambiguous duplicate keys excluded. Primary and lower secondary ages 15–24, upper secondary 20–29, higher education 25–29. These are repeated cross-sections.
- next_level.py, quintiles.py, recovery.py, odds.py: run in that order after gradients.py. The next-level tests use DHS only. Q2+3 and Q3+4 approximate the middle 40%. Recovery uses 10,000 paired country-block wild draws per scenario. The bounded scenarios apply a logit shift to clipped simulated rates, so even the null can have nonzero average slopes. Results are conditional on the observed exposure and residual structure.

## Follow-up: shared changes, independent MICS and mixed survey dates

Run odds_mc.py, calibrated.py, mics_check.py, mics_calibration.py and combined.py after the earlier scripts. The Monte Carlo scripts use the common loader and estimator in odds_mc.py. All follow-ups are exploratory. No individual records.

- odds_mc.csv: 20,000 draws per scenario. The primary-to-lower task asks whether five coefficients increase strictly and the Q5–Q1 spread reaches 1.134. Common growth and cross-stage shocks generate different null frequencies.
- stage_correlations.csv and calibrated_mc.csv: 55 unique DHS intervals in 24 countries. The joint model uses the observed covariance of all ten stage-by-quintile annual gains after subtracting each stage's interval mean. It reproduces both features in 7.62% of sampled simulations. Paired models preserve only the five same-quintile correlations. These are scenario frequencies, not confirmatory p-values.
- mics_coverage.csv, mics_intervals.csv, mics_correlations.csv: 19 independent intervals in 18 countries. Only Eswatini has three dates outside the DHS sample. Nepal's 2025 rates are suspect. The MICS-calibrated simulation uses independent MICS covariance on DHS dates and starting rates; it is not a replication of the regression. Zero of 20,000 sampled joint draws reproduced both features.
- combined_dates.csv and combined_windows.csv: merge all eligible DHS and MICS dates within country, both levels ages 15–24, all five quintiles with bases at least 50. No eligible same-year ties. D and M mark the programmes. Use all consecutive triples, including overlaps, with the same adjusted log-odds model as odds.py. The DHS-only estimates reproduce the prior results. The combined sample has 53 windows in 31 countries versus 31 in 24 for DHS alone. Seven new countries contribute ten windows.
- combined_results.csv reports the five slopes and the Q5 minus Q1 contrast with pointwise country-clustered intervals. Combined slopes −0.340, −0.141, +0.158, +0.306, +0.933. The spread is +1.273 [1.103, 1.443]. The clean sensitivity excludes Nepal and requires both intervals to span at least three years: spread +0.966 [0.440, 1.492], without strict ordering. The 32 switch windows and 21 same-programme windows differ in timing and coverage.
- combined_raw.csv gives unadjusted estimates. combined_leave_one.csv omits one country at a time. combined_paired.csv compares switch windows against DHS-only windows in nine common countries with paired country jackknife intervals. combined_middle.csv holds the two DHS endpoints fixed and substitutes each intervening MICS date. These comparisons cannot separate programme effects from survey timing. The additional countries are too few for the full adjusted model. No causal or independent confirmation claim.
