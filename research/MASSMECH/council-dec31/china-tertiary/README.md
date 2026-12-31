# China expanded college admissions to address employment pressure. When did those students graduate?

In March 2019 China proposed a million additional places in higher vocational education. The government cited employment and the shortage of skilled workers. The [implementation plan](https://www.moe.gov.cn/srcsite/A07/moe_737/s3876_qt/201905/t20190513_381825.html) extended recruitment to veterans, laid-off workers, migrant workers and farmers. Some admitted late could start in spring 2020. The [government announcement](https://app.www.gov.cn/govdata/gov/201903/06/436270/article.html) and the [ministry’s account of the programme](https://www.moe.gov.cn/jyb_xwfb/xw_zt/moe_357/jjyzt_2022/2022_zt07/gushi/202205/t20220510_626246.html) distinguish this expansion from ordinary recruitment.

Short-cycle admissions grew by **1,147,805** in 2019. This was 93% of the increase in regular undergraduate admissions that year. Bachelor’s admissions grew by just 91,290. Three years later the number of short-cycle graduates rose by **963,584**. The timing holds within China. Across its 31 provincial systems, the changes in admissions in 2019 and graduations in 2022 correlate at **0.965**. The rank correlation is 0.950. After expressing each change as a percentage of its previous class, the correlation is 0.910. Removing any one province gives 0.958 to 0.972.

![Changes in admissions and graduation](../youth-global/china_graduation.png)

The ministry reports 1.165 million in the 2019 expansion programme and 1.574 million in 2020. These are programme totals. The net increase in all short-cycle admissions in 2020 was 407,218. Counting programme admissions as additional entrants each year would exaggerate the change. A separate [2020 graduate employment policy](https://www.moe.gov.cn/jyb_xwfb/moe_176/202005/t20200525_458563.html) expanded master's enrolment and routes from junior college into bachelor's programmes. In the published counts, master's admissions rose by about 179,000 between 2019 and 2020 and academic bachelor's transfers by 300,400. The [transfer series](../china-degrees/README.md) shows a peak in 2023 and a subsequent decline.

## What can be predicted from entering classes?

| Graduation year | Change in entrants three years earlier | Change in graduates | Provincial correlation |
|---|---:|---:|---:|
| 2020 | +75,256 | +128,753 | .939 |
| 2021 | +180,982 | +217,200 | .941 |
| 2022 | +1,147,805 | +963,584 | .965 |
| 2023 | +407,218 | +585,234 | .954 |
| 2024 | −169,563 | −128,650 | Unavailable |

For 2022, shifting the admissions change to two, four or five years earlier gives correlations of −.168, .359 and .004. The three-year slope is 0.79 extra graduates per extra entrant, with an HC3 interval of 0.70 to 0.88. These comparisons describe the location of the institution. They cannot link individual students or establish whether a province retained graduates.

Holding the 2021 ratio of graduates to the 2018 intake fixed separately for each province gives a forecast of 5.22 million graduates in 2022, compared with 4.95 million observed. For 2023 it gives 5.65 million against 5.53 million. The [2021 bulletin](https://hudong.moe.gov.cn/jyb_sjzl/sjzl_fztjgb/202209/t20220914_660850.html) includes 452,000 transfers from five-year programmes in the admissions total. The [2020](https://hudong.moe.gov.cn/jyb_sjzl/sjzl_fztjgb/202108/t20210827_555004.html) and [2022](https://hudong.moe.gov.cn/jyb_sjzl/sjzl_fztjgb/202307/t20230705_1067278.html) bulletins report those transfers separately. Removing them gives a fall of about 170,000 entrants in 2021. The ministry reports a fall of 180,300 on the alternative basis including transfers in both years. The national 2024 check predicts 5.48 million graduates, versus 5.40 million observed. The province comparison stops at 2023 because the provincial transfer counts are missing. The ratio is a count benchmark that can exceed one because different cohorts contribute to the same year. The change in the size of the entering classes captures the timing better than it captures the number of graduates every year.

## Did this account for the unemployment increase?

The two public distributions of ILO estimates agree that China's youth unemployment rate rose by a little over three points in 2021–23. They also agree that fewer young people were employed. They disagree on the direction of labour-force participation.

| Ages 15–24, 2021 to 2023 | ILO via World Bank | ILOSTAT direct |
|---|---:|---:|
| Youth unemployment rate | +3.16 pp | +3.33 pp |
| Participation rate | +1.02 pp | −1.11 pp |
| Labour force | +1.61m | −1.82m |
| Employed | −1.13m | −4.18m |
| Unemployed | +2.74m | +2.35m |

The first column uses the December 2026 World Development Indicators release and UN age counts. The second uses the direct ILO modelled estimates, with published labour-force counts. Both imply almost the same total population. The direct ILO data and the World Bank distribution give different participation estimates, especially in 2022. The release dates alone do not establish why. A claim that new graduates entered the labour force faster than jobs were created depends on which distribution is used.

The number of short-cycle graduates in 2023 exceeded 2021 by 1.55 million. That is a difference in annual flows. The number unemployed is a stock. To compare the scales I held the 2021 labour market fixed and added half of that extra class to the labour force, assuming 40% of the added workers were unemployed. This would raise the rate by **0.27 percentage points** under either series, about 8% of the observed increase. If both the 2022 and 2023 excess classes remained in the labour force, the same assumptions would give about 0.43 points. These are scenarios, not estimates of the actual effect. Some students would have entered the labour market earlier without the expansion. Others are over 24, continue studying or already have work.

The [Peking University graduate survey](../youth-studies/README.md) provides a separate check. The share waiting for work rose between 2021 and 2023 while the share entering further study fell. The [urban youth series](../china-youth/README.md) uses a different age range and changes definition in 2023. I kept it separate.

## Replication

The [regional tables](tertiary.csv) include source URLs for all 14 originals. The 2015–20 tables list ordinary bachelor and short-cycle courses together. From 2021 vocational bachelor programmes appear separately. A blank vocational bachelor intake in the 2023 provincial table is zero where total intake equals short-cycle intake and the vocational bachelor roll is zero. Every provincial sum reproduces the published national total for graduates, entrants and enrolment. These series exclude transfers into bachelor courses reported separately by the ministry.

Run `python3 flows.py` and `python3 labour.py` with pandas, NumPy and SciPy. The [lag comparisons](lag_checks.csv) and [forecast](forecast.csv) report the changes and province estimates. The [direct ILO estimates](ilo_vintage.csv) use the six public files identified by the indicator codes in labour.py. The [World Bank-based comparison](labour_change.csv) reads the frozen [global panel](../youth-global/panel.csv.gz). The [scenarios](scenario_checks.csv) report the sensitivity to labour-force entry and unemployment assumptions. For the year 2025, the [ministry bulletin](https://hudong.moe.gov.cn/jyb_sjzl/sjzl_fztjgb/202607/t20260706_1442870.html) reports 5.73 million short-cycle graduates. The regional data stop in 2024. The [national check](national_check.csv) uses the transfer-adjusted figure for 2021.

## How much of the rise was a change in the denominator?

Between 2019 and 2023, the two distributions agree on the size of the increase in unemployment. They differ somewhat on the loss of employment. The [count comparison](population.csv) uses the common years in the estimates for ages 15–24. The population for the direct ILO distribution is the labour force divided by the participation rate, which is rounded. The World Bank comparison uses UN age counts.

| Change, 2019–23 | China, World Bank | China, ILOSTAT | World, ILOSTAT |
|---|---:|---:|---:|
| People aged 15–24 | −3.61m | −3.61m | +31.73m |
| Employed | −7.24m | −6.72m | +15.38m |
| Unemployed | +3.53m | +3.50m | −6.12m |
| Outside the labour force | +0.10m | −0.39m | +22.47m |
| Unemployment rate | +4.88 pp | +4.97 pp | −1.40 pp |
| Unemployment change at initial labour-force size | +4.20 pp | +4.34 pp | −1.18 pp |

China had around **3.5 million more unemployed young people**. Holding the 2019 labour force fixed leaves 4.2 to 4.3 points of the increase. The smaller denominator adds about two thirds of a point. At the average employment rate for the two years, the shrinking youth population accounts for about 1.5 to 1.6 million of the decline in employment. The fall in the share working accounts for the remaining 5.2 to 5.7 million. The two distributions disagree on the labour-force change in 2021–23 but both put the number unemployed substantially higher.

Meanwhile China’s [tertiary roll](school_population.csv) rose by 12.42 million, from 47.00 million to 59.42 million. The gross ratio rose from 56.61% to 74.59%. Keeping the official-age population fixed at its 2019 size gives a 2023 ratio of 71.57%. The count increase thus accounts for about 15 of the 18 points in the gross ratio when calculated first. Tertiary students can be older than 24 or employed. A change in the number enrolled cannot be subtracted from the change in the number working.

Run `python3 population.py` with pandas to reproduce the [comparison](population_plan.md). The count decomposition uses the average of the two endpoint rates for the population term and the average of the two endpoint populations for the rate term. The unemployment comparison instead holds the initial labour force constant and attributes the rest to the denominator. These are accounting identities.
