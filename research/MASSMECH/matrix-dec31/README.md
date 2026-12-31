# What keeps school systems growing?

> **Grade 1 correction.** Use the [revised results](../council-dec31/alignment/README.md) for Grade 1 size and loss and the associated multiple-testing adjustments. The archived tables below describe the original run.

The clearest finding is that the stream of pupils arriving at upper secondary can keep growing while the share enrolled stalls. Where the school-age population shrank, the number of pupils still rose in 41 of 104 pauses. In the 28 of those 41 histories with comparable completion estimates, more young people finishing lower secondary could have offset the demographic loss in half. At unchanged transition rates and time in school, that would have covered the entire increase in just one.

[Explore the comparisons](matrix.html) · [Full results](matrix.csv.gz) · [Same histories before, during and after](checks.csv) · [Population and completion](decomposition.csv) · [Country periods](histories.csv)

## What happened after a pause?

A pause follows a three-year rise of more than three percentage points in the upper-secondary gross enrolment ratio. During the next three years the ratio moves by at most three points either way. The comparison group had another rise of more than three points. The table counts periods. Countries can appear more than once.

| School-age population over the next three years | Pupil numbers grew after a pause | Pupil numbers grew after a further rise |
|---|---:|---:|
| Growing | 81 of 93 (87%) | 134 of 168 (80%) |
| Shrinking | 41 of 104 (39%) | 82 of 185 (44%) |

The split uses population measured after the pause. It describes where growth was possible. The question of what the pause changed requires a comparison of earlier outcomes. In the three years before the pause, the share adding pupils was 11.15 percentage points lower in the eventual pause group. Three years after the pause it was 1.94 points higher. The difference in differences was +13.09 points (1.62 to 24.56). The earlier estimate of +0.4 points compared the groups only afterward, using a different set of periods. The new result has a Holm-adjusted p of .28. The change in the gap in actual pupil growth was +2.02 log points (−2.32 to +6.37). The two results describe different outcomes.

[All pause comparisons](pause_did.csv) · [Country contributions](pause_did_cases.csv)

## What could more lower-secondary graduates explain?

Hold fixed the fraction of graduates entering upper secondary and the average time they spend there. Approximate the pool of potential entrants by multiplying the upper-secondary school-age population by the lower-secondary completion rate. The log change in the product is the sum of the log changes in its components. The population covers several ages. This makes the calculation an approximation to the flow of new entrants. I use modelled completion four years later to allow for the age at which completion is measured.

Among the 122 pauses followed by more pupils, 94 have the aligned completion observations. Each country has equal weight within each row.

| Population | Periods | Countries | Pupil growth | Population | Completion | Remainder |
|---|---:|---:|---:|---:|---:|---:|
| Growing | 66 | 40 | 16.24 | 5.82 | 4.74 | 5.69 |
| Shrinking | 28 | 19 | 9.66 | −2.89 | 2.10 | 10.44 |
| All | 94 | 57 | 14.31 | 3.06 | 3.92 | 7.33 |

All four change columns are in log points. The completion term amounts to 29% of growth with a growing population and 22% with a shrinking population. The latter share has a country bootstrap interval of 12% to 36%. Using same-year modelled completion gives 26%. Using reported survey values gives 43% with the shift and 62% without it, on 14 and 20 periods respectively. The survey estimates vary with coverage and dating. The remainder can include entry, persistence, repetition, changes in age composition and reporting. It needs national grade data to distinguish these.

## How the comparisons work

The [annual panel](panel.csv.gz) covers 217 systems from 1998 through 2024. The [variable key](units.csv) and [coverage table](coverage.csv) give units, exposure rules and available groups. The [matrix](matrix.csv.gz) has 112,013 estimates across nine designs and samples. The main comparison has 15,801 cells. Each cell uses the countries reporting both variables at the required dates. The number of distinct countries in each group can overlap because a country may change groups over time.

For each exposure, compare a rise with a flat or falling value in the same three years. For fertility, agriculture's share of employment and grade loss, compare a fall with a flat or rising value. Additional rows compare larger changes with zero or opposite changes. The suffix 3 denotes at least three percentage points for enrolment or completion. The suffix 5 denotes at least 5% for spending or staff counts. For aid, 20 compares a rise of at least 20% with a fall of at least 20%. The exposure is assigned from the change over the interval. These are exploratory comparisons of concurrent changes, with scope for reverse causation and common shocks.

For an exposure from year t to t+3, the concurrent estimate subtracts the gap at t from the gap at t+3. The prior and later estimates use t−3 to t and t+3 to t+6. The growth estimate compares the later change with the earlier change, excluding the exposure interval. Both groups must be represented in the same calendar year. The region check also requires the same region. Exposed countries have equal total weight across eligible periods. Controls reproduce the exposed calendar weights. The [same-history checks](checks.csv) and [extended comparisons](trajectories.csv) use a single set of observations across all three intervals. They are particularly useful where the cross-sectional samples differ.

The matrix requires five countries per arm. Country-clustered intervals are approximate, conditional on observed comparison sets. The matrix reports unadjusted intervals, Benjamini–Hochberg q values and Holm-adjusted p values within each design and sample. A cell with almost no variation can have an undefined test. The separate event tables require eight countries per arm for intervals and use the smaller arm for reference degrees of freedom. Regional and matched checks can lose substantial coverage. Matching uses up to three controls in the same year with nearby starting outcomes and log income. These estimates depend on parallel trends for a causal reading. Several comparisons below show why that would be a strong assumption.

## What grew together?

The figures below compare three-year changes. Each row uses its own sample. The last column gives the pointwise interval.

| Exposure | Outcome | Countries A / B | Difference in changes | 95% interval |
|---|---|---:|---:|---:|
| Primary teachers up at least 5% | Primary pupils, log points | 137 / 132 | +8.59 | 6.95 to 10.22 |
| Same | Primary gross enrolment, points | 131 / 130 | +2.82 | 1.59 to 4.06 |
| Same | Primary completion, points | 139 / 129 | +0.84 | 0.55 to 1.12 |
| Same | Primary non-survival to last grade, points | 117 / 97 | +0.15 | −0.94 to 1.25 |
| Same | Primary repetition, points | 154 / 142 | −0.01 | −0.28 to 0.25 |
| Same | Estimated primary grade-one loss, points | 59 / 52 | +3.76 | −3.53 to 11.05 |
| Secondary spending up at least 5% | Upper-secondary teachers, log points | 71 / 55 | +11.44 | 3.83 to 19.04 |
| Same | Upper-secondary pupils, log points | 67 / 49 | +10.60 | 3.37 to 17.83 |
| Lower-secondary completion up at least 3 points | Upper-secondary pupils, log points | 69 / 14 | +15.68 | 8.85 to 22.50 |
| Same | Upper-secondary completion, points | 89 / 46 | +2.77 | 2.31 to 3.24 |

Where primary staffing grew, the extra growth in pupil counts was already present. Restricting the comparison to the same histories, the pupil growth gap was +8.64 log points before, +8.37 during and +4.42 afterward. For the lower-secondary completion comparison, the upper-secondary pupil growth gap was +18.14, +15.26 and +15.96. The data show a sustained difference in growth between groups. The change between the first and last periods was −2.19 log points (−13.72 to +9.35). The same comparison in low- and middle-income systems had just seven comparison countries.

## Money from abroad

Donor disbursements have no reported zeroes in the overlapping country-years. Missing reports stay missing. The government accounts contain 76 zeroes in 18 systems. Seven systems had a zero at both ends of at least one three-year interval. Comparing positive funding at both ends with zero at both ends gives +1.34 log points in primary staffing (−2.56 to +5.24). Only six zero-funding systems contributed to that comparison. The accounts measure foreign money recorded by government. The donor series also includes expenditure outside those accounts. The net series removes E01 and E02 where all three amounts are recorded.

The [primary aid audit](aid_audit.csv) compares 107 rises and 95 falls in one-year disbursements. It uses three-year growth ending a year before the change and three-year growth starting a year after the second aid date. The staffing growth gap went from −0.83 to −1.56 log points, a difference of −0.73 (−7.08 to +5.62). The pupil growth gap went from −3.21 to +0.33, a difference of +3.54 (0.35 to 6.73). The latter has a Holm-adjusted p of .18. The gap in growth in teachers per child changed by −1.80 (−8.04 to +4.44).

## Jobs, wages and fertility

When upper-secondary completion rose by at least three points, wage employment gained an additional 0.73 points, the urban share 0.69 points and GDP per capita 3.69 log points. The agricultural employment share fell by an additional 0.13 points (−0.79 to +0.53). Fertility fell by an additional 0.086 births per woman. In the same region and calendar year the fertility estimate was +0.034 (−0.028 to +0.096).

The reverse comparison is informative. Where fertility fell, the upper-secondary completion growth gap moved from +0.07 points before the decline to +0.44 afterward. The difference was +0.37 (0.09 to 0.64). In low- and middle-income countries it was +0.56 (0.10 to 1.03), moving from −0.60 to −0.04. This is a closing gap. The same-region estimate was +0.77 (0.35 to 1.18) and the matched estimate was +0.33 (−0.04 to +0.70). The corresponding difference in pupil growth was −1.14 log points (−6.50 to +4.21).

Where tertiary gross enrolment rose, real monthly pay for upper-secondary workers grew 8.95 log points less (−15.27 to −2.63). The share of 25–54-year-olds at that level in paid work rose 1.61 points more (−0.24 to +3.47). The pay sample consists of 17 and 11 systems. The same-region pay interval includes zero. Only one system per arm has complete pay observations across all three intervals. The evidence for a change in pay is much thinner than the evidence for continued expansion.

[Policy and aid dates](events.csv) · [Cohort comparisons](cohorts.csv)

The policy comparisons use sustained increases in compulsory or free schooling against unchanged rules. Upper-secondary completion gained 0.72 points more (0.06 to 1.37), falling to 0.36 (−0.41 to +1.13) after matching on income and starting completion. The cohort comparisons use five-year groups, female and male attainment at ages 20–24 and births at ages 25–39. When female primary attainment first crossed 50% and stayed above it, births at ages 25–39 fell by an additional 0.118 per woman. The matched estimate was +0.01. When births at those ages first fell below three, upper-secondary completion in the following generation rose by an additional 1.97 points (1.05 to 2.89), or 1.29 (0.22 to 2.36) after matching. These are comparisons of stages in demographic transitions. The cohort fertility measure covers years beyond the attainment date.

## Measurement and reproduction

The primary and lower-secondary grade-one loss measures reconstruct enrolment from repeater counts divided by repetition rates. Subtract the share repeating grade one and the share entering grade two as non-repeaters the following year from 100. The calculation requires repetition rates of at least 0.1%, at least 100 first-grade pupils and a result between zero and 100%. Transfers, changing coverage and rounding can affect the result. The lower-secondary measure covers general education. Non-survival is 100 minus the UIS survival rate to the last primary grade. Neither measure gives directly observed individual dropout.

The annual schooling data come from the MASSMECH trajectories panel and UIS completion and repetition tables. Gross enrolment uses all ages in the numerator. Counts use natural logs multiplied by 100. Primary and secondary staffing comparisons in the matrix require consistent entry ages and cycle lengths. The secondary budget covers both secondary levels. The household measure is education expenditure as a share of GDP. Public accounts use EFW 2024, with the GDP deflator and the existing annual account checks. The donor series is in millions of 2024 US dollars. Employment and pay use the prior ILOSTAT series, keeping the source with the most reporting years per country. Wage premia are log earnings ratios. Expected employee pay multiplies conditional pay by the probability of paid work, assigning zero employee earnings outside paid work. The prime-age occupational measures report bounds. The low- and middle-income split uses the fixed WIDE classification.

Run the scripts from this directory with Python, pandas, NumPy and SciPy. The frozen annual panel and auxiliary inputs allow the estimates to be reproduced without new downloads. Run matrix.py, viewer.py, pause.py, changes.py, events.py, broad.py and aligned.py. The checks.py script reproduces the smaller same-history table. The verify.py script checks the reported gaps and decomposition. The panel.py script rebuilds the annual panel from the adjacent MASSMECH source directories. The [original pause study](../did-dec31/README.md), [public accounts](../council-dec30/growth/METHODS.md), [primary aid](../council-dec30/primary_aid/README.md) and [labour analysis](../progression-dec30/README.md) document the source series.
