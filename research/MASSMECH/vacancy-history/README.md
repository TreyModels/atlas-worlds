# Massification and Its Mechanisms · Philippine household evidence, 1993–2022

How far did the expansion of schooling reach? In 1993, a quarter of Filipinos aged 25–34 in the bottom two household asset quintiles had completed at least secondary school. In 2022, nearly half had. Among those in the top two quintiles, the proportion rose from 80% to 92%. Over the same period the gap between the two groups widened in education beyond secondary school.

In [the Philippine manuscript](../philippines/massification2%20v7.md), I proposed three reasons why expansion might continue once a school system was in place. Families sought a better livelihood. Employers wanted workers who could do the job and a cheap way to identify them. The state stood to gain revenue it could spend on any of its purposes. I called the interaction of these three interests the surplus motor.

The [household evidence](predictions.md) supports one part of the argument. Participation continued to grow well beyond the cities and the better-off households. The surveys also show how much access to social insurance varied with schooling. They leave open whether the prospect of a job led families to keep a child in school, how much a diploma saved employers in recruiting costs and how much revenue the state gained from educating a cohort. Each of the three parties could have benefited without those benefits causing further expansion.

![Secondary completion and education beyond secondary among adults aged 25–34, by current household wealth group, Philippines, 1993–2022](wealth.png)

## Where the gap moved

The [seven Philippine Demographic and Health Surveys](dhs_sources.csv) describe successive groups of people at the same ages. I compared the top two and bottom two quintiles of the household asset index within each survey. A person's earnings after leaving school can affect the assets recorded at interview. These comparisons tell us how schooling was distributed among adults by their current circumstances. They cannot recover what their parents could afford when they were children.

| Ages 25–34 | 1993 | 2022 | Change in percentage points, pointwise 95% interval |
|---|---:|---:|---:|
| Completed at least secondary, national | 53.9% | 72.7% | +18.77 [16.39, 21.15] |
| Completed at least secondary, rural | 39.1% | 63.3% | +24.24 [21.06, 27.43] |
| Completed at least secondary, urban | 65.8% | 79.5% | +13.71 [10.45, 16.98] |
| Gap in completing at least secondary, top minus bottom | 55.14 points | 44.04 points | −11.10 [−14.57, −7.62] |
| Gap in education beyond secondary, top minus bottom | 45.47 points | 53.14 points | +7.67 [3.69, 11.65] |
| Gap in going further among those who had reached at least secondary completion | 34.93 points | 39.63 points | +4.70 [−1.05, 10.44] |

Sources are the [survey estimates](dhs.csv) and [changes](differences.csv). Higher education includes people who left without a degree. The last row changes the denominator. Among people in the bottom two quintiles who had finished secondary school, the share who went further rose from 31.8% to 38.1%. For those in the top two, it rose from 66.7% to 77.7%. The estimates allow for little change in the gap among secondary completers even though the gap across all adults of this age clearly widened. At ages 30–39 the corresponding changes in the three gaps were −8.35, +8.90 and +6.13 points. The last interval there narrowly excludes zero [0.15, 12.11].

I separated these changes after inspecting the survey estimates. In each group, the proportion with education beyond secondary equals the proportion reaching at least secondary completion multiplied by the fraction of those completers who went further. I varied each fraction in turn, holding the other at its average across the two dates. At ages 25–34, the rise in secondary completion accounted arithmetically for 8.0 points of the 10.3-point gain in higher education in the bottom group and 8.5 of 17.9 points in the top group. The rest came from changes in the fraction going further, weighted by how many qualified in each group. These [components](progression.csv) are descriptive point estimates. The surveys followed different people at the two dates.

A similar calculation separates urban population growth from changes in schooling within urban and rural areas. Of the 18.77-point national increase in secondary completion, [0.49 points](urban.csv) came from the shift in the urban share and 18.28 from changes within the two areas. Current residence can reflect migration after schooling. The calculation addresses the changing urban share alone.

## What would make another year of school worth paying for?

A credential can attest to a skill, improve an applicant's rank or qualify someone to apply in the first place. I used *relational floor* for the third of these. If families judge that their children need a credential to remain eligible, they may continue to pay for school even when the earnings advantage of a graduate falls. The surveys let us check where participation fell short. They do not establish that families made this calculation.

Among 18–20-year-olds, attendance in the survey school year rose from 34.6% in 2003 to 73.7% in 2022. Secondary attendance rose from 7.9% to 41.5%, accounting for 33.61 of the 39.12 additional percentage points, or 86%. Attendance above secondary rose from 26.1% to 32.0%. A longer secondary cycle can keep young adults in secondary school at ages when earlier cohorts had already left it. These figures compare the same age range and use a common denominator for all levels within each year.

In 2022 the share of 18–20-year-olds who were out of school without a secondary diploma was 23.6% in the bottom two quintiles and 9.3% in the other three. The [earlier calculation by last grade completed](../motor-test/ph/floor.csv) places 12.78 of the 14.25 points separating those groups below Grade 10. The [comparison with the manuscript's predictions](predictions.md) explains the small difference in denominators across the two calculations. A claim about families voluntarily withdrawing a child despite having the means to pay would require evidence on motives, resources at withdrawal and alternative qualifications.

## Work and public revenue

In 2022, reported coverage by the Social Security System or the Government Service Insurance System rose from 17.8% among 25–34-year-olds below secondary completion to 46.4% among those who stopped at secondary and 71.1% among those with higher education. I gave each age and sex combination equal weight within each group. Dependants can have coverage, so these percentages measure a connection with social insurance. They cannot tell us how many of the respondents themselves held formal jobs.

[National series](economy.csv) show that the wage and salary share of employment rose from 50.1% to 62.9% between 1993 and 2022. Real GDP per person rose to 2.21 times its 1993 value. Tax revenue rose from 13.68% to 14.62% of GDP. Multiplying these two series puts implied real tax receipts per resident at 2.36 times the initial level. Most of that increase follows from the growth of income per person. The calculation cannot assign any particular part of that growth to schooling. The separate government education expenditure series in these files ends in 2009.

[Lower-secondary enrolment](providers.csv) illustrates a difficulty with using the number of private pupils as evidence of household demand. From 1998 to 2017 the estimated private roll rose from 1.07 to 1.33 million, yet fell from 19.7 to 14.9 pupils per 100 people of the official age. Public enrolment rose from 2.92 to 6.23 million, or from 53.8 to 69.8 per 100. These gross ratios include pupils outside the official age range. The type of school alone gives no measure of what families paid.

## Survey checks and replication

The [design](design.md) recorded the longer comparisons after earlier Philippine analyses. This is an exploratory study. The additional splits by credential, the upper three quintiles and the arithmetic in [progression.csv](progression.csv) followed inspection of the estimates. Intervals are pointwise and do not adjust for the number of comparisons. I left a measure blank where the survey lacked the necessary information. The 1998 recode had no observations in the separate completed-secondary category, so I omitted the secondary-completion measure for that year.

At a common age and sex composition the national increase was 19.29 points. A threshold of ten reported years gave 21.22 points. The 2022 country-specific grade codes gave 72.76% for at least secondary completion, close to 72.70% in the standard recode. As a check on the comparability of successive surveys, I also compared people born in approximately 1964–68 as they aged. Their estimated share with at least secondary completion changed by −1.93 points [−5.03, 1.17]. Sampling, migration and survival can all change who appears in this comparison.

The code uses people present the previous night, DHS weights HV005 and clusters HV021. It uses HV022 strata except for approximate strata from HV023 in 2003 and HV024 in 2008, when the main field was missing or gave singleton strata. The program forms linearized scores at the cluster level and accounts for covariance within survey contrasts. It uses a t critical value within waves and independent-wave standard errors for changes. It requires at least 100 people, 20 clusters, ten observations on each side of an outcome and no more than 15% weighted missingness. Standardized estimates require at least 15 people in every age and sex cell. Published sample sizes round to tens.

Run the following from this directory in a working copy. The first two commands use only the released aggregates. The third uses the adjacent [national data](../motor-test/README.md) and [fiscal series](../surplus-motor/fiscal/prepare.py). Their input hashes appear in [input_hashes.txt](input_hashes.txt). The last command needs licensed Philippine DHS household member recodes in separate year folders and the separate wealth indices for 1993 and 1998. [inputs.py](inputs.py) documents the directory layout and [dhs_sources.csv](dhs_sources.csv) lists the input hashes. Keep those files in private storage. No individual survey records accompany this release.

```sh
python3 verify.py
python3 plot.py
python3 economy.py
python3 trends.py /path/to/licensed/Philippines
```

Python 3.10 was used with pandas 2.3.3, NumPy 1.24.3, SciPy 1.15.3, pyreadstat 1.3.8 and Matplotlib 3.10.9. To check the original archive before regenerating anything, run `shasum -a 256 -c SHA256SUMS`. The figure is also available as a [PDF](wealth.pdf).

## Appendix · What employers advertised

The [Subic comparison](subic/README.md) links the dated advertisements and distinguishes an explicit diploma requirement from an alternative. The [additional years](early/README.md) document the wider wording search. The [call-centre examples](private.md) and [supermarket listings](other.md) illustrate how the job, branch and written description affect what can be inferred. [Government posts](public.md) have item numbers that permit closer matching. The [price calculation](price.md) compares scheduled starting pay at the same grade over time. The posting scripts used lxml 6.2.1 and PyMuPDF 1.28.2. None of these sources links employers to the people surveyed.
