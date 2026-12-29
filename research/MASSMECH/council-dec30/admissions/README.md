# Did schools rely more on where pupils lived as they relied less on marks?

A family may be able to choose a school once the school stops screening pupils by grades. If it gives priority to local residents, the family's address may still put it out of reach. We asked whether these two admission criteria moved in opposite directions across education systems between 2018 and 2022.

In the OECD's [PISA surveys](https://www.oecd.org/en/publications/pisa-2022-results-volume-ii_a97db61c-en/full-report/component-13.html), principals reported whether they considered a pupil's academic record, including placement tests, and whether they considered residence in a particular area. The OECD counted the share of pupils in schools that used each criterion at least sometimes. A school can use both.

## What changed

Of the 69 systems with both measures and all the required standard errors, 38 recorded a fall in the share for academic records. In 18 the share for residence rose. In 20 it fell. Survey uncertainty leaves several interpretations open.

| Change in share for academic records | Residence fell | Residence rose | Residence uncertain |
|---|---:|---:|---:|
| Fell | 0 | 2 | 2 |
| Rose | 6 | 1 | 2 |
| Uncertain | 2 | 0 | 54 |

The table counts systems. A direction is clear here if the simultaneous 95% interval excludes zero. These intervals allow for all 162 changes in the original comparison, even where the OECD did not publish enough information to estimate an interval.

* In Türkiye the share for academic records fell by 20.74 percentage points and the share for residence rose by 21.58 points. In North Macedonia the corresponding changes were much smaller, a fall of 0.81 and a rise of 2.41 points.
* In Baku (Azerbaijan) and Malta the share for academic records fell, but we could not determine the direction for residence.
* In Poland, Brunei Darussalam, Cyprus, Montenegro, Qatar and Singapore the share for academic records rose while the share for residence fell. In Iceland both rose.

At ordinary 95% intervals, taken one measure at a time, Baku and Chile had declines in both shares. In Chile the upper limit for residence was just 0.006 percentage points below zero. Neither pair of declines was clear after adjustment. The evidence leaves the claim of automatic substitution unresolved. Even in Türkiye different schools could account for the two changes. A shift in the distribution of pupils across schools could also change both shares.

## Reproduction

We had read the chapter and some national examples before recording [the analysis plan](PLAN.md). This is a retrospective comparison. [Table II.B1.6.29](https://stat.link/qa7j9x) gives both changes and their standard errors. We used the normal approximation with a Bonferroni multiplier of 3.60794. This adjustment permits correlated estimates. It does not correct for changes in respondents or survey coverage.

[Coverage](coverage.csv) preserves all 81 entries. Nine lacked data and three had a suppressed standard error for the academic item, Japan and Hong Kong (China) in 2018 and Macao (China) in 2022. See the [OECD reader's guide and Annex A3](https://www.oecd.org/content/dam/oecd/en/publications/reports/2023/12/pisa-2022-results-volume-ii_222a5ef6/a97db61c-en.pdf). Excluding systems flagged for sampling issues and the restricted Ukrainian entry left 59 systems and the same nine pairs with two clear directions.

Run from this directory with Python 3.10+ and openpyxl 3.1.5. Leave Python assertions enabled.

```sh
curl -fLsS 'https://stat.link/files/a97db61c-en/qa7j9x.xlsx' -o chapter6.xlsx
python3 -B compare.py chapter6.xlsx >results.txt
python3 -B check.py chapter6.xlsx >check.txt
```

[Intervals](intervals.csv) and [counts](cross.csv) include misses and unresolved comparisons. [The independent calculation](check.txt) reads the workbook XML directly. Only published aggregates enter the calculations.
