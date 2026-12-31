# How unusual was the upper-secondary-age gain?

Participation among young people of upper-secondary age increased 1.71 percentage points after the 112 pauses. In other countries, the average change at the same starting level and calendar date predicts 1.70 points. Including the previous six years of participation changes lowers the prediction to 1.39. The remaining gain of 0.32 points is small relative to its uncertainty. Below 80% participation the observed gain was 3.23 points against 3.06 expected.

The upper-minus-lower gap was wider than expected. On 98 common windows, the upper-age increase was 1.50 points versus 1.30 expected. Participation at lower-secondary age fell 0.78 points versus an expected increase of 0.33. The raw difference between the changes was 2.28 points, of which 0.97 was predicted by different starting points and preceding trends. Of the remaining 1.31 points, 1.11 came from lower-age participation falling short of its benchmark.

| Comparison | Systems | Windows | Observed change | Expected change | Difference | 95% interval |
|---|---:|---:|---:|---:|---:|---:|
| Upper age, starting rate and year | 58 | 112 | 1.71 | 1.70 | +0.01 | −1.10 to +1.12 |
| Upper age, also using two prior changes | 58 | 112 | 1.71 | 1.39 | +0.32 | −0.83 to +1.47 |
| Upper age, unique matched controls | 46 | 85 | 1.80 | 1.25 | +0.55 | −0.77 to +1.87 |
| Age gap, starting rate and year | 54 | 98 | 2.28 | 1.27 | +1.01 | −0.50 to +2.52 |
| Age gap, also using two prior changes | 54 | 98 | 2.28 | 0.97 | +1.31 | −0.26 to +2.88 |
| Age gap, unique matched controls | 38 | 69 | 1.86 | 0.40 | +1.46 | −0.57 to +3.49 |

The table reports country-level t intervals. Re-estimating the two-trend models after deleting each country from the training and evaluation data gives jackknife intervals of −0.91 to +1.55 for the upper-age excess and −0.27 to +2.89 for the gap. None of the four main tests using trends or unique matches survives Holm adjustment.

## What changed in the later release?

The February release puts Cabo Verde's lower-age participation at 90.79% in 2019 and 33.72% in 2022. The revised series shows a 0.51-point loss instead of 57.07. Azerbaijan's 2017 pause had a 11.65-point rise in upper-age participation and a 16.30-point fall in lower-age participation. The 2017 upper-age rate is missing in November. Omitting both systems from the February evaluation leaves a raw gap of 1.50 points, with 0.94 predicted and 0.56 remaining. Omitting all windows with an absolute gain greater than ten points at either age leaves a 1.12-point raw gap and a 0.27-point residual. These sensitivity checks followed inspection.

The November rerun keeps the original pause dates and reconstructs the complete histories using the new data. The upper-age gain is 1.73 points against 1.07 expected in 102 windows in 53 countries. The residual is +0.66 (jackknife interval −0.40 to +1.72). The paired gap is 1.54 points against 0.82 expected in 87 windows in 49 countries. The residual is +0.72 (−0.35 to +1.78). The corresponding unique matches yield residuals of −0.08 and +0.18. On the exact same 87 paired windows the February gap was 1.93 and the residual 0.86. Both changing coverage and revisions matter.

## Benchmark construction

The unit is a country, year and official age group. Participation means the UIS total net enrolment rate at any level. The four dates t−6, t−3, t and t+3 require a valid enrolment rate and an out-of-school count consistent with the age population to within 0.01 percentage points. Official entry ages and durations must stay constant annually. All 112 February target dates meet the upper-age criteria. Lower-age coverage falls to 98 windows because it also requires the earlier participation history. The previous age-review used 104 lower-age comparisons over a shorter interval.

The training data include all eligible histories regardless of gross enrolment changes. February has 848 upper-age windows in 125 countries and 870 lower-age windows in 122. Each model holds out the entire country for which it predicts a change. The two age bands have separate models. The first uses a piecewise linear function of initial participation, with knots at 60%, 80% and 95%, and year indicators. The second adds percentage-point changes from t−6 to t−3 and t−3 to t. One pooled model with common coefficients gives a residual of −0.08 points at upper age and +1.10 on the gap. The short history model using one previous change allows 101 pairs and gives −0.08 and +0.92. We weight each country equally in the training and evaluation samples.

For matching, we excluded all 58 countries with target windows from the donor pool. The assignment uses one unique country-year observation per target and age band. Donors come from the same age band and may have any gross enrolment history. The global assignment maximizes coverage, then minimizes the sum of squared differences scaled by the tolerances. Starting participation and each prior change must be within five percentage points and the calendar date within three years. The 85 upper-age matches have 31 donor countries. Iceland supplies 13 distinct dates. Dropping each donor in turn from the finished comparisons gives upper residuals of +0.37 to +0.95 and paired residuals of +0.64 to +1.81. Using a three-point starting tolerance leaves 78 upper matches and 65 paired matches with residuals of +0.69 and +0.58. The two age bands can have different donors on the same target date.

A further check uses every other country within the matching tolerances, with each country's eligible histories averaged before ranking. The mean rank for upper-age gains was the 56th percentile on 105 windows and the 54th percentile on 77 windows with at least five other countries. The median target had ten comparison countries. These are conditional comparisons of observed changes. Participation is bounded, and age groups differ in how much room they have to increase. The estimates do not identify what caused the changes.

## Files

Run from research/MASSMECH with pandas, NumPy, SciPy and statsmodels. The scripts read the original age-attendance directory, did-economy/structure.csv and the November archive in ~/overnight-research-local/entry-validation/opri-tail.

    python council-dec31/age-benchmark/benchmark.py
    python council-dec31/age-benchmark/benchmark.py --november
    python council-dec31/age-benchmark/sensitivity.py
    python council-dec31/age-benchmark/jackknife.py

The two releases have separate histories, model predictions, matches, ranks and summary estimates. Results marked fit_full include both prior changes. The main matches use all three participation tolerances and the date tolerance. The November rerun, country-deletion intervals and influential-case checks were added after examining the February comparison. PLAN.md records the original design.
