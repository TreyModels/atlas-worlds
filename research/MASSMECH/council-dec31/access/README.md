# When does an offer change the next step in schooling?

The most informative case here is Bogotá. A voucher increased the probability of finishing Grade 8 more than it increased the probability of finishing Grade 6. The additional pupils who reached Grade 8 had generally done so without repeating a grade. In Ghana and Kenya, the completion gains were closer to the gains at an earlier milestone.

## Comparable questions, different milestones

The entries below are percentage-point differences at a common follow-up within each study. Colombia and Ghana use unadjusted differences by lottery assignment among respondents. Kenya uses the discontinuity at the admission score threshold in the author's 80-point window. The last column tests the difference between the two effects on the same observations. Its intervals are pointwise 95% intervals.

| Setting | Earlier milestone | Later milestone | Later minus earlier |
|---|---:|---:|---:|
| Bogotá 1995, 1,147 respondents | Grade 6 completed +2.62 | Grade 8 completed +11.19 | +8.58 [3.46, 13.69] |
| Ghana, 1,980 respondents in 2013 | Ever enrolled in senior high school +34.81 | Completed senior high school +35.91 | +1.09 [−2.76, 4.95] |
| Kenya, 1,943 observations in the 80-point window | More than eight years completed +12.82 | At least 12 years completed +16.36 | +3.54 [−3.97, 11.05] |

For each study, subtract completion from the earlier milestone to define the fraction who reached the first milestone but stopped short of the second at follow-up. The last column is the negative of the change in this fraction. We used everyone in the assigned groups, including those who did not enroll. The result compares milestones and does not identify the effect on a pupil conditional on entering.

## Bogotá

In the 1995 PACES lottery, applicants had already secured a private-school offer. The voucher could be renewed if the pupil advanced. We used Grade 6 completion as the early milestone. This is a stronger requirement than simply starting Grade 6. The study measured whether a pupil started Grade 6 in private school, and the voucher increased this outcome by 6.29 points. Attending any school at follow-up increased by 1.86 points. The corresponding controlled estimates were 5.74 and 0.69. [Angrist et al. 2002, pp. 1537–42](https://eml.berkeley.edu/~saez/course131/angristetalAER02.pdf) · [MIT replication archive](https://economics.mit.edu/people/faculty/josh-angrist/angrist-data-archive)

| Status at follow-up | Winners, n=585 | Non-winners, n=562 | Difference in percentage points |
|---|---:|---:|---:|
| Finished Grade 8 without repeating | 412 | 329 | +11.89 |
| Finished Grade 8 after a repetition | 23 | 26 | −0.69 |
| Still in school below Grade 8 completion | 85 | 128 | −8.25 |
| Out of school below Grade 8 completion | 65 | 79 | −2.95 |

The first two rows explain the 11.19-point completion difference. The first row survived correction across all 106 tests (Holm p=.002). The difference in still attending below Grade 8 completion also survived (Holm p=.026). The 8.58-point difference between the milestones survived correction within Colombia (p=.015) but fell short across all three studies (p=.076). With the authors' controls the difference was 7.73 points. The survey records whether a pupil used any scholarship at follow-up, so it cannot distinguish PACES renewal from other assistance. These findings describe progression under a promotion-linked voucher package.

Among 1,124 winners approached, 585 had complete records, against 562 of 1,125 non-winners. Without assumptions about missing records, the Grade 8 effect ranges from −42.9 to +55.1 points. If the offer could only increase the chance of a complete interview, trimming winners to match the comparison group's inclusion rate gives an effect of 10.1–14.3 points. The additional Grade 8 gain beyond Grade 6 was 7.6–11.8 points under that assumption. These are bounds on point estimates and omit sampling uncertainty.

## Ghana and Kenya

In Ghana, 558 of 653 winners had enrolled and 419 had completed senior high school by 2013. Of 1,327 non-winners, 672 had enrolled and 375 had completed. We recovered the four sex-by-assignment counts uniquely from the rounded percentages and denominators in Table F2. The female non-winner count for ever enrolling is 302 under that calculation. Table F3 gives 301 in its conditional sample. We used F2 throughout. Follow-up covered 1,980 of 2,064 randomized pupils. Allowing arbitrary outcomes among the 84 missing cases, the enrollment gap is 29.2–37.4 points and the completion gap is 30.3–38.6 points. The later report gives 2017 completion rates of 72.6% and 44.6%, a narrower gap of 28 points. The 2013 figure measures progress by that date and the later survey is not an identical sample. [3ie report, Table F2](https://www.3ieimpact.org/sites/default/files/2019-01/3ie%20Impact%20evaluation%20report%2042_0.pdf#page=47) · [Duflo, Dupas and Kremer, 2026, p. 17](https://economics.mit.edu/sites/default/files/2026-11/DDK_GhanaScholarships_working%20paper_september%202026.pdf#page=18)

Kenya's cutoff separated students by their primary examination score. Among 378 older men the completion discontinuity was 26.57 points. The earlier milestone changed by 25.78 points, giving an excess of 0.78 points (−11.52 to +13.09). The archive records completed years, so the first milestone does not capture every secondary start. Narrowing the window to 60 or 40 points did not reveal a clear excess in the full sample or the older groups. [Ozier 2018, article and data](https://owenozier.github.io/publication/2018-01-01-impact-secondary)

Under monotonicity at the first milestone, the completion difference among those who would have crossed it anyway is bounded by 9.1–11.9 points in Bogotá, 2.2–44.2 in Ghana and 5.6–25.8 in the full Kenya sample. Only Bogotá has a clearly positive lower endpoint on the corresponding population contrast before adjustment. The Ghana and Kenya point bounds alone are insufficient to establish additional progress among those who would have crossed anyway. The intervals in bounds.csv are identified sets at the observed means, not confidence intervals.

## Could the next step change the decision to finish the preceding one?

The three designs begin after the prior school stage. A closer comparison is Sandholtz's Tanzania study. In the 2024 working paper, families with an older child who had failed to pay the Grade 9 examination fee before the secondary fee reform were compared with families that had paid. Among younger pupils, the differential gain in Grade 7 passes was 3.3 points (SE 0.8). The gain in reaching the Grade 9 examination was 4.0 points (SE 1.1), and Grade 7 examination absence fell 0.6 points (SE 0.1). Mean Grade 7 scores changed by an imprecise 0.028 standard deviations. Passing an exit exam unlocks access to the next stage. This is evidence on the value of that option for pupils reaching the final primary grade. It does not count everyone who left primary school earlier. The exposure contrast comes from pre-reform family payment records and a nationwide policy, with no randomized rollout. The final article abstract reports revised ranges. These working-paper estimates are quoted separately and were not re-estimated from student records. [2024 working paper, Table 2](https://www.ifo.de/DocDL/cesifo1_wp11343.pdf) · [Forthcoming AEJ article](https://www.aeaweb.org/articles?id=10.1257/pol.20240873)

## Reproduction

The raw records stay local. For the two direct replications download [aerdat4.sas7bdat](https://economics.mit.edu/sites/default/files/inline-files/aerdat4.sas7bdat) and [the Kenya archive](https://owenozier.github.io/files/data/ozier2018JHRv1_1.zip), saving the second as kenya.zip. The frozen SHA-256 values appear in PLAN.md and access.py. Run python3 access.py followed by python3 verify.py with pandas, numpy and scipy. The Ghana inputs are transcribed from Table F2 in access.py.

The main estimates are estimates.csv. The adjusted Colombia replication appears in colombia-controls.csv. The country counts, bounds and attrition diagnostics are in colombia-outcomes.csv, colombia-contact.csv, ghana-counts.csv, bounds.csv and missing.csv. The difference in grade milestones is a negative binary indicator because it equals later minus earlier. The initial program used the binary variance formula without taking its absolute value and returned a missing standard error. The corrected formula uses the indicator's absolute value, and the independent script confirms both its estimate and its standard error. The initial and final hashes are recorded in design.sha256 and implementation.sha256.
