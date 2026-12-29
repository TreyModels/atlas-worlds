# Why did the gap widen in higher education?

In the Philippines in 1993, about 25 of every 100 adults aged 25–34 in the two poorest fifths of households had completed secondary school. Eight of the hundred had gone further. By 2022, 48 had completed secondary school and 18 had gone further. In the two richest fifths, the number going further increased from 53 to 71 per hundred. The poorer group more than doubled its participation in higher education. The richer group gained nearly eight percentage points more.

Did the advantage of the richer group grow once both groups had finished secondary school? In 1993, 67% of secondary graduates in the richer group and 32% in the poorer group had continued. In 2022 the corresponding figures were 78% and 38%. The estimated increase in the gap among graduates was 4.70 percentage points. The 95% interval runs from a narrowing of 1.06 points to a widening of 10.46. The increase of 7.67 points among all adults of this age is more precisely estimated (3.67 to 11.66).

Consider what happens when more people in both groups finish school and the richer graduates already go on to higher education at about twice the rate of the poorer graduates. Even identical increases in the number finishing school per hundred adults would then send more of the richer group on to higher education. The same arithmetic works in the other direction. An identical rise in the percentage of graduates continuing would benefit more people in the group that already had more graduates.

## How much did each change contribute?

The table divides the change in the gap in higher participation among all Filipinos aged 25–34 in the two groups. Positive numbers widen the gap. The terms use the average of the two survey dates to weight a change. Within each date I give the two groups equal weight when I calculate their mean.

| What changed between 1993 and 2022 | Contribution in percentage points | Pointwise 95% interval |
|---|---:|---:|
| Poorer adults gained on richer adults in finishing secondary school | −5.95 | −7.82 to −4.07 |
| More adults finished secondary school on average, and richer graduates continued more often | +6.45 | +5.61 to +7.30 |
| More graduates continued on average, and the richer group had more graduates | +4.29 | +2.90 to +5.68 |
| The advantage of richer graduates in continuing increased in the point estimates | +2.87 | −0.65 to +6.39 |
| Total change in the gap in higher education | +7.67 | +3.67 to +11.66 |

The first two rows sum to +0.51 points before rounding. That small number in the earlier two-part calculation concealed two large movements in opposite directions. The other two rows sum to +7.16. Of that contribution, 4.29 points arose because the average share continuing increased where the shares finishing secondary school were already unequal. The remaining 2.87 points depend on whether the advantage among graduates itself grew. The data are consistent with a small decline or a substantial increase in that advantage.

Indonesia gives a particularly clear illustration. From 2007 to 2017 the gap in higher education grew 8.11 points (5.56 to 10.65). Among secondary graduates the gap may even have narrowed (−2.04 points, interval −6.22 to +2.13). Starting in 2002–03, when the geographic coverage was more limited, gives a 12.08-point widening overall (9.58 to 14.59) and an estimated 2.69-point widening among graduates (−2.25 to +7.64). The date changes which group appears to have gained among graduates. Neither comparison locates that change precisely. At ages 30–39, the overall gap widened 8.64 points in Indonesia from 2002–03 and 8.90 in the Philippines from 1993.

## One level earlier

For the next table the first column compares the top and bottom two asset quintiles in completing primary education. The second restricts the comparison to those who completed at least primary education and asks what share completed secondary school. The third gives the secondary completion gap among all adults aged 25–34. All entries are changes in gaps in percentage points. A positive number indicates that the richer group gained more.

| Country and survey dates | Primary completion | Secondary completion among primary completers | Secondary completion overall |
|---|---:|---:|---:|
| Cambodia, 2010 to 2021–22 | −10.75 | +3.11 | +9.46 |
| Indonesia, 2002–03 to 2017 | −8.71 | +3.59 | +4.95 |
| Philippines, 1993 to 2022 | −10.44 | −12.22 | −11.10 |
| Vietnam, 1997 to 2002 | +2.28 | +10.66 | +9.53 |

In the Philippines, poorer adults gained at both stages. In Cambodia they gained in primary completion and fell further behind in secondary completion. Both countries' changes in the first and last columns survive the adjustment for multiple tests. Indonesia’s widening secondary gap and both of Vietnam’s overall changes fall short after adjustment. In the middle column, the narrowing in the Philippines and the widening in Vietnam survive Holm’s adjustment. Vietnam's estimate among primary completers has a pointwise interval of 4.58 to 16.75 and a Holm-adjusted p-value of .0445. Its more conservative simultaneous interval includes zero. Vietnam covers only five years and many birth years occur in both samples.

The two higher-education comparisons are the only ones with adequate survey coverage at that level. Cambodia has reportable cumulative gaps at ages 25–34 in 2014 and 2021–22, but its 2014 conditional estimate failed the earlier sample screen. The other Cambodian age range and both Vietnamese age ranges lack a valid pair of dates for the cumulative comparison. The screen remains in force even when two released percentages could be divided to approximate an omitted share.

## What the calculations measure

The Demographic and Health Surveys (DHS) rank households by assets at interview. The surveys do not establish the relative wealth of these same adults’ families when they were pupils. They also do not follow the same people between interviews. Here 'continued' means reported attainment above the earlier threshold in the same survey. It tells us neither when someone enrolled nor whether they completed a degree. A change in who finishes school changes who enters the comparison among graduates.

For each group at each date let p denote the fraction completing the earlier level and q the fraction of those completers reaching the next threshold. Their product y is the fraction reaching the next threshold among all eligible adults. Let G denote richer minus poorer and M the unweighted mean of the two group proportions. Then Gy = Gp × Mq + Gq × Mp. For either product the exact change equals the change in one factor times the midpoint of the other, plus the reverse. This gives the four signed contributions. Averaging the two orders of substitution gives the same split. Across the 16 comparisons, neither order reversed the sign of either broad contribution. Substitution here allocates a difference algebraically. It does not simulate a school reform.

The earlier release gave separate survey errors for the rates. Those errors alone cannot recover their joint uncertainty. For each reported comparison I retained the four proportions p and q in the richer and poorer groups, and their 4 by 4 covariance matrix. For each proportion I summed the weighted deviations from that proportion within each survey cluster and divided by the eligible group’s total weight. Every sampled cluster enters the calculation, including those with no eligible people. I recovered the covariance of any two such score vectors a and b as [V(a+b) − V(a−b)]/4, using the same within-stratum variance calculation as the prior survey analysis. The score of pq equals q times the score of p plus p times the score of q. Both the rates and the standard errors for the resulting gaps agree with the earlier release.

The calculation treats the surveys at the two dates as independent and retains the full covariance within each survey. For a vector f of the nine quantities, J is its derivative with respect to the eight group proportions at the two dates. The approximate joint covariance is JΣJᵀ. The code uses complex-step derivatives checked against central differences. Intervals use the smaller of the two survey design degrees of freedom. All reported intervals in the prose and tables are pointwise unless identified as simultaneous. The adjustment covers 144 reported quantities across 12 main comparisons and four alternative Indonesian comparisons. Those include related and repeated estimates. The Holm p-values and the wider Bonferroni intervals each control family-wise error at 5% under the stated sampling approximation. Neither procedure accounts for the earlier exploratory search.

## Methods consulted

Huntington-Klein, *The Effect*, §§10.1 and 13.3.2, guided the choice to define who enters each denominator and to retain dependence within survey clusters. Saltelli and colleagues, *Global Sensitivity Analysis: The Primer*, §1.3, p. 54, and *Sensitivity Analysis in Practice*, §5.10, p. 145, discuss dependence among inputs. I kept correlated quantities together and distinguished accounting for a change from allocating variance. Thulin, *Modern Statistics with R*, second edition, §3.7.1, discusses family-wise error and Holm’s adjustment. The product identities above follow directly from the algebra. The survey variance code extends the earlier DHS estimator.

## Reproduction

With Python 3, NumPy, pandas and SciPy, run `python3 decompose.py --out replay` here. The public inputs are `windows.csv` and `covariance.csv`. Rates in the latter are fractions. Its upper-triangle entries cov_ij use the order p_top, q_top, p_bottom, q_bottom and are in squared fractions. For the cross-check against the earlier release, add `--prior PATH` pointing to the original `research/MASSMECH/dhs-wealth-transitions` directory. This option adds the earlier-release error column to `checks.csv`. All estimates and intervals replay without access to restricted surveys.

The optional command `python3 build_covariance.py PATH ARCHIVE --out rebuilt` reproduces the matrix inputs for an authorized holder of the original DHS archive, using the earlier `surveys.py` and its original dependencies including pyreadstat. PATH is the earlier release directory. ARCHIVE follows the country and survey folders specified there. The program checks the earlier file hashes against `source.sha256` and the source survey hashes against the earlier manifest. Run `python3 decompose.py --base rebuilt --prior PATH --out replay` to use those rebuilt inputs.

The files `changes.csv` and `components.csv` give signed estimates, standard errors, pointwise limits (lo, hi), raw and Holm-adjusted p-values (p, holm) and simultaneous limits (sim_lo, sim_hi). The estimates and errors are in percentage points. The suffixes gap_term and mean_term identify which factor changed. The file `orders.csv` reports the two orders of substitution, `checks.csv` verifies the arithmetic, and `exclusions.csv` retains all omitted country and age comparisons.
