# Comparable systems at the same date

The unit is one system at one level and origin. An earlier rise, a pause or a fall refers to a three-year movement. A system can reappear at different dates or levels. Its partner can change. Counts below refer to windows or pairs of windows. The design avoids counting a missing observation as a pause.

## What happened after an earlier rise?

| Level | All eligible | Matched systems at each date | Starting at 50 to under 90 | Starting at 90 or higher |
|---|---:|---:|---:|---:|
| Primary | 199/565 | 100/292 | 76/110 | 116/448 |
| Lower secondary | 345/836 | 213/522 | 129/243 | 134/472 |
| Upper secondary | 424/900 | 256/566 | 207/389 | 107/338 |
| Tertiary | 489/850 | 354/586 | 222/406 | 33/58 |

Each cell gives the number that rose again over the number with an earlier rise. The last two columns use all eligible windows within the stated starting band. The starting positions matter. Of 565 earlier primary increases, 448 began the next interval at a ratio of at least 90. At tertiary, 58 of 850 did. Within the middle band primary had the highest continuation rate, although its rate was lowest overall. These are gross ratios, which can exceed 100 even when some eligible children remain out of school.

## How systems were paired

Each system was eligible for pairing once within its year, schooling level and earlier direction. Higher income could exceed lower income by at most 30%. The two initial gross enrolment ratios could differ by at most 7.5 points. I first maximised the number of disjoint pairs. Among solutions pairing that many systems I minimised total distance, using the following cost for each allowed pair.

    (ratio gap / 7.5)² + (log income ratio / log 1.30)² + (difference in prior movements / 10)²

I supplied only baseline information for selection. Eligibility requires a measurable later movement. The algorithm in match.py uses NetworkX maximum weight matching with negative costs converted to a common integer scale. The tight comparison uses 5 points and an income ratio of 1.20 in both eligibility and distance. The regional comparison adds a common-region requirement to the original criteria.

Of 8,184 eligible windows in 185 systems, 5,402 formed 2,701 pairs. The median pair differed by 2.61 enrolment points and 9.22% in income. The median absolute difference in earlier movements was 1.67 points, but the largest was 75.07 points. Sharing a direction does not ensure similar magnitudes. Matching took place within each level. The mix of countries and starting conditions can differ substantially across levels.

## Accounting for the differences

The change in the gross ratio equals the sum of two contributions. For initial and final pupil counts N₀, N₁ and official age populations A₀, A₁, the pupil contribution in points is 50 × (N₁ − N₀) × (1/A₀ + 1/A₁). The population contribution is 50 × (N₀ + N₁) × (1/A₁ − 1/A₀). This averages the two possible orders of changing the count and the population.

In 84 upper-secondary pairs both had expanded earlier. One continued and the other stalled. The mean gap in their subsequent changes was 10.68 points. Pupil numbers accounted for 8.68 points and age populations for 2.00. These are arithmetic contributions. Selecting the pairs on different subsequent movements guarantees a difference in changes and cannot identify what caused it.

## Reading the files

* [All cases](results/transition_cases.csv), [all transitions](results/transitions.csv) and [matched transitions](results/transitions_matched.csv). Shares use the eligible windows for each earlier direction. A rebound regains the earlier level if the final ratio reaches the start of the previous three-year period. The opposite flag refers to strictly opposite signs of pupil and ratio changes, including small movements.
* [Starting income](results/transitions_income.csv), [starting ratio](results/transitions_starting.csv) and [both](results/transitions_cross.csv). Income thirds use the midpoint rank among eligible systems at the same level and date, sharing a rank between ties. Starting ratios below 50, from 50 to under 90 and at least 90 include every eligible observation. A small cell may depend on a single system.
* [Pairs](results/pairs.csv) list system codes alphabetically. [Support](results/pairs_support.csv) distinguishes systems without a candidate from those without a selected partner. [Balance](results/pairs_balance.csv) reports distances and coverage. [Outcomes](results/pairs_outcomes.csv) order each divergent pair by subsequent movement, up before flat before down. Gaps subtract the second from the first. Each pair receives equal weight. The rows with prior set to all pool pairs across earlier directions. They duplicate the separate counts and must be read alone.
