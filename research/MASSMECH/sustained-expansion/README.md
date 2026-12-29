# Does a school system keep expanding once the original stimulus ends?

MASSMECH · In Search of the Surplus Motor · 29 December 2026

A government pays for extra school places for four years. Twenty-five years after the extra money runs out, a larger share of children still go to school than would have gone without it. Has the expansion kept going?

In the reference upper-secondary simulation, 56.80 out of every 100 pupils enrolled in the last year of the grant. In the last five years of follow-up, the average was 55.60. The grant still made a difference of 5.22 pupils per hundred compared with the same system without it. Enrolment remained below the level reached in the fourth year.

The surplus motor proposes that families seeking a better living, employers looking for people they can hire and governments seeking more resources can each encourage the others to keep investing. The [simulation](simulation/README.md) asks what would have to happen for these responses to sustain an expansion. The [forecast comparison](countries/README.md) asks whether we can predict enrolment more accurately when we let measures of the three actors’ decisions interact. A [historical check](history/README.md) follows what happened in systems where spending or relative pay rose and then fell back.

[One-page figure](after-funding.pdf) · [All nine reference comparisons](simulation/enrolment.csv) · [Country forecasts and misses](countries/predictions.csv) · [Historical episodes](history/episodes.csv) · [Plans and timestamps](plans.json)

![Government grants left persistent enrolment differences in three simulated systems. Further growth depended on assumed responses and affordability. Models with the additional national measures had larger forecast errors in all three comparisons with a simpler baseline.](after-funding.png)

## What sustained the gain?

Panel A compares two simulations after the same temporary grant. In one I let families, firms and government continue to respond to the changes they had helped set in motion. In the other I switched off those responses in year five. Schools could still use existing places in either case. Over years 25–29, the upper-secondary difference from a system without the grant fell from 5.22 points with those responses to 0.18 without them. The chart labels the final year alone.

| Difference from a system without the extra public funding, in percentage points | Year 4 | Average in years 25–29 | Same average with responses off after year 4 |
|---|---:|---:|---:|
| Primary | 5.49 | 3.73 | 0.18 |
| Upper secondary | 5.55 | 5.22 | 0.18 |
| Tertiary | 5.49 | 4.62 | 0.18 |

In the nine reference comparisons I varied the school level and the initial source of demand or funding. In each case the treated system retained an advantage over its counterpart. In each case its own enrolment averaged less in years 25–29 than in year four. In the reference equations the family and employer interventions increase willingness to enrol by the same amount. The extra resources available to families make little difference when they can already afford to send their children. These two interventions therefore give identical reference paths.

Panel B shows how the answer changed across [324 combinations](simulation/counts.csv) of assumptions. Of the 87 that passed the test for further growth, 82 also passed when I removed random shocks. At the middle response strength all 18 successes occurred in systems that began with spare places. None of the 81 comparisons with a tight household budget passed. The equations let the same response reinforce a decline. Enrolment in the untreated system fell in 72 of the 87 successes. I therefore required an increase in the treated system itself.

The assumed responses determine how much of a small increase governments eventually replace. The [arithmetic](history/README.md) shows why a stronger response can make growth easier. I have no estimate of how many countries operate under any one of these conditions. The simulations omit a common trend in development so that such a trend cannot by itself produce the result.

## What could the international series predict?

For panel C I withheld countries and later years from estimation and asked how much the gross enrolment ratio would change in three years. The simpler forecast used the starting ratio and recent trend, the size of the relevant age group and income per resident, including changes in both. I then added household education funding, public expenditure, relative pay, the private share of enrolment and regional trends. Finally I let the first three measures interact.

| Level | Systems | Forecasts | Simple model | Additional measures separately | With interactions |
|---|---:|---:|---:|---:|---:|
| Primary | 34 | 157 | 4.15 | 4.65 | 4.50 |
| Upper secondary | 48 | 290 | 9.60 | 12.57 | 12.52 |
| Tertiary | 50 | 271 | 4.07 | 4.58 | 4.85 |

The last three columns give mean absolute error in percentage points, averaging first within each system. Adding the interactions helped a little at primary and upper secondary relative to adding the measures separately. All three adjusted intervals for this particular comparison included zero. The simpler model had smaller errors at every level. Allowing one missing actor measure and averaging over 30 draws from training records extended coverage to 101, 96 and 82 systems. The simpler model still led at all three levels. When I hid recorded values, the middle 90% of donor draws covered only 44% to 73% of them, depending on the measure and school level. The [paired comparisons](countries/paired.csv) include the reverse forecasts.

Household funding covers all education. Employee earnings describe people already in jobs. The spending figures for secondary education combine both levels, whereas the enrolment figures cover upper secondary. The data record neither employers’ minimum qualifications for the same vacancies over time nor families’ applications for places they could not obtain. A three-year forecast using these proxies tests a narrower proposition than a 25-year simulation of household, employer and government decisions.

## How much of this can we see over 25 years?

Among 15 tertiary systems with an initial enrolment gain and the requisite observations, 14 recorded a further gain five years after the spending increase. Spending had risen again above the reversal threshold in nine of the 14. Of the five with spending still at or below the threshold, four grew further. [Comparisons added after seeing the result](history/matches_summary.csv) found that continued expansion was also common elsewhere. Only one tertiary system had the necessary enrolment observations for a 25-year comparison after a spending reversal. There were three at primary and none at upper secondary.

The [DHS comparison](history/survey_counts.csv) illustrates another limit. In ten of eleven systems where the national primary ratio was flat or falling between surveys, a larger share of young people in both the poorer and richer groups had finished primary school. The two measures concern different cohorts. A slowing enrolment ratio can coincide with improvements in completion.

## Replication

The archived [simulation](simulation/PROTOCOL.md), [forecast](countries/PROTOCOL.md) and [historical](history/PROTOCOL.md) plans precede their respective calculations. These are timestamped project records. The archive had already been used for related studies. Withheld observations test the forecast rules within a previously studied, revised archive. The later checks are marked separately in each directory. No individual survey records were accessed for this exercise.

The release includes the scripts, aggregate inputs, misses, diagnostic tables and figure source. The [country methods](countries/METHODS.md) and [simulation methods](simulation/METHODS.md) describe definitions, timing, uncertainty and textbook sources. Use Python 3.10.2 with the versions in requirements.txt for the closest reproduction. From this directory run

```sh
shasum -a 256 -c SHA256SUMS
python3 -B replay.py
```

The replay works in a temporary directory. It recreates the tables from their inputs, checks the numerical CSV payloads against the release, verifies the fitted forecasts by a second method and rebuilds the figure. For an additional check, supply the path to [the earlier MASSMECH archive](https://github.com/TreyModels/atlas-worlds/tree/044048bbe62e997cee63d141e74f38cd0b70e4fd/research/MASSMECH) as the argument to replay.py. This also reconstructs the inputs from the archived public aggregates. A change in platform or numerical libraries can affect the last digits and thus a strict byte comparison.
