# Where did the extra high-school pupils go?

Between 2021 and 2024 the ordinary share of upper-secondary admissions rose in **29 of 31 provincial systems**. In 25 it rose in every year. In 24 provinces ordinary intake grew while vocational intake fell. Across China, ordinary admissions rose by 1.31 million, vocational admissions fell by 707,000, and the combined total rose by 606,000. The vocational series here excludes technical schools. The [national series](../china-progression/README.md) adds those schools back as a separate check.

Nine provinces had fewer junior-secondary graduates. Together they had 150,315 fewer junior graduates and 133,927 fewer upper-secondary entrants, yet ordinary admissions rose by 105,565. Ordinary intake grew in seven of the nine. The share of ordinary admissions rose from 64.90% to 71.46%, close to the change in the other 22 provinces, from 64.93% to 71.18%. This is a change in the type of schooling offered and taken up even where overall numbers contracted.

## The shift in intake

| Change, 2021–24 | All provinces | Fewer junior graduates | More junior graduates |
|---|---:|---:|---:|
| Junior graduates | +1,110,890 | −150,315 | +1,261,205 |
| Ordinary admissions | +1,312,487 | +105,565 | +1,206,922 |
| Vocational admissions | −706,586 | −239,492 | −467,094 |
| All admissions in scope | +605,901 | −133,927 | +739,828 |
| Ordinary admissions attributable to graduate numbers | +644,548 | −96,762 | +741,310 |
| Attributable to admissions per graduate | −223,010 | +3,274 | −226,284 |
| Attributable to the share going to ordinary high school | +890,948 | +199,053 | +691,896 |

Write ordinary intake as junior graduates times total admissions per graduate times the ordinary share. First divide the change in ordinary entrants between total intake and the share using midpoint weights. Then split the total intake change between junior graduates and admissions per graduate, again with midpoint weights. This accounts for all of the change in each province. The table sums those local contributions. Treating China as a single unit instead gives +655,996, −243,498 and +899,990. Holding initial provincial shares of total intake fixed still yields a 6.31-point shift toward ordinary schools, close to the actual 6.32 points.

Admissions per graduate is a ratio of same-year counts. It can exceed 100, as in Qinghai and Shanghai, and does not follow individual pupils. The change in the ordinary share could reflect school allocation, student preferences, migration or reporting. The [earlier comparison](../china-earlier/README.md) shows that ordinary schooling gained share before 2021 and that the shift subsequently became steeper.

## Classrooms and places

The number of first-year classes in ordinary high schools rose from 183,835 to 210,686. There were more such classes in 30 provinces. The mean number of pupils per class moved from 49.28 to 49.24. The 1.31 million additional pupils in the first grade were accommodated through more classes. Counting the schools and their classes separately gives about 796,000 additional pupils associated with more schools, 524,000 with more first-year classes per school and −5,000 with class size. These are changes in operating classes. They cannot date the decision to build a school or measure unused capacity.

The net increase of 1,170 schools includes 1,251 more stand-alone senior high schools, 109 fewer combined secondary schools and 28 more twelve-year schools. The [2023 national plan](https://www.moe.gov.cn/srcsite/A06/s3321/202308/t20230830_1076888.html) explicitly called for expanding ordinary high-school places. The [2022 ministry explanation](https://www.moe.gov.cn/fbh/live/2022/54414/mtbd/202204/t20220428_623030.html) allowed local differences in the balance between vocational and ordinary education. Both statements are relevant to the interpretation. The observed change began before the 2023 plan.

## Sources and checks

The [Ministry of Education tables](moe.csv) give junior and ordinary enrolment, admissions, graduations and grade counts. The [additional tables](moe_extra.csv) give nontechnical vocational admissions, schools and class counts. Each row contains its source URL. All 16 tables sum exactly to the national rows across 31 provinces, and all ordinary grade counts add to the overall enrolment. Some junior systems have a fourth grade, so the first three junior grades alone need not sum to the total.

Run `python3 analysis.py` and `python3 groups.py` with pandas and NumPy. The [provincial changes](changes.csv) and [group comparisons](groups.csv) report the full decomposition. An independent reviewer reproduced all 32 rows and checked the table definitions.
