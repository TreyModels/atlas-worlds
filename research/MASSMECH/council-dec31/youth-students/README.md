# How much does excluding students change youth unemployment?

China now excludes students from its urban age-specific unemployment rates. The direction of that change cannot be inferred from the fact that most people aged 16–24 attend school. What matters is how many of those students participate in the labour force and how often they are unemployed.

Across 94 economies with matched age-by-attendance histories, excluding students would have **raised** the unemployment rate at ages 15–24 in 52 and **lowered** it in 42. The mean change was +0.03 points. The median was +0.15. In 38 economies the absolute difference exceeded one point, and in ten it exceeded three. The average is therefore a poor guide to the effect in any particular country. China's observed ILO student breakdown covers only 2000, and the figures do not meet the completeness check. These data cannot bridge the two Chinese series.

| Ages | Economies | All youth | Outside education | Students' share of labour force | All minus outside education |
|---|---:|---:|---:|---:|---:|
| 15–19 | 104 | 22.20% | 23.96% | 33.40% | −1.76 pp |
| 15–24 | 94 | 18.82% | 18.85% | 21.01% | −0.03 pp |
| 20–24 | 108 | 18.56% | 18.41% | 15.07% | +0.15 pp |
| 25–29 | 89 | 12.58% | 12.42% | 9.10% | +0.16 pp |

Each economy receives equal weight after averaging available surveys between 1991 and 2024. These are averages of survey histories, separate from the published world aggregate. Students were 51.8% of the population aged 15–24 in these histories but only 21.0% of the labour force. The all-youth rate is the rate outside education plus the share of students in the labour force times the student-minus-nonstudent unemployment gap.

For 31 countries with the same source in 2019 and 2023, overall youth unemployment fell by 0.88 points. Unemployment among students fell by 1.81 points and among nonstudents by 0.43. The change in the student share of the labour force contributed −0.16 points. The two groups' own rate changes contributed −0.48 and −0.25 points. The [change table](changes.csv) uses midpoint weights and reports other periods.

## Schooling after unemployment

In 38 countries with repeated histories, a five-point increase in unemployment among young people outside education over three years predicted **−0.51 points** [−1.63, +0.60] in the share of the age group attending school over the next three years. For all youth the estimate was −0.68 [−1.96, +0.60]. For students alone it was −0.75 [−1.70, +0.20]. A one-year gap leaves the answer much the same. None of the 24 age, labour group and timing contrasts survived Holm adjustment. The [full table](timing.csv) also covers school enrolment ratios and the employment share.

The comparison uses country and year effects, initial schooling and unemployment, income per person and its growth. Standard errors cluster by country. Each age group and survey source is followed separately. These are three-year changes in a national rate, not the chance that a particular unemployed person returned to school.

Run `python3 data.py` and `python3 analysis.py` with pandas, NumPy and SciPy. The [sources](sources.csv) are ILOSTAT population, employment, unemployment and labour-force counts by age and attendance. The 15–24 group sums the 15–19 and 20–24 counts. We require valid, unflagged totals and student and nonstudent components that reconcile within rounding. Averages and intervals are in [levels.csv](levels.csv). The [Chinese rate definition](../china-youth/README.md) also differs in age and urban coverage.

The [reverse test](after.csv) asks whether rising school participation preceded an increase in unemployment among young people outside school. At ages 15–24, a five-point increase in enrolment anywhere at official upper-secondary ages predicted +0.37 points [−0.63, +1.37] of subsequent unemployment among nonstudents, −0.58 [−2.23, +1.06] among students and +0.19 [−0.78, +1.15] overall. The sample had 303 windows in 40 countries. The corresponding [broader net participation study](../youth-net/README.md) includes over three times as many countries. Run `python3 after.py` after the rate calculations to reproduce the subgroup estimates.
