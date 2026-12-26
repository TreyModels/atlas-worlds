# Rural service coverage at the transition from 20% to 50% national enrolment

Across four school levels only one country pair met the comparison rules. In upper secondary, Ghana reached 50% six years after its 2007 baseline. Cameroon remained below 50% through its last observation, 18 years after its 2005 baseline. Ghana started with higher rural electricity access and rural vaccination coverage. One pair gives no cross-national estimate of the contribution of either service.

|National gross enrolment stage|Eligible first 20% crossings|Rural electricity, rural vaccination and income available|Reached 50% in follow-up|Matched pairs|
|---|---:|---:|---:|---:|
|Primary|7|0|0|0|
|Lower secondary|13|5|2|0|
|Upper secondary|28|11|1|1|
|Tertiary|81|7|0|0|

Use the first observed crossing from below 20% in the national, both-sex UIS gross enrolment series. Exclude countries that enter the series above the threshold, crossings bracketed by more than five years and jumps straight to 50%. Time is measured to the first report of at least 50%. Reporting gaps can delay that date. Keep countries that have yet to reach 50% at their last report. The sample reflects the period of available data and cannot represent early expansion worldwide.

Use same-year rural electricity access and Maddison GDP per capita. For vaccine coverage take the most recent preferred DHS rural DPT3 survey ending within the previous five years, including the baseline year. The 294 survey estimates cover 76 systems from 1990 to 2025. DPT3 records vaccination among eligible young children. It measures one health service and can differ from access to clinics. World Bank rural electricity figures can include source estimates. No missing survey or threshold is filled. Match without replacement within five calendar years, five enrolment points, and 0.25 log income points. Require one country to exceed the other's baseline by at least ten percentage points on both service measures. A survey sampling interval could change whether a pair meets that criterion.

The companion tables include every eligible crossing, the service and income values, time to the endpoint or last observation, the censoring indicator in the pair file, and DHS survey IDs and values. run.py downloads the rural inputs and uses archived UIS OPRI (February 2026), UIS SDG (November 2026), and Maddison Project GDP data.

[DHS indicator definition](https://api.dhsprogram.com/rest/dhs/indicators?f=json&indicatorIds=CH_VACC_C_DP3) · [World Bank rural electricity](https://data.worldbank.org/indicator/EG.ELC.ACCS.RU.ZS) · [UIS data](https://databrowser.uis.unesco.org/) · [Maddison Project Database](https://www.rug.nl/ggdc/historicaldevelopment/maddison/)

## Strict timing sensitivity

Run `python run.py --strict` to measure electricity in the last observed year below 20% and require the rural vaccine survey to end on or before that year, within five years. Joint coverage by stage stays at 0, 5, 11 and 7 systems. Ghana and Cameroon still qualify (31.4% and 19.5% rural electricity, 75.8% and 59.3% rural DPT3). With four eligible upper-secondary pairings and no replacement, the matching rule picks Cameroon and Cambodia instead. Both were below 50% at their last reports, 18 years after crossing 20%. One tertiary pair qualifies under strict timing. Vietnam reached 50% after 17 years. India's last observation was at 15 years, before Vietnam's event time. Neither strict pair establishes which country reached 50% faster.
