# What was observed and what was assumed

## Why this design

The local research methods index was consulted under Monte Carlo design and model calibration and validation. Three readings informed specific decisions.

* Art B. Owen, *Monte Carlo Theory, Methods and Examples*, chapter 8, §8.4, PDF pp. 10–12, especially equations 8.6–8.10, and §8.6, PDF p. 17. Each ordered pair of explanations receives equal weight. The variance calculation uses variation among worlds within pairs. The comparison with an intervention removed uses the same random draws at the same dates. The precision calculation for differences keeps these pairs together.
* Manuel D. Rossetti, *Simulation Modeling and Arena*, third open edition, chapter 3, §§3.2.2 and 3.3.2, PDF pp. 174 and 176 (printed pp. 159 and 161). A replication is a world. The 187 systems in it share conditions. With equal allocation and binary accuracy, 3,136 test worlds give a worst-case standard error of about 0.89 percentage points and a normal 95% half-width of about 1.75 points. For one true initial or later process there are 448 worlds, for an ordered pair 64. Their respective worst-case errors are about 2.36 and 6.25 points.
* Marco A. Janssen, *Introduction to Agent-Based Modeling*, online 2026 edition, chapter 13, PDF pp. 180–181 (printed pp. 174–175). Quite different processes can produce similar observations. Hold out complete synthetic histories, vary how closely the processes resemble one another, and reserve any claim of empirical validity for a comparison with independent evidence.

These choices and the decision thresholds are local to this exercise. The books supply the reasoning behind the design. They supply none of the behavioural coefficients.

## Published observations

The source is the [MASSMECH archive, f272e29f](https://github.com/TreyModels/atlas-worlds/tree/f272e29fb8b3570f8e9d7f95b3ab741008383990/research/MASSMECH). The three source checksums in SOURCES.sha256 match that worktree. Only published national aggregates were read for construction of the experiment. The extract includes real income changes, regions and indicators of availability. No personal or household records enter the pilot.

Of 217 systems in the enrolment file, 187 have positive PPP income per resident throughout 1998–2024. Requiring all 27 observations excludes 30 systems. The regions and the 26 log income changes (Y) come from the World Bank series in motor-test/aggregate.csv.gz, including WDI NY.GDP.PCAP.PP.KD. Fixing the same economic histories and patterns of availability in training and testing makes the result conditional on that particular panel.

Each row of design.csv records whether the archive supports a change between the preceding year and the indicated year. An observed zero in a share can be valid. A zero in a coverage column means the change was unavailable.

| Change | Availability requirement |
|---|---|
| E, gross enrolment | Positive UIS rolls and official-age population at both dates. The levels are primary, upper secondary and tertiary. |
| P, privately managed share | Both private and public rolls at both dates in the same file. The upstream check requires valid percentages summing to 100 within 0.1 point. |
| G, log real government spending per resident | Positive expenditure and population at both dates in persistence-hysteresis/government/spending.csv. UIS spending covers both secondary levels together. |
| W, log monthly employee earnings ratio | In persistence-hysteresis/premiums.csv both dates have the broad monthly definition and matching ILOSTAT sources and reporting notes. Two blank notes count as a match. |
| Y, log real PPP income per resident | All dates observed in the selected systems. |

For W the numerator and denominator are basic and less than basic, intermediate and basic, and advanced and intermediate respectively. These groups do not coincide exactly with the school levels. Published agency estimates remain eligible. The [UIS source notes and attribution](https://github.com/TreyModels/atlas-worlds/tree/f272e29fb8b3570f8e9d7f95b3ab741008383990/research/MASSMECH/persistence-hysteresis/government) apply, including [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/) for the UIS extracts and transformations. UIS has not endorsed this analysis.

A missing report, an unusable denominator and a change in earnings source all limit what an observer can compare. The files do not always establish why a series is absent. coverage.csv separates source and note changes from missing earnings endpoints. No missing observation was interpolated, imputed or counted as zero economic activity. Filling blank notes for string comparison affects only metadata. Unfilled places, applicants' alternatives, hiring rules and governments' expectations are absent by construction from these five series. More complete reporting of the series would still leave these decisions unobserved.

## Synthetic histories

All four schooling, finance and earnings paths are synthetic. One world contains three parallel simulations with common shocks and starting ranks across levels. Their initial enrolment ranges and their reporting patterns differ. There is no model of individual pupils or progression across levels. The lagged stock of qualified workers is an approximation. The model bounds the underlying enrolment ratio below one, whereas an observed gross ratio can exceed one.

The exact equations are in pilot.py, functions shocks and histories. The exogenous intervention has mean strength one. At each active date a local multiplier is uniform on 0.25 to 1.75. The diffusion alternative uses regional start dates and multipliers, with additional weight on regions whose other systems expanded in the previous year. The development alternative puts more weight on income growth and distributes the impulse across all three actors. The interlocking process distributes it across the same actors, with additional responses to shortages of places and to changes in the supply of qualified workers. The four other alternatives direct the impulse into household willingness, state commitments, productive hiring or screening respectively. Higher screening pressure can increase the cost of lacking a qualification even if observed relative pay falls.

The normal shocks to household, state and firm decisions include common regional and income components. Household willingness responds to earlier productive hiring, eligibility, government support and the declining rank advantage of a common qualification. Places expand with a lag after funding. Both excess demand and spare capacity can affect spending. Actual enrolment is the smaller of willing demand and capacity. The stock adjusts each year by a tenth of the gap between itself and 80% of the previous enrolment ratio. These parameters are assumptions about responses, with no estimates of the separate private or fiscal returns.

Observed changes add reporting noise. The private share rises with household pressure and can decline with public provision, alongside unrelated transfers. Government spending moves with commitments, income and unrelated expenses. Relative earnings reflect the productivity signal and the growing stock qualified to work. These mappings give clues to the observer by assumption. Equal input distributions need not yield identical signal strength, persistence or rates of saturation. The pilot does not establish that these mappings or the resulting increases in enrolment approximate any particular system.

For the blended intervention the assigned route receives 25% plus one seventh of 75%, and each other route receives one seventh of 75%. All seven act together. The target is the route with the largest assigned weight. Its realised contribution to enrolment can be smaller than another route's. The observer trained on distinct interventions sees these mixtures only at test time. This measures transfer of the original rule. It leaves open how a rule trained on mixtures would fare.

## Fitting and uncertainty

Before generating histories the protocol and then the code and settings were hashed separately. The local UTC records are FREEZE_UTC.txt and CODE_UTC.txt. There were no changes to the frozen files, no exclusions or simulation failures and no tuning on the test sample. Training and test draws use PCG64 with SeedSequence inputs [20261229, split, batch], split 0 or 1 respectively. Each batch has 49 independent rows in the order given by the Cartesian product of the seven alternatives in PROTOCOL.md. That order is never a predictor. The permutation uses [20261229, 2, 0] to reassign whole pairs of labels.

Within each period a correlation uses the country-year changes available for that comparison. The 2012 change uses its 2011 base, but no lagged comparison spans the split. Ten correlations compare different series in the same year. Twenty-five compare an earlier change in one series with the next change in each series, including its own. One compares a system's change with the preceding mean change among other reporting systems in its region. The fixed income series has an invariant own lag, leaving 35 predictors. The enrolment baseline has two, its own lag and the peer comparison. feature_counts.csv reports the number of observations entering each correlation. Each observation receives equal weight, so systems with more observations contribute more.

Fit separate linear discriminants for each period, level and reporting condition. Standardise on the training set. Use equal class priors and mix 80% of the estimated pooled within-class covariance with 20% of the identity. Select the highest of the seven scores. A signed difference between the family and state scores is retained for separate auditing. It cannot influence the decision rule.

For accuracy, estimate the variance as the sum across 49 ordered pairs of the sample variance of the 64 binary outcomes divided by 64 and by 49 squared. For recall, use the seven relevant strata instead of 49. For precision use the corresponding ratio approximation. These errors condition on the fitted rule, fixed design and distributions of parameters. They omit uncertainty from the training sample and real-world measurement and specification. The standard deviation of shuffled accuracy is conditional on the prediction totals and the balanced label counts.

The post-run checks in checks.py use a training batch to reconstruct correlations independently, alter every unavailable value, and compare identical inputs and identical mixtures under different labels. They also check accuracy and its Monte Carlo error against simple counts. These arithmetic tests offer no external check on the model.
