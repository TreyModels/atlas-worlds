# Upper-secondary participation and subsequent youth unemployment

The primary result replicates. A five-point larger three-year change in the upper-secondary gross enrolment ratio predicts a 0.249-point larger change in unemployment among 15–24-year-olds over the following three years. The standard error is 0.073, the 95% interval is 0.105 to 0.393 and the four-test Holm-adjusted p-value is 0.0033. The estimate covers 1,987 windows in 147 economies. It is a slope across both increases and decreases. It is weak when enrolment actually expands.

## How it was verified

The inputs are the frozen annual panel and same-source survey observations in ../youth-global. The audit does not import timing.py. It joins each date by country and calendar year, checks uniqueness, excludes the United States and weights each economy equally regardless of the number of windows. The design includes explicit country and year dummy columns, initial upper-secondary gross enrolment and youth unemployment, initial log GDP per capita, changes in log GDP per capita and the upper-secondary age cohort. It fits weighted least squares using a rank-revealing QR solver. The country-clustered sandwich uses all fitted parameters in its finite-sample correction and a t distribution with one fewer degree of freedom than the country count.

The primary sample requires a later school observation at t+3 even for the reverse comparison. Dropping this requirement adds 213 windows in ten economies and gives +0.193 [0.064, 0.322]. Excluding pandemic windows gives +0.238 [0.046, 0.430]. The input outcome is the World Bank's ILO modelled unemployment rate for ages 15–24, as a share of that age group's labour force. It does not identify graduates. The schooling measure is pupils of any age divided by the population of official upper-secondary age. A five-point gross ratio gain need not mean more pupils.

## Timing and source

On 1,717 windows with the same school and labour observations available for both comparisons, t to t+3 gives +0.321 [0.136, 0.506]. Moving the outcome to t+1 through t+4 gives +0.158 [0.020, 0.296]. This subtracts +0.123 from the first year and adds −0.040 from the fourth. With an earlier labour-market baseline and six years on each side, years two and three still account for most of the increase, with no clear rise in the preceding years. Thus the shared endpoint does not explain the full association. The shift in timing is consequential.

On 964 exact windows in 83 economies with the same survey source, the modelled outcome gives +0.268 and survey rates +0.271 using the same regressors. The difference is +0.004 [−0.028, 0.036]. Switching the baseline to the observed value gives +0.267. This checks dependence on modelling. The ILO model may use these survey observations. On 802 windows with all five survey dates and the observed baseline, advancing the outcome one year changes the coefficient from +0.335 to +0.117 [−0.094, 0.329].

The unemployment rate can change with the size of the labour force. Holding the baseline specification fixed, the share of all youth unemployed rises +0.091 points, of which +0.090 is the unemployment-rate component and +0.001 the participation component. The change in youth unemployment relative to adults aged 25 or older is +0.189 points. Adult rates here are derived from the aggregate labour-force data. Using directly observed age-group rates on 960 windows gives +0.228 points for the age gap. These are population-level comparisons, without longitudinal observation of the same individuals.

## Contraction and the denominator

| Gross-ratio change by pupil count | Economies | Windows | Estimate | 95% interval |
|---|---:|---:|---:|---:|
| Pupil counts rose | 139 | 1,278 | +0.035 | −0.199 to +0.270 |
| Pupil counts fell | 102 | 696 | +0.655 | +0.375 to +0.935 |
| Ratio and counts rose | 138 | 1,111 | −0.039 | −0.297 to +0.220 |
| Ratio and counts fell | 81 | 364 | +1.077 | +0.461 to +1.694 |

Each subgroup re-estimates the model, requiring at least two observations per economy. The split is exploratory. In the same 95 economies with at least two growth and two contraction periods, slopes are +0.118 and +0.648. The difference in a single interaction model is −0.302 [−0.577, −0.026] for growing pupil counts relative to declining counts. The analogous difference for a growing age cohort is −0.083 [−0.318, 0.152]. With a one-year gap and unchanged sample, the estimate for falling pupil counts moves from +0.614 to +0.328 (SE 0.188). For rising counts it moves from +0.130 to −0.101.

A separate piecewise specification uses pupil counts directly. The slope per five log points of enrolment change is +0.357 on the contraction side and −0.020 on the expansion side. The estimated difference is −0.377 [−0.629, −0.125]. These slopes describe how changes compare within each side of zero. They can arise if larger contractions precede larger improvements in youth unemployment. They do not show that additional schooling causes unemployment or that leaving school improves job prospects.

The accounting identity holds to machine precision. For a ratio R = 100 N/A, the numerator contribution is 100 times the change in N times the midpoint of 1/A. The denominator contribution is 100 times the change in 1/A times the midpoint of N. Both are divided by five in the regressions. Including both, with the original age change control, gives +0.255 (SE 0.073) for the pupil component and −0.033 (SE 0.214) for the cohort component. Nonlinear age controls and future age trends barely change the primary coefficient. A denominator-only explanation is weak.

The count split holds on survey support. On 462 windows with falling counts, the modelled and survey estimates are +0.855 and +0.856. On 412 with rising ratio and counts, they are −0.049 and −0.036. After a one-year gap, the corresponding observed slopes are +0.723 (SE 0.272) and −0.074 (SE 0.276). The continuous piecewise response weakens under that timing change.

## Reporting checks

February and November UIS releases agree on the direction of the pupil change in 1,854 of 1,858 shared windows. For falling counts, the February and November estimates are +0.611 and +0.659. For rising counts they are +0.041 and +0.033. Keeping fixed entry age and programme duration gives +0.829 and −0.015. On records without reporting qualifiers across both school endpoints the sample is smaller and less precise. These checks address changes in coverage, classification and input revisions. A durable misclassification common to both releases remains possible.

## Reproduction

Requires Python with pandas, NumPy and SciPy, ../youth-global/panel.csv.gz, ../youth-global/observed.csv.gz, ../youth-global/primary.csv and ../age-staff/annual.csv.gz. Run audit.py for results.csv. Run composition.py, shrinkage.py, reporting.py and observed.py for same-named CSV tables. These scripts share models.py and run independently. No source files are modified. All ancillary contrasts are diagnostics with unadjusted confidence intervals.
