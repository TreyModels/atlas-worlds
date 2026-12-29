# Who spent more time in classes their parents bought?

In Korea in 2012, 15-year-olds in the highest quarter of the PISA index of family background reported 5.15 hours a week in commercial classes their parents paid for. Those in the lowest quarter reported 2.08 hours. The difference was 3.07 hours, with simultaneous 95% limits of 1.10 to 5.04 hours. The index combines economic, social and cultural circumstances. Each education system has its own four groups.

The [OECD survey](SOURCES.md) distinguishes those purchases from work with a personal tutor, who might have helped for free. It also asks how much time pupils spent on study their teachers assigned. If pupils from more advantaged homes spent longer studying in general, we might find a difference in paid classes even without a particular preference for them.

| Hours per week, top quarter less bottom | Median difference across systems | Positive estimates | Clearly positive | Clearly negative | Unresolved |
|---|---:|---:|---:|---:|---:|
| Parent-paid commercial classes | +0.15 | 48 | 12 | 0 | 52 |
| Study assigned by teachers | +1.58 | 63 | 35 | 0 | 29 |
| Personal tutor, paid or unpaid | +0.22 | 50 | 14 | 0 | 50 |
| Difference for commercial classes minus difference for assigned study | −1.27 | 4 | 0 | 14 | 50 |

Each row covers the same 64 education systems. We took the median after calculating each system's difference. Across the 64 systems the median gap in parent-paid classes came to about nine minutes a week.

## How much hinges on the comparison?

The commercial class difference was clearly positive in Japan, Korea, Poland and Spain among the 34 OECD members at the time. Eight partners also showed a clear difference, Hong Kong, Latvia, Peru, Shanghai, Singapore, Chinese Taipei, Thailand and Viet Nam. The [country estimates](contrasts.csv) retain OECD labels. Shanghai represents one city. Neither OECD membership nor the partner category defines national income.

Measured in hours, the difference between the two groups was usually larger for work teachers assigned. The evidence rules out an equal number of extra hours for the two activities in 14 systems. The direction changed in 24 systems when we compared proportions instead. In each of those systems the commercial class difference was smaller in hours but larger relative to the starting level. **No proportional comparison was clear** after accounting for uncertainty across the two activities and the full set of systems. The wide intervals leave open whether the same proportionate difference applies to both activities.

A group average could rise because more pupils attended commercial classes or because those already attending stayed longer. The survey does not price the hours. It cannot distinguish a family trying to keep a child from falling behind from one trying to get ahead of other families.

## Evidence and reproduction

We used the mean weekly hours and standard errors in [PISA 2012 Table IV.3.28](https://doi.org/10.1787/888932957460). Albania's entries were unavailable. The [source note](SOURCES.md) explains why the 2025 questions cannot extend this series. The [plan](PLAN.md) fixed the comparisons after inspecting coverage. No individual records entered the analysis.

Each [published mean](source.csv) for the top and bottom quarters received a normal interval. The Bonferroni adjustment covers 390 possible means across the 65 original systems, three activities and two groups. Opposite endpoints give conservative bounds on the differences without assuming independent survey estimates. The proportional comparison multiplies each group's commercial hours by the other group's assigned hours and takes the difference. It tests equal multipliers without dividing by a potentially small denominator. The [summary](summary.csv) includes the unadjusted sensitivity and ranges for counts consistent with the simultaneous intervals. Sampling error cannot account for all the ways respondents might interpret the questions differently.

Use Python 3.10 or later and xlrd 2.0.2. The [independent calculation](check.txt) checks the corners of the uncertainty intervals. It uses 1.96 for the unadjusted sensitivity. The exact normal quantile gives the same classifications.

```sh
curl -fLsS 'https://statlinks.oecdcode.org/982013061P1T005.xls' -o chapter3.xls
python3 -B compare.py chapter3.xls >results.txt
python3 -B check.py chapter3.xls >check.txt
```
