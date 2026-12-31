# Upper-secondary-age participation and subsequent youth unemployment

The original +0.8084 estimate is reproducible. Its units are percentage points of participation change per five points of later youth unemployment change. With the same sample and controls, the prospective regression gives **+0.508 unemployment points per five-point participation gain**. Both regressions describe the same positive conditional association, but the coefficients answer different questions.

## Independent replication

The November 2026 upper-secondary panel in ../joint/panel.csv.gz reports participation anywhere at official upper-secondary ages. A valid record has net participation between 0 and 100, positive gross enrolment and an out-of-school complement that agrees within 0.01 point. The outcome is unemployment among 15–24-year-olds in the national labour force from ../youth-global/panel.csv.gz. Each observation spans school years t to t+3, followed by unemployment change t+3 to t+6. Require the starting school percentage, unemployment at t+3, initial log GDP per person, GDP growth and log growth of the school-age population. Each economy must have two or more observations, and its weights sum to one. An explicit dummy regression includes all country effects and year effects with one reference year. Country-clustered errors use the full design rank for the finite-sample adjustment.

| Specification | Economies | Windows | Estimate | 95% interval |
|---|---:|---:|---:|---:|
| Participation on later unemployment, original | 135 | 1,382 | +0.808 | +0.299 to +1.318 |
| Unemployment on earlier participation, same controls | 135 | 1,382 | +0.508 | +0.174 to +0.841 |
| Unemployment on earlier participation, starting unemployment at t | 135 | 1,382 | +0.405 | +0.042 to +0.769 |
| Unemployment on earlier participation, starting unemployment at t−3 | 131 | 1,244 | +0.354 | −0.108 to +0.816 |

The original estimate has a standard error of 0.2578 and a p-value of 0.00210. It matches the original Holm-adjusted family result of 0.01893. The subsequent diagnostics are exploratory, with unadjusted intervals.

## Direction and timing

The result is not uniquely associated with declining participation. A piecewise model estimates +0.627 on the decreasing side and +0.428 on the increasing side. The change in slope is −0.199 [−0.829, +0.431]. Estimating each side separately, the increase-only slope is +0.297 [−0.212, +0.806] and the decline-only estimate is +0.490 [−0.049, +1.029]. With unchanged entry age, unchanged duration and both school rates rising, the one-year-gap slope is +0.535 [0.012, 1.058]. Requiring both counts to rise too leaves +0.221 [−0.413, 0.856]. These subgroup estimates have different within-country support. The interaction gives the direct contrast.

On 1,285 windows in 132 economies with both subsequent intervals observed, the baseline slope is +0.535 [0.146, 0.923]. Moving the outcome one year later, to t+4 through t+7, gives +0.477 [0.125, 0.829]. The first year contributes +0.066, years two and three +0.468 and year four +0.009. With unemployment fixed at the start of the school window, the same shifts give +0.437 and +0.356 [−0.042, 0.753]. These estimates are sensitive to the choice of unemployment baseline. On a common 959-window sample that includes earlier and later observations, the school-window slope for contemporaneous unemployment is +0.050. The following three years give +0.568, followed by +0.040 in years four through six. The three-period offset samples retain positive estimates but differ in precision.

A stable entry age and duration leave +0.549 [0.196, 0.903] across 1,329 observations. The full 1,268-window common-vintage sample yields +0.475 in February and +0.497 in November. Among 1,022 windows where both published net percentages agree within 0.01 point and the age populations are identical, both vintages give +0.486 [0.035, 0.938]. The low- and middle-income-only estimate is +0.351 [−0.118, 0.821] across 700 windows.

## Participation, enrolled counts and gross enrolment

On the 1,365 episodes in 134 economies with all four measures observed, the net percentage refers to official upper-secondary-age youth enrolled anywhere. The gross ratio counts everyone enrolled at upper secondary, regardless of age. The age-specific count equals net participation times the official-age population. The count derived independently from the out-of-school complement yields the same estimate to three decimals. The use of enrolment counts does not identify individuals or establish transitions.

| Predictor, each with its own initial level | Following three years | With a one-year gap |
|---|---:|---:|
| Net participation, five points | +0.507 [0.173, 0.841] | +0.475 [0.122, 0.828] |
| Gross enrolment, five points | +0.204 [−0.026, 0.434] | +0.057 [−0.137, 0.252] |
| Enrolled anywhere at official age, five log points | +0.161 [0.043, 0.280] | +0.122 [−0.029, 0.274] |
| Upper-secondary pupils of any age, five log points | +0.062 [−0.070, 0.195] | +0.017 [−0.086, 0.120] |

The gapped column uses the same 1,270 windows in 131 economies for every predictor. In the joint ratio model, the net and gross coefficients are +0.450 and +0.071. In the joint count model, the official-age and level counts give +0.152 and +0.010. With a gap, the joint count estimates are +0.137 and −0.043. The age-specific term is larger, but the measures overlap and the association is more precise for the net percentage. Neither measure distinguishes children entering upper secondary from children still attending lower levels.

## Survey support

Require a unique, consistent ILO survey identifier for all years t, t+3 and t+6 in ../youth-global/observed.csv.gz. That gives 734 windows in 77 economies, of which 561 windows are high-income. The prospective slope is +0.433 [−0.221, 1.086] for modelled unemployment and +0.425 [−0.219, 1.069] for observed unemployment using each series' own t+3 baseline. With identical regressors, the observed-minus-modelled difference is +0.014 [−0.035, 0.064].

Requiring both series and the identical survey identifier at t, t+3, t+4, t+6 and t+7 yields 615 windows in 66 economies. On those dates the adjacent estimates are +0.512 modelled and +0.554 observed. After a one-year gap, each with its own starting unemployment level, they are +0.874 [0.154, 1.594] modelled and +0.713 [0.028, 1.397] observed. Holding the original t+3 control fixed gives +1.025 observed. The gapped survey result restricted to rising participation is −0.022 [−0.919, 0.874]. The survey and modelled series may share underlying observations.

## Reproduction

Run audit.py, splits.py, timing.py, observed.py and calendar_check.py with Python, pandas, NumPy and SciPy. All scripts use files in ../joint and ../youth-global, and write only local CSV outputs. The independent estimator checks the original coefficient, standard error, interval and p-value against net_response.csv. The other scripts import audit.py without calling the original estimation code. No individual data are involved.
