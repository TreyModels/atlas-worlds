# Did richer households pull ahead after poorer households gained ground?

### Dr. Trey Menefee · MASSMECH · Exploratory analysis

Between 2006 and 2016, the share of young people in poorer Nepalese households who had finished primary school rose from 48% to 81%. Among those in richer households, the share rose from 82% to 92%. In ten years the poorer group had closed almost 23 percentage points of the gap in primary completion.

If richer families responded by sending their children further through school, where would we expect to see it? I looked at young people aged 15–24 who had finished primary school. In richer households 86.65% of them had also finished lower secondary school in 2016. By 2022 that figure had risen to 91.73%. How much of this increase would have surprised us if we knew nothing about the earlier gains of poorer households?

I used the pace of expansion in the other 22 countries to estimate where the richer group in Nepal might have ended up, given its starting completion rates, the existing gap at lower secondary and the six years available. The estimate was 90.46%. The richer group finished 1.27 points above that figure. The poorer group finished 1.21 points above its own estimate.

**In 14 of the 16 countries where poorer households gained ground in primary completion, the richer group subsequently advanced at lower secondary.** In seven of the sixteen, it advanced further than the comparison with other countries suggested. In the seven countries without prior catch-up, the corresponding counts were six and three. Richer households also advanced where poorer households had gained no ground.

[All country comparisons](countries.md) · [Chart as PDF](competition.pdf) · [Same-age adult comparisons](rosters/notes.md) · [Independent checks](qc/QC.md)

![The rate at which poorer households gained ground at primary had little association with the richer group’s subsequent progress relative to the benchmark or relative to the poorer group.](competition.png)

## What I counted as catching up

In Madagascar, the primary completion gap closed 2.64 points from 2004 to 2009. Almost the entire change came from a fall of 2.48 points among the richer group. I credited the poorer group with its own gain of 0.16 points. In a country where the poorer group lost ground in absolute terms, I counted no catch-up even if the richer group lost more.

I began with 218 DHS survey years in 69 countries in the [April 2026 UNESCO World Inequality Database on Education](https://www.datocms-assets.com/41369/1779962350-wide_2026_apr_v2.csv). The Philippines suggested the question and remains [separate](discovery.csv). Of the other 68 countries, 23 had three or more usable surveys for the primary comparisons. In each country I chose the first, the last and the survey nearest the midpoint. The earlier interval measures catch-up. The later interval measures subsequent expansion. The intervals ranged from four to eleven years and from five to fourteen years respectively.

I gave the two lowest asset quintiles equal weight in the poorer group and the two highest equal weight in the richer group. For each group I divided its average lower-secondary completion rate by its average primary completion rate. For example, the 2016 figures for the richer group in Nepal were about 80 in a hundred and 92 in a hundred. The ratio gives the share who had finished lower secondary among those who had finished primary. Both measures refer to ages 15–24. The published denominators agree in every quintile used here and primary completion is always at least as common as lower-secondary completion.

This calculation represents a population with equally sized asset quintiles. It can differ from pooling all the people aged 15–24 in two quintiles, which need not contain equal numbers of young people. The surveys rank households by assets at interview. Young people in successive surveys can belong to overlapping birth cohorts, and many had finished school before the middle survey. We can order the surveys. We cannot date each family's decision or tell whether a child came from a household in the same asset group when the decision was made.

## How much faster?

I compared countries where poorer households closed a primary completion gap at different speeds. The table gives the estimated change at the next level associated with closing **ten more points of the earlier gap per decade**. Every entry is in percentage points per decade above or below the pace expected for that group. The last column subtracts the poorer group’s result from the richer group’s. Parentheses give approximate 95% intervals from refitting the comparison after omitting each country in turn.

| Later measure, 23 countries | Richer | Poorer | Richer minus poorer |
|---|---:|---:|---:|
| Lower secondary among primary completers, ages 15–24 | −0.30 (−5.47 to +4.87) | −0.48 (−5.62 to +4.65) | +0.18 (−3.37 to +3.73) |
| Lower secondary among all aged 15–24 | +2.00 (−2.14 to +6.13) | +1.68 (−3.33 to +6.70) | +0.31 (−5.11 to +5.73) |
| Upper secondary among all aged 20–29 | −3.41 (−17.38 to +10.55) | −0.27 (−5.41 to +4.88) | −3.15 (−15.68 to +9.39) |

The first two rows differ in who enters the denominator. A larger share of young people can complete lower secondary as primary completion rises, even if the share of primary completers who go further changes very little. The positive estimate for richer households among all 15–24 year olds also appears among poorer households. Once I restrict the comparison to primary completers, the two estimates are both close to zero. The uncertainty in the first row still allows an increase of nearly five points per decade among the richer group. An acceleration of that size remains a possibility.

The third row uses different ages for the two levels. I compared earlier changes in primary completion at 15–24 with later changes in upper-secondary completion at 20–29. It tells us considerably less about how far primary completers went.

At the next level, 21 countries had three observations for upper-secondary completion at 20–29 and at least two years of higher education at 25–29. **Only Colombia and Tajikistan recorded qualifying catch-up in upper secondary in the earlier interval.** In Colombia the richer group's later rate in higher education exceeded the estimate. In Tajikistan it fell short. The calculated slope for the richer group changes sign when a single country is removed. The comparison failed the minimum coverage rule, so I report [the observations](countries.md) without an inferential claim.

## Which alternatives fit?

In Sierra Leone, primary completion in the poorer group rose by 24.32 points from 2008 to 2013 and in the richer group by 12.15 points. By 2019, 72.31% of primary completers in the richer group had finished lower secondary, up from 70.05% but short of the expected 76.30%. A reader looking only at which group did better relative to expectations would find the richer group ahead. The poorer group had fallen further short. That is why I asked separately whether the richer group advanced unusually fast.

The main benchmark assumes that a country starting close to universal completion has less room to expand. For the richer group's lower-secondary completion among primary completers, it missed the final percentage by 5.59 points on average. Simply leaving the percentage unchanged missed by 8.60 points. Giving every country the average annual movement in log odds seen elsewhere missed by 5.26 points. Adding the initial primary rate and wealth gap helped little on this measure.

I repeated the main comparison under the [alternative rules](sensitivity.csv) recorded before estimation. The entries below give the richer group’s slope for lower secondary among primary completers, in the units of the first table unless indicated.

| What changed | Richer group |
|---|---:|
| Allow for time and saturation alone with a common annual change in log odds | −0.15 |
| Predict changes directly in points with starting rates and the existing gap | +1.19 |
| Include each group's earlier pace in the main benchmark | −0.85 |
| Use the poorer group's earlier gain alone, without any richer rate in the predictor | −1.41 |
| Keep the full signed change in the gap, including richer losses | +0.11 |
| Give no credit to intervals where the richer group's primary rate fell | −1.75 |
| Use all consecutive three-survey comparisons, averaging within country | +0.26 |
| Use raw interval totals, in points per ten points of catch-up | +0.16 |
| Ask whether earlier richer progress went with **later** primary catch-up | −2.87 |

The middle survey enters twice. For example, understating richer primary completion at that date can overstate catch-up and affect the denominator of the later comparison. Five countries had enough surveys to measure the two changes without sharing a survey. Using the simpler common pace benchmark, I estimated +2.95 points for the richer group and +6.53 for the poorer group. On the original dates in these same five countries the comparable richer estimate was +2.39. Where the dates are separate, the larger estimated gain belongs to the poorer group. Five countries leave little scope for separating a common expansion from a response to competition.

## The Philippines and the household surveys

A separate [analysis of published survey aggregates](rosters/notes.md) compares adults aged 25–34 and repeats the calculation at 30–39. These surveys let me ask about **any participation** in higher education among adults who had completed secondary school. Here the benchmark applies the poorer group's observed change in log odds to richer adults who started with an advantage. It asks whether that advantage increased within the country.

In the Philippines, among adults aged 25–34, the poorer group gained an estimated 3.04 points on the richer group in secondary completion between 1993 and 2008. The conservative survey interval for this earlier gain includes zero. From 2008 to 2022, continuation beyond secondary rose by 6.00 points per decade for the richer group and 4.77 for the poorer group. Their estimated difference was +1.22 points, with a pointwise survey interval from −2.68 to +5.13. The richer group did accelerate relative to its own earlier pace. The estimated acceleration of 4.26 points per decade had an interval from +0.12 to +8.40 before accounting for the other comparisons and −2.72 to +11.25 after adjustment. At ages 30–39 I found the same pattern of later gains without earlier catch-up.

One level earlier, the Philippine result went the other way. From 2008 to 2022, among primary completers aged 25–34, the poorer group gained 4.69 points per decade more in secondary completion than the richer group. The simultaneous interval ran from 0.33 to 9.04 points. About 90% of richer primary completers had already finished secondary school in 2008, compared with 48% in the poorer group.

The observation that motivated the question remains compatible with competition. In these comparisons I found no consistent tendency for richer households to advance faster than expected after poorer households gained on them. Families could compete over schools, courses, credentials or occupations without changing the level of schooling captured here. The survey measures would miss such a response.

## Methods and audit trail

The [plan](protocol.md), [poorer-gain diagnostic](supplement-plan.md) and [adult survey plan](rosters/protocol.md) precede these calculations. The questions arose from the earlier [country trajectories](https://github.com/TreyModels/atlas-worlds/tree/9a17b1be6e2ea1ff148b271985c33cefad666f7a/research/MASSMECH/dhs-wealth-transitions), [saturation model](https://github.com/TreyModels/atlas-worlds/tree/5b020314cd2421c8e35de69e8f9c406069557833/research/MASSMECH/dhs-saturation) and [relative odds comparison](https://github.com/TreyModels/atlas-worlds/tree/4d9b5258f63b4341ab882afd3c7f2b633f67944c/research/MASSMECH/dhs-advantage). I used previously examined surveys for this exploratory comparison. [Survey eligibility](wave_screen.csv) requires both rates and a count of at least 50 in every required cell. The [coverage table](coverage.csv) keeps countries with fewer than three eligible surveys. Missing cells remain empty.

**Catch-up.** Let L denote the rate at the earlier level and Y the outcome at the next level, both in percentage points. Let R and P denote richer and poorer groups. A and B are the first two selected dates. G is the richer minus poorer gap in L. I measure catch-up as

    K = max(0, min(G_A, L_P,B − L_P,A, G_A − G_B)).

This caps the poorer gain at the initial gap and the part of it that closed. The predictor x = K / (B − A) ranges from 0 to 2.434 in the primary comparisons. A one-unit change means ten more points per decade.

**Expected growth.** I used the same boundary transformation as in the earlier saturation study. For a percentage y, h(y) = logit(0.001 + 0.998 y / 100). For each group g in each country i I fitted the following equation by least squares on the other countries. The response interval starts at B and ends at C.

    [h(Y_g,C) − h(Y_g,B)] / (C − B)
        = a + b L_g,B / 100 + c (Y_R,B − Y_P,B) / 100 + error.

I multiplied the fitted annual rate by C − B, added h(Y_g,B), applied the inverse transformation and limited the predicted percentage to the interval from 0 to 100. I then regressed each group's excess, 10 × (observed final percentage − predicted final percentage) / (C − B), on x with an intercept. The difference uses the two excesses from the same country. The predictor itself was not residualized. The slope describes how much faster or slower the group advanced than its benchmark. The countries supply one observation each. Changing the final observations in the country under evaluation left its own predictions unchanged in all 588 checks. Four richer-group comparisons in the main conditional model had at least one predictor outside the training range. No richer-group predictions required bounding there.

The comparison uses other countries' later results, which might not have been available at the middle survey. It cannot serve as a forecast made at that date. Adjusting for the middle survey can absorb a response that has already occurred. A new public school system or an economic shock could change both groups’ rates. Neither the timing nor the controls distinguish these possibilities from competition.

**Uncertainty.** I removed one country at a time, refitted the remaining benchmarks from scratch and recomputed the slope. The jackknife variance is (n−1)/n times the sum of squared deviations of these slopes from their mean. The pointwise intervals use a t reference with n−1 degrees of freedom. They describe variation across countries under an independence approximation. Geographic dependence, survey error, overlapping age cohorts and selection into the available sample can alter that uncertainty. The WIDE cell counts do not recover the sampling design.

I planned eight two-sided comparisons, two for each outcome. They cover richer excess and richer minus poorer excess. The two with insufficient variation kept their places in Holm’s adjustment with a value of one and no reported test. None of the six estimable comparisons passed, even before adjustment. The adult survey analysis adjusts its 50 comparisons separately. Neither correction covers the earlier exploratory work.

**Methods consulted.** Hernán and Robins, [*Causal Inference: What If*](https://miguelhernan.org/whatifbook), §§7.3 and 7.6, informed the treatment of common causes and intermediate measurements. Huntington-Klein, [*The Effect*](https://theeffectbook.net/ch-FixedEffects.html), §§13.3.2 and 16.3.1, discusses uncertainty and observations that share a sampling unit. Hyndman and Athanasopoulos, [*Forecasting: Principles and Practice*](https://otexts.com/fpp3/accuracy.html), §5.8, motivate keeping test observations out of the benchmark. Thulin, [*Modern Statistics with R*](https://modernstatisticswithr.com/basicstatistics.html), §3.7.1, covers adjustment across several tests. The choice of catch-up rule and benchmark is mine.

## Reproduction

Only aggregate data enter the scripts. The supplied tables suffice for the new calculations. I used Python 3.10, NumPy 1.24.3, pandas 2.3.3, SciPy 1.15.3 and Matplotlib 3.10.9. In a working copy, check the original files before regenerating the graphics.

```sh
shasum -a 256 -c SHA256SUMS
python3 competition.py
python3 plot.py
python3 rosters/timing.py --out replay
```

[Summary](summary.csv) · [Country values and predictions](cases.csv) · [Benchmark accuracy](performance.csv) · [Country deletions](jackknife.csv) · [Alternative windows](other_cases.csv) · [Independent audit](qc/QC.md)

In the country files, A and B delimit the earlier-level change and S and C delimit the later-level outcome, including when the order is reversed. The letters l and y mark the two levels, r and p the richer and poorer groups. The fields rich and poor subtract expected from observed change, scaled per decade. The difference column subtracts poor from rich. The [inputs](inputs.csv) list the published quintile rates and counts that passed the screen. The [adult survey notes](rosters/notes.md) explain the other estimates.

To rebuild inputs from the April WIDE file and the earlier aggregate directory alongside this one in the repository, use the following commands. The [checksums](sources.sha256) identify the required versions.

```sh
python3 prepare.py /path/to/wide_apr2026.csv
python3 competition.py
python3 rosters/prepare.py ../dhs-wealth-transitions
python3 rosters/timing.py
python3 qc/counts.py /path/to/wide_apr2026.csv
python3 qc/qc.py
```
