# Can saturation explain how education gaps changed in 33 countries?

The observed pattern does not require an explicit assumption of positional competition. The gap can narrow at primary and widen at upper secondary even if neither group responds to what the other group does. A simple model of expansion gets **91 of 99 directions** right in the 33 countries I examined. It gives all three directions correctly in 25 countries. It misses both countries where the gap narrowed in higher education.

The model gives richer and poorer people the same proportional change in their adjusted odds of reaching a level, starting from the inequality already observed there. That assumption does considerable work. The fact that participation cannot exceed 100% would also be consistent with several other models, some of which performed poorly. The comparison leaves open what produced the initial advantage of richer families and what led either group to stay in school longer.

## What saturation can do

Suppose 10% of a poorer group and 30% of a richer group have reached a particular level of education. Double both groups' odds of doing so. Their rates rise to 18% and 46%, respectively. The difference grows from 20 to 28 percentage points. Start instead at 70% and 90%. Doubling the odds raises participation to about 82% and 95%, and the gap falls from 20 to 12.4 points. The rule is identical in the two examples. The difference lies in how many people had already reached that level.

In the [original comparison](https://github.com/TreyModels/atlas-worlds/tree/9a17b1be6e2ea1ff148b271985c33cefad666f7a/research/MASSMECH/dhs-wealth-transitions), all six countries where the upper-secondary gap narrowed also recorded a narrowing at primary. The two countries where the higher education gap narrowed belonged to those six. Sorting countries at random into three independent sets had made this look unusual. The saturation model preserves a feature of the actual countries that random sorting discards. A country in which many people have completed upper secondary will generally also have widespread primary completion.

The main calculation starts from the two groups' initial rates. I give the model one more number for each country and stage, the average of the two groups' final rates. I find the common change in log odds that reproduces this average. The model then divides the gain between the two groups. It would predict exactly the same gap if I exchanged their final rates. It uses the observed scale of expansion, so its 91 correct directions are a retrospective fit.

For this model, a positive gap grows as the two groups' average moves closer to 50% and shrinks as it moves away. This simple rule gives the same direction as the full calculation in **all 99 cases**. The [algebra and independent checks](QC.md) show why. Thus the direction alone tells us little about whether one group sought more education to stay ahead of the other.

[Download the figure](saturation.pdf) · [Read the 33 country comparisons](countries.md)

![Observed and modelled changes in wealth gaps at three levels of schooling](saturation.png)

## How close did the model come?

I used the same surveys and dates within each country as before. The measures are primary completion at ages 15–24, upper-secondary completion at 20–29 and at least two completed years of higher education at 25–29. Different age groups appear in each comparison. The higher education measure does not require a degree.

| Which gaps narrowed? | Observed | Common shift fitted to expansion | Growth from the other 32 countries | Fixed annual growth in log odds |
|---|---:|---:|---:|---:|
| None | 10 | 12 | 11 | 12 |
| Primary only | 17 | 14 | 19 | 18 |
| Primary and upper secondary | 4 | 6 | 3 | 3 |
| All three | 2 | 0 | 0 | 0 |
| Upper secondary only | 0 | 1 | 0 | 0 |

The fitted model expects narrowing in 20 countries at primary, seven at upper secondary and none in higher education. The observed counts were 23, six and two. Jordan is the one country where the model predicts narrowing at upper secondary without narrowing at primary. In fact, the Jordanian gaps widened at all three levels.

The high overall score conceals a problem. Always predicting that the higher education gap widened gets 31 of 33 cases right. The fitted model does exactly that. The gains in accuracy over the most common direction at each stage came at primary (30 correct versus 23) and upper secondary (30 versus 27).

| Model or rule | Correct direction out of 99 | All three correct out of 33 | Mean absolute error in percentage points |
|---|---:|---:|---:|
| Common logit shift, fitted to the two-group average | 91 | 25 | 3.76 |
| Common probit shift, fitted to the same average | 91 | 25 | 3.47 |
| Common logit shift applied to four quintiles separately | 91 | 25 | 3.56 |
| Equal percentage-point changes until a boundary | 12 | 0 | 9.84 |
| Equal fraction of remaining room to expand | 31 | 2 | 10.96 |
| Logit shift observed in the national rate | 90 | 25 | 4.07 |
| Logit shift observed only in the middle quintile | 85 | 23 | 11.62 |
| Median annual logit shift in the other 32 countries | 87 | 24 | 6.59 |
| Fixed +0.05 in log odds per year | 86 | 23 | 6.71 |
| Predict widening below a starting midpoint of 50%, narrowing above | 86 | 23 | Direction only |
| Most common direction at that stage in the other 32 countries | 81 | 17 | Direction only |
| Median annual gap change in the other 32 countries | 81 | 17 | 7.25 |
| Unchanged gap | 0 | 0 | 10.69 |

The equal-additions rule left 87 gaps unchanged. The equal-fraction rule narrowed every gap. In the five cases where the two-group average fell, this rule removed the same fraction of participants from both groups. Neither rule produced the observed mix of widening and narrowing. The success of the logistic and probit calculations depends on how an increase in opportunity translates into a change in participation at different starting rates.

The national rate draws on the people whose outcomes I am trying to explain. The middle quintile excludes both groups. Using only its growth to set the common shift gets most directions right, but the mean error in the size of the change exceeds the error from assuming no change. For the other-country comparison I withheld each country's final rates in turn. It reproduced the ordering without a single exception, yet it identified only two of the six upper-secondary narrowings and neither higher education narrowing. The fixed annual shift also reproduced the ordering. These exercises show why a model can get the sequence right and still tell us little about which countries will depart from it.

## Where it missed

At primary the model predicted widening in Côte d’Ivoire, Madagascar and Senegal, where the gap narrowed. At upper secondary it predicted widening in Bolivia and narrowing in Jordan and Kenya. In higher education it predicted widening in Egypt and Tajikistan. These eight countries account for all eight missed directions.

A correct direction can still conceal a large error. In Jordan from 2007 to 2023, the share completing two years of higher education rose from 51.2% to 73.2% in the richer group and from 19.2% to 19.6% in the poorer group. The gap widened by 21.6 points. The model expected 3.3 points. At primary in Nigeria the poorer group's completion rate fell while the richer group's rose. The model predicted less than one point of widening against an observed 18.0.

Of 70 observed changes of at least five percentage points, the fitted model got the sign right in 68. It also predicted a change of at least five points in the correct direction in 64. These [size checks](thresholds.csv) help distinguish near ties from larger movements. A small change could switch signs under survey noise. The published data provide no design-based standard errors for these contrasts.

## How much confidence should we place in the fit?

I resampled the 33 countries 20,000 times, keeping each country's three observations together and pairing the models within each draw. The fitted model's advantage over the most common direction was 10.1 percentage points in accuracy. The middle 95% of resampled differences ran from +2.0 to +17.2 points. The advantage using only growth in the other countries was 6.1 points [−1.0, +13.1]. The fixed annual shift gained 5.1 points [−2.0, +12.1]. The [resampling table](resampling.csv) holds each prediction fixed and changes the representation of the countries. These ranges do not include survey sampling error, uncertainty from refitting or country selection.

I knew the pattern before [fixing the modelling rules](protocol.md). Neither the choice of a saturation model nor the country sample was independent of earlier results. The comparison establishes that a model with no explicit positional response can produce the broad ordering. It cannot establish why schooling expanded. Competition over credentials may already have shaped the starting rates or the expansion the fitted model takes as given. The remaining errors could reflect changes in relative advantage, provision, policy, measurement or the composition of the two groups. They cannot identify competition on their own.

## Data and replication

The [April 2026 UNESCO WIDE public file](https://www.datocms-assets.com/41369/1779962350-wide_2026_apr_v2.csv) supplies the DHS estimates. The poorer rate is the simple mean of asset quintiles one and two. The richer rate is the mean of four and five. The gap subtracts the poorer rate from the richer one. Their midpoint gives both groups equal weight and excludes the middle quintile. Every input used here has a published count of at least 50. The Philippines, where the original question arose, remains outside the sample. No individual records were used.

The main calculation transforms a rate p on the unit interval to log odds after replacing p by 0.001 + 0.998p. I reverse that adjustment after adding the common shift. It permits finite log odds for the 11 poorer-group starting rates of zero. Varying the adjustment to 0.0001 or 0.005 gave the same sign counts. [Removing those 11 comparisons](interior.csv) left 80 correct directions out of 88. The [model scores](score.csv), [pattern counts](patterns.csv), [country directions](country_patterns.csv) and [all predictions and errors](predictions.csv) include the alternatives. The error column subtracts the observed change from the modelled one. In the pattern counts, W means no narrowing, including a tie. Direction scores distinguish a tie from widening.

To reproduce the results from [inputs.csv](inputs.csv), run the commands below in a working copy. Python 3.10, NumPy 1.24.3, pandas 2.3.3, SciPy 1.15.3 and Matplotlib 3.10.9 were used.

```sh
shasum -a 256 -c SHA256SUMS
python3 model.py
python3 plot.py
```

The source rebuild and independent audit use the [previous comparison](https://github.com/TreyModels/atlas-worlds/tree/9a17b1be6e2ea1ff148b271985c33cefad666f7a/research/MASSMECH/dhs-wealth-transitions) and the public WIDE file. [Source hashes](sources.sha256) identify the versions. In the repository they run from this directory as follows.

```sh
python3 prepare.py /path/to/wide_apr2026.csv ../dhs-wealth-transitions
python3 model.py
python3 qc.py ../dhs-wealth-transitions/wide/cells.csv /path/to/wide_apr2026.csv
```
