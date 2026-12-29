# Which families gave more weight to the price of schooling?

In Korea, the share of pupils whose parents said low expenses mattered in choosing a school was 18.7 percentage points higher in the bottom socioeconomic quarter than in the top quarter. For a school’s good reputation the order reversed. Parents of pupils in the top quarter more often rated it important, by 8.2 points.

The [OECD reported the general pattern](https://www.oecd.org/en/publications/pisa-2022-results-volume-ii_a97db61c-en/full-report/component-13.html). I asked where both differences could be distinguished from zero within the same system after allowing for 32 estimates. **Seven of the 16 reporting systems met that test.** They were Colombia, Hong Kong (China), Italy, Korea, Latvia, Macao (China) and Portugal.

[![Survey gaps by system. Cost more often mattered to the lower quarter and reputation to the upper quarter in seven systems after adjustment.](priorities.png)](priorities.pdf)

## What parents answered

The [PISA 2022 parent questionnaire, pp. 12–13](https://www.oecd.org/content/dam/oecd/en/data/datasets/pisa/pisa-2022-datasets/questionnaires/PARENT%20QUESTIONNAIRE%20PISA%202022.pdf#page=12) introduced the alternatives families had when choosing the school their child attended. Parents or guardians could answer together. They rated each consideration separately. A family could attach importance to both cost and reputation even if only one local school was available.

Each estimate compares the share of pupils whose parents rated a consideration important or very important. I subtracted the share for the bottom quarter from the share for the top quarter in the same system. The [PISA index](https://www.oecd.org/en/publications/2023/12/pisa-2022-results-volume-i_76772a36/full-report/equity-in-education-in-pisa-2022_4008c06e.html) combines information about parental education, occupations and household possessions. An income comparison alone would use different groups.

## How many comparisons hold up?

| Evidence | Systems with both differences in the expected directions |
|---|---:|
| Directions of the point estimates | 14 of 16 |
| Separate 95% intervals | 10 of 16 |
| Simultaneous intervals for 32 estimates | 7 of 16 |
| Same intervals, OECD members | 5 of 8 |
| Same intervals, partner systems | 2 of 8 |
| Same intervals, no coverage or sampling warnings | 5 of 9 |

Germany had negative estimates on both items. The Dominican Republic had positive estimates on both. Neither system had two clear differences after adjustment. In the full comparison, 12 systems showed a clear gap toward the lower quarter for low cost and 10 toward the upper quarter for reputation. These counts include systems where only one difference was clear.

The distinction between priorities was clearer than the direction of both gaps. In 13 systems, the top-minus-bottom gap for reputation exceeded the corresponding gap for low expenses. Ireland illustrates the distinction. The gap for low expenses was −29.4 points. The estimate for reputation was +2.1 points and its interval included zero.

## Can we distinguish reputation from academic results?

A parent may value a school’s reputation because of how well its pupils perform. I added a separate question about pupils’ academic achievement. Even with simultaneous intervals across 48 estimates, the original seven paired results held. The top quarter more often emphasised academic performance in 14 systems. **In none of the 16 could I distinguish the gap for reputation from the gap for academic performance** under this conservative comparison. The data leave open whether parents sought social standing, instruction, examination results or a combination of these.

## Coverage and uncertainty

Seventeen systems distributed the parent form. The [published workbook](https://stat.link/qa7j9x) gives an overall response for Costa Rica in Table II.B1.6.24 but no corresponding socioeconomic differences in Table II.B1.6.25. The [coverage table](coverage.csv) keeps the entries for all 81 systems. A missing value supplies no evidence about the size of a difference.

Coverage was below 50% in Belgium and Germany and at least 50% but below 75% in Brazil, Hong Kong (China), Latvia and Panama for the first two items. The OECD flags sampling concerns for Hong Kong (China), Ireland, Latvia and Panama. Croatia has a coverage warning on academic performance only. The three-item comparison therefore has eight systems without either warning. The intervals reflect reported sampling uncertainty. They leave differences in who answered unresolved.

For each gap I used the published estimate plus and minus 3.163 standard errors for the 32 comparisons and 3.279 for the 48. These are normal approximations with a Bonferroni adjustment for 5% family error. For a difference between gaps I subtracted the upper endpoint of one interval from the lower endpoint of the other, then reversed the endpoints for the upper bound. This avoids assuming a correlation between answers that the tables do not provide. It can give wide intervals. The [plan](PLAN.md) sets out the comparison. The OECD chapter had already described the general direction before this analysis.

## Reproduction

Download the public workbook using the command below. The main calculation uses Python 3.10 or later. The independent check uses openpyxl 3.1.5. The figure uses Matplotlib 3.10.9.

```sh
curl -fLsS 'https://stat.link/files/a97db61c-en/qa7j9x.xlsx' -o chapter6.xlsx
python3 -B compare.py chapter6.xlsx >results.txt
python3 -B check.py chapter6.xlsx >check.txt
python3 -B figure.py
```

[All intervals](intervals.csv) · [Summary](summary.csv) · [Independent results](check.txt) · [Figure as PDF](priorities.pdf)

The family column gives the number of estimates used for adjustment. A value of one gives separate intervals. The pair field lists reputation first and cost second. A question mark indicates an interval that includes zero. Attainment refers to the item on high academic achievement in the school.

Source OECD (2023), [PISA 2022 Results, Volume II](https://doi.org/10.1787/a97db61c-en), Table II.B1.6.25. The intervals and comparisons are the research team's calculations.
