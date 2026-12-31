# Did staffing keep pace with greater participation?

Teacher numbers generally rose during increases in participation. The connection was stronger with the pupils enrolled at the level than with the number of children of the corresponding age enrolled anywhere. After accounting for the roll, the age-specific count added little predictive information. The evidence for a later staffing response is weaker.

The November 2026 UIS records give 2,088 primary, 1,061 lower-secondary and 1,029 upper-secondary three-year intervals. I required stable official ages and durations, observed teacher headcounts and agreement between net enrolment and the complement of the out-of-school proportion. The pupil-teacher ratio describes headcounts, with no direct measurement of class size.

## Which pupil count tracks staffing?

I estimated the change in teacher headcounts associated with ten log points of growth in each pupil count, allowing for the other count, growth in the official-age population, date and the initial net, gross and pupil-teacher ratios. Each country receives equal weight. The first estimates use weighted least squares and country-clustered intervals. The robust estimates downweight large residuals using Huber weights and recompute the fit after deleting each country in turn.

| November | Countries | Roll, ordinary | Age count, ordinary | Roll, robust | Age count, robust |
|---|---:|---:|---:|---:|---:|
| Primary | 178 | +3.27 | +1.09 | +4.64 | −0.39 |
| Lower secondary | 131 | −2.51 | +3.85 | +2.69 | +0.21 |
| Upper secondary | 125 | +4.36 | −0.31 | +5.27 | −0.97 |

The upper robust roll estimate has a 95% interval of +2.28 to +8.27 and the age estimate −4.14 to +2.19. The analogous February estimates were +4.85 and −0.99. None of the six ordinary estimates passed Holm adjustment. Adding age-count growth to a model with roll growth raised held-out mean squared error by 3.31%, 1.52% and 2.37% at primary, lower and upper respectively. These are retrospective comparisons on held-out countries.

On the same 395 upper-secondary windows with staffing data before, during and after, the robust roll association was +1.89 before, +3.04 during and +2.84 afterwards. All three intervals include zero. The timing does not establish a response to prior pupil growth.

## What happened where participation rose?

When the age population changed by at most 3% and net participation rose at least three points, teacher numbers grew in 73% of primary, 68% of lower-secondary and 77% of upper-secondary comparisons, weighted by country. The pupil-teacher ratio fell in 60%, 40% and 56% respectively. The mean change in the upper ratio was −7.05 log points, while the median country recorded −0.02. Burundi's reported upper headcount went from 1,637 in 2009 to 13,991 in 2012 and back to 5,086 in 2014. Omitting Burundi reduces the mean decline to 2.30 log points. Excluding all intervals with a change above a factor of 1.25 in either direction in either pupil count or staffing gives a mean rise of 1.25 log points in the ratio.

The lower-secondary repetition analysis supplied 67 gain windows with little age growth. Only 43 in 19 countries also have teacher counts. On these dates, the roll rose by 6.04 pupils per hundred initially school-aged, with 0.13 additional recorded repeaters. Teacher numbers rose in 58% of country-weighted comparisons and the pupil-teacher ratio rose by 8.18 log points on average. Micronesia's reported teacher count fell from 584 in 2019 to 257 in 2022. The count difference is sensitive to such cases.

The earlier February upper-secondary pause study supplied 112 periods. Among the 64 with teacher counts, the roll fell 0.77 log points while teacher counts rose 7.27. The mean pupil-teacher ratio fell 8.04 log points. The sample with counts is selective.

## Institutional ownership and qualifications

When participation rose by at least three points, the public contribution per hundred initially school-aged pupils was 4.61 at primary, 4.83 at lower secondary and 4.59 at upper. The corresponding private contributions were 1.64, 1.34 and 1.53. The public share of additional enrolment was about three-quarters at all three levels. The calculation uses the public and private percentages applied to the roll and does not measure funding.

The November SDG professional qualification data cover fewer systems. I required agreement with the separately reported headcount ratio and the same source descriptions as in council-dec30/qualified_support/periods.csv. Across 90 primary, 43 lower and 45 upper gain periods, the professional share rose 1.92, 3.33 and 0.18 points respectively. Estimated numbers meeting the national professional standard rose 11.61, 14.15 and 9.83 log points. The upper share fell in 37% of country-weighted observations. In the broader upper sample with ratio agreement but without the identical source check, the share fell 0.79 points. The source check matters for interpretation.

## Reproduction

Run data.py, windows.py, estimate.py, robust.py and review.py in order from research/MASSMECH. These scripts use the adjacent joint, age-attendance, vintages and years directories and the two OPRI and single SDG archives listed in data.py. The design is in PLAN.md. The robust fit, country deletions and strict qualification source check are follow-up diagnostics. The main results appear in means.csv, estimates.csv, scores.csv, robust.csv, qualifications.csv and influence.csv.
