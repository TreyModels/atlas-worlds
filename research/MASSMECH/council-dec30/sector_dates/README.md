# When schooling rose, did employment and output shift out of agriculture together?

In Bolivia, mean schooling among people aged 15–64 rose from 4.8 to 6.7 years between 1975 and 1985. The share of people working outside agriculture rose from 47.5% to 56.5%. What happened to the share of the economy they produced? Measured at 2005 prices, it fell by 2.7 percentage points. At the prices prevailing in each year it rose by 5.1 points.

The answer matters for any account of why families continued to educate their children. A ministry using the share of output produced outside agriculture as a measure of the jobs available there could get the direction of change wrong. And a count of people already working in a sector still leaves us without a count of vacancies for school leavers.

## How often did the choice of measure matter?

I compared the same ten years in the same system. The earlier [sequencing study](https://github.com/TreyModels/atlas-worlds/tree/bd782be4d15c834f054b1ecc650e54565f6b292f/research/records/2026-11-25-e6e8-sequencing) used a gain of one year of schooling and a shift of three percentage points in the composition of the economy. I kept both cutoffs. Here the boundary between agriculture and all other activities is the same for employment and output. I used value added at 2005 prices to measure output.

| Change over ten years in the share outside agriculture | Schooling rose by at least a year | Smaller gain or decline |
|---|---:|---:|
| Employment and output both rose by at least three points | 22 | 12 |
| Only employment did | 46 | 22 |
| Only output did | 3 | 2 |
| Neither did | 30 | 33 |
| Total intervals | 101 | 69 |
| Systems contributing intervals | 31 | 27 |

In 49 of the 101 intervals with a large schooling gain, changing the measure changed the classification. This occurred at least once in 24 of the 31 systems. In 30 intervals the two shares moved in opposite directions. In 29 of those 30, people working outside agriculture accounted for a growing share of employment and a shrinking share of output. In ten intervals in eight systems both shares moved by at least one point in opposite directions.

[See all 170 intervals in the figure (PDF)](sectors.pdf) · [Source numbers for each point](windows.csv)

![Changes in nonagricultural employment and value-added shares. The signs differ in 30 of 101 intervals with a large schooling gain and in 19 of 69 other intervals.](sectors.png)

A large gain in schooling accompanied 22 of 34 intervals when both economic shares cleared the cutoff, 46 of 68 when only employment did, three of five when only output did and 30 of 63 when neither did. This comparison cannot date a change in hiring relative to an individual’s decision to attend school. These estimates include students and others outside the workforce. Younger people replacing older people can raise the average.

## How much depended on the starting point and the counting rule?

Some economies had less than three points left to gain. Restricting the comparison to intervals with enough room on all three measures left disagreement in 47 of 88 intervals with large schooling gains and 23 of 46 other intervals. With alternate start dates, the figures were 31 of 62 and 12 of 40.

The 34 systems contribute five overlapping intervals apiece, beginning every fifth year from 1975 through 1995. Some systems contribute more intervals to one column than to the other. In the full sample, 48.5% of the intervals in the first column and 34.8% in the second gave different classifications. Giving equal weight to each contributing system within each column put those figures at 46.0% and 44.8%. The two columns still contain different mixes of countries. Dropping one system at a time put the pooled first-column estimate between 45.8% and 50.5%. These checks describe the available systems. The intervals overlap and the leave-one-out range measures sensitivity to individual systems.

## What explains a reversal?

Compare two ratios in Bolivia. From 1975 to 1985, the number of workers outside agriculture relative to the number in agriculture rose by about 44%. Over the same period, output per worker outside agriculture relative to output per worker in agriculture fell by about 44%. The second change more than offset the first. The two ratios multiply. Multiplying 1.44 by 0.56 gives about 0.81, a fall of about 19% in the ratio of output outside agriculture to agricultural output.

For each measure X, let R(X) be the total outside agriculture divided by the agricultural total. Then R(output) equals R(employment) times relative output per worker. The ratio of R(output at current prices) to R(output at 2005 prices) measures relative valuation. In Bolivia that last ratio rose enough to reverse the sign again. Across the 101 large-gain intervals, switching from constant to current prices changed the three-point classification of output 20 times. Employment and output at current prices disagreed 33 times. This accounting uses persons engaged, including people working for themselves. It cannot distinguish changes in hours, worker skills, machinery or the mix of industries.

## Sources and correction

The [generating script](https://github.com/TreyModels/atlas-worlds/blob/c1c6efbf4612884cca3617eb3ecf89e53b3e090f/research/records/2026-11-23-transition/scripts/transition.py#L60) reads the [15–64 series](https://ourworldindata.org/grapher/mean-years-of-schooling-long-run). The [archived metadata](https://github.com/TreyModels/atlas-worlds/blob/c1c6efbf4612884cca3617eb3ecf89e53b3e090f/research/records/2026-11-23-transition/data/owid_metadata/mean-years-of-schooling.metadata.json) correct a 25+ label in the [later Q2 script](https://github.com/TreyModels/atlas-worlds/blob/962136ec2c30b949fc2bb16e8e813c418803ec56/research/records/2026-11-24-next-tests/scripts/q2_adult_stock_placebo.py#L2). Both copies of the panel have the same SHA-256. This correction applies to this file. The combined series for both sexes uses the [Lee and Lee (2016) estimates](https://barrolee.github.io/BarroLeeDataSet/DataLeeLee.html) for all these dates. The projections from 2015 onward play no part. Estimated attainment excludes repeat years and pre-primary education. The seven five-year estimates need no further interpolation here.

The [Groningen 10-Sector Database, 2014 release](https://www.rug.nl/ggdc/structuralchange/previous-sector-database/10-sector-2014) covers persons engaged and value added at current and 2005 prices. See Timmer, M. P., de Vries, G. J., and de Vries, K. (2015), “Patterns of Structural Change in Developing Countries,” in J. Weiss and M. Tribe (eds.), *Routledge Handbook of Industry and Development*, pp. 65–83. Agriculture includes forestry and fishing. The totals come from the adjusted sector accounts and can differ from national accounts. Where the archive combines service categories we use the reported combined amount. All 714 sums agree with their totals within the specified tolerance. The [coverage file](coverage.csv) counts missing dates for each input. The 43 source codes include an alternate Nigerian series and former West Germany. We mapped MOR to MAR for Morocco.

## Reproduction

The [frozen plan](PLAN.md) has SHA-256 `9368db80cf43dda6068fbcc2dad82a8e860600707dddf28a9a0b99d8c4b9347e`. The older panels and published summaries were available before this follow-up. This comparison has no holdout sample.

Use the [pinned schooling panel](https://github.com/TreyModels/atlas-worlds/blob/c1c6efbf4612884cca3617eb3ecf89e53b3e090f/research/records/2026-11-23-transition/data/long_run_panel.csv) as `long_run_panel.csv` and save the [Groningen archive](https://www.rug.nl/ggdc/docs/10sd_jan15_2014.zip) as `ggdc_10sd_2014.zip` in the same input directory. The scripts check the input hashes. Run from this folder with Python 3, pandas and Matplotlib.

```sh
python3 -B support.py INPUT_DIRECTORY >support.txt
python3 -B compare.py INPUT_DIRECTORY >results.txt
python3 -B check.py INPUT_DIRECTORY >check.txt
python3 -B figure.py
```

In [levels](levels.csv) and [changes](windows.csv), e, q and v refer to employment, constant-price output and current-price output. Each share equals 100 times (total minus agriculture) divided by total. Suffix 0 gives the initial percentage, d gives the change and dlog the change in the natural log of R. The productivity and valuation columns report contributions in log units. In [all eight patterns](schooling_by_pattern.csv), the three digits record whether e, q and v rose at least three points, in that order. Read the codes as text to retain leading zeros. [Comparisons](comparisons.csv) list the measures in the order used for first and second. [System rows](by_system.csv) show empty denominators explicitly. [Independent check](check.txt) uses decimal arithmetic and recomputes the sector totals and identities.
