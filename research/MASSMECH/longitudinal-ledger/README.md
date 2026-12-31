# MASSMECH longitudinal calculations

The record covers 113 commits through 6913e6dd and 248 Atlas Bridge messages. The 167 folders include studies, supporting material and reports. The 1,746 source tables include input data, cases, estimates and repeated versions. The list of 268 questions gives the original comparison and the measures used in each case.

## The numerical record

| Calculation | Rows | With a probability | Holm ≤ .05 |
|---|---:|---:|---:|
| Original checklist | 4,380 | 3,869 | 129 |
| Corrected household join | 4,380 | 3,867 | 127 |
| February, 1998–2024 | 4,383 | 3,871 | 128 |
| February, extended | 4,404 | 3,895 | 150 |
| November, 1998–2024 | 4,198 | 3,689 | 98 |
| November, extended | 4,261 | 3,763 | 153 |
| November, extended national matrix | 110,684 | 109,995 | 2,517 |
| November, extended economy | 45,585 | 36,474 | 14 |
| November, extended matched comparisons | 19,900 | 8,088 | 0 |
| ILO, observed | 339,414 | 339,414 | 66 |
| ILO, imputed | 504,572 | 504,572 | 3 |

The four national panels yielded 446,669 estimates, with 114,196 distinct comparison keys. The earlier 112,013-row matrix is included separately because the Grade 1 correction changed eligibility. The February extension isolates the additional years. The November release also changes the observations within the original years. The 169,255 economic comparisons and 79,340 matched comparisons include repeated questions across releases.

In the November checklist, 104 of the 153 comparisons that passed Holm had an earlier difference. Three lacked an earlier comparison. Of the remaining 46, 32 referred to the period that defined the groups, three selected on earlier change and two concerned birth cohorts. Nine concerned subsequent outcomes and eight also survived correction across the combined family. A small earlier difference leaves the untreated trajectory unknown.

The ILO calculation covered 1,205 cached source files. Of 1,764,528 attempted comparisons, 843,986 yielded an estimate. The 69 Holm rejections had no key in common across the two treatments of missing data. Each key identifies the series, subgroup, level and direction. The ILO panel began in 1990.

## What continued to grow

In November, pupil and teacher numbers both grew by at least 2% in 112 of 735 upper-secondary periods with flat enrolment ratios. Teacher counts were missing in 328 periods. The lower bound was 15.2%. In the separate comparison following a pause, pupil numbers grew after 63.86% of pauses and 60.84% of continued rises. The estimated difference was 3.01 percentage points (−7.72 to 13.74).

When the relevant population shrank, growth in the pool completing lower secondary could account for the full increase in upper-secondary enrolment in one of 33 observed expansions in November. In 13 it predicted some growth. Where the age group grew, the same calculation accounted for the full increase in 30 of 77 expansions. These are counts among the periods with enough information to make the calculation.

The strongest evidence on the school sequence came from the first grade. Knowing the size of Grade 1 reduced forecast error for growth in primary pupils excluding repeaters by 9.89% in the original sample, 11.90% in the longer February series and 12.22% in November. In 23 systems with a first sustained rise in Grade 1 numbers, subsequent growth exceeded the same-year comparisons by 13.33 log points in November (9.77 to 16.88). The earlier gap was 3.53 points. Grade 1 includes repeaters and the forecast uses the next year's repeater count.

## Employment, fertility and the state

Administrative employment grew before upper-secondary expansion in 24 of 27 low- and middle-income countries with the required observations in November. It grew faster than total employment in 18. After adjustment, the gap was 6.59 points (−2.80 to 15.98). The 56-country study of employment, administrative jobs and electricity access reproduced 198 estimates and 12 contrasts. The smallest adjusted probability in the nine main comparisons was .698 at three years and 1.00 at five.

In the extended household survey comparison, a five-point increase in youth unemployment coincided with a 1.49-point increase in reported upper-secondary completion (0.87 to 2.11) across 1,072 pairs in 124 countries. With country effects the estimate was 1.24 points (0.45 to 2.03). With country effects and modelled completion it was 0.24 (−0.01 to 0.49).

The first crossing of 50% female primary attainment was followed by a relative slowing in the decline of births at ages 25–39. The difference was +.145 births in the common histories, with an earlier difference of +.010. The same cohort observations entered all four panels.

## Neural forecasts

The three-year forecast withheld both countries and years. Of 61 outcomes with sufficient support, two beat the flat forecast, the previous growth rate and ridge regression after correction. For lower secondary, the mean absolute error was 7.84 log points across 118 systems. For upper secondary it was 12.42 across 113 systems. These are country-weighted forecast errors.

In the 35 upper-secondary intervals after a pause, 26 expanded. The network correctly identified 24 expansions and seven of the nine contractions. Repeating the previous growth rate gave 25 correct directions in total. Mean absolute error fell from 10.79 to 9.78 log points. The difference was −1.02 (−3.82 to 1.79) across 25 systems. The four-stage Holm probability was 1.00.

The larger training panel contained 35,206 country-years across 216 systems. Earlier observations improved 77 of 164 annual forecasts. Five improvements survived correction against the recent-history model. They concerned the primary school-age population, lower-secondary teachers, electricity access, the crude birth rate and the health budget. For the historical series the longer record improved eight of 12 forecasts. The reverse exercise recovered earlier outcomes better than all three benchmarks in nine of 52 cases at three years, eight of 52 at five and ten years, and four of 48 at twenty years.

## Extent of the recalculation

The table register records 852 files with fresh calculations or training runs, 150 with previous recalculations and 48 checked using saved columns. The remainder includes source records, reports, indexes, one simulation table with a changed value and 317 indexed files. Of the indexed files, 81 have headers suggesting estimates or summaries. Some contain input cells, cross-sectional studies or extracts of published results. The unverified list identifies these files individually. There are no estimates for the 920,542 ILO comparisons that lacked support.

The original simulation summary had 4,096 rows. One probability changed by one draw in 2,000. For the tertiary restart comparison with a 2006 cut and five-year sample, the serial simulation gave .9920 against .9925 in the archive. The linked Monte Carlo standard error changed accordingly.

The file register gives the source path, Git revision, row count and evidence for each calculation. A date in the register is the range of years found in the source fields. Eligibility depends on the complete set of dates required by a given calculation. The arithmetic checks on saved columns cover the stated identities only. The aggregate checks and the fresh runs retain the original samples, formulas and correction families.

The files in the results archive include the row-level national matrix, the six checklist versions, the economic comparisons, the ILO estimates, the forecasting scores and the study outputs. The earlier reports and source checks are identified by their original folders. The neural forecasts are in refit, the separate long histories in long_refit and the country-level recalculations in reproduced. The main estimates are in results/families.csv, results/first-grade-events.csv, results/upper-secondary-growth.csv, results/upper-secondary-pauses.csv, results/administrative-takeoff.csv, results/network-benchmarks.csv and results/network-after-pauses.csv.
