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
