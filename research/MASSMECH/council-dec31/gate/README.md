# Did the employer enforce the advertised education minimum?

One employer who advertised for a four-year degree called back an applicant whose résumé reported some college. It also called one of three degree holders. That was the only callback among 33 experimental applications that reported less schooling than the advertised four-year degree. The case establishes an exception at the callback stage. The data give us little basis for estimating how common such exceptions were.

The comparison uses the 4,870 résumés that Bertrand and Mullainathan sent to 1,323 job ads in Boston and Chicago. Their experiment randomized names and examined racial differences in callbacks. Their Table 7 reports which ads asked for education. This analysis asks a separate question about the same records. How did employers respond to the educational background on the résumé when the ad gave a minimum? [Original study](https://doi.org/10.1257/0002828042002561) · [OpenIntro data documentation](https://vincentarelbundock.github.io/Rdatasets/doc/openintro/labor_market_discrimination.html)

## Who could have been screened out?

| Advertised minimum | Ads | Ads sent a résumé below it | Callbacks below it | Callbacks meeting it | Ads sent both |
|---|---:|---:|---:|---:|---:|
| High school | 12 | 0 | 0/0 | 0/46 | 0 |
| Some college | 68 | 7 | 0/9 | 17/243 | 6 |
| Four-year degree | 57 | 18 | 1/33 | 10/187 | 17 |
| All explicit rules | 137 | 25 | 1/42 | 27/476 | 23 |

Two résumés sent to four-year degree ads did not report a level. Across the 23 ads that saw résumés on both sides of the stated minimum, 20 called neither side, two called only applicants meeting the requirement, and one called both. An ad that saw only degree holders cannot reveal how the employer would have treated someone with less education. In 37 of the 57 degree ads, every résumé reported a degree.

## How did degree holders fare in the same vacancy?

For each ad we subtract the callback rate of résumés reporting less than a degree from the rate of those reporting a degree. Each ad gets one vote. We omit résumés with unreported education and require both groups in the same ad.

| Education rule | Mixed ads | Ads with a callback | Degree gap, percentage points |
|---|---:|---:|---:|
| No stated minimum | 512 | 107 | +3.81 |
| High school or some college | 26 | 4 | −1.28 |
| Four-year degree | 17 | 2 | −1.96 |

The degree gap at four-year ads was 5.77 points smaller than at ads with no stated minimum. The 95% interval runs from 15.50 points smaller to 3.96 points larger. Restricting the comparison to some college versus a degree gives a difference of −6.44 points. Comparing only résumés in the same high or low quality group gives −2.76 points. The six feasible comparisons all have Holm-adjusted p-values of one. No ad had applicants on both sides sharing both the quality group and the randomized name group.

The apparent degree advantage at ads with no stated minimum is sensitive to which occupations we include. Reweighting these ads to the city and job composition of the degree ads gives −2.33 points. A single Boston manager vacancy accounts for that reversal. It was the only control in its cell and called all the applicants reporting less education and none reporting a degree. Requiring five control ads per city and job category brings the comparison back to +3.8 points. We also report the results of omitting each cell in turn.

What these callbacks can tell us is limited by the design. The researchers selected résumés to fit jobs, and degree holders differed in honors, employment gaps and other characteristics. A broad category such as some college may conceal a qualification the employer regarded as equivalent. These data record responses to experimental applications. They do not measure hiring or a family's decision to seek more education.

## Reproduction

The public CSV is available from [OpenIntro via Rdatasets](https://vincentarelbundock.github.io/Rdatasets/csv/openintro/labor_market_discrimination.csv). Save it as source.csv in this directory. The script verifies the archived version by checksum. Run python3 gate.py followed by python3 review.py with pandas, numpy and scipy. The second script reproduces the central counts and the weighted gap independently in SQLite. The protocols are PLAN.md, coding.md and review-plan.md.

The outputs contain aggregates. applications.csv gives the schooling categories, exceptions.csv gives ad-level counts and intervals, within.csv gives mean gaps with ad bootstrap intervals, contrasts.csv reports the between-group differences and multiplicity adjustment, occupation.csv gives the city and job comparisons, and cells.csv and leverage.csv show the support checks. balance.csv gives the résumé differences. The source file includes experimental names and has no role in the published outputs.
