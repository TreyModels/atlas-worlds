# What changed for pupils who just passed?

Two pupils sit the same English language examination. One initially receives 179 marks and a D, the other 180 and a C. A school can request a review. Even after those reviews, the pupil who started at 180 was much more likely to hold a C. By age 19, pupils on that side of the boundary were also more likely to have completed an upper secondary qualification equivalent to two A levels.

In Texas the boundary fell later in a pupil’s education. Passing the high school exit exam on the last scheduled attempt was associated with more students entering public colleges in the state. The study could follow them for seven years. The difference in the share who received an associate or bachelor’s degree was small, with an interval that includes zero.

These cases help explain why families might care about a credential well before an employer asks to see it. A grade can affect the courses a pupil can take next. Both studies found differences in further study. The evidence leaves open whether admissions rules, pupils’ own decisions or other responses to the grade produced those differences.

## Six comparisons

Each estimate compares the higher side of the original examination threshold with the lower side. The entries are percentage points. They describe pupils near different boundaries in different systems.

| Setting and outcome | Difference | Pointwise 95% interval | Holm p |
|---|---:|---:|---:|
| Texas, public college enrolment in year one | +8.6 | +6.64 to +10.56 | <.001 |
| Texas, ever enrolled during follow-up | +4.2 | +1.85 to +6.55 | .0019 |
| Texas, associate or bachelor’s degree | −0.2 | −0.98 to +0.58 | .6171 |
| England, enrolled for a Level 3 qualification by 19 | +8.1 | +4.38 to +11.82 | <.001 |
| England, completed a full Level 3 qualification by 19 | +6.3 | +1.40 to +11.20 | .0241 |
| England, enrolled at Level 4 or above at 19 | +5.3 | +1.38 to +9.22 | .0241 |

Five comparisons cleared the 5% threshold after adjustment for six tests. The Texas degree comparison did not. The first-year and cumulative enrolment estimates concern overlapping groups. A test of their difference would require their covariance. The studies do not supply a common measure of how often the same pupils persisted.

## Texas

[Clark and Martorell (2014)](https://doi.org/10.1086/675238) studied 37,571 students who still needed to pass one or more sections of the Texas exit exam in the spring of their final high school year in 1993–97. The running score is the lowest margin above or below the pass mark among the remaining sections. Students could retake failed sections, pursue an alternative certificate or qualify for a waiver. Passing the exam left other graduation requirements in place.

The estimated difference in receipt of a diploma was 48.4 points by the end of summer, 42.0 within one year, 41.5 within two and 41.2 within three. The difference in receipt of the alternative GED certificate was −6.2 points. These figures help explain why the effect of crossing the pass mark and the effect of possessing a diploma are different quantities.

The difference in second-year enrolment was +0.5 points. The estimate for academic credits attempted was +0.33 credits. The college records cover public institutions in Texas. Students who moved away or attended private colleges could be missed. The estimated difference in annual earnings across observed years was about $26 (95% interval −$373 to +$425). This measure covers earnings reported under state unemployment insurance over seven to eleven years, including observations with zero earnings. It gives no hourly wage and cannot reveal which applicants employers screened out.

I used the [published paper](https://masteringmetrics.com/wp-content/uploads/2015/02/clark_martorell_2014.pdf), Tables 2 and 3, column 2, and the numerical estimates in the Figure A2 caption. These use separate quadratic fits on either side over the available score range. The plotted curves use a different polynomial. The authors examined the distribution of scores and prior characteristics and found little evidence of sorting. Those checks cannot rule out all differences between pupils on the two sides. The earnings calculation uses the authors’ standard error clustered by student.

## England

[Machin, McNally and Ruiz-Valenzuela](https://doi.org/10.1016/j.jpubeco.2020.104224) studied the 2013 English Language GCSE. I used the [June 2019 author manuscript](https://personal.lse.ac.uk/machin/pdf/sm%20sm%20jrv%20june%202019.pdf), Table 7 and Figure 7. All numbers here refer to that version. The adjacent comparison covers 1,409 pupils in 742 schools who took the Higher Tier paper. These were linked records with the required controls and a C or D both before and after review. The retained sample excludes, for example, a pupil whose initial C became a B. This selection could affect the comparison.

Among the pupils retained, the probability of a final C was 73.9 points higher at 180 than at 179. The [plan](PLAN.md) called this C or better. The sample restriction means every final pass in this comparison was a C. Reviews were selective and the final marks clustered at C. Using original marks avoids sorting directly on the reviewed mark, although the sample still depends on the final grade. Later resits were possible and were separate from reviews. I could not recover a comparable estimate for resits.

Table 7, panel F, column 5 gives the initial mark’s association with the final grade. Panels C–E, column 6 give the differences in later schooling associated with the initial mark, adjusted for baseline characteristics using probit models. The standard errors account for clustering in the school attended at age 16. Two adjacent marks leave no separate score slope to estimate. Column 4 uses a wider window and gives +7.3, +6.6 and +4.0 points. The unadjusted differences at 180 versus 179 in Figure 7 were +8.1, +6.1 and +5.2 points. The figure does not specify clustering. I used the age-19 definition in the appendix for Level 4, which covers the 2015/16 academic year alone. The full Level 3 measure uses an alternative rule for one missing administrative indicator in that year.

## Reproduction and scope

Two AI readers checked each set of published cells visually, including the signs and the precision of standard errors. These are recalculations from published aggregates. They do not reproduce either study from pupil records. The authors also use the original mark as an instrument to estimate the effect of the credential. I used the jumps at the original mark. Treating those as the effect of the credential itself would require ruling out other ways a pass or failure could alter a pupil’s choices.

Atlas Bridge recorded the retrospective [plan](PLAN.md) as 563c327c-1545-40c1-9a50-387e814ff34d. The normal approximations use published estimates and standard errors. Rounding half a last digit in either direction leaves the same five findings. The independent calculation checked the Holm adjustment against Bonferroni tests of every nonempty subset of the six comparisons. This correction covers neither the prior literature search nor other reported outcomes.

Run these commands in a copy of this directory with the Python 3.10 standard library. The two paper paths are optional and check the source versions. Compare the [Texas](texas.csv) and [England](england.csv) transcriptions with the tables and figures to verify the underlying judgments. The [results](results.csv) include all 21 estimates, units and rounding checks. The separate [verification table](check.csv) covers the six designated outcomes.

```sh
python3 -B compare.py
python3 -B compare.py /path/to/texas.pdf /path/to/england.pdf
python3 -B check.py texas.csv england.csv > check.csv
python3 -B verify.py
```
