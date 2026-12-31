# The first five years of work

I compared people aged 20–24 with the same birth cohorts at ages 25–29, five years later. In 123 countries the unemployment rate fell from 17.31% to 10.52%. It fell in 118. The difference is still 6.38 percentage points after subtracting the change in unemployment among all adults aged 25 and over.

The surveys sample the same birth years at two ages. A cohort can change through migration, further schooling and entry into the labour force. The results show what happens to the group as it ages. They cannot establish the duration of an individual's search.

## How much of the gap closes?

The [cohort estimates](cohort.csv) use 1,699 pairs of surveys with the same source. I averaged within countries before giving each country equal weight. The same-year gap between the two age groups at the beginning was 6.40 points. Unemployment among people aged 25–29 fell by 0.39 points over the five years. The combination accounts for the 6.79-point decline for the cohort. In 25 of the 28 countries from the [growth comparison](../youth-graduates/README.md), unemployment fell by an average of 4.72 points and the direction held in 23. These histories span all available five-year intervals for those countries.

| Education, 79 countries with both groups | Ages 20–24 | Ages 25–29 | Change, percentage points | 95% interval |
|---|---:|---:|---:|---:|
| Tertiary | 23.01% | 12.17% | −10.83 | −12.63 to −9.04 |
| Intermediate | 19.56% | 11.27% | −8.30 | −9.49 to −7.11 |
| Tertiary less intermediate | +3.44 pp | +0.90 pp | −2.54 | −3.86 to −1.21 |

The intermediate category includes upper-secondary and post-secondary non-tertiary qualifications. The tertiary category includes short-cycle programmes. All three changes survive correction across the cohort comparisons. The tertiary unemployment rate fell in 78 of 79 countries. The difference in declines survives the pre-2020 and nonoverlapping comparisons. In the subset of 16 countries from the earlier growth study, the difference is −3.51 [−8.00, +0.98]. The [individual country periods](cohort_windows.csv.gz) retain the two ages at both dates.

Who is in the graduate group changes. In [81 countries](composition.csv) with the necessary population counts, the tertiary share of the cohort rose from 15.76% to 32.32%. Restricting the comparison to changes of at most five points in that share leaves 20 countries. Graduate unemployment still fell by 9.31 points. The difference in declines between the two education groups was −1.42 [−3.93, +1.10]. There is better evidence of a decline in unemployment as cohorts age than of an additional benefit among those who already had a degree.

## What work did the cohort find?

![The five-year transition](transition.png)

The [matched histories](paths.csv) cover 91 countries with education, unemployment, employment, wage status and occupational skill recorded for both ages. The share of the cohort working rose from 51.09% to 70.67%. The share of those working in high-skilled occupations rose from 17.76% to 30.89%. The wage share among workers rose only 0.47 points [−0.69, +1.63]. High-skilled jobs and wage jobs can overlap.

The [accounting exercise](accounting.csv) multiplies the share working by the share of workers in each kind of job. I use the average of the two endpoint values of each factor to weight the change in the other. Of the 13.18-point increase in the share of the cohort in high-skilled work, 5.03 points came from rising employment and 8.15 from the changing mix of jobs. For wage work the corresponding contributions were 15.60 and 0.09. In 47 low- and middle-income countries, the high-skilled increase was smaller at 8.40 points, with 4.81 from the job mix. The [larger occupation sample](age_jobs.csv) shows a rise in the high-skilled share of workers in 99 of 100 countries.

The classification describes work in occupations at ILO skill levels 3 and 4, including managers, professionals and technicians. It does not measure whether a person uses a particular degree. The age-specific occupation tables do not cross these occupations with the education of the worker. I used a separate [all-age comparison](occupation.csv) to test whether more graduates coincided with less access to highly skilled work for graduate workers. In 81 countries, a ten-point rise in the share of workers with tertiary education went with a 0.71-point fall in the high-skilled share among tertiary workers [−7.35, +5.93]. On the same dates, the number of tertiary workers holding high-skilled jobs rose. The latter comparison partly reflects the arithmetic of having more graduate workers.

## Did a larger graduating class prolong the transition?

The [age-gap comparisons](exposure.csv) use changes in national schooling and same-source labour surveys. A ten-point increase in the first-degree graduation ratio over three years went with a change of +0.004 points [−0.21, +0.22] in the unemployment gap between ages 20–24 and 25–29 in 69 countries. A ten-point increase in the share of people aged 20–24 with tertiary education gave −0.07 [−0.48, +0.33] in 88. Neither measure showed a reliable association with the subsequent gap. The [five-year path comparison](path_drivers.csv) gives similar results for unemployment and skilled work.

The clearest tertiary association was with the share participating in the labour force. As the gross tertiary ratio rose by ten points, the participation rate at ages 20–24 fell 1.16 points relative to ages 25–29 [−1.63, −0.70]. The employment rate changed by −0.97 [−1.46, −0.47]. The unemployment gap changed by +0.04 [−0.32, +0.41]. These are changes over the same three years. Five-year changes in participation show a similar pattern, followed by a narrowing of the participation gap.

I divided the change in participation into changes in the proportion of students and changes in participation within student groups. In [38 countries with both ages and student status](students.csv), the estimated participation difference was −0.91 points, of which −0.40 came from student composition and −0.51 from participation within groups. The estimates are too imprecise to isolate the mechanism. The comparison concerns two age groups at the same dates and does not follow one cohort through a decade.

**Upper secondary.** A ten-point rise in modelled completion went with a 3.29-point widening of the age gap [1.57, 5.01] in 91 countries. The [source checks](secondary.csv) give +4.55 points for unemployment at ages 20–24 and +1.26 at ages 25–29. Moving the completion series back four years to approximate school leaving reduces the difference to +1.71 [−0.86, +4.28]. The next three years give −0.20 [−1.75, +1.34].

The [reported completion test](validation.csv) uses pairs of surveys three to six years apart. On identical dates in 71 countries the modelled estimate was +2.58 and the reported estimate +0.70. In all 72 countries with reported observations the estimate was +0.75 [0.08, 1.43], with an adjusted probability of 0.36. Accounting for the preceding change in the age gap gives +0.41 [−0.22, +1.04]. The modelled association was sensitive to how completion was measured and dated. A rise in unemployment could also encourage students to remain in school.

## China

China lacks comparable observations on these two age groups by education over five years. The [national comparison](china.csv) instead follows stocks of employment and annual graduate flows. From 2019 to 2023 the ILO modelled estimates give 5.26 million more people in high-skilled occupations and 6.72 million fewer employed young people aged 15–24. Regular tertiary programmes produced 39.76 million graduates across 2020–23. The occupation figure measures the net change in jobs across all ages. The graduate figure counts qualifications awarded. Retirements and replacement hiring, transitions between jobs and further schooling all matter. These figures cannot yield a graduate employment rate.

There is direct evidence of changing eligibility in the [central civil service notices](../china-degrees/access.csv). From 2019 to 2023, openings accepting short-cycle qualifications fell from 154 to 49 per million short-cycle graduates. At the 2019 number of openings the larger graduating class alone would have reduced this to 101. The remaining decline came from fewer eligible openings. The corresponding number for bachelor’s graduates rose from 3,294 to 6,930 per million. These jobs are a small part of the market. They illustrate how the value of a qualification can change even as the total number of openings increases.

## Reproduction

Run `cohort.py`, `exposure.py`, `secondary.py`, `validation.py`, `composition.py`, `occupation.py`, `transition.py`, `paths.py`, `china.py` and `plot.py` with Python, pandas, NumPy, SciPy and Matplotlib. The [plan](PLAN.md) set out the comparisons. Frozen inputs include the [age panel](../youth-global/age_series.csv.gz), [education-specific rates](../youth-level/observed.csv.gz), [population counts](../youth-graduates/attainment.csv.gz), [graduation data](../youth-graduates/degree.csv), [completion data](../completion/uis.csv), [national economic measures](../../did-economy/econ.csv.gz) and [student rates](../youth-students/rates.csv.gz). Use the flag `--rebuild` with occupation.py, transition.py and paths.py to re-extract the ILOSTAT occupation and wage aggregates from the local archive. Otherwise the scripts use the included compressed extracts.

The country and year models use equal total weights per country. The age-gap models control for initial levels, income and adult employment and changes in the latter two. The occupational models use employment counts for all ages. Reported completion comparisons retain the shortest available interval at each start date. Country intervals account for repeated observations. Holm adjustments cover each sample and horizon in the exploratory tables, with the two path specifications pooled in the path comparison. The reruns overlap in countries and dates. National comparisons exclude the United States.
