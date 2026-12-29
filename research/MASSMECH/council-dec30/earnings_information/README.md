# What changed when families heard what graduates earned?

In the Dominican Republic, eighth-grade boys heard how much more men with a secondary education earned each month than men who had finished primary school. Four to six months later the boys expected a substantially larger pay difference for themselves. Most of the change came from what they thought they would earn if they stopped at primary.

In both countries, schools assigned to provide earnings information had higher estimated pupil participation than comparison schools. The size of each difference remains uncertain. The Dominican estimate allows anything from a small fall in the share who returned to school to a rise of nine percentage points. In Madagascar the measure was whether enrolled pupils attended on the day an observer arrived.

| Published comparison | Difference | Pointwise 95% interval | Two-sided p | Holm p |
|---|---:|---:|---:|---:|
| Dominican Republic, change in expected monthly pay difference, 2001 pesos | +366 | +309 to +423 | <.001 | <.001 |
| Dominican Republic, return to school, percentage points | +4.2 | −0.7 to +9.1 | .093 | .198 |
| Madagascar, distance from an earnings benchmark, proportional units | −0.149 | −0.308 to +0.010 | .066 | .198 |
| Madagascar, attendance, percentage points | +7.80 | −1.87 to +17.46 | .114 | .198 |

After I adjusted for four tests, only the change in the Dominican boys’ expected pay difference met the 5% threshold. Neither study gave clear evidence on both the selected belief measure and the selected participation measure. Each estimate points in the predicted direction. Neither attendance interval rules out an increase that would matter to a school.

## Two different decisions

[Robert Jensen (2010), Table IV](https://www.povertyactionlab.org/sites/default/files/research-paper/518%20perceived%20returns%20to%20schooling%20QJE2010.pdf#page=20), began with 2,250 boys in 150 schools. He assigned schools to a survey with or without a short account of earnings. Before and after the intervention the boys estimated their own monthly pay at ages 30–40 under different schooling choices. Compared with the change in the control group, the boys who heard the information revised their forecast with primary education down by 284 pesos and their forecast with secondary education up by 82 pesos. The difference widened by 366 pesos. These are the coefficients in panel A. The prose on p. 533 gives about 80 for the second component. This decomposition illustrates the published result and was outside our four-test rule.

The change in expected pay used 1,859 observations. Students could legally leave after eighth grade. In October 2001 the study measured whether 2,241 had returned, including 1,123 in the information group and 1,118 controls. Relatives and neighbours supplied some answers. School verification was incomplete. The estimates represent the 30 largest cities and towns. Information could have travelled between schools.

The 2005 follow-up included 2,074, with additional tracking for pupils who had fallen behind. Boys in the information group completed an estimated 0.18 more years of schooling (−0.012 to +0.372). The share completing secondary school was 2.0 percentage points higher (−2.7 to +6.7). Those are descriptive follow-ups of the same experiment.

[Trang Nguyen (2008), Tables 6 and 7](https://www.povertyactionlab.org/sites/default/files/documents/Nguyen%202008.pdf#page=48), compared a school meeting with information on earnings and jobs against a routine meeting in rural Madagascar. Families received information cards. I used the group that received statistics without a role model, TG1, against TG0. Assignment in February 2007 was by school. The design allocated 640 schools across eight groups. The separate schools without a programme meeting fall outside these contrasts.

Parents estimated how much proportionally their child would gain at each education level. The study compared their estimates with predictions from a wage regression. A parent could move closer by revising expected gains up or down. This measure cannot establish the true gain. Table 6, panel D, column 2 uses 38,262 observations across education levels and treatment groups. Multiple observations can concern a single family. Missing answers and attrition limit what we can learn about all parents assigned to treatment.

In a random subset of 176 schools across the groups, observers made one unannounced visit after assignment. They counted the fourth graders present and divided by the number enrolled. Table 7, panel D, column 1 gives 7.796 percentage points. The discussion reports the related panel A estimate of 7.846. The 176 schools include other arms. The table does not give the two arms’ separate attendance sample sizes. The treatment could have changed what pupils or teachers did even if parents’ estimates stayed the same.

## How to check the comparison

The [plan](PLAN.md) records prior exposure and the four contrasts. Atlas Bridge recorded it under b03bd983-3080-42d4-aef4-dd015a10a59a before extraction of the complete set. These are calculations from published estimates. Selection of studies and outcomes was retrospective. The correction covers only these four tests.

I used the published school-clustered standard errors for the Dominican estimates and the Madagascar belief outcome. The attendance regression used school-level robust errors, sampling and class-size weights and a control for visit time. Normal approximations from rounded entries give p = .093 for returning to school. Jensen reported .091. Changing the printed coefficient and standard error by half the last digit in opposite directions allows .083–.104. Across both rounding checks the same one of the four contrasts passes Holm at 5%. The intervals in the table use each estimate separately.

Run these commands in this directory with Python 3.10. The first uses only the standard library. With both PDF paths supplied, the script verifies the source hashes and reads back all six pairs of coefficients and standard errors. The independent check recomputes the Holm probabilities by testing every nonempty subset with Bonferroni correction. I tested with PyMuPDF 1.28.2, SciPy 1.15.3 and NumPy 1.24.3.

```sh
python3 -B extract.py > replay.csv
cmp replay.csv results.csv
python3 -B extract.py /path/to/Jensen.pdf /path/to/Nguyen.pdf > from_papers.csv
cmp from_papers.csv results.csv
python3 -B check.py
```

[Results in printed units, including the rounding checks](results.csv). The Dominican return and completion rows in the CSV are fractions. Multiply those by 100 to read the percentage points used here.
