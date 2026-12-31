# Independent audit of upper-secondary completion and youth unemployment

I reproduced the result from the original annual completion observations and school calendars. The reported association is **1.47 percentage points more completion growth for a five-point increase in contextual youth unemployment**. The estimate holds under several restrictions, but its magnitude varies with the sample and the outcome. The strongest direct survey evidence is concentrated in high-income economies.

## Rebuilding the sample

Use ../completion/uis.csv for annual reported completion, ../joint/panel.csv.gz for November school calendars and ../youth-global/panel.csv.gz for labour-market and income observations. Select the nearest reported follow-up three to six years later for each starting observation, without substituting a new pair if a later check fails. Exclude the United States. Require identical entry age and duration during both sets of nominal upper-secondary school years, then both reported and modelled completion at the survey dates. There are 1,043 candidate pairs. Of these, 1,027 in 122 economies have the required labour, income and region data.

At survey year s, the measured cohorts are three through five years older than the official age for the last grade. Construct their birth years from reported school entry age and duration. Average the youth unemployment rates across each cohort's entire upper-secondary sequence, counting each cohort-year equally. A three-year programme, for example, assigns the five years s−7 through s−3 weights 1, 2, 3, 2, 1. The 15–24 unemployment rate is an age-group labour-market measure. It includes young people who have already completed school and cannot identify conditions faced by individual students. A nominal age-year assignment does not establish actual attendance.

The model predicts the change in reported completion from the difference in these unemployment exposures divided by five. Include explicit starting-year indicators, initial reported completion, elapsed time, initial youth unemployment exposure, initial average log GDP per capita and its change. Country weights sum to one per economy. Cluster residual scores by economy, adjusting for the number of fitted parameters and using a t distribution with one fewer degree of freedom than the country count. The QR calculation matches the original coefficient, interval and p-value without using the original exposure table, pair file or estimator.

## Main estimates

| Test | Economies | Pairs | Estimate | 95% interval |
|---|---:|---:|---:|---:|
| Reported completion | 122 | 1,027 | +1.470 | +0.809 to +2.131 |
| With country effects | 109 | 1,014 | +1.128 | +0.289 to +1.968 |
| Modelled completion, same dates | 122 | 1,027 | +0.868 | +0.482 to +1.254 |
| Modelled completion with country effects | 109 | 1,014 | +0.257 | −0.008 to +0.523 |
| Reported completion without requiring modelled coverage | 130 | 1,044 | +1.271 | +0.622 to +1.920 |
| Same identified education programme | 86 | 591 | +1.073 | +0.584 to +1.563 |
| Same programme with country effects | 68 | 573 | +1.107 | +0.429 to +1.785 |
| Same programme, low- and middle-income economies | 51 | 207 | +1.213 | +0.078 to +2.348 |
| Same programme, low- and middle-income economies, country effects | 33 | 189 | +0.885 | −1.036 to +2.807 |

The primary p-value is 0.0000232, with the original four-test Holm adjustment giving 0.0000773. The remaining diagnostic intervals are unadjusted. The modelled and reported completion series share underlying observations. The modelled result with country effects is imprecise and appreciably smaller.

## Survey composition

A programme match requires a common recognized UIS source category at both dates. The categories are DHS, MICS, EU-LFS, LFS and ECLAC. Pairs with two unspecified sources do not count as matches. A stricter comparison requires the same normalized source title after removing years, punctuation and survey coverage descriptions. The stricter estimate is +1.048 [0.583, 1.513] in 557 pairs, or +0.756 [−0.025, 1.537] with country effects. School survey programme-pair indicators give +1.413. The interaction between observed programme change and the unemployment slope is +0.305 [−1.107, 1.717].

The 102 DHS/MICS pairs alone give +1.592 [−0.567, 3.751]. Only nine have the full same-source labour histories. Labour-force surveys may contribute to both schooling and labour indicators. Excluding any LFS label and any paired schooling records identified as ILO harmonized survey estimates gives +1.875 [0.761, 2.990] in 399 pairs. This is a source-label restriction. It does not prove independent samples.

## Same-source labour-market data

Require a unique ILO source with youth unemployment observed in every year in the union of both exposure windows. Obtain this from ../youth-global/observed.csv.gz, where annual observations use age 15–24. Of 510 complete pairs, 428 come from high-income economies and 82 from 19 middle-income economies. No low-income economy meets this coverage rule.

| Common sample | Modelled unemployment | Reported unemployment |
|---|---:|---:|
| All 510 pairs | +0.397 | +0.410 |
| With country effects, 507 pairs | +1.294 | +1.310 |
| Same school programme, 360 pairs | +1.006 | +0.991 |
| Same school programme and normalized survey title, 353 pairs | +0.992 | +0.979 |

The observed estimate in the first row has a 95% interval of −0.926 to +1.746. The third row has an observed interval of +0.466 to +1.515. These comparisons indicate that source coverage explains much of the change in the coefficient when switching from modelled to observed youth unemployment. The two series are related because the ILO model can incorporate those survey data.

The age distinction is less certain. In the 353-pair stricter sample, adult unemployment also predicts completion, with an estimate of +2.420 [1.003, 3.836]. The youth coefficient with adult unemployment exposure and its change included is +0.336 [−0.994, 1.667]. Youth minus adult unemployment gives +1.340 [0.450, 2.230]. This difference has a different interpretation from the coefficient controlling both series. These tests cannot isolate a youth-specific mechanism.

## Timing and magnitude

Exposure histories overlap in 935 of the 1,027 primary pairs. The 92 disjoint pairs have a larger estimate, +2.893 [1.182, 4.603]. Only 33 disjoint pairs have unchanged school programmes, giving +0.755 [−5.630, 7.139]. The disjoint sample alone does not settle programme comparability.

On the same 918 pairs with all relevant dates available, nominal alignment gives +1.416 [0.733, 2.098]. Moving the entire exposure four years earlier gives +0.268, four years later +0.176 and using the survey year −0.257. The same-school-programme subset gives +1.110, −0.050, +0.320 and −0.172 respectively. On a 510-pair same-programme sample with six years of earlier and later exposure coverage, the estimates at nominal alignment and one and two years later are +0.925, +1.116 and +0.983. This supports a broad interval near the nominal final school years. It does not identify the exact year of a decision.

Capping reported changes at ±10 points retains the sample and gives +1.063 [0.605, 1.522]. Removing the 49 pairs outside those limits gives +0.592 [0.198, 0.985]. The analogous estimates in low- and middle-income economies are +1.013 and +0.371, with the latter interval spanning zero. Leaving out individual economies yields +1.285 to +1.636. These are sensitivity checks. Removing large outcome changes selects on the dependent variable and can attenuate estimates even when the underlying association is genuine.

## Reproduction

Use Python with pandas, NumPy and SciPy. Run rebuild.py, checks.py, timing_check.py, programmes.py and influence.py from this directory. They read only the aggregate inputs named above and write replication.csv, checks.csv, timing.csv, programmes.csv and influence.csv. The latter four scripts independently import rebuild.py. Reported uncertainty uses clustered country scores. Multiple comparisons and changing sample coverage warrant restraint in interpreting the secondary diagnostics.
