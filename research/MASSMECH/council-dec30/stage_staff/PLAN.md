# Did the mix of teachers follow pupils or the size of the age groups?

This is a retrospective comparison in the November 2026 UIS OPRI release. The council checked coverage and metadata before freezing. We have used some series in earlier work. We have yet to score directions for this question.

## Eligible systems and dates

Use the 217 systems in ../guarantees/systems.txt and the region field in ../stage_aid/flags.csv. Use anchors t from 2004 to 2018, inclusive. A complete history requires positive totals for teachers at lower and upper secondary (20164, 20170) at t−4, t−1, t, t+3, t+4 and t+7. Require positive pupils (20064, 20070) and official age populations (SAP.2, SAP.3) at t and t+3. No missing status or nonblank qualifier for teachers and pupils. Each series requires one named source, with exactly the same source text across its required dates. Require a positive, unflagged, unchanging value in each of 999975 through 999978 at every annual date t−4 through t+7. No interpolation or imputation across missing reports or changes in series definitions.

The all-unflagged comparison stopped at 62 histories in 15 systems. For this separate comparison allow either unflagged or NAT_EST population totals. Require one common status and one matching named population source after the population marker across all four age cells. No other relaxation. Preserve source counts. Sources differ across systems and a blank flag can denote a modelled series. We use the recorded age estimates as a competing predictor. We do not assume an independent census.

## Decision before looking at staff directions

Compare the direction of change in the upper to lower ratio of pupils with the corresponding age ratio over t to t+3. Use exact decimal cross multiplication. Report coverage, same signs, any ties and opposing signs by country, anchor, region and population source. If opposing signs occur in fewer than 30 systems or fewer than three named regions, publish coverage and stop without evaluating teacher directions. The minimum is a feasibility rule. It guarantees neither power nor representativeness.

## If the gate passes

In each opposing history, code +1 if the upper to lower teacher ratio moves with the pupil ratio, −1 if it moves with the age ratio, zero for no change. Compute this for the prior (t−4 to t−1), concurrent (t to t+3) and later (t+4 to t+7) intervals. Intervals share no endpoints. These comparisons allow staffing to precede the shift in enrolment. Equal weight per history within a system, then equal weight per system. The sole main contrast is the mean later score minus the mean prior score in these same systems. A positive difference together with positive later alignment favors a delayed staffing response. Similar or stronger prior alignment would undermine the timing claim. The concurrent score describes co-movement. With only these records we cannot separate anticipation, planned intake, repeated shocks and changes in reporting.

Show the 95% percentile interval for the main difference from 19,999 whole-system resamples with replacement, seed 301704, sorted system codes. Report the leave-one-system range. The resampling assumes independent systems and does not account for common shocks. Treat all other summaries as descriptive. Show all three signs, ties, changes in each stage count, raw direction counts, source and region breakdowns, results through t+7 ≤ 2019 and a check with disjoint histories picked in order of earliest t per system then at least 12 years apart. Report both orientations of the pupil shift. Record whether both teacher counts rose or both fell. Do not infer hiring, teacher transfers or unmet family demand from changes in a ratio. Stop here regardless of results.
