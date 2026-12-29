# Do changes in teacher preparation come before changes in primary staffing?

In Austria, 1,555 fewer people finished generalist teacher training in 2018 than in 2017. The number of primary teachers under 30 fell by 166 between 2019 and 2020. It had risen by 286 between 2015 and 2016. In this example, the direction of change in graduations matched the later change in staffing and differed from the earlier one.

How often does this sequence hold across countries? I compared 126 six-year periods in 27 systems. For each period I counted a match if the two numbers both rose or both fell. I averaged a country's matches over its periods and then gave each country equal weight. I repeated the calculation for health and welfare graduates to see whether the timing was distinctive to teacher training.

| Graduating field | Match with earlier change in teachers under 30 | Same years | Later change | Later less earlier, percentage points |
|---|---:|---:|---:|---:|
| Generalist teacher preparation | 46.6% | 46.6% | 51.7% | +5.1 |
| Health and welfare | 53.2% | 48.0% | 56.0% | +2.8 |
| All education programmes | 58.0% | 58.3% | 48.6% | −9.4 |
| All tertiary programmes | 52.2% | 50.7% | 55.6% | +3.3 |

The apparent gain of 5.1 points for generalist preparation has a 97.5% interval from −8.7 to +19.9 points. Its advantage over health and welfare comes to 2.2 points, with an interval from −14.3 to +19.8. I calculated each difference before rounding. Both intervals include sizeable differences in either direction. Dropping the periods with graduations in 2017–18 turns both estimates slightly negative.

The two fields moved in opposite directions in 47 periods across 21 systems. Here the generalist match rate was 1.6 points lower for later staffing than for earlier staffing. The two fields differed by −3.2 points on that measure. In another 19 periods the generalist count stayed the same, including 18 with zero at both ends. A tie scores no match. A recorded zero can reflect how a country classifies its programmes.

## What the comparison can tell us

The records show no clear sequence specific to teacher preparation. A country can hire new graduates while more of its teachers turn 30 or leave. Some generalist programmes prepare people to teach other age groups. Graduation data usually refer to calendar years, and teachers appear in school-year returns. The [definitions and sources](SOURCES.md) explain which counts can be compared. Tracking graduates into jobs would require additional evidence.

The [plan](PLAN.md) fixes the two comparisons and the rule for judging them. I resampled whole countries together with all their years 19,999 times. The intervals allow for two comparisons and describe uncertainty across these reporting countries. They cannot account for a shock shared across countries, including the pandemic. Of 234 possible periods, 108 failed the reporting rules. I left those periods out and retained the [reasons](eligibility.csv). Twenty-nine included periods had teachers of unknown age. Excluding them gives gains of 3.8 and 7.8 points respectively.

## Reproduction

Use Python 3.10 or later and NumPy. Run here with assertions enabled.

```sh
python3 -B coverage.py data/grad02.json data/perp01.json >inventory.txt
python3 -B compare.py data/grad02.json data/perp01.json >results.txt
python3 -B check.py data/grad02.json data/perp01.json >check.txt
```

See [counts](counts.csv), [annual changes](cases.csv), [comparisons](directions.csv), [sign combinations](cross.csv), [sensitivity checks](summary.csv) and the [independent calculation](check.txt). In the files, F0113 denotes generalist preparation, F09 health and welfare, F01 education, and extra the difference between F0113 and F09. The columns before, same and after compare teacher changes to graduate changes. The earlier pair of teacher counts ends one year before the first graduate count. The later pair starts one year after the last graduate count.

Source © European Union, Eurostat, [graduates by field](https://doi.org/10.2908/educ_uoe_grad02) and [teachers by age](https://doi.org/10.2908/educ_uoe_perp01), accessed 30 December 2026. The included JSON files preserve the original returns. All calculations and interpretations are the research team's own. Eurostat has not endorsed them. [Eurostat reuse conditions](https://ec.europa.eu/eurostat/help/copyright-notice).
