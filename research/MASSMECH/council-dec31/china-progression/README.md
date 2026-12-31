# China's upper-secondary intake, 2015–24

China added 2.14 million annual upper-secondary admissions over the period when technical schools are counted in both years. The number of junior-secondary graduates rose by 2.81 million. A larger graduating class accounts for an increase of 2.72 million admissions, offset by a decline of 0.58 million associated with fewer admissions per graduate.

Ordinary senior high schools accounted for all the net increase. Their intake rose by 2.40 million and their share of the combined intake rose from 56.99% to 64.29%. The larger graduating class contributed 1.65 million ordinary admissions, the lower aggregate intensity subtracted 0.35 million and the change in track shares added 1.10 million. Vocational admissions including technical schools fell by 0.26 million.

## Measurement

The Ministry of Education bulletins include technical schools through 2020 and exclude them from 2021. The 2020 table reports 6,446,607 vocational entrants, including 1,600,551 technical entrants. Subtracting those gives 4,846,056. The next year's bulletin reports 4,889,890, a rise of 43,834 on comparable coverage. The apparent decline of 1.56 million in the headline figures is a reporting change. [2020 table](https://www.moe.gov.cn/jyb_sjzl/moe_560/2020/quanguo/202108/t20210831_556364.html) · [2021 bulletin](https://www.moe.gov.cn/jyb_sjzl/sjzl_fztjgb/202209/t20220914_660850.html) · [2021 table](https://www.moe.gov.cn/jyb_sjzl/moe_560/2021/quanguo/202301/t20230104_1038067.html)

I used the junior-secondary school subtotal in the older tables, excluding adult junior schools. In 2020 the broader junior-secondary stage had 53,231 additional adult graduates. Using the school subtotal matches the bulletins. Every year's primary input agrees with the published bulletin to within rounding, and the detailed tables supply the exact counts for calculations.

I use two vocational definitions. The narrower one excludes technical schools in every year. The broader includes the technical-school intake reported by the Ministry of Human Resources and Social Security from 2021. These are national intake totals, including entrants from other ages and stages. The 2024 technical figure comes from public reproductions of the ministry bulletin, since its original PDF was inaccessible. The later technical counts are rounded more coarsely than the education tables. [2021](https://www.gov.cn/xinwen/2022-06/07/5694419/files/92476f85ea1748f3816775658bbd554f.pdf#page=8) · [2022](https://www.mohrss.gov.cn/SYrlzyhshbzb/zwgk/szrs/tjgb/202306/W020230620362129217161.pdf#page=8) · [2023](https://www.mohrss.gov.cn/xxgk2020/fdzdgknr/ghtj/tj/ndtj/202406/W020240617617024381518.pdf#page=8) · [2024 reproduction](https://www.tjnjdata.com/newsview/20260113160227)

The ratio of intake to same-year graduates is an accounting quantity. It is not an observed transition probability. In 2015 the broad ratio was 98.61% while the ministry reported a junior transition rate of 94.1%. In 2024 the broad ratio was 94.91%. The ordinary intake per junior graduate increased from 56.19 to 61.02 per hundred. [2015 bulletin](https://www.moe.gov.cn/srcsite/A03/s180/moe_633/201607/t20160706_270976.html) · [2024 bulletin](https://www.moe.gov.cn/jyb_sjzl/sjzl_fztjgb/202506/t20250611_1193760.html)

## Decomposition

Let J denote junior graduates, E total upper admissions per junior graduate, T total admissions, and Q the ordinary share. Then T = J × E and ordinary intake A = T × Q. For each product, the change equals the change in the first factor times the average second factor plus the reverse. The cohort and intensity contributions to T are each multiplied by the mean ordinary share, and the track term is the change in Q times mean T. Vocational intake uses the complementary share. The decomposition sums exactly and is descriptive.

| Scope and intake | Change, millions | Larger graduating class | Entry intensity | Track mix |
|---|---:|---:|---:|---:|
| Broad total | +2.139 | +2.715 | −0.577 | 0 |
| Ordinary, broad | +2.396 | +1.647 | −0.350 | +1.099 |
| Vocational, broad | −0.257 | +1.069 | −0.227 | −1.099 |
| Narrow total | +1.781 | +2.465 | −0.684 | 0 |
| Ordinary, narrow | +2.396 | +1.647 | −0.457 | +1.206 |
| Vocational, narrow | −0.615 | +0.818 | −0.227 | −1.206 |

The result depends on the chosen years. From the 2018 low to 2024, broad vocational admissions still increased by 0.185 million. The broader ordinary share increased by 5.56 points over that interval. The 2015–24 increase in total admissions would have been 2.767 million if admissions per graduate had stayed at the 2015 level.

Files annual.csv and tables.csv give the two inputs and all underlying URLs. The first is in ten thousands and the second in people. harmonized.csv and decomposition.csv show all calculations, with counts in ten thousands. Run python3 decompose.py with pandas and NumPy to regenerate the outputs.
