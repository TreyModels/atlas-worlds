# What kept enrolment growing?

### MASSMECH · In Search of the Surplus Motor · Research results, 29 December 2026

[One-page chart](enrolment.pdf) · [All systems](results/ratio_systems.csv) · [Hits and misses](results/patterns.csv) · [Methods and replication](METHODS.md)

In Rwanda, upper-secondary schools enrolled 250,966 students in 2019 and 259,822 in 2022. Over those three years the population of official upper-secondary age grew from 776,919 to 905,776. An additional 8,856 students left the gross enrolment ratio 3.62 percentage points lower. The ratio counts students of all ages relative to the population of official school age. It can exceed 100.

I compared three-year changes beginning in 2017–21. I averaged the available changes within each system and gave each system equal weight. At upper secondary the ratio rose in 29 systems by an average of 3.34 points and fell in 17 by an average of 5.47. In seven of those 17 the student count rose on average. Across all 46 systems the ratio gained 0.08 points.

| Level | Systems | Three-year windows | Contribution of student counts | Contribution of age population | Change in ratio |
|---|---:|---:|---:|---:|---:|
| Primary | 60 | 224 | +1.75 | −1.94 | −0.19 |
| Upper secondary | 46 | 175 | +2.80 | −2.72 | +0.08 |
| Tertiary | 44 | 187 | +0.59 | +1.02 | +1.62 |

All contributions are in percentage points. In this sample, demographic change accounted arithmetically for most of the increase in the tertiary ratio. At upper secondary it absorbed almost the whole increase attributable to student numbers. [The accounting](results/ratio_summary.csv) averages the two possible orders of changing the numerator and denominator. It cannot establish why either changed. I added this check after seeing the forecast errors. Among the 21 upper-secondary systems with all five starting years, the ratio fell by 0.66 points on average.

## Would knowing more about families, firms and governments have helped?

In the surplus motor, households seek a better living, firms seek workers they can hire and put to productive use, and governments seek resources and administrative capacity. Each actor has reasons to keep investing when an immediate wage gain is hard to see. The skills, relative standing and eligibility that a credential can confer enter the household decision. They are distinct from the three actors.

I asked how much better I could predict enrolment if I knew about household contributions, government spending, the earnings of employees with different levels of schooling and the growth of neighbouring levels. The starting model already knew about past schooling, the size of the age group, income, fertility, urbanisation and wage employment. The comparison concerns the additional information in a particular set of responses over three years.

| Mean absolute error in percentage points, smaller is better | Primary | Upper secondary | Tertiary |
|---|---:|---:|---:|
| Carry the current ratio forward | 4.04 | 5.62 | 5.00 |
| Development and previous schooling | 4.01 | 6.28 | 4.31 |
| Add human capital responses | 4.00 | 6.20 | 4.29 |
| Add credential competition | 4.01 | 6.25 | 4.29 |
| Add regional trends | 4.05 | 5.75 | 4.32 |
| Add the surplus motor | 4.19 | 6.62 | 4.36 |

The motor predicted an upper-secondary gain of 4.05 points. The development model predicted 3.43. The regional model came closer at 2.22. A forecast of no change had the lowest average error at this level. The development model also beat the motor on the [same 149 system-years at all three levels](results/coverage_checks.csv), covering 39 systems. Each of the [12 adjusted intervals](results/paired.csv) for differences between the motor and its four rivals includes zero. These estimates leave room for gains and losses.

I also compared the same 35 upper-secondary systems over [three periods](results/timing.csv), using an earlier training period and letting the data determine the signs of the responses. For starts in 2014–16, the model with the additional variables predicted a gain of 2.81 points. The ratio rose 0.72. For starts in 2020–21 it predicted a gain of 3.31 points. The ratio fell 2.48. The overprediction was already visible before 2020. The later comparisons include disruption during the pandemic. They cannot separate its contribution from other changes.

## Could I have recognised the mechanism if it were there?

I first simulated histories in which I knew which model generated the outcomes. My original rule required a model to match every eligible group average within a specified margin. With 79 overlapping averages in each of two samples, even the exact prediction used to generate the data passed only 2.25% of the time once I added noise. That makes failure under this rule hard to interpret.

I kept the original results and fixed [a second rule](design/JOINT.md) before scoring the historical sample. I widened the margins together to allow for the largest error across the full set of comparisons. With fresh artificial histories the new rule retained the exact prediction 95.13% of the time. With the generating model hidden, it picked out the motor alone in 439 of 500 strong cases and only 35 of 500 weak cases. In 407 of those weak cases several models fit. The size of the signals and the noise in this experiment are assumptions.

I tested the models against 95 historical averages covering enrolment, spending, earnings and productivity. Under the original rule no model passed training. The forecasts above therefore use the closest fit in the training data. With the wider margins all five had acceptable training fits. The regional model then matched 90 of the 95 averages and the motor matched 81. None matched them all. Regional convergence could reflect shared economic conditions, policy diffusion or both. This exercise gives little reason to prefer the particular equations I wrote for the motor. We still lack a direct measure of how employers changed their hiring rules or how households and governments valued the next place.

## What the more direct measures showed

**Entry.** In 27 systems with 36 eligible observations of entry to bachelor's or equivalent programmes, adding the motor variables increased mean absolute error from 7.63 to 10.02 log points. It improved forecasts in six systems. [The registers](results/entry_calendar.csv) supplied too few earlier comparisons to score upper-secondary entry. There was no comparable primary series in the extract. Programme entry can include a change of programme.

**Wealth gaps.** Suppose the richer and poorer groups experienced the same change in the log odds of completion. Given the two groups' final average, would that reproduce the direction of change in the gap between their completion rates? In MICS systems outside the 33 used for calibration in DHS, it did so in 21 of 24 at primary, 19 of 23 at upper secondary and 8 of 21 for two years of higher education. Allowing richer groups to gain faster improved the primary result by one case. The best nonnegative extra gain was zero at the other two levels. The higher education prediction often failed even after [screening for questionable observations](results/survey_screen.csv). The surveys can show how a percentage-point gap changes as completion spreads. They cannot tell us whether a family sent a child on because another family had caught up.

The 62 systems with enrolment outcomes had operating school systems. Few started with low participation at primary or upper secondary. These data speak to continued expansion. To establish who started it, we would need earlier records. The three-year comparisons also end well before most pupils enter paid work.

## Reproduction

Run `python3 -B verify.py` to check the archived results and `python3 -B replay.py` to rebuild all 40 tables in a temporary directory. Run `python3 -B figure.py` for the figure. The archive includes scripts, frozen plans, checksums, aggregate inputs and individual system results. [Methods](METHODS.md) specifies the source versions, changes after the first run, missing data and limits of the comparisons.
