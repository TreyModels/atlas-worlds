# What happened after the extra funding ended?

In the reference upper-secondary system, four years of additional public funding put 5.55 more pupils in school per 100 than in the same system without the extra funding. Over the last five years of the simulation, the difference was still 5.22. Enrolment in the system receiving the grant had fallen 1.20 points since the fourth year. In the other system it fell .86 points.

Consider what happened when families had more resources for four years instead. The difference in enrolment widened from 2.20 to 2.65 points. Here, too, enrolment fell in the system that received the extra resources, by .41 points. Had we only looked at the difference between the two systems, we would have counted this as further expansion.

## Enrolment per 100 members of the entering cohort

The initial gap is the difference in year four, the last year of the intervention. The late gap averages years 25–29. A measures how much the gap widened. Its Monte Carlo standard error is in parentheses. The last two columns show the change in enrolment itself over the same interval in each system. Differences use unrounded values.

| Level | Four-year intervention | Initial gap | Late gap | A (MCSE) | Treated change | Untreated change |
|---|---|---:|---:|---:|---:|---:|
| Primary | Public funding | 5.49 | 3.73 | −1.76 (.012) | −2.34 | −.58 |
| Primary | Household resources | 2.19 | 1.87 | −.32 (.010) | −.90 | −.58 |
| Primary | Employer demand | 2.19 | 1.87 | −.32 (.010) | −.90 | −.58 |
| Upper secondary | Public funding | 5.55 | 5.22 | −.34 (.015) | −1.20 | −.86 |
| Upper secondary | Household resources | 2.20 | 2.65 | .45 (.012) | −.41 | −.86 |
| Upper secondary | Employer demand | 2.20 | 2.65 | .45 (.012) | −.41 | −.86 |
| Tertiary | Public funding | 5.49 | 4.62 | −.88 (.014) | −1.63 | −.75 |
| Tertiary | Household resources | 2.17 | 2.33 | .15 (.010) | −.60 | −.75 |
| Tertiary | Employer demand | 2.17 | 2.33 | .15 (.010) | −.60 | −.75 |

Employer demand and household resources produced identical enrolment figures here. The equations give both the same direct effect on willingness to enrol. Only the second change also raises the share able to pay. Families in the reference systems already had sufficient resources for those wanting places.

The upper-secondary grant had consequences well after it ended. In the final five years, desire for places exceeded the untreated level by 6.28 points, annual public investment by .59 places per 100, the share of qualified workers by 3.26 points and the share of jobs requiring the qualification by 1.69 points. With all five responses removed in year five, the 5.55 point enrolment gap shrank to .18 points. The responses preserved much of the initial advantage. None of the nine reference comparisons met the [predeclared conditions](PROTOCOL.md) for further expansion, even at a zero-point cutoff.

## When did enrolment keep rising?

The design crosses three starting rates at each of three levels with three response strengths, four budget and capacity conditions and three interventions. In 87 of the 324 comparisons, the enrolment gap widened by more than one point, the treated system grew, and the other predeclared conditions held. With a cutoff of zero points 88 qualified and with two points 77 qualified. These counts describe the chosen grid. Several comparisons share the same untreated history or produce identical results.

| Assumed response | Reference | Spare places | Tight public investment | Tight affordability |
|---|---:|---:|---:|---:|
| Half | 0/27 | 0/27 | 0/27 | 0/27 |
| Central | 0/27 | 18/27 | 0/27 | 0/27 |
| One and a half times | 26/27 | 25/27 | 18/27 | 0/27 |

In each of the 87 cases, the systems had reached year four before a response was removed. Of these cases, three still qualified without productivity gains, three without positional competition, eight without government responsiveness, 54 without employer responsiveness and 64 without a credential requirement. None qualified with all five removed. The effects overlap. In particular, the employer decision includes the decision to require a credential. All 18 successes at central strength required each of the five responses under these rules.

## Checks added after seeing these results

Untreated enrolment fell in 72 of the 87 cases. With stronger responses and public funding at the central upper-secondary starting rate, the advantage widened 16.72 points. Enrolment rose 10.23 points in the treated system and fell 6.49 in the other one. Of the latter decline, 5.32 points came from a fall in the average of effective demand and capacity and 1.17 from a larger discrepancy between the two. This accounting identity cannot tell us how much of the earlier fall in demand resulted from a lack of places.

With all disturbances set to zero, the untreated system held steady and the funded one gained 10.31 points. Across the grid, 82 of the 87 cases still qualified, with no new successes. The five exceptions all started at 98% primary enrolment. For instance, in the stronger reference case with additional household resources, the treated system gained only .15 points and the other one lost 2.77 points. Without disturbances the treated gain was .69, below the one-point threshold.

A separate set of histories let the additional household resources change only what families could afford. None of the 108 cases qualified, compared with 32 under the original conditions on these same new histories. Halving the effect on willingness yielded 29. Phasing in employer demand over four years while preserving its four-year total yielded 29 of 108, compared with 33 originally. The [supplementary plan](DIAGNOSTIC_PLAN.md) records the alternatives before the reruns.

The model assumes that a larger pool of qualified workers can make additional schooling more attractive and help pay for more places. Raising several of these responses together can make either a decline or an expansion accelerate. The simulations establish what these assumptions permit over 25 years. They cannot establish how governments, families or firms actually responded, whether the parameters apply to a particular country, or whether further expansion would continue beyond the period studied.

## Reproduction

Run these commands from this directory with Python 3 and NumPy. The original environment used Python 3.10.2 and NumPy 1.24.3. No download or empirical input is required. The commands regenerate the result files in place.

```sh
python3 -B experiment.py
python3 -B diagnostics.py
python3 -B audit.py
```

See [METHODS.md](METHODS.md) for equations, sources, version checks and a guide to the tables. The [nine comparisons](enrolment.csv) and [sensitivity counts](counts.csv) give the shortest route to the results.
