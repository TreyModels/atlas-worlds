# What happened to the advantage of richer families as schooling expanded?

### Dr. Trey Menefee · MASSMECH · Exploratory analysis

In Nepal in 2006, about two in every hundred young adults in poorer households had finished upper secondary school, compared with twenty in every hundred in richer households. By 2022 the two figures were fifteen and fifty-four. A much larger share of the poorer group finished school, and the richer group gained more than twice as many percentage points.

Consider the odds of finishing school. In 2006, for every two people in the poorer group who had finished, about 98 had not finished. In the richer group the corresponding numbers were twenty and eighty. Dividing the odds for the richer group by those for the poorer group gives an odds ratio of 12.34, using the unrounded survey percentages. By 2022 the ratio had fallen to 6.45. Over the same years the difference between the two completion rates grew from 18.22 to 38.38 percentage points.

| Upper-secondary completion in Nepal, ages 20–29 | 2006 | 2022 |
|---|---:|---:|
| Average of the two poorest asset quintiles | 2.015% | 15.145% |
| Average of the two richest asset quintiles | 20.235% | 53.525% |
| Difference in percentage points | 18.22 | 38.38 |
| Richer group’s odds divided by poorer group’s odds | 12.34 | 6.45 |

I found the same combination in **19 of the 26 countries where the point gap widened** and both odds ratios could be calculated. In all 19, fewer than five in a hundred of the poorer group had finished upper secondary at the start. In Jordan, where 38 in a hundred had, the poorer group’s completion rate hardly moved between 2007 and 2023. The richer group’s rate rose from 70% to 82%. Its advantage grew on both measures.

[Country table for all three levels](countries.md) · [Download the chart](advantage.pdf) · [Survey decomposition](rosters/notes.md) · [Independent checks](qc/QC.md)

![Countries grouped by the starting upper-secondary completion rate in the poorer group. In 10 of 12 below 1%, 9 of 11 from 1% to below 5%, and none of nine starting at 5% or more, the point gap widened while the odds ratio fell.](advantage.png)

## What the earlier model got right

I had asked whether richer families had to respond to the gains of poorer families for the gap to narrow at primary and widen at a higher level. In an [earlier calculation](https://github.com/TreyModels/atlas-worlds/tree/5b020314cd2421c8e35de69e8f9c406069557833/research/MASSMECH/dhs-saturation), I gave each group the same increase or decrease in log odds, just enough to reproduce the observed average of the two final rates. The calculation reproduced the direction of the change in the point gap in 91 of 99 comparisons. A simple rule based on whether the average moved closer to 50% gave the same directions. The calculation used the final average, so it could say little about how far schooling would expand.

That model held the richer group’s relative advantage fixed on the scale it used. How well did that assumption describe the observations? In Nepal the model got the direction right and added 29.52 points to the gap. The actual increase fell short of that figure by 9.36 points. Once the final average is given, a smaller gap than the model implies also means a smaller relative advantage. This follows because the richer rate goes down and the poorer rate goes up as the gap closes around a fixed average. The two checks use the same information.

## How often did the relative advantage fall?

I compared the first and last eligible surveys in the same 33 countries. Each country contributes one comparison per level over the same dates, five to twenty years apart. Because the age bands differ, the primary completion of those aged 15–24 cannot tell us how many of today’s 25–29 year olds finished primary school before going on to higher education.

| Measure | Lower odds ratio | Wider point gap and lower odds ratio / wider point gap | Typical final odds ratio as a multiple of its initial value | 95% country resampling range | Adjusted p |
|---|---:|---:|---:|---:|---:|
| Primary completed, ages 15–24 | 15/33 | 3/10 | 1.02 | 0.83–1.12 | .728 |
| Upper secondary completed, ages 20–29 | 24/32 | 19/26 | 0.65 | 0.59–0.87 | .021 |
| Two years of higher education completed, ages 25–29 | 16/23 | 14/21 | 0.58 | 0.34–0.95 | .186 |

Each row counts only countries with finite odds ratios at both dates. The typical multiple is the exponential of the median change in log odds ratios. Dividing each change by its survey interval and expressing the rates of change over ten years gives multiples of 1.02, 0.73 and 0.64 respectively. The ten-year figures standardize the units without indicating how much changed in any particular intervening year.

Upper secondary is the one level where the signs depart from an even split after adjusting for three tests. At primary, where twenty-three point gaps narrowed, the relative advantage rose in eleven of those twenty-three. At the higher level we lack a finite comparison in ten countries. Taking all ten as unknown leaves the number of declines anywhere from 16 to 26 out of 33. The corresponding bounds at upper secondary are 24 and 25. Niger accounts for the one missing comparison there.

## How much depends on starting near zero?

At upper secondary, the initial completion rate for the poorer group was below 1% in 13 countries, including Niger. Raising a rate from a fraction of one percent to several percent can multiply the odds many times over. Few additional people per hundred need to finish for this to happen.

| Upper secondary, by starting rate in the poorer group | Countries with finite odds | Lower odds ratio | Typical multiple | Wider point gap and lower odds ratio / wider point gap |
|---|---:|---:|---:|---:|
| All starting rates | 32 | 24 | 0.65 | 19/26 |
| At least 1% | 20 | 13 | 0.76 | 9/15 |
| At least 5% | 9 | 4 | 1.04 | 0/4 |

The last row changes the countries as well as the range of starting rates. It gives little reason to expect the result to travel to systems where poorer families already had wider access. Five percent was one of two sensitivity checks chosen before this calculation. There is no reason here to think that reaching it changes what families do.

The choice of scale also matters. In 27 of the 32 comparisons the richer group’s completion rate fell relative to the poorer group’s rate. In 29 the poorer group’s **noncompletion** rate rose relative to the richer group’s noncompletion rate. Both can occur as schooling expands. Multiplying these two ratios gives the odds ratio. Changing the scale to a normal quantile, or probit, gave sixteen decreases and sixteen increases in the distance between groups. Comparing the richest fifth with the poorest fifth on the original odds scale gave 21 decreases in 32 countries.

The earlier model adjusted each proportion slightly to accommodate zeros. Applying exactly that adjustment to the observations gives 24 declines at upper secondary in all 33 countries, including Niger, and 23 in the 32 with finite raw odds. On the model’s own scale, six of the 33 final odds ratios were between 0.80 and 1.25 times the starting value. The corresponding counts using raw odds were 19 of 33 at primary, 6 of 32 at upper secondary and 3 of 23 in higher education. I chose that range to illustrate how much the ratios moved. I have no basis for treating differences inside it as immaterial.

I also dropped the first survey in the 21 countries with at least three suitable surveys. Sixteen upper-secondary odds ratios fell over the original interval and fourteen fell over the shorter one. The correlation between the initial log odds advantage and its subsequent change was −0.71 in the 32 finite comparisons. A measurement error that inflates the starting value also makes the measured change smaller. Replacing the starting value by the average of both dates reduced the correlation to −0.45. Neither exercise separates measurement error from genuine differences in the rate of change.

## What happened among adults who finished the previous level?

The Philippine surveys allow a comparison that the preceding table cannot make. Among adults aged 25–34 the gap in secondary completion narrowed by 11.10 points between 1993 and 2022. The gap in reaching higher education widened by 7.67 points. Did richer secondary graduates become more likely, relative to poorer graduates, to continue?

Among secondary graduates the richer group’s lead grew an estimated 4.70 points, with a survey interval from −1.06 to +10.46. Suppose the same additional share of graduates in each group continued. The group with more secondary graduates would still send more people per hundred adults to higher education. The [four-part calculation](rosters/notes.md) assigns 4.29 points of the overall widening to the increase in average progression where secondary completion was already unequal. A further 2.87 points depend on the estimated increase in the progression gap itself. Its interval runs from −0.65 to +6.39. Two changes in who finished secondary school accounted for the remaining half point, with contributions of −5.95 and +6.45 points before allowing for rounding.

Indonesia provides the other usable higher-education comparison. From 2007 to 2017 the overall gap grew 8.11 points, while the estimated gap among graduates narrowed 2.04 points (−6.22 to +2.13). Starting with the geographically more limited 2002–03 survey reverses that last estimate. Cambodia and Vietnam lack adequate coverage for this comparison. These survey calculations use the same age group at successive levels and count **any** higher education. The 33-country comparison requires two years. The Philippines suggested the original question and remains outside those 33 countries.

The wider point gap can arise while the poorer group is gaining proportionately faster and while earlier differences in completion still limit the numbers who can go on. We do not need to assume that richer households responded to poorer households to account for that pattern. A single fixed relative advantage also misses substantial changes in the observed odds. These surveys tell us little about how a family would have changed its plans had other families made different choices.

## Methods and replication

The [analysis plan](protocol.md) and [roster plan](rosters/protocol.md) were recorded before the new calculations, after the earlier results were known. This is exploratory work on previously examined data. The [April 2026 UNESCO World Inequality Database on Education file](https://www.datocms-assets.com/41369/1779962350-wide_2026_apr_v2.csv) supplies published Demographic and Health Survey (DHS) estimates from 2003 through 2024. The [prior release](https://github.com/TreyModels/atlas-worlds/tree/9a17b1be6e2ea1ff148b271985c33cefad666f7a/research/MASSMECH/dhs-wealth-transitions) documents survey selection. I required at least 50 observations in each of the four quintile cells per stage and survey. I gave each of the two quintiles in a group equal weight. Their average can differ from a pooled percentage for the age group. Household assets at interview may reflect an adult’s own schooling.

For proportions T and B in the richer and poorer groups, the log odds advantage D equals log(T/B) + log((1−B)/(1−T)). I subtract D at the start from D at the end. A reported zero has no finite log odds. The [individual comparisons](changes.csv) give the direction implied by taking each zero literally in a separate column. Every boundary case would count as a decline under that convention. The primary estimates leave those cases out. The prior model used 0.001 + 0.998p in place of each proportion p. At all 99 endpoints the sign of the change on that scale agrees with the sign of the observed gap less the modelled gap.

With no ties in any of the three comparisons, the two-sided sign tests compare the observed number of declines with the binomial distribution for independent country signs, each equally likely to be positive or negative. The unadjusted upper-secondary probability was .007. I used Holm’s adjustment across the three levels. The reference distribution makes no allowance for common shocks, selection into the sample or the earlier specification search. It tests a balance of measured directions. It cannot determine whether each individual country departed from constant odds.

For the ranges I drew 33 countries with replacement 20,000 times, keeping all of each country’s observations together and using the available pairs for each comparison. The ranges show the middle 95% of resampled medians. They describe sensitivity to the country mix. They exclude survey sampling errors and are pointwise, which helps explain why the higher-education range can exclude 1 while the adjusted sign test remains inconclusive. [Bootstrap results](bootstrap.csv) give the annual contrasts for the same countries, including 32 upper-secondary versus primary and 23 higher versus upper-secondary observations. Twenty batches give an approximate check on simulation error at each endpoint.

The separate [household survey calculations](rosters/notes.md) use survey weights, strata and clusters, and keep the covariance among estimates from each survey. A local script aggregated authorized DHS files under the earlier suppression rules. The package includes 28 aggregate covariance matrices. No household or person records or identifiers are included. The published aggregates suffice to replay every new estimate. The four-country survey adjustment covers 144 quantities separately from the three WIDE sign tests. The intervals given for individual country estimates in this note use the survey design, with pointwise 95% coverage under the sampling assumptions.

I drew on Huntington-Klein, [*The Effect*](https://theeffectbook.net/ch-FixedEffects.html), §§16.2 and 16.3.1, for the distinction between country levels and within-country changes and for dependence within countries. Thulin, [*Modern Statistics with R*](https://modernstatisticswithr.com/basicstatistics.html), 2nd ed., §§3.6.7, 3.7.1 and 3.10.1, covers resampling, multiplicity and reporting. Saltelli and colleagues, *Global Sensitivity Analysis: The Primer*, §1.2.1, p. 24, distinguish local and global sensitivity. The [scale and support checks](sensitivity.csv) are limited comparisons of specified choices. They do not allocate variance across independent inputs.

### Reproduce the estimates

I used Python 3.10, NumPy 1.24.3, pandas 2.3.3, SciPy 1.15.3 and Matplotlib 3.10.9. From this directory, run the following commands on a working copy. Check the supplied files before regenerating the graphics, whose bytes can vary across platforms.

```sh
shasum -a 256 -c SHA256SUMS
python3 advantage.py
python3 plot.py
python3 rosters/decompose.py --out replay
```

[Summary counts](summary.csv), [joint counts](joint.csv), [alternative start dates](later_start.csv) and [measurement checks](baseline.csv) use [endpoints](inputs.csv), [intervening waves](waves.csv) and [prior predictions](prior_predictions.csv). The [audit](qc/QC.md) rebuilds the results independently. In the repository, where both earlier releases sit alongside this one, run the following to rebuild the aggregate inputs and verify all comparisons against [source hashes](sources.sha256).

```sh
python3 prepare.py
python3 advantage.py
python3 rosters/decompose.py --prior ../dhs-wealth-transitions --out replay
python3 qc/qc.py
```
