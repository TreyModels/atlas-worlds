# Did secondary schools add teachers after the balance of enrolment shifted?

We compared the ratio of upper to lower secondary pupils with the ratio of the two school-age populations. Most of the time the ratios moved in the same direction. In 90 of 299 periods they pointed in opposite directions. In these 90 periods, **the balance of teachers between the two stages matched the change in enrolment more often before it happened than afterwards**. The difference is uncertain. We found little support for a general rule that staffing followed enrolment with a delay.

Indonesia illustrates what a match means. Between 2014 and 2017, lower secondary schools enrolled about 803,000 more pupils and upper secondary schools about 972,000 more. The ratio of upper to lower enrolment rose. The corresponding ratio for the two age groups fell. In 2018–21 the ratio of teachers rose, so we counted a match with enrolment. Yet the reported teacher count fell by 218,809 at lower secondary and 99,503 at upper secondary. One stage lost staff faster than the other.

## The same periods and systems

For each of the 90 periods, I compared the direction of the shift in pupils with the direction of the shift in teachers at three points. For a change in pupils from 2014 to 2017, for instance, the earlier staffing interval ran from 2010 to 2013 and the later interval from 2018 to 2021. The two outside intervals shared no dates with the pupil comparison.

| When the teacher ratio changed | Matched pupils | Matched age groups | Both teacher counts rose | Both fell | Matched pupils, equal weight per system |
|---|---:|---:|---:|---:|---:|
| Before | 54 | 36 | 37 | 27 | 61.9% |
| During | 53 | 37 | 29 | 40 | 57.1% |
| After | 40 | 50 | 31 | 23 | 42.7% |

There were no ties. The last two count columns describe the same periods as the first two. With equal weight for each of the 36 systems, agreement with enrolment fell **19.3 percentage points** from before to after. A 95% interval from resampling whole systems ran from a fall of 38.1 points to a rise of 0.3. The [frozen score](PLAN.md) gives +1 for agreement and −1 for disagreement. With no ties, the difference in shares is half the difference in scores. The [main score difference](interval.txt) was −0.385. It ranged from −0.453 to −0.339 when I omitted each system in turn.

The direction of the shift matters. In the 66 periods when upper secondary gained pupils relative to lower secondary, staffing matched that shift 43 times before and 25 times after. In the 24 periods when upper secondary lost ground, staffing matched 11 times before and 15 times after. Sixteen systems contributed to the latter comparison. Some systems contributed to both. Within East Asia and the Pacific, the raw count was seven of 14 both before and after, across only five systems. These [breakdowns](summaries.csv) help locate the difference. They offer little basis for drawing regional conclusions.

## What the comparison can tell us

Earlier teacher growth might have made room for pupils. It might also have followed a common plan for both stages, or responded to earlier changes in enrolment. Selecting periods when two ratios disagree can pick out temporary changes and reporting errors. We counted small changes as well as large ones. The records give no basis for assigning an intention to a ministry or tracing a teacher’s move between schools.

The intervals overlap across successive starting dates. Retaining only the earliest nonoverlapping histories gave a score difference of −0.306 across 37 periods. Restricting the comparison to histories ending by 2019 gave −0.540 across 47 periods in 21 systems. The main interval uses 19,999 draws of whole systems with replacement. Shared shocks across systems and uncertainty in national estimates fall outside this calculation.

## Coverage and reproduction

I started with [217 systems](../guarantees/systems.txt) and 15 possible starting dates from 2004 through 2018. Of 3,255 possible histories, 410 had all six teacher dates at both stages. I required positive, unflagged pupil and teacher counts, unchanged source labels for each series and unchanged official entry ages and durations over 12 years. The [coverage file](support.csv) records the first failed check or the ratio directions. A missing report cannot establish an unchanged source. No missing counts were filled.

The comparison requiring unflagged population figures stopped at 15 systems, below the specified minimum of 30. The separate comparison admits national population estimates when both stages and dates carry the same status and use the same population source. Of the 49 systems with complete histories, 15 used UN World Population Prospects 2024, 24 Eurostat and 10 national submissions. An unflagged population can itself be an estimate. [Source labels](sources.csv) cannot guarantee identical estimation methods over time. The systems differ across sources. Among the 36 with opposing movements, 17 were in Europe and Central Asia. The [independent tabulation](check.txt) lists all retained dates, sources and systems.

Download [UNESCO Institute for Statistics, November 2026 OPRI](https://download.uis.unesco.org/bdds/202611/OPRI.zip). Run from this directory in the repository with Python 3.10 and NumPy 1.24.3. The extraction verifies the archive, frame and [region lookup](../stage_aid/flags.csv) by SHA-256. To repeat just the staffing calculation use the second command with the included [national counts](opposing.csv). The [directions](directions.csv) and [system means](systems.csv) retain hits and misses.

```sh
python3 -B extract.py /path/to/OPRI.zip > coverage.txt
python3 -B compare.py > interval.txt
python3 -B check.py /path/to/OPRI.zip ../guarantees/systems.txt ../stage_aid/flags.csv > check.txt
python3 -B reconcile.py
```

Source UNESCO Institute for Statistics. The derived national extracts and tables are available under [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/). The providers have not endorsed the analysis.
