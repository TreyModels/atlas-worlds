# Independent checks of the timing comparison

The surveys at A, B and C describe people of the same ages at different dates. They do not follow families. A gain among poorer households between A and B can coincide with more places for everyone. For this reason I compared subsequent gains among richer households both with the estimated pace in comparable systems and with the corresponding deviations among poorer households.

## Denominators

In 127 country-years outside the Philippines, WIDE reported at least 50 observations per quintile in Q1, Q2, Q4 and Q5 for both primary and lower secondary completion at ages 15–24. Counts agreed within every quintile. Rates, nesting and timing must also qualify. For each wealth group the conditional measure divides the mean of the two lower secondary rates by the mean of the two primary rates. This gives the two quintiles equal weight in the original population. It gives more weight among primary completers to the quintile where more finished primary. Equality of counts alone cannot verify who responded to each item. Comparisons across different age bands use cumulative rates.

## What sharing the middle survey can do

Suppose the richer group at B has primary completion rate *p* and lower secondary completion rate *y*, both expressed as fractions. Everyone who finished lower secondary finished primary. In an illustrative simple random sample of *n* independent observations, the two indicators have product equal to the lower secondary indicator. Their sample rates therefore have covariance *y*(1 − *p*)/*n*.

Consider the decline in the primary wealth gap from A to B and the subsequent increase in richer pupils’ lower secondary completion from B to C. The richer group's B rate enters both changes with a minus sign. If waves and groups are independent, sampling error alone contributes **positive** covariance *y*(1 − *p*)/*n* between these uncapped, unscaled changes, even if no household reacts to another.

For the conditional share *q* = *y*/*p*, first-order covariance between the primary rate and the conditional share is

    [Cov(p̂, ŷ) − q Var(p̂)] / p = [y(1 − p) − q p(1 − p)] / (n p) = 0.

The actual design has clusters, two-quintile averages, a cap on catch-up and a fitted benchmark that uses B again. The calculation explains the value of checking conditional rates and separate surveys. It gives no correction for these data. Only five countries support the separate-survey check. Conditioning on the lead at B can also absorb any response that had already occurred by B.

## Findings and limits

Across 23 countries, ten additional points of earlier primary catch-up per decade correspond to **+2.00** points of subsequent lower secondary completion per decade above the benchmark among richer 15–24-year-olds and **+1.68** among poorer ones. Among primary completers the estimates are **−0.30** and **−0.48** respectively. The difference of **+0.18** spans **−3.37 to +3.73** in the approximate 95% country interval. The interval allows sizable gains or losses. Counting no catch-up in intervals where the richer primary rate fell changes that difference to **−0.53**. Only two countries show positive catch-up before higher education, too few for the planned inference.

In the separate Philippine roster comparison at ages 25–34, the secondary completion gap narrowed by 3.04 points in 1993–2008. The conservative range for catch-up includes zero. Among secondary completers, the share who had attended education beyond secondary school rose by 6.00 points per decade in the richer group and 4.77 in the poorer group during 2008–2022. The directly calculated difference was 1.22 points, with an ordinary 95% interval from −2.68 to +5.13. The adult age bands overlap. The many windows from each country also reuse surveys.

## Reproduction

Run `python3 -B qc/qc.py ../dhs-wealth-transitions` from the release directory with NumPy, SciPy and pandas installed. The argument can point to another copy of the earlier public aggregate release. The script verifies its input hashes. Run `python3 qc/counts.py /path/to/wide_apr2026.csv` for the separate denominator check against the published WIDE file.

* Independent calculations reproduced all 90 country-route comparisons, the refitted jackknife, eight-test Holm adjustment and selected timing and exposure checks. Unsupported tests retain their place in the family.
* Replacing each held-out country's endpoint outcomes left all 588 fitted predictions for that country unchanged across the main, reverse and rolling checks. Other countries contribute observations from later dates. This validates country separation only. A prospective forecast would require training on earlier dates.
* The roster check recovered same-wave covariance from the two group variances and the variance of their difference. Analytic derivatives reproduced 810 standard errors and intervals across 54 windows and 50 simultaneous intervals. These calculations assume independent survey waves. The WIDE country intervals cannot account for survey error in the same way.

For temporal validation see Hyndman and Athanasopoulos, [Forecasting: Principles and Practice, §5.10](https://otexts.com/fpp3/tscv.html). For selection and dependent measurement errors see Hernán and Robins, [Causal Inference: What If, §§8.1 and 9.2](https://miguelhernan.org/whatifbook). The covariance calculation above is specific to this comparison.
