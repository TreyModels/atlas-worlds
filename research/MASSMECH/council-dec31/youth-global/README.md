# Youth unemployment and the decision to stay in school

The clearest association appears when I put the unemployment measure in the years when the cohort was still in school. In 122 countries, a five-point rise in youth unemployment over those years was associated with **1.47 percentage points more upper-secondary completion**. The estimate falls to 1.07 using the same school survey programme at both dates. It is weaker when the data on employment are confined to direct observations from the same survey series, and the comparison cannot isolate the youth market from a wider recession.

For the school roll, higher youth unemployment did not reliably predict growth over the next three years. A country could have more pupils and more unemployed young people at the same time. China had both, alongside an explicit decision to expand vocational education in response to employment pressures.

## China and the world

![Youth unemployment and tertiary enrolment](china_world.png)

| Ages 15–24 and tertiary education | 2019 unemployment | 2025 unemployment | 2019 tertiary gross ratio | 2025 tertiary gross ratio |
|---|---:|---:|---:|---:|
| World | 15.25% | 13.41% | 38.71% | 43.82% |
| China | 10.68% | 15.80% | 56.61% | 75.81% |

The world totals use the [World Bank distribution of ILO estimates](https://data.worldbank.org/indicator/SL.UEM.1524.ZS) and [UNESCO enrolment ratios](https://data.worldbank.org/indicator/SE.TER.ENRR). Country comparisons exclude the United States. Among 104 national systems with both measures in 2019 and 2024, 40 recorded increases in both. China’s youth rate rose 4.36 points and its tertiary ratio rose 20.27 points. No other system had increases at least that large in both. Only 45 systems have both measures through 2025. The [country comparison](joint_ranks.csv) therefore uses 2024 for the broader check.

The labour-force share of China's youth fell 1.74 points from 2019 to 2025. The share employed fell 4.07 points and the share unemployed rose 2.34. The employment decline therefore reflects both unemployment and a lower proportion in the labour force. In 2019–23 the direct ILO distribution and the World Bank distribution agree on the broad direction. They differ on whether participation rose or fell from 2021 to 2023. The [China graduate comparison](../china-tertiary/README.md) reports both. The [Chinese examination comparison](../china-choices/README.md) distinguishes admissions from registrations. The [Chinese urban rate](../china-youth/README.md) refers to ages 16–24, excludes students under the new definition and should be read separately.

## Does unemployment predict later expansion?

Each row compares two consecutive three-year changes. The first column gives the change in school enrolment for a five-point increase in unemployment. The second gives the change in unemployment for a five-point increase in enrolment. The estimates use country and year effects, starting levels, real income per person and its change, growth of the official age group, equal country weights and country-clustered intervals.

| Gross enrolment ratio | Countries | Youth unemployment first | Enrolment first |
|---|---:|---:|---:|
| Upper secondary | 147 | +0.45 [−0.25, +1.14] | +0.25 [+0.11, +0.39] |
| Tertiary | 139 | −0.42 [−1.14, +0.30] | +0.14 [−0.19, +0.47] |

The upper-secondary reverse estimate survives Holm adjustment across these four comparisons. The [net participation comparison](../youth-net/README.md) gives the corresponding result for attendance at any level among children of upper-secondary age. The [independent audit](../youth-audit/README.md) shows why the average is misleading. When the gross ratio and pupil count both rose, the estimate was −0.04 [−0.30, +0.22] across 138 countries. The positive slope was concentrated in contractions. It was weaker when the unemployment interval started a year later. There is little basis here for attributing an increase in youth unemployment to massification.

The [country holdouts](forecast.csv) show almost no forecast gain from either signal. Adding the change in youth unemployment to past schooling reduced upper-secondary prediction error from 9.448 to 9.446 points. With a year between the intervals it slightly increased the error. Other measures, including underemployment, wider labour underutilization and informal work, also failed to give a reliable forward signal after adjustment. The [additional results](slack_results.csv) keep unemployment and the alternative measures on matched dates.

### Did the same countries continue expanding when unemployment rose and fell?

I kept countries with at least one rise and one fall in youth unemployment. For each direction I calculated the share of the following three-year periods in which the student count rose, then gave each country equal weight. The [paired comparison](continuation.csv) uses the same dates for student counts and gross ratios.

| Level and sample | Countries | After a rise | After a fall | Difference in points, 95% interval |
|---|---:|---:|---:|---:|
| Upper secondary, all | 132 | 67.7% | 64.6% | +3.1 [−2.1, +8.3] |
| Upper secondary, low and middle income | 80 | 73.2% | 74.3% | −1.0 [−7.7, +5.6] |
| Tertiary, all | 121 | 71.4% | 78.3% | −6.9 [−12.6, −1.3] |
| Tertiary, low and middle income | 72 | 78.9% | 83.3% | −4.4 [−11.4, +2.6] |

The apparent tertiary difference falls to −1.7 [−7.5, +4.0] after adjustment for starting levels, income, population change, country and year. Neither the count nor ratio difference clears the four-test correction. The [country histories](continuation_histories.csv.gz) include overlapping windows. Requiring nonoverlapping windows reduces the samples to 70 and 73 countries respectively.

The countries that started with relatively few pupils finishing secondary school were the most likely to keep expanding. Among the 57 countries in the lower half of initial upper-secondary completion, the upper-secondary roll grew in 79.9% of periods after a rise and 77.4% after a fall. In 41 of the 57, growth was more common than contraction in both sets of periods. The starting median was 37.58%. The tertiary comparison has a different median and a different set of countries. In its lower half, 45 of 55 countries expanded more often than they contracted under both conditions.

### What sustained the larger school rolls?

Using the [fixed progression calculation](intake.csv), I held the ratio of students to the official-age population times preceding-level completion fixed. In 70 low- and middle-income countries, upper-secondary enrolment grew at 3.26 annual log points after unemployment rose and 3.68 after it fell. The lower-secondary completion component contributed 1.97 and 2.02 points respectively. Population contributed another 0.58 and 0.41. Together these account arithmetically for 78% and 66% of growth. The residual was 0.71 and 1.25, with a difference of −0.54 [−1.58, +0.51].

These are retrospective estimates from modelled completion, aligned four years earlier to approximate the end of school. The [windows](intake_windows.csv.gz) also contain the unshifted estimates and the much smaller samples with directly reported completion. The latter cover only 25 low- and middle-income countries in the aligned comparison. The residual includes changes in progression, time enrolled and measurement. This exercise cannot identify the choices of individual students. The [continuation plan](continuation_plan.md) and [intake plan](intake_plan.md) describe the tests.

### Continued growth after a pause

After 128 upper-secondary pauses with rising youth unemployment, the gross ratio rose in 83% of windows. It also rose in 65% of 113 pauses when unemployment was flat or falling. The country and year comparison with starting conditions gave an estimated 8-point difference in the probability of growth, with an interval from −22 to +38. On observed labour surveys the difference in the size of the rebound was −0.11 [−5.46, +5.24]. The [pause comparison](pause.csv) is exploratory. A pause means an absolute three-year change of at most one point. The [raw comparison](persistence.csv) reports both equal-country and raw window percentages.

## Match the labour market to the cohort

A completion survey usually measures residents three to five years older than the last grade’s official age. In a three-year course their school exposure is concentrated three to seven years before the survey. I average national youth unemployment across each cohort’s intended school years, then compare the two averages for a pair of surveys three to six years apart. A five-point increase refers to that difference. The [independent reconstruction](../youth-cohort-audit/README.md) verifies the annual records.

![The timing of unemployment and completion](completion_timing.png)

| Upper-secondary completion comparison | Countries | Survey pairs | Points per five-point rise | 95% interval |
|---|---:|---:|---:|---:|
| Reported completion | 122 | 1,027 | +1.47 | +0.81 to +2.13 |
| Country effects | 109 | 1,014 | +1.13 | +0.29 to +1.97 |
| Same school programme | 86 | 591 | +1.07 | +0.58 to +1.56 |
| Same programme and complete observed labour series | 45 | 360 | +0.99 | +0.47 to +1.52 |
| DHS and MICS only, WIDE | 39 | 66 | +1.03 | −2.91 to +4.97 |

The first estimate has a Holm-adjusted probability of 0.000077 across four stage and outcome comparisons. These are follow-up tests. The first three rows use modelled unemployment and the fourth uses observed unemployment. In the 360-pair sample the corresponding modelled estimate is +1.01. The [DHS and MICS analysis](../youth-dhs/README.md) is too imprecise to confirm the relationship in poorer countries. In the broadest sample, removing 49 changes outside ±10 points cuts the estimate to +0.59, and capping those changes gives +1.06. The survey year gives −0.27 [−0.72, +0.18] on the comparable dates.

The school years are the strongest part of the timing profile, though the exact year is uncertain. The association also appears using the ILO’s direct modelled distribution. Adding unemployment to the country forecast reduced average error only from 5.47 to 5.39 points. In 105 countries with both secondary levels measured on the same dates, the upper- and lower-secondary coefficients on the **same** labour exposure are +0.94 and +0.94. Their difference is −0.003 [−0.47, +0.47]. The broader comparison therefore does not establish a distinctive effect at the upper-secondary threshold.

### What distinguishes this from a general downturn?

The timing check shifts country unemployment histories while preserving each country's trend and the annual mean. Only 0.56% of the simulated comparisons attained an absolute coefficient as large as the observed one when the baseline was recomputed for every simulation. When adult unemployment was left in place and only the youth excess was shifted, 17.0% did. The [simulation table](phase.csv) reports the 4,999 independent rotations, a common rotation and sign reversals. These are reference distributions under specified assumptions. They do not establish that the timing is causal.

The tighter comparison with the same school and labour sources also shows an adult unemployment association. Allowing for the adult change reduces the youth coefficient to +0.34, with an interval from −0.99 to +1.67. The [education-specific comparison](../youth-floor/README.md) asks whether unemployment rose more among those with less education. No age-specific gap survives the multiple-testing correction. The [student comparison](../youth-students/README.md) separates unemployment among students from unemployment outside education. The [published studies](../youth-studies/README.md) identify circumstances in which the type of jobs available at the decision point matters.

The evidence is consistent with some families keeping children in school when work is scarce. It is also consistent with school systems creating places during a downturn and with common changes in the economy. The annual histories do not tell us which mechanism accounts for the association.

## Reading and reproducing the files

The [school-year comparison](completion_results.csv), [timing profile](cohort_timing.csv), [source and age checks](cohort_sources.csv), [country forecasts](cohort_forecasts.csv) and [paired levels](paired_levels.csv) are based on the same reported survey dates. The [school participation comparison](participation.csv) tests whether participation and completion moved together. The [2008–09 recession check](recessions.csv) used 31 countries with the same school programme across three survey dates. A larger increase in youth unemployment predicted +0.50 [−0.58, +1.57] points of additional completion between 2010 and 2013. The contrast with the preceding change was +0.59 [−0.72, +1.90] in 26 countries. The [gender comparison](gender_results.csv) tests whether female-minus-male unemployment changes predicted changes in the female-minus-male school ratio. Neither direction yielded a robust association.

The core country panel links population counts for ages 15–24, annual national labour indicators, official ages for each school level and reported and modelled completion. The [source ledger](sources.csv) identifies the December 2026 WDI releases. An age count comes from the frozen UN age series in the earlier Atlas youth study. For the age-specific unemployment contrast, the estimated adult rate subtracts youth workers and jobseekers from the corresponding totals. The [direct series check](direct_checks.csv) uses the separate ILO 25-and-over rate. For aggregated regions I calculate the share of the population unemployed as participation minus employment. Published aggregate unemployment rates are separate statistical aggregates and need not equal the ratio of these two quantities.

To replicate the core comparisons from the supplied files, use Python 3.10 or later with pandas, NumPy, SciPy and Matplotlib. Run from this directory. The first group uses the frozen [panel](panel.csv.gz), [observed rates](observed.csv.gz), [age table](age_series.csv.gz), [gender ratios](gender.csv.gz) and [WDI table](wdi.csv.gz). The additional scripts consume the adjacent MASSMECH studies as documented.

    python3 timing.py
    python3 persistence.py
    python3 continuation.py
    python3 intake.py
    python3 pause.py
    python3 forecast.py
    python3 ages.py
    python3 china.py
    python3 compare_china.py
    python3 completion.py
    python3 cohort_timing.py
    python3 cohort_predict.py
    python3 cohort_care.py
    python3 paired.py
    python3 pathways.py
    python3 participation.py
    python3 recessions.py
    python3 phase.py
    python3 figures.py

The simulation seed is 62302. In phase.csv the rows marked refit update the starting unemployment control in each draw. The plain rows hold it fixed. Both use the observed changes in income, age, initial completion and survey spacing. The common rotation has 29 alternative dates. Nominal intervals in exploratory tables do not adjust for the number of possible specifications. The [timing plan](PLAN.md), [pause plan](pause_plan.md), [cohort plan](cohort_plan.md), [simulation plan](phase_plan.md) and [recession plan](recessions_plan.md) describe the successive comparisons and when they were proposed.

For source reconstruction, `fetch.py` reads the WDI distribution, `prepare.py` reads the archived age, school and ILO inputs, `direct.py` and `slack.py` use the local ILOSTAT archive, and `gender_data.py` and `gender.py` use the UIS and ILO archives. The full national and aggregate releases are available through the URLs in the ledgers. These public sources change over time, so the frozen tables are necessary for exact replication.

The [research brief](brief.pdf) brings the country comparisons and the China results together. Build it with `python3 brief.py` using ReportLab and pypdf after generating the figures here and in [china-choices](../china-choices/README.md).
