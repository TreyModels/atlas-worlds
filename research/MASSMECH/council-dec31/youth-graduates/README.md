# What happens when more young people graduate?

The unemployment gap between young and older workers was already widespread when secondary and tertiary schooling were rare. What changed in China from 2019 to 2023 was the size of that difficulty relative to the rest of the labour market. The difference between youth and adult unemployment grew by 5.29 percentage points. The median change among the other 27 growing economies with falling adult employment was −0.06 points.

## Was the age gap already there?

I used the [age-specific ILO survey histories](../youth-global/age_series.csv.gz). Each comparison uses the same country, year and source for ages 15–19, 20–24, 25–29 and 25 and over. Before 2019 the unemployment rate at ages 20–24 exceeded the rate for ages 25 and over in every observed year in 166 of 168 countries. Requiring five observations leaves 102 of 104. The median country’s gap was 8.48 percentage points. The comparison with ages 25–29 alone gives a smaller gap of 5.15 points.

The age gap is visible even where relatively few young people finished secondary school. In 27 countries I found 59 survey years with upper-secondary completion below 25% and tertiary gross enrolment below 10%. The unemployment rate at ages 20–24 exceeded the rate for ages 25 and over in all 59. In the 13 countries with wage and salaried employment also below a quarter of employment, the median gap was 3.84 points. The [threshold comparisons](baseline.csv) describe those years. The cutoffs are descriptive. This sample is defined by schooling levels in each year. The [age data](age_gap.csv) cannot tell us how long any individual spent looking for work. A persistent age difference can result from a succession of brief searches or from long spells of unemployment.

## Did more graduates mean higher unemployment?

I kept the [same 28 countries](peers.csv) where GDP per person grew and the share of adults aged 25 and over working fell between 2019 and 2023. Unemployment among the labour force aged 15–24 was higher than among adults in 27 in each year. The gap widened in 14. China went from 6.86 points to 12.14, the largest increase. The adult rate fell by 0.41 points while youth unemployment rose by 4.88. The share working at ages 25 and over can fall even as unemployment falls if fewer adults participate.

![Completion, first degrees and youth unemployment](graduation.png)

I used three different measures of graduation. None gives a reliable positive association with the change in youth unemployment.

| Measure | Countries including China | Rank correlation with youth unemployment change | China |
|---|---:|---:|---:|
| Modelled upper-secondary completion | 26 | −0.16 | +8.75 points |
| Gross first-degree graduation ratio | 14 | −0.15 | +12.27 points |
| Annual tertiary graduates, levels 5–8 | 7 | 0.00 | +39.6% |

The first-degree ratio measures the number graduating from first-degree programmes at ISCED 6 or 7 relative to the population at the theoretical graduation age. It excludes short-cycle tertiary education. The [UIS series](degree.csv) comes from the [February 2026 release](https://download.uis.unesco.org/bdds/202602/OPRI.zip), indicator GGR.6T7. The [secondary series](../completion/uis.csv) estimates completion among older cohorts. It measures attainment several years after the end of school. I also used the official-age population times completion as a proxy for the number completing. The proxy assumes the age distribution remains comparable and cannot recover annual graduations.

The [direct counts](counts.csv) come from [Eurostat](https://doi.org/10.2908/educ_uoe_grad02) for Austria, Germany, Iceland, Norway, Romania and Switzerland and the Chinese Ministry of Education for China. These seven countries have the relevant endpoints in these inputs. The Chinese total combines short-cycle, bachelor’s and postgraduate graduates in regular programmes. The scope of the Chinese and European counts can differ. This is a check on scale. The [wider comparison](wider.csv) includes 76 growing economies. The first-degree correlation is +0.06 in the 42 with both endpoints. For upper-secondary completion it is −0.16 in 71.

**How much does the international comparison explain?** I fitted the relation without China and multiplied each slope by the difference between the Chinese change and the average change among the available peers. For the first-degree ratio the result is −2.72 points. Leaving out Mongolia gives −0.07. Mongolia’s first-degree ratio rose 21.19 points while youth unemployment fell 9.52. The secondary estimate is −2.68 points, with an interval from −6.15 to +0.78. The analogous count proxy gives −0.04. The [joint estimates](estimates.csv) are especially unstable. China’s GDP growth also exceeds the range in the other 27, so adjusting for it requires extrapolation. These estimates give no defensible share of China’s increase attributable to graduating more pupils.

## Did the jobs become more formal?

Wage employment is a measure of employment status. It includes jobs with and without formal protection. In 24 of the 28 countries the share of workers earning a wage or salary increased. Only 13 saw an increase in the share of the working-age population in wage jobs. Neither change ranks countries by their increase in youth unemployment. The rank correlations are −0.02 and −0.03. In China the wage share rose from 60.44% to 61.55% while the estimated proportion of people aged 15 and over in wage work fell from 38.87% to 38.63%. I calculated the latter as the wage share times the employment rate. A larger wage share can coincide with fewer jobs per person. The [direct informality comparison](formal.csv) is much smaller. Four of nine countries with consistent surveys saw an increase in the formal share of employment. Among workers aged 20–24 the share rose in three of six. Neither comparison includes China.

The [age-specific comparison](age_changes.csv) has 15 countries with consistent sources at both dates. The median change in unemployment was +1.27 points at 15–19, −0.35 at 20–24 and −0.34 at 25–29. The [education decomposition](mix.csv) is smaller still. In the seven countries with complete counts by education at ages 20–24, unemployment rose by an average of 0.62 points. Changing the distribution of qualifications among people in the labour force accounts for 0.09 points, keeping the average unemployment rates at each qualification fixed. Changes in rates within groups account for 0.53. This uses the average of the two endpoint weights and rates. The sample excludes China. It shows how little a change in the composition of the labour force explains in these seven cases.

## The size of the Chinese graduating class

| China | 2019 | 2023 | Change |
|---|---:|---:|---:|
| Upper-secondary graduates excluding technical schools | 11.84m | 12.76m | +0.92m |
| Short-cycle and bachelor’s graduates | 7.59m | 10.47m | +2.88m |
| All regular tertiary graduates including postgraduate study | 8.22m | 11.49m | +3.26m |
| Share of surveyed graduates waiting for work | 12.3% | 21.0% | +8.7 points |
| Unemployed aged 15–24 | 8.99m | 12.53m | +3.53m |

The [Chinese series](china.csv) links the [2019 bulletin](https://www.moe.gov.cn/jyb_sjzl/sjzl_fztjgb/202005/t20200520_456751.html) and [2023 bulletin](https://www.moe.gov.cn/jyb_sjzl/sjzl_fztjgb/202410/t20241024_1159002.html) to the [national graduate counts](../china-degrees/graduates.csv) and the [graduate destination surveys](../youth-studies/README.md). I removed technical schools from the earlier vocational total to match the later coverage. The increase in senior high school graduates was about 712,000, and the comparable vocational increase was about 204,000. The two levels should not be added as labour entrants. A secondary graduate may continue to college.

**If only the class had grown**, keeping the 2019 waiting share fixed, the extra 3.26 million graduates would add about 401,000 people waiting for work. Applying the rise in the waiting share to the larger 2023 class adds another 999,000. The [midpoint calculation](waiting.csv) attributes 543,000 to class size and 857,000 to the higher waiting share. Either order puts the larger contribution on the increase in waiting. The surveys covered 32 institutions in 2019 and 45 in 2023. Applying the shares to national counts is illustrative. Waiting for work is a destination at the time of the survey. The unemployment estimate is an annual labour-force measure. Some graduates are over 24 and others continue studying.

The [labour-force scenarios](scenarios.csv) ask a different question. Suppose half the additional tertiary graduates were in the 2023 youth labour force and 40% of those were unemployed. Removing that group from both numerator and denominator would lower the rate by 0.51 points, about a tenth of the 4.88-point rise. Even if every extra graduate were under 25, active and unemployed, the one-year comparison gives 3.56 points. This extreme calculation holds everyone else fixed. It says nothing about graduates from earlier years still looking for work or displacement of other workers.

What jobs were available? The [World Bank’s China Economic Update](https://documents1.worldbank.org/curated/en/099062002232318248/pdf/P1757970fbdcf3053096ae006cda0a3e01a.pdf#page=38) reports that the ratio of vacancies to applications for college graduates fell from 1.6 in 2018–19 to 1.0 in 2020–22. For all workers the decline was from 2.0 to 1.7. The [central civil service comparison](../china-degrees/access.csv) shows a different pressure. Openings accepting a short-cycle qualification fell from 560 in 2019 to 272 in 2023, as total openings rose from 14,537 to 37,100. Openings accepting bachelor’s degrees rose substantially. These results give reason to investigate the mix of jobs and the qualifications they require. An unemployed graduate and a graduate working in a job requiring less education are different cases.

## Reproduction

Run `python3 peers.py`, `python3 ages.py`, `python3 baseline.py`, `python3 china.py` `python3 formal.py` and `python3 plot.py` in this directory with pandas, NumPy, SciPy and Matplotlib. The [plan](PLAN.md) describes the comparison. The scripts use the existing [economic histories](../youth-triad/README.md), [Eurostat archive](../../council-dec30/graduates/data/grad02.json), and the frozen [graduation ratios](degree.csv) and [labour counts](attainment.csv.gz). To reconstruct the two latter inputs from the local UIS and ILO archives, run `python3 data.py --rebuild`. The formality table uses ILOSTAT EMP_NIFL_SEX_RT_A and EMP_3IFL_SEX_AGE_RT_A. Use `python3 formal.py --rebuild` to recreate it. The age-specific comparison uses only unflagged observations. For the 28-country comparison I use the World Bank distribution of ILO estimates for ages 15–24 and the derived 25-and-over rate from the earlier study. The survey comparisons use observed age-specific rates. For the education decomposition I require one common survey source, complete counts and agreement with the reported totals to within 2%. The figures describe associations and accounting scenarios. They cannot identify the effect of the additional graduates on unemployment.
