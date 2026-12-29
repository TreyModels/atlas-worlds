# When the enrolment ratio stalled, did school systems keep growing?

Mongolia enrolled 55,335 more primary pupils in 2019 than in 2016 and reported 1,495 more teachers. Over those three years the number of children of primary school age rose by 68,137. As a result, the gross enrolment ratio **fell** from 97.3 to 94.1 pupils per 100 children of official age.

The [earlier comparison](../../trajectories/README.md) classified this period as a decline. That classification answers a question about the number of pupils relative to the age group. A ministry also has to decide how many teachers to employ. I went back to the same 8,184 three-year periods to see how often both pupil and teacher numbers increased.

## How much growth can a pause conceal?

I counted a pause when the gross ratio changed by less than three percentage points in either direction. I counted growth in both when the number enrolled and the number of teachers each rose by at least 2%. The thresholds serve different purposes. A small change in the ratio can accompany a large change in either count.

| Level | Periods of pause | Systems | Both grew by at least 2% | Range as a share of pauses |
|---|---:|---:|---:|---:|
| Primary | 1,413 | 169 | 337–461 | 23.8–32.6% |
| Lower secondary | 1,088 | 153 | 182–395 | 16.7–36.3% |
| Upper secondary | 681 | 143 | 93–277 | 13.7–40.7% |
| Tertiary | 737 | 131 | 250–393 | 33.9–53.3% |

The lower number counts documented increases. To get the upper number I counted every missing staff comparison as an increase wherever pupil growth reached 2%. For instance, primary schools lacked usable staff numbers in 289 pauses. In 124 of those periods, pupil numbers rose enough for the staff count to change the answer. Those 124 account for the difference between 337 and 461. The ranges describe what the missing reports could change. They give no sampling probabilities.

A pause can include a small gain. I therefore looked separately at every period in which the ratio failed to increase. The counts moved against the ratio in both directions.

| Level | Both rose at least 2% when the ratio did not rise | Both fell at least 2% when the ratio rose at least 3 points |
|---|---:|---:|
| Primary | 246–334 of 1,366 | 16–28 of 475 |
| Lower secondary | 86–217 of 874 | 15–69 of 693 |
| Upper secondary | 43–110 of 611 | 36–75 of 829 |
| Tertiary | 42–69 of 431 | 14–23 of 810 |

When the ratio fails to rise despite an increase in pupils, the official age group has necessarily grown at least as fast. Repetition and entry at other ages also affect the ratio. These figures establish that schools sometimes handled more pupils and employed more staff during an apparent pause or decline. How many additional pupils gained access for the first time remains a separate question.

## Did the system with the better ratio also grow faster on both counts?

I compared the partners in each of the original 2,701 pairs. The partners started in the same year with similar income and gross enrolment and the same earlier direction of change. Within each pair I first identified which partner had the larger change in the gross ratio, measured in points. Then I compared their percentage changes in enrolment and staff. A system could lead on both counts by contracting more slowly than its partner.

| Level | Pairs | Missing at least one staff comparison | Higher ratio change led on both | Lower ratio change led on both |
|---|---:|---:|---:|---:|
| Primary | 909 | 345 | 234–449 | 109–239 |
| Lower secondary | 705 | 507 | 82–423 | 39–205 |
| Upper secondary | 534 | 377 | 68–353 | 35–127 |
| Tertiary | 553 | 314 | 137–380 | 17–88 |

The upper bound for primary is 449 of 909 pairs, just below half. Omitting Cyprus or Mauritius alone brings that bound above half. In 15 of the 234 documented primary leads both counts fell in the leading system. In 133 of the 234 both grew by at least 2%.

At the other three levels, missing reports leave a majority possible. Restricting all four levels to the 1,336 pairs where the partners ended in different categories also leaves the majority question open at every level. Among the 395 such primary pairs, for example, the range is 122 to 218. Where both partners have unflagged counts and stable reported school structure, the corresponding figure is 79 of 154. Those 154 pairs need not represent the other 241.

## What changes under different rules?

If any increase counts, however small, the two primary counts grew together during 478 to 654 of the 1,413 pauses. With the original 2% rule and equal weight for each system, the range is 24.8–34.9% of its pauses on average. The [individual summaries](summary.csv) show the corresponding changes at each level, the matched and unmatched groups, and the direction of population change. Periods overlap and the same systems recur.

The [pair summaries](comparisons.csv) include tighter matches, matches within regions, periods ending before 2020 and a check on flags and school structure. The last check requires constant entry age and duration for all four annual dates. For tertiary education, it checks the structure of upper secondary only. Staff counts can reflect changes in reporting practice. They give neither teaching hours nor vacancies. I kept the levels separate because one teacher may work at several levels.

## Reproduction

The [plan](PLAN.md) was fixed for this follow-up after earlier work on the archive. The [input hashes](INPUTS.sha256) identify the four [February 2026 UIS files and derived results](../../trajectories/METHODS.md). The scripts use the Python standard library. With Python 3.10 or later, keep the repository layout and run the commands here.

```sh
python3 -B audit.py ../../trajectories >results.txt
python3 -B check.py ../../trajectories >check.txt
```

[Periods, counts and flags](periods.csv) · [Every pair](paired.csv) · [Omit one system](leave.csv) · [Independent calculation](check.txt)

In the summaries, threshold 0 means a strict change in the indicated direction. Direction 1 means growth and −1 means contraction. The possible column gives the highest compatible count. In the pair tables, higher and lower refer to the two changes in the ratio. The subset different keeps pairs with different outcome categories. Both means that the higher partner led on each proportional change. Lower_both counts cases where its partner led on both.

Source UNESCO Institute for Statistics. Calculations from national aggregates under [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/).
