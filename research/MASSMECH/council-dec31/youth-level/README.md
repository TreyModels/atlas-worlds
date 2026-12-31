# Did unemployment rise disproportionately among young people with secondary schooling?

Across observed ILOSTAT histories, the unemployment rate of young people with intermediate education did not systematically worsen relative to the tertiary group. Between 2019 and 2024 there was a short-run divergence, particularly at ages 15–24, but it was sensitive to the sample and reporting breaks. There is no corresponding time series for China in these published age-by-education records.

## What the groups mean

The [ILOSTAT education classification](https://ilostat.ilo.org/methods/concepts-and-definitions/classification-education/) includes upper secondary and post-secondary non-tertiary qualifications in intermediate education. Advanced education includes tertiary qualifications. The precise upper-secondary category, ISCED 3, is available for ages 15–24 in the archive. At ages 20–24 and 25–29 only the broader categories are available. This is a comparison by recorded attained education. Young people still in school can contribute to the intermediate category before completing tertiary education. That is one reason to examine the older age band separately.

The national comparisons exclude the United States. The main sample requires a complete set of rates on employment, participation and unemployment for the same age, country, source and year. I exclude any flagged observation. For a three-year comparison all four annual observations must be present, with unchanged source descriptions and notes on unemployment. The employment rate must agree with participation times one minus unemployment to within 0.05 percentage points. For 20–24 and 25–29, the direct counts independently reproduce the three rates on 1,409 of 1,410 and 1,543 of 1,544 valid dates respectively.

## Differences across three-year windows

The gap is intermediate minus tertiary. Changes are in percentage points. Positive changes in the unemployment gap and negative changes in the employment gap indicate relative deterioration for the intermediate group. Each country receives equal weight. Where several surveys cover a country-year their changes are averaged first. Intervals use variation between country averages.

| Ages | Countries | Windows | Unemployment gap change | Employment gap change |
|---|---:|---:|---:|---:|
| 15–24 | 84 | 850 | +0.40 [−0.19, 0.99] | −0.36 [−1.20, 0.48] |
| 20–24 | 79 | 831 | +0.10 [−0.60, 0.79] | +0.15 [−0.89, 1.18] |
| 25–29 | 82 | 926 | −0.21 [−0.70, 0.27] | −0.03 [−0.81, 0.75] |

None of the six comparisons survives Holm adjustment. For 15–24 with exactly upper-secondary education, the unemployment change relative to tertiary was −0.06 [−1.16, 1.03] across 61 countries. For 20–24 and 25–29 on exactly the same 788 country-years in 75 countries, the changes were −0.01 and −0.25 respectively. The low- and middle-income results had intervals spanning zero in every age group.

These are differences in changes. The youth employment gap averaged −11.5 points at the start of the 15–24 comparisons, against −5.8 at ages 25–29. The corresponding unemployment gaps were −1.7 and −0.2. Someone who remains in education may be absent from the labour force, so the denominators differ.

## 2019 to 2024

At ages 15–24 the unemployment rate fell 1.34 points for intermediate education and 2.76 points for tertiary, a difference of +1.42 points in 44 countries. The employment rate rose 0.18 versus 4.47 points. The gap widened by 4.30 points, mostly alongside divergent participation. The change in the share of the whole age group unemployed was only +0.45 points relative to tertiary. At 25–29 unemployment fell 0.66 versus 1.39 points, while employment rose 1.03 versus 2.20. This is a slower improvement in the intermediate group.

The 33 countries with exact upper-secondary rates show an unemployment gap change of +2.61 [0.28, 4.94]. The median country change is only +0.14. Excluding intervals with a one-year change exceeding 20 points in employment, unemployment or participation in either broad group gives +1.74 [−0.35, 3.83] in 31 countries. The corrected p value in the full comparison is .234.

Russia illustrates the need for the checks. Between 2021 and 2022 its employment rate for 15–24-year-olds with intermediate education fell from 75.3% to 34.1%, while the tertiary rate rose from 27.2% to 69.1%. This occurs in the same source with no recorded break. The older groups also show large changes in education composition. Omitting Russia reduces the 15–24 employment gap change from −4.30 points to −2.49. Excluding all large changes gives −1.84 [−3.55, −0.13] in 39 countries. The original comparison does not survive adjustment across the eight age and education comparisons.

A separate comparison fits an annual slope in the education gap over 2005–14 and 2015–24 for the same national survey sources. It requires six annual points spanning six years in each period. At ages 25–29, the difference in annual unemployment slopes across the two periods was +0.08 points [−0.19, 0.34] in 39 countries. None of the eight before-and-after slope comparisons survives Holm adjustment.

## Not in employment, education or training

The education-specific NEET series carries no age dimension. I verified the published total against the same-source 15–24 total, retaining only identical values to within 0.001 points. This check passes for 1,964 of 2,143 country-source-years. On the validated observations the three-year relative NEET change was +0.46 [−0.46, 1.38] across 73 countries. On the 2019–24 dates the difference was +1.78 [−1.53, 5.09] in 30 countries. The [ILOSTAT definition](https://ilostat.ilo.org/data/snapshots/youth-neet-rate/) concerns the whole youth population. It does not provide a separate education-specific 25–29 series in the local archive.

## China

China appears only in 2000, source AA:992. At ages 15–24, the reported unemployment rates were 18.25% for intermediate education and 13.44% for tertiary education. At 25–29 they were 9.36% and 3.86%. These observations cannot establish a contemporary trend. The national youth unemployment rate and the rate for graduates are different outcomes.

## Reproduction

From this directory run data.py, pairs.py, analysis.py, check.py and trend.py in order with pandas, NumPy, SciPy and statsmodels. The scripts read published annual ILOSTAT files from ~/overnight-research-local/massmech-ilo and the Atlas income classification. inputs.csv records file names and hashes. The retained observations, reconciled rates and windows are in observed.csv.gz, panel.csv.gz and changes.csv.gz. The summary estimates are in results.csv, sensitivity.csv and paired_trend_results.csv. PLAN.md records the initial design. Additional NEET validation and extreme-change checks followed the first comparison.
