# China's urban youth unemployment

The revised 16–24 rate rose sharply each summer, then fell. The end-of-summer peaks barely changed across 2024–26. The annual increase from 2024 to 2025 came mostly from other months. In the first eleven months of 2026 the increase slowed, and the gap with workers aged 25–29 narrowed slightly.

## Comparisons within each definition

| Revised series | June | August | November | June to August | Net of 25–29 | Net of 30–59 |
|---|---:|---:|---:|---:|---:|---:|
| 2024 | 13.2% | 18.8% | 16.1% | +5.6 pp | +5.1 pp | +5.7 pp |
| 2025 | 14.5% | 18.9% | 16.9% | +4.4 pp | +3.9 pp | +4.5 pp |
| 2026 | 14.9% | 18.9% | 16.7% | +4.0 pp | +3.6 pp | +4.1 pp |

The older comparison subtracts each older group's own change across the same months. The rise is concentrated in ages 16–24. The [NBS population and employment department](https://www.stats.gov.cn/xxgk/jd/sjjd2020/202610/t20261019_1965632.html) attributes the July–August pattern to graduation season. These aggregate rates alone cannot identify which individuals entered the labor force, how long their searches lasted or how much of the increase was attributable to graduates.

| Comparison | Ages 16–24 | Net of 25–29 | Net of 30–59 |
|---|---:|---:|---:|
| 2024 to 2025, full year | +0.84 pp | +0.45 pp | +0.85 pp |
| 2024 to 2025, excluding July and August | +0.93 pp | +0.53 pp | +0.94 pp |
| 2025 to 2026, January through November | +0.14 pp | −0.07 pp | +0.07 pp |

Annual averages are unweighted means of the twelve monthly percentages, not pooled survey estimates. January–November comparisons pair eleven identical months. The published rates are rounded to one decimal. Differences near zero are descriptive. The old series rose from 14.26% in 2021 to 17.56% in 2022, a 3.30 point increase and 2.98 points net of ages 25–59. For February–June 2022 to February–June 2023, the increase was 2.60 points and 3.28 points net of ages 25–59. The legacy June–August changes were +3.1, +1.5, +1.4, −0.1 and −0.6 points across 2018–22. Different labor markets and student eligibility rules make the shift in seasonal shape difficult to interpret.

## Measurement

The [August 2023 NBS briefing](https://www.stats.gov.cn/sj/sjjd/202308/t20230815_1942020.html) announced the suspension of age-specific releases. June 2023 is the final legacy month. July–November 2023 are left blank. December 2023 starts a [revised series](https://www.stats.gov.cn/sj/zxfb/202401/t20240117_1946641.html) excluding enrolled students from each age group's labor force and unemployed population. The old 25–59 category was divided into 25–29 and 30–59. There is no overlap. Each rate uses the urban labor force in its age group as denominator, including both employed and unemployed. The [overall urban rate](https://www.stats.gov.cn/hd/lyzx/zxgk/202406/t20240619_1955075.html) still includes students who meet labor-force criteria.

The [NBS definition](https://www.stats.gov.cn/zs/tjws/zytjzbqs/tcsyl/202411/t20241115_1957491.html) uses a three-month search window and availability within two weeks. The [ILO standard](https://www.ilo.org/wcmsp5/groups/public/---dgreports/---dcomm/---publ/documents/publication/wcms_519717.pdf#page=32) generally uses the last four weeks or month, with classification by work, search and availability. Student status alone does not determine labor-force membership. [ILOSTAT](https://ilostat.ilo.org/dataviz/getyouth/) uses ages 15–24 for global estimates and 15–29 for some country breakdowns. Its global estimates cover the national population, including rural areas. The NBS urban 16–24 rates cannot be directly substituted for that series.

In March 2023, [NBS estimated](https://www.stats.gov.cn/xxgk/jd/sjjd2020/202304/t20230419_1938831.html) 96.37 million urban youth aged 16–24, 32.19 million in the labor force and 6.32 million unemployed. That is 19.6% of the labor force and 6.56% of the population. Of those unemployed, 3.86 million had already graduated. The other 2.46 million were mostly students looking for work as graduation approached. These counts cannot recover the revised rate because the number of employed students is also needed.

The NBS published additional rates by attainment for ages 25–59 in February–June 2023. High school unemployment fell from 5.2% to 4.4%, junior college from 4.1% to 3.9% and bachelor's or higher rose from 3.0% to 3.2%. These are separate age and education cells, not unemployment among recent graduates. See by-education.csv and the corresponding monthly source in nbs.csv.

## Sources and replication

sources.csv records primary definitions and the source of each month. The NBS monthly database returned HTTP 403. I used official NBS monthly releases for April 2022 to June 2023 and December 2023, with public transcriptions of NBS rates for earlier and later periods. The two published compilations overlap for March–December 2024 and agree in all 30 age-month observations. January 2023 for ages 25–59 remains missing. All 16–24 observations are present within each definition through November 2026. No month was imputed.

Run `python3 youth.py` followed by `python3 seasonality.py` using pandas and Matplotlib. Inputs are legacy.csv, nbs.csv and revised.csv. Outputs are monthly.csv, annual.csv, same-window means in comparable-old.csv and comparable-revised.csv, and percentage point contrasts in seasonal.csv and year-over-year.csv. The chart is in youth.png and youth.pdf. Missing values in the age columns denote unavailable observations or a group outside that month's definition.
