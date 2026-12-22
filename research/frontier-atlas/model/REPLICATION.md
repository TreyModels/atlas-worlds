# Replication and geographic sensitivity

Run `python reproduce_paper.py` and `python audit_equilibrium.py` with standard Python. Run `python grid_atlas.py --draws 24 --seed 7` with the dependencies in requirements.txt.

## Published numerical example

All reported Appendix A.6 components match at the paper's displayed precision. The published difference of −0.7953 uses rounded components. The unrounded result is −0.7952396. The match uses a zero floor for local strength and the rebate-adjusted cutoff for imperial damage. Those are inferred conventions. Using the physical blocking cutoff and the unfloored strength in the displayed section 3.5 integrand gives −6.090549. The direction of the comparison is the same.

## A.1 border rule and the A.3 no-threat candidate

Appendix A.3 solves the spending game within the region where both states retain territory. Appendix A.1 also includes a collapse rule. Holding distinct capitals fixed at separation d, the candidate gives each state investment M = y/(4βθd), a half share of taxable income y, and payoff y/2 − θM². Spending just above M + βd² wins the whole taxable base under the stated rule. At the paper's symmetric capital separation, d³ = y/(4θβ²), so M = βd². The takeover payoff approaches y − 4θM². Its gain over the candidate approaches y/2 − 3θM² = y(1/2 − 3d/4).

Thus, for d < 2/3, a strict spending deviation increases payoff. With the Appendix A.6 parameter values but setting external pressure to zero, the candidate payoff is 624.4813 and the explicit deviation tested by the script gives 997.9253. Small deviations in both directions reduce payoff. This distinguishes a local optimum from a global best response. The check is for the no-threat spending subgame. It does not characterize all equilibria, or verify the positive-threat equilibria. If collapse is excluded by an additional strategy restriction, that restricted game is a different benchmark.

## Mesa grid

A separate sensitivity run uses fixed nearest-seat jurisdictions, coarse coastlines, and the competition surcharge already documented in the README. Both arrangements share each draw. There are 168 pairs per row below, pooling seven intensities across 24 draws.

| Geography | Pressure distribution | Only one government viable | Only multiple governments viable | Both | Neither |
|---|---|---:|---:|---:|---:|
| China | Distributed | 0 | 30 | 99 | 39 |
| China | Half north bias | 1 | 11 | 96 | 60 |
| China | North only | 10 | 1 | 89 | 68 |
| Europe | Distributed | 0 | 75 | 72 | 21 |
| Europe | Half north bias | 1 | 50 | 70 | 47 |
| Europe | North only | 3 | 33 | 69 | 63 |

These are scenario counts under the chosen intensity grid. They are not estimated historical probabilities. The fixed-jurisdiction model compares one government with up to 18 jurisdictions and omits the A.1 strategic transition. No historical calibration or holdout validation has been run. A next replication would need to define the intended treatment of collapse before carrying equilibrium behavior onto the grid, then obtain dated jurisdictions, population, fiscal records, and conflict measures with comparable coverage.
