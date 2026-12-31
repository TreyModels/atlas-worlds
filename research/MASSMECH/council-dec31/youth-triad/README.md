# Youth unemployment, economic growth and mass schooling

In 73 countries I could compare periods of economic growth with rising and falling adult employment. Where GDP per person grew and the share of adults working fell, youth unemployment rose by 1.66 points. Where both grew it fell by 2.47. The rate of expansion of secondary and tertiary education was much the same.

## Two kinds of growth

I used overlapping three-year intervals and required observations for the preceding and following three years. I first averaged within country for each kind of growth, then gave each country equal weight. The employment measure is the proportion of people aged 25 and over with work. Employment among young people therefore cannot enter the comparison directly through the adult measure. Youth unemployment is the share of the labour force aged 15–24 without a job. Enrolment is the gross ratio at each level.

| Change during growth | Adult employment fell | Adult employment rose | Adjusted difference, 95% interval |
|---|---:|---:|---:|
| Real GDP per person, log points | +6.52 | +10.06 | |
| Adult employment, pp | −1.21 | +1.52 | |
| Youth unemployment, pp | +1.66 | −2.47 | +2.29 [1.48, 3.10] |
| Adult unemployment, pp | +0.71 | −1.14 | +1.01 [0.61, 1.40] |
| Share of youth working, pp | −1.87 | +0.94 | −1.87 [−2.46, −1.28] |
| Upper-secondary enrolment, pp | +3.64 | +3.49 | −0.64 [−2.72, +1.44] |
| Tertiary enrolment, pp | +3.30 | +3.53 | −0.10 [−1.10, +0.89] |

![Differences before, during and after growth](growth.png)

The [adjusted comparison](growth.csv) allows for the size of the increase in real GDP, initial schooling, income, adult employment and unemployment at both ages, population size and change, country and calendar year. The youth unemployment difference is +0.12 [−0.53, +0.77] in the previous three years and −0.73 [−1.72, +0.25] in the following three. The contemporaneous estimate survives Holm adjustment across six unemployment and schooling comparisons. A [second implementation](check.py) using explicit country and year indicators reproduces the coefficient and interval.

The difference is +2.32 [1.30, 3.34] in 38 low- and middle-income countries and +2.01 [0.65, 3.37] in 46 countries with consistent labour surveys. The [six alternative calendars](spacing.csv) all give positive unadjusted differences. The adjusted intervals include zero in the four calendars with enough data. Each calendar uses a different subset of 14 to 38 countries. The [735 periods](windows.csv.gz) overlap and share countries. The tests describe economic histories with both kinds of growth. The assignment to each group is an observed outcome of the same economy.

The [frequency comparison](persistence.csv) gives a different way of reading the school results. Upper-secondary ratios rose in 70% of periods when adult employment fell and 67% when it rose. For tertiary the figures were 81% and 79%. In the following three years the four percentages were 67%, 66%, 70% and 74%. Thus, where the jobs picture diverged sharply, the continuation of school expansion remained common.

## Why did unemployment rise?

The distinction between cyclical unemployment, job search and structural mismatch matters for this comparison. A recession reduces hiring across age groups. People leaving school can spend time searching for a first job. Employers can also demand qualifications that applicants lack. These explanations can coexist. See [OpenStax on the business cycle](https://openstax.org/books/principles-economics-3e/pages/21-3-what-causes-changes-in-unemployment-over-the-short-run) and [search and structural unemployment](https://openstax.org/books/principles-economics-3e/pages/21-4-what-causes-changes-in-unemployment-over-the-long-run).

**Employment and participation.** Let E be the share working and L the share working or looking for work. Unemployment equals 100 × (1 − E/L). I calculated the change attributable to each term in both orders and averaged the two. Across 139 countries, periods of rising youth unemployment averaged a 3.05-point increase. The decline in employment contributed 6.17 points and the fall in participation offset 3.12. Restricting the comparison to 87 low- and middle-income countries gives +5.62 and −3.24 for a net increase of 2.38. The [arithmetic](decomposition.csv) describes changes in the observed rates. It cannot identify who stopped looking, who lost a job or who never found one.

**The wider economy.** In [1,890 periods in 140 countries](channels.csv), a one-point fall in adult employment went with 0.90 points more youth unemployment [0.68, 1.13], holding GDP growth fixed. A ten-log-point increase in real GDP per person went with 1.44 points less youth unemployment [0.61, 2.26] at fixed adult employment. These estimates barely change when the two enrolment ratios enter. The employment association is 0.62 points in 88 low- and middle-income countries and 0.99 in 78 with consistent survey observations. A one-point increase in adult unemployment went with 2.03 points more youth unemployment in the [joint model](system.csv). The latter is a measure of shared labour-market conditions. Adult unemployment in the World Bank panel is derived from the all-age and youth series. The [direct comparison](system.csv) uses the separately published ILO 25-and-over rate.

**Beyond students.** In [35 countries with a common survey](search.csv), a one-point fall in adult employment went with 1.16 points more unemployment among youth outside education [0.61, 1.71]. Employment among them fell by 0.92 points. In 26 countries with comparable unemployment duration counts, the corresponding increase in youth unemployment was 1.15 points. Spells lasting at least a year accounted for 0.66 points and shorter spells for 0.49. The two separate duration estimates missed the multiple-test threshold. The data measure the stock of people looking for work, including those with previous work experience. They cannot distinguish slow first-job entry from job loss.

**Job mix.** I added 16 indicators individually to the economic comparison. The number of jobs recorded in national surveys also moved inversely with youth unemployment. Productivity is mechanically linked to the number working because the measure divides output by employment. At fixed output, losing jobs raises measured productivity. The [sector and pay comparisons](structure.csv) cover farming, industrial and service employment, manufacturing, public administration, wage employment, formality, real monthly pay and urbanization. Coverage varies considerably. Only 32 countries enter the formal share comparison and 36 the pay comparison. I excluded shares outside 0–100 and used the already logged pay series.

## Does schooling change the response to the economy?

An increase in the high-skilled share of employment went with more upper-secondary enrolment and more youth unemployment during the same three years. The [occupation comparison](skills.csv) gives +0.89 and +0.39 points respectively per point of high-skilled employment share. The upper-secondary association fell to +0.13 [−0.19, +0.45] and the unemployment association to +0.04 [−0.41, +0.50] in 35 countries with direct occupational surveys. The modelled series also gives weaker evidence when the number of jobs replaces the share. The survey and modelled samples cover different countries. I used the sum of managers, professionals and technicians in ISCO-08 for the survey check.

The [interaction tests](interactions.csv) ask whether unemployment responds differently to changes in output and adult employment when schooling is growing or already widespread. In the modelled histories, every ten additional points of initial tertiary enrolment increased the unemployment response to a one-point fall in adult employment by 0.16 points. In the survey histories it was 0.04 [−0.06, +0.15]. The [additional comparisons](levels.csv) allow the response to vary with initial income, unemployment, participation, urbanization and the shares of wage and farm employment. The schooling interaction weakens. Differences in the starting labour market can account for much of the apparent interaction. The association between GDP growth and unemployment was also weaker when tertiary enrolment rose rapidly in the modelled histories. That comparison did not replicate in surveys.

**Completion.** The [cohort comparison](cohorts.csv) matches unemployment to the years pupils would have been in school. In 121 countries, a five-point rise in youth unemployment went with 1.57 points more upper-secondary completion. Holding adult employment and unemployment fixed raised this to 2.77 [0.84, 4.70]. Keeping the school survey programme constant reduced it to 1.24 [−0.04, +2.52]. In 45 countries with consistent school and labour surveys it was 0.35 [−1.04, +1.74]. The [China and Turkey studies](../youth-studies/README.md) provide a more direct way to study the incentive to stay in school when jobs open up for those with little schooling.

**Feedback.** The [joint model](system.csv) compares all directions across six measures. The contemporaneous unemployment association is strong. A rise in adult unemployment also predicts a subsequent fall in youth unemployment. This is consistent with recovery after a common shock. In the [country holdouts](forecast.csv), adding economic and schooling changes to the baseline and unemployment history did not improve three-year forecasts. The mean absolute error for youth unemployment was 3.38 points using past youth unemployment and 3.41 with all changes. For upper secondary, a model with initial levels alone gave 5.97 points of error and the model including economic changes gave 5.95. The history model estimates the coefficient on the previous change from the training countries.

## China

Between 2019 and 2023 Chinese real GDP per person grew by 18.69 log points, while adult employment fell 1.45 percentage points. Youth unemployment rose 4.88 points, upper-secondary gross enrolment rose 8.24 and tertiary gross enrolment rose 17.99. Of 76 countries with rising GDP per person and all five measures, China had the largest youth unemployment increase. In the 28 where adult employment also fell, the median decline in adult employment was almost identical to China's. The median change in youth unemployment was −0.06 points. The [country comparison](china_peers.csv) uses common dates, and the direct ILO series gives the same ranking.

A [four-year comparison fitted without China](china.csv) gives a contribution of −2.23 points from GDP growth and +1.15 from adult employment in the two-variable model. These are the contributions of the two changes alone, excluding starting conditions, country and year effects. China's unusually large increase warrants a separate explanation. The [vocational expansion](../china-tertiary/README.md) and [graduate examinations](../china-choices/README.md) document a large graduating class and intense competition for public-sector work. These records do not measure the rate of job finding among new graduates. China’s revised urban unemployment measure excludes students and covers a different age group. I used the international series throughout this comparison.

## Reproduction

The [plan](PLAN.md) set out the timing and outcomes. The six variables give 30 directed comparisons per timing. I corrected the count in the plan before publication. I used the local editions of Hernán and Robins, *Causal Inference: What If*, chapters 19–21, for time-varying confounding, Huntington-Klein, *The Effect*, chapter 18, for earlier trends and Hyndman and Athanasopoulos, *Forecasting: Principles and Practice*, chapter 5, for baseline comparisons. I treated the additional interaction checks as exploratory. The observed relationships can reflect common shocks, feedback and changes in the composition of the labour force. No national comparison here identifies a causal response of families to unemployment.

Run the scripts below in this directory with Python 3.11, pandas, NumPy, SciPy, statsmodels and Matplotlib. The analysis uses the frozen [youth panel](../youth-global/panel.csv.gz), [direct ILO estimates](../youth-global/direct.csv.gz), [age surveys](../youth-global/age_series.csv.gz), [economic series](../../did-economy/econ.csv.gz) and [observed jobs](../../did-economy/observed.csv.gz). The completion comparison uses [survey pairs](../youth-global/completion_exposure.csv). To rebuild the two survey inputs from the ILOSTAT archive under ~/overnight-research-local/massmech-ilo, pass the argument --rebuild to skills.py and search.py. The [occupation counts](skill_survey.csv.gz) and [duration counts](duration.csv.gz) are supplied to permit replication independently of the archive.

    python3 triad.py
    python3 channels.py
    python3 growth.py
    python3 check.py
    python3 forecast.py
    python3 cohorts.py
    python3 interaction.py
    python3 levels.py
    python3 skills.py
    python3 search.py
    python3 plot.py

The joint test adjusts 30 directed coefficients in each timing and 60 across both. The country groups, source checks and timing alternatives share observations. Adjustments within the other tables are by comparison family, with the additional job-mix and interaction checks pooled within each sample. Coverage and weights are reported in each table. The 73-country comparison requires both growth histories and a full nine-year window. The 140-country analysis only requires the three-year changes. The six-year analysis requires the following three years as well. National comparisons exclude the US.
