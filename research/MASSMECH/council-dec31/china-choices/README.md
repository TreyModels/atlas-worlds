# China’s graduate admissions and examination demand

Between 2023 and 2025, Chinese universities admitted **88,400 more master's students** while **860,000 fewer people** registered for the national master's entrance examination. There were 23.26 admissions per hundred bachelor’s graduates in both years. The number of graduates grew by 7.7%, almost exactly the growth in admissions. The registration count fell 18.1%. A larger graduating class can sustain expansion even when the entrance examination attracts fewer candidates.

![China’s graduate admissions and examination demand](choices.png)

| Entry year | Master’s exam registrations | Master’s admissions | Bachelor’s graduates | Qualified civil service applicants | Applicants per opening |
|---|---:|---:|---:|---:|---:|
| 2019 | 2,900,000 | 811,300 | 3,947,157 | 1,379,300 | 95 |
| 2023 | 4,740,000 | 1,148,400 | 4,937,346 | 2,597,700 | 70 |
| 2024 | 4,380,000 | 1,185,700 | 5,189,540 | 3,033,000 | 77 |
| 2025 | 3,880,000 | 1,236,800 | 5,317,400 | 3,416,000 | 86 |
| 2026 | 3,430,000 | | | 3,718,000 | 98 |
| 2027 | 3,470,000 | | | 3,450,000 | |

The master's figures come from the Ministry of Education's examination announcements and annual education bulletins. The civil service figures count applicants who passed the eligibility review for central government posts. The [source table](inputs.csv) links to each release or report. The [graduate figures](../china-degrees/graduates.csv) include academic and vocational bachelor’s programmes. The [opening counts](../china-hiring/slots.csv) come from the national recruitment plans. I use the entry year throughout. Applicants ordinarily register in the preceding autumn. The 2027 civil service count is the number qualified at the review deadline.

## Which applicants accounted for the decline?

A [published breakdown](https://www.jfdaily.com.cn/wx/detail.do?id=821622) puts the share of current graduates among master's exam registrants at 51.56% for 2023 and 48.18% for 2024. Applying those shares to the ministry’s totals gives about 2.44 million and 2.11 million current graduates. They account for roughly 334,000 of the 360,000 fall. The corresponding number per hundred bachelor’s graduates fell from 49.5 to 40.7. The [same figures](https://lib.kmu.edu.cn/info/1102/9429.htm) appeared in another account. I could not establish the original sampling frame for the shares. This calculation is indicative. The national totals come from ministry releases.

The numerator and denominator describe different populations. Some people apply years after graduating. Others receive a recommendation that exempts them from the examination. Under the [ministry’s rules](https://www.moe.gov.cn/srcsite/A15/moe_778/s3261/202410/t20241008_1156243.html), candidates admitted through this route cannot also register for that year’s national examination. The admissions count includes these entrants. Neither the registrations nor admissions per hundred graduates measure an individual transition probability. The change in registrations could partly reflect a shift in the route to a degree.

## Did the exam route get smaller?

The [2025 education survey](https://kaoyan.eol.cn/e_ky/zt/report/2025/content02.html) counts 872,200 planned places through the national examination at universities, up 13,000 from 2024. It excludes recommendations, separate exams, research institutes and party schools. There were 19,000 more professional master's places and 6,000 fewer academic master's places. The survey reports that the share of planned places assigned by recommendation was broadly stable. The [2024 report](https://www.eol.cn/e_ky/zt/report/2024/content01.html) describes a similar pattern.

The [scale comparison](competition.csv) gives 5.10 registrations per planned place in 2024 and 4.45 in 2025. The coverage differs, so these ratios cannot be read as odds of admission. The increase in places open to the examination gives little support to an explanation based on a shrinking exam route. The counts cannot identify how many individual candidates would have registered in the absence of a recommendation.

## What did applicants see in the labour market?

The [revised urban unemployment series](../china-youth/README.md) gives rates of 17.6%, 17.7% and 18.0% for people aged 16–24 in September 2024, 2025 and 2026, just before the autumn application period. The corresponding rates for ages 25–29 were 6.7%, 7.2% and 7.4%. The series excludes students. It describes the labour market facing new entrants, including those considering their options as graduation approached. There are only three comparable autumns.

From the 2023 to the 2026 competition, the number passing the civil service review rose by 1.12 million, against an increase of 1,019 advertised openings. In the same interval the share of openings requiring postgraduate qualifications rose from 7.8% to 11.0%. In the 2027 competition, the number passing review fell while master’s registrations rose slightly. People can apply to both examinations. The two totals tell us little about whether the same individuals chose a government job over another degree.

The [2019 vocational expansion](../china-tertiary/README.md) provides a documented example of a government increasing places in response to employment pressure. The master's figures show how far that explanation can be taken. The supply of places continued to grow even as the exam drew fewer candidates. Over 2023–25 the increase in bachelor’s graduates alone would have sustained almost exactly the observed rise in admissions at the initial ratio.

## Reproduction

Run `python3 compare.py` using pandas and `python3 figure.py` using Matplotlib. The [route table](routes.csv) subtracts the reported increase from the 2025 plan to recover the 2024 comparison. The [comparison](comparison.csv) and [changes](changes.csv) retain the unrounded calculations. The annual announcements round registrations to the nearest ten thousand. The 2027 civil service count refers to those who passed the review by 26 October 2026. Blank cells denote unavailable figures. See the [plan](PLAN.md) for the comparison.
