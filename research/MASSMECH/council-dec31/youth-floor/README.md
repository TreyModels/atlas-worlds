# Are job prospects worse for those who stop at the old floor?

The most informative comparison would be between otherwise similar people who stopped at junior secondary and those who finished high school. The published series usually combine primary and lower-secondary education in the basic group, upper and post-secondary non-tertiary in the intermediate group, and college or university in the advanced group. The broader categories give a longer history.

I compared the difference in unemployment changes between the basic and tertiary groups during the school years of two cohorts. The outcome is the difference in upper-secondary completion between the cohorts. The table gives the percentage-point change in completion associated with a five-point increase in the basic-minus-tertiary unemployment gap. Each comparison uses the same countries, dates and labour source for all three levels of education.

| Labour-force ages | Economies | Pairs | Completion change | 95% interval | Holm p |
|---|---:|---:|---:|---:|---:|
| 15–24 | 40 | 277 | +0.68 | −0.42 to +1.77 | .435 |
| 20–24 | 38 | 258 | +0.86 | +0.02 to +1.69 | .132 |
| 25–29 | 42 | 309 | +0.96 | +0.09 to +1.84 | .127 |
| 25 and older | 51 | 467 | +0.71 | −0.50 to +1.92 | .435 |

The direction is consistent across age groups, but none of the four estimates survives the adjustment. Adding country effects reduces the 20–24 estimate to +0.46 [−0.58, +1.50] and the 25–29 estimate to +0.65 [−0.41, +1.70]. The exact lower- versus upper-secondary contrast at 15–24 is −0.24 [−1.50, +1.02]. The employment-to-population gap for basic versus tertiary schooling is similarly imprecise. The distinction between labour conditions and school behaviour is particularly hard to make at young ages, when some people classified as having basic education are still studying.

The [completion timing](../youth-global/README.md) and [education-specific labour study](../youth-level/README.md) address different questions. The first compares the experience of two cohorts while in school. The second asks whether job access changed for workers who had already reached different levels of schooling. Neither establishes what an individual could have earned had they stopped school earlier.

Run `OPENBLAS_NUM_THREADS=1 python3 school.py` with pandas, NumPy and SciPy. The input is the frozen [education-specific ILO table](education.csv.gz), with sources listed in [sources.csv](sources.csv), and the [completion exposure table](../youth-global/completion_exposure.csv). The [full results](results.csv) include each level separately, a joint model, the gap and the gap with the tertiary rate held fixed. All control for initial completion, starting unemployment by education, income per person and growth, survey spacing and year. Intervals cluster by country. See [the plan](PLAN.md).
