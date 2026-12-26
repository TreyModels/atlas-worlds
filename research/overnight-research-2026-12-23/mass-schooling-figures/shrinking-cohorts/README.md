# Why did upper-secondary enrolment grow as the eligible population fell?

From 2000 to 2019, 29 systems in the original comparison had a flat or falling population at the official ages for upper secondary. In fact, all 29 recorded a decline. Upper-secondary enrolment rose in 18. The comparison includes systems with pupil and age counts at both endpoints and the same official upper-secondary duration at those endpoints. The 11 systems where enrolment fell provide a comparison. [Country-by-country scorecard](scorecard.csv) · [Original selection](../youth_count_changes.csv)

## Did more pupils finish primary?

I estimated how many primary completers belonged to the cohorts due to occupy the upper-secondary grades in each endpoint year. In 14 of the 18 expanding systems, the records support that calculation. The estimated number of primary completers grew in six and **fell in eight**. Upper-secondary enrolment grew faster than the estimated number of primary completers in all 14. Using the upper-secondary resident population to estimate cohort size extends the comparison to 17 systems. All 17 show the same result. The direct administrative check uses new entrants to the last primary grade. It covers five expanding systems at both cohort-aligned endpoints. Upper-secondary enrolment outgrew that measure in all five.

| System | Change in estimated primary completers of the appropriate ages | Change in estimated lower-secondary completers of those ages | Change in upper-secondary enrolment |
|---|---:|---:|---:|
| Cambodia | +110% | +168% | +179% |
| Indonesia | +7% | +34% | +123% |
| China | −21% | −4% | +69% |
| Morocco | +45% | +26% | +111% |
| Cuba | −12% | −11% | +48% |
| South Africa | −7% | −5% | +34% |

In Cambodia, a much larger group reached the end of lower secondary. In China and Cuba, upper-secondary enrolment grew even though both estimated groups of completers shrank. Across the 14, upper enrolment outgrew estimated lower-secondary completers in 13. This ratio can rise through entry into upper secondary, longer stays, repetition, migration or a change in classification. The completion records give a check on what pupils ultimately achieved. Upper-secondary completion improved in 16 of the 17 expanding systems with estimates at both dates. The median gain was 14 percentage points. Completion also improved in all eight systems with these data among the 11 where pupil numbers fell.

Lower-secondary completion rose by a median 12.7 percentage points across the 17 expanding systems with records, against 1.0 point across eight with falling enrolment. The corresponding primary completion gains were 1.5 and 0.1 points. These are unweighted changes in national modelled rates. Some systems already had nearly universal primary completion. A raw count of countries with rising primary rates obscures how much further pupils went after primary school.

## Which came first?

I used all 29 systems for the timing test, including the 11 where upper-secondary enrolment fell. Each comparison measures three years of growth, leaves a full year between the periods and measures growth over the following three years. On identical records I also ran the test in reverse. In 28 systems, growth in lower-secondary enrolment preceded growth in upper-secondary enrolment (partial correlation +.31, 95% interval +.10 to +.52). Reversing that sequence gave −.05 [−.23, +.13]. The difference was +.36 [+.14, +.59]. It survives a Holm correction across the five directional contrasts with sufficient data (adjusted p = .012). Accounting for prior growth in the outcome gave +.37 forward and −.01 in reverse.

Earlier growth in final-grade primary intake also preceded upper-secondary enrolment growth (+.30 in 23 systems). Its forward and reverse estimates were harder to distinguish. For estimated primary finishers the forward correlation was +.18 [−.02, +.37]. Upper-secondary teacher growth gave +.14 [−.20, +.48] in 14 systems, and the reverse estimate was near zero. On the 96 windows with both lower-secondary enrolment and upper-secondary teachers, the forward correlations were +.45 and +.15. Both are imprecise on this smaller sample. Dropping all windows that touch 2012 or 2013 to check sensitivity to changes in education reporting leaves only early windows in this design. The lower-secondary forward estimate falls to +.08 [−.36, +.53]. The full-period result supplies evidence about timing. We cannot call it a stable effect across reporting periods. [Models and intervals](timing_models.csv)

## Did governments add places and teachers first?

I compared the first sustained increases in each series against the 2000 level. At the 10% threshold, two consecutive annual counts must clear the threshold. A missing observation can obscure an earlier crossing. The table assigns an order only when missing years cannot change it. A series can cross temporarily during 2000–2019 even if its endpoint gain is smaller.

| First sustained 10% rise among the 18 expanding systems | Systems |
|---|---|
| Upper-secondary teachers first | Cambodia, Iceland |
| Upper-secondary pupils first, teachers later | United Kingdom, Uruguay |
| Pupils and teachers in the same year | Cuba, Indonesia |
| Cannot order the two increases | 12 systems, including seven with no 2000 teacher count |
| Real government spending on upper secondary first | Chile, Iceland, Morocco |
| Upper-secondary pupils first, government spending later | Uruguay |
| Cannot order spending against pupils | 14 systems without a 2000 spending baseline |

The teacher series counts staff in public and private institutions together. All seven expanding systems with teacher counts at both endpoints added teachers, and five of the seven increased teachers faster than pupils. The records establish that staffing expanded. They establish an early staffing increase in only two systems at this threshold. At a 5% threshold teachers led in one, pupils in three and the two crossed together in three. The 15% check also gives mixed sequences. The government spending series is specific to upper secondary, in constant purchasing-power dollars. It includes recurrent costs.

Of seven expanding systems with comparable public and private pupil counts at both endpoints, six added public pupils. In Iceland, private enrolment increased by about 3,345 while public enrolment fell by 2,238. A public pupil count measures use of a place. We lack comparable dates or counts for new public seats across these 29. The World Bank Education Statistics senior-secondary pupil/classroom series returns only two observations, both for Albania, outside this sample. Public-only teacher records in the archived Eurostat extract cover only the UK among the 18 during 2000–2019, with six years and no 2000 baseline. These limits prevent a general test of whether governments built classrooms first. [World Bank classroom series](https://api.worldbank.org/v2/country/all/indicator/PER.SR.PCR?source=12&format=json&per_page=30000) · [Sector definitions](../private-public-findings.md)

## How to read the cohort estimates

For upper-secondary year t, each grade j from zero through official upper duration minus one corresponds to an expected last-primary-grade year t − j − lower duration − 1. For each such year I multiplied the population of last-primary-grade age by its modelled primary completion rate measured four years later. I summed over the upper grades. For the lower-secondary estimate I used the same original populations and the lower completion rate four years after the expected last lower grade. UNESCO measures completion among youth three to five years above the intended final-grade age. The four-year shift centres that band. Shifting by three or five years leaves the 14-of-14 primary result unchanged. These are estimates for the same birth cohorts under standard grade progression. They cannot follow individuals who migrate, repeat or enter late. Durations within the interval can change. [UNESCO indicator definition](https://www.uis.unesco.org/sites/default/files/medias/fichiers/2025/07/Metadata-4.1.2.pdf)

For the alternative estimate I multiplied the upper-age resident population by the mean of the aligned primary rates. It assigns equal weight to the upper grades and allows population change between primary and upper-secondary ages. It gives estimates for Canada, Chile and the UK, which lack early single-age counts for the main calculation. St. Vincent and the Grenadines lacks the required completion series. The modelled primary-finisher series is retrospective and cannot serve as a real-time forecast.

The directional models use country and anchor-year effects and preceding official upper-age population growth. Each direction uses identical country-years for a given driver. Systems need two windows, and models need eight contributing systems. Overlapping windows share observations across anchors. Intervals allow for dependence within each system. The pointwise intervals and clustered tests do not incorporate uncertainty in the modelled historical completion rates. The all-sector teacher and sector enrolment series have different coverage. These comparisons do not assign a share of growth to a particular government or household decision.

## Research questions and replication

1. In the original 29 systems, did the number of primary completers who could reach upper secondary grow enough to explain the rise in upper-secondary pupils? Does the answer change with the cohort dates, administrative intake or population measure?
2. Did lower-secondary enrolment or upper-secondary staffing lead later pupil growth on the same dates used to test the reverse order?
3. In the 18 expanding systems, which rose first relative to 2000: pupils, teachers or government spending? Where can public provision be measured separately?

The archived [annual inputs](annual.csv) contain the national UIS, Eurostat and population extracts for these systems. The main sources are the OPRI February 2026 and SDG November 2026 releases used in the [earlier study](../youth_hashes.json) and the earlier [primary intake and final-grade ages](../../cross-level-dec26/inputs.json). Real spending uses X.PPPCONST.3.FSGOV. The capital share (XSPENDP.3.FDPUB.FNCAP) is included as a share of institutional spending. A change in that share alone cannot measure investment in new places. [Country changes and age sensitivities](country_changes.csv) · [Timing by country and threshold](timing.csv) · [Cohort inputs by year](aligned.csv) · [Paired windows](windows.csv)

Run from this directory with Python, NumPy, pandas and base R. The archived annual input suffices. To rebuild that input in the full repository, supply the OPRI ZIP path with the --build option.

```sh
python analysis.py
Rscript timing_models.R
python scorecard.py
Rscript verify.R
```
