# Do school systems follow their neighbours?

### MASSMECH · 29 December 2026

[One-page figure](regional.pdf) · [Country sequences](results/border_sequences.csv) · [Forecasts](results/forecast_cases.csv) · [Plan](PLAN.md) · [Methods](METHODS.md)

In 2009 Bolivia's reported compulsory schooling increased from eight to fourteen years. The comparable figures for Brazil rose from eight to fourteen in 2013. Paraguay also reported an increase between those dates. Its requirement rose from nine years to thirteen. The sequence gives us grounds to ask whether the governments were responding to one another. The country series tell us when the reported requirements changed. They tell us little about who proposed a reform, whom the ministry consulted, or how many children continued in school.

## What the 90 meant

The [earlier comparison](https://github.com/TreyModels/atlas-worlds/tree/89d39c46edd7dd25b2a6a1ca831c19ec4e7e27c3/research/MASSMECH/pattern-comparison) counted a match whenever the prediction came within a specified distance of a group average. There were 44 enrolment comparisons, 15 each for household and government spending, nine for employee earnings and 12 for productivity. Countries, dates and some measures recur. The regional equations added terms for enrolment and public spending only.

In the 23 systems with observations after a decline in the relative earnings of employees with intermediate schooling, the upper-secondary ratio fell by 1.52 percentage points on average. The regional model predicted a rise of 1.74 points. The distance between the two was 3.26 points and the margin was 3.54. I counted a match.

| Forecast | Within the wider margin, out of 95 | Right direction, out of 95 |
|---|---:|---:|
| No change | 94 | No direction predicted |
| Development and previous schooling | 87 | 60 |
| Add regional terms | 90 | 61 |

All four [additional matches](results/old_audit.csv) came from upper-secondary comparisons where the model predicted growth and the ratio fell. It lost one other match. Across the 44 enrolment averages the regional model did reduce mean absolute error from 1.73 points to 1.25, compared with 1.38 for no change. Averages can conceal errors of opposite signs in individual systems. I would retire the match count as evidence for diffusion.

## Competing explanations

| Explanation | What we would expect | What this test contributes |
|---|---|---|
| Shared development and cohort change | Systems with similar income, jobs, fertility and age profiles follow similar paths, including outside the region. | Compare economically similar systems inside and outside each region. |
| Catch-up | Systems starting far below their peers gain more even when those peers stop growing. | Separate the level gap from earlier changes elsewhere, allowing a nonlinear effect of own enrolment. |
| A common target, economic shock or regional agreement | Several systems change around the same date. | Subtract the average for each region in each year in the policy test. This also removes any diffusion common to the whole region. |
| Governments learn from one another or compete | A change travels along a connection with a delay. Closely copied rules may share an endpoint. | Compare actual borders and official-language links with reshuffled ones, then check whether the new durations coincide. |
| Common local conditions | Neighbours share labour markets, migration, policy programmes or reporting practices beyond the regional average. | Compare nearby systems without a shared border. Several local explanations remain. |
| Household, firm and state demand | Participation can grow without a new law. A formal requirement can also change while effective access stands still. | The earlier motor test used spending and pay proxies. Neither test observes actors' intentions. |

### Enrolment

I compared each system with three to five others in its region and the same number outside it. I matched them on earlier schooling, income and demographic conditions. After including the starting gap, economic circumstances in the region and the behaviour of comparable systems elsewhere, how much did I gain by knowing how fast the regional peers had expanded?

| Level | Systems | Forecasts | Reduction in absolute error, points | Adjusted interval |
|---|---:|---:|---:|---:|
| Primary | 58 | 217 | −0.004 | −0.044 to +0.042 |
| Upper secondary | 44 | 168 | +0.025 | −0.013 to +0.062 |
| Tertiary | 42 | 180 | less than +0.001 | −0.011 to +0.010 |

These 60 distinct systems contributed 565 three-year comparisons. All [nine adjusted intervals](results/gain.csv) included zero. With a year between the peer measures and the forecast origin, adding earlier regional growth increased upper-secondary error by 0.29 points. On present evidence the regional growth rate adds little to a forecast of enrolment. The same results leave open the possibility that common policies had already influenced the starting levels.

### Compulsory schooling

I counted increases of at least one year that remained in place the following year. Among 113 systems with a qualifying land neighbour I found 70 increases from 2003 to 2024. Each ten-point increase in the percentage of neighbours that had extended compulsory education two to four years earlier went with a **0.46 percentage point** increase in the annual probability of an extension here. The average annual frequency was 2.82%. The comparison allows for persistent differences between systems, regional changes each year, previous requirements, recent extensions and development indicators.

I reshuffled the connections 1,999 times within region and broad income groups. The border estimate stood out against those networks (two-sided reference p = .015, Holm .030). For systems linked by an official language without a common border, the estimate was +0.24 points across 106 systems (Holm .644). These probabilities describe the chosen reshuffling exercise. Countries never received borders by lottery.

The border coefficient stayed positive when I dropped each region or system. Among 111 systems with a nearby comparison, the coefficient was +0.41 points for a common border and −0.34 for nearby non-neighbours. In a [follow-up](results/lag_check.csv) over common years 2006–24 the association was clearest two to four and three to five years apart. The windows overlap and share many of the same changes.

**How far can we take that result?** Only eight of 31 connected sequences ended at the same number of required years. The reshuffled networks produced a median of 21% with the same endpoint and a middle 95% range of 6–38%. The observed 26% falls inside it. In 2003–20, earlier and later changes across the border gave almost identical associations (+0.43 and +0.41 points). A border connects both countries, so a pair can enter the comparison in either order. The record supports clustering in time. It does not identify a government that borrowed a rule.

A more discriminating test would use dated proposals or ministry records naming a foreign model, a network of advisers or membership in a common reform programme established before the proposal. It would compare the specific provision adopted, distinguish enactment from implementation and ask whether entry or completion changed next. A shared change in an age limit, a new compulsory preschool year and a new secondary requirement can yield identical changes in total duration.
