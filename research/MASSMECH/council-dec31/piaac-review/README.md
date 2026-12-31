# Independent review of the PIAAC comparison

The clearest change is in employees’ judgments about whether the usual hiring qualification is necessary for the work. Across 25 two-digit occupations with comparable support, 4.64 percentage points more employees reported that less schooling would suffice and 3.30 points fewer said more was needed. The share reporting a bachelor's degree or above as the usual entry requirement rose by only 0.67 points after holding the occupation distribution fixed.

## Survey coverage and wording

NCES designed the 2017 household sample for comparison with the combined US 2012/14 household sample. The two files cover ages 16–74. The earlier sample includes a supplemental study with oversampling. Use the weighting specific to each file. The survey areas were selected to minimize overlap between waves. Adding the variances assumes independence. The study does not follow the same employees or jobs over time. [NCES training](https://nces.ed.gov/training/datauser/PIAAC_07/assets/PIAAC_07_transcript.pdf)

The 2012 and 2017 US questionnaires have the same wording and routing for D_Q12aUS, D_Q12b and F_Q07b. The first item asks what qualifications an applicant would normally need today. The second asks whether that degree is necessary to do the job satisfactorily. The separate further-training question asks about the worker's present tasks. None records actual employer screening or independent job performance. [Earlier questionnaire](https://nces.ed.gov/surveys/piaac/final_en_bq.htm) · [2017 questionnaire](https://nces.ed.gov/surveys/piaac/2017-en-household-bq.htm)

D_Q04=1 isolates employees in their main jobs. The 167 and 61 records with a valid qualification requirement and missing employee status are excluded. None of the self-employed records gives the hiring requirement. There were 4,119 and 2,113 employees of all ages. Among 25–54-year-olds, 2,678 and 1,349 reported the usual qualification. Of those, 89 and 39 reported no formal schooling requirement and correctly skipped the follow-up. One and three positive requirements lacked an answer to the adequacy question. Excluding these unanswered cases yields the main comparison with 2,677 and 1,346 respondents. The stricter analysis of workers who answered the adequacy question includes 2,588 and 1,307.

The US and international codes map consistently. D_Q12A values 12, 13 and 14 correspond to ISCED 2011 levels 7, 8 and 9 and include bachelor's degrees or higher. D_Q12AUS_C category 3 includes associate degrees and is too broad for that threshold. The incumbent's qualification is recorded separately. B_Q01A=15 is a foreign qualification without sufficient detail to place it in the US sequence. ISCO2C identifies the current occupation. The codes above 96 are invalid for this exercise. The most recent start-year category covers 2006–12 in the first file and 2006 or later in the second. It should not be described as a common tenure interval.

## Replication

Both files contain 45 active paired jackknife weights. Each variance is the sum of squared deviations from the full-weight estimate. In both files every one of the 35 inactive replicates equals the full weight byte for byte. The standard error for the difference uses the sum of the two wave variances. Across common occupations we perturb each wave separately, recalculating cell means and the target occupation distribution. The sample support is held fixed. [NCES technical report, §8.3](https://nces.ed.gov/pubs2016/2016036_rev.pdf#page=143)

| Outcome | 2012/14 | 2017 | Raw change | Within common occupations | Standard error |
|---|---:|---:|---:|---:|---:|
| Bachelor's or above usually required | 32.57% | 35.63% | +3.06 | +0.67 | 1.60 |
| Lower qualification sufficient | 25.86% | 30.47% | +4.60 | +4.64 | 1.66 |
| Higher qualification necessary | 11.48% | 8.51% | −2.97 | −3.30 | 1.03 |
| Bachelor's required and lower sufficient | 8.62% | 11.09% | +2.46 | +1.53 | 1.16 |

The within estimates use the average of the two observed occupation distributions. Occupations with at least 20 people in both samples cover 2,349 and 1,220 workers. Their shares of the complete samples are 87.1% and 89.9%, respectively. Within these occupations the reported bachelor's requirement rose by 2.38 points, of which 1.71 points reflect the changing occupation mix. The three other contrasts give different divisions. A lower sufficient qualification gained 5.08 points, of which 4.64 came from within-occupation changes. The choice of first-year weights gives the same broad conclusion.

## Current employee evidence

Among workers with a positive schooling requirement and an adequacy answer, 15.64% in the first period and 12.55% in the second held less schooling than they said a new applicant would need. The strict intersection of lower own schooling, a lower adequate qualification and no reported need for further training was 4.39% and 5.12%. Its change was +0.73 points (95% interval −1.16 to +2.62). A worker may have obtained a job when hiring standards were different or gained experience after joining. Current attainment is not necessarily the attainment at hiring.

In the 72 auxiliary tests, the only two Holm rejections concerned the decline in reports that more schooling was needed, on common one- and two-digit occupation samples. These are related specifications. The stricter three-way test does not establish an increase in the number of incumbents who could work with less schooling than the usual hiring rule.

A useful external comparison is the BLS Occupational Requirements Survey, which asks about requirements for successful performance. Its 2018 fact sheet reports no formal minimum for 31.5% of civilian workers. The PIAAC 2017 share reporting no usual schooling requirement was 2.9% in this prime-age sample. The universes, measurement, dates and sampling weights differ. The discrepancy illustrates why the usual credential as reported by an incumbent cannot be equated with a formal minimum. [BLS fact sheet](https://www.bls.gov/ors/factsheet/2018/minimum-formal-education.htm)

## Files

Run python3 support.py, python3 review.py and python3 verify.py in this directory. The survey sources are read from the sibling piaac directory and never written out as individual records. The scripts require pandas, numpy and scipy. PLAN.md describes the alternative comparisons. review.csv presents those tests. parent.csv, pooled.csv and occupation.csv reproduce the primary results and direct standardization. The last script checks the main analysis's pooled estimates and standard errors against its rates.csv file. The independent checks use normal intervals, while the primary analysis reports t intervals.
