# Did subsidised apprenticeships add to the number who trained?

A young person offered a subsidised apprenticeship might already have had a place lined up. A firm that took a subsidised apprentice might have taken someone else. In seven towns in Côte d’Ivoire, a public programme gave researchers a way to check both possibilities.

The agency first found firms willing to take apprentices. Young people applied for particular trades. The researchers randomly selected firms to receive placements, then randomly selected applicants to fill the positions in each trade and locality. The programme helped match the two groups and provided a stipend, training and access to certification. Most placements were complete by January 2015. The researchers contacted both groups again between March and June 2016, about 20 months into the programme on average.

The [published trial](https://doi.org/10.1093/restud/rdae094) compares people offered places with other eligible applicants, and firms assigned apprentices with other participating firms. In each comparison, the increase in formal training exceeded the fall in traditional training. **More applicants began an apprenticeship of either kind, and firms took more new apprentices.**

| Difference by assignment | Formal | Traditional | Either type, with simultaneous 95% limits |
|---|---:|---:|---:|
| Applicants who started, percentage points | +71.2 | −18.5 | +52.8 [46.5, 59.1] |
| Applicants in training at the survey, percentage points | +49.0 | −12.5 | +36.5 [29.9, 43.1] |
| New apprentices per firm since assignment | +1.398 | −0.318 | +1.080 [0.472, 1.688] |
| New apprentices still with the firm at the survey | +0.787 | −0.174 | +0.613 [0.110, 1.116] |

The fall in traditional training was clear for applicants. The firm estimates allowed for either a fall or a rise. The applicant difference was 16.3 percentage points smaller at the survey than for starting at any time [3.4, 29.2]. A course could have ended by then, or an apprentice could have left early. Both differences include everyone in the respective analysis groups, including those who never took up the offer. They cannot tell us the dropout rate among starters.

## What happened to the earlier apprentices?

The researchers also asked firms how many apprentices they had altogether. This count includes people already working there before the trial. The estimated increase was 0.464 apprentices per firm [−0.593, 1.521]. The difference among earlier apprentices still present was −0.154 [−0.852, 0.544]. The new intake grew. The effect on the full roster remains uncertain.

The full roster came from an employer count. The new intake came from histories of apprentices. The two estimates in note 33 and Table 2 imply 0.613 − 0.154 = 0.459, compared with 0.464 in Appendix Table A11. The discrepancy of 0.005 exceeds the 0.0015 that rounding three numbers to three decimals could explain. We retained the printed estimates. The article does not establish that the two measures reconcile exactly.

## How far this goes

The trial provides direct evidence that young people and firms both responded to one public programme. We can rule out complete replacement **within each assignment comparison** under the published design. Other applicants or firms outside the study could still have lost opportunities. [Crépon and Premand, §5.3](https://doi.org/10.1093/restud/rdae094) use a model of the wider market to estimate net positions. Our calculations do not impose that model. The experiment leaves open how much families would have spent, which part of the offer mattered most and whether the government subsequently expanded funding.

## Sources and checks

[Published estimates](published.csv) come from Table 2, Appendix A11 column 3 (supplement, printed p. 23) and note 33. The article uses weights for unequal chances of selection and trade-by-locality indicators for young people, and sector and locality adjustments for firms. The columns refer to different units. We transcribed adjusted assignment differences and robust standard errors. We did not refit the study or condition on accepting an offer.

* Table 2 gives 1,661 youth observations. Some trades had no variation in assignment. Notes 7 and 8 describe exclusions. Section 2.3 reports 911 assigned applicants and note 16 refers to 914. The midline survey and both tables report 674 firms, while §4.5 describes 667 in the regression. Note 33 supplies no separate sample count. The sample fields preserve table counts. Exact common regression membership remains unverified.
* Note 18 describes survey loss. Notes 22 and 28 explain why the formal category covers two programmes. Control firms also reported some formal entrants (note 32). No table links each young person's answer to the firm's report.
* The paper adjusts p-values for six outcomes at a time. Our [retrospective check](PLAN.md) allows for rounding in the approximate simultaneous normal intervals across 14 published estimates. This requires valid marginal errors and allows dependence. We subtracted opposite endpoints to bound [differences across measures](differences.csv). The intervals do not correct for spillovers or selective response.

Run `python3 -B audit.py >results.txt` and `python3 -B check.py >check.txt` with Python 3.10 or later. [The second calculation](check.txt) uses an independent transcription. [All intervals](intervals.csv) include both the ordinary and the adjusted limits. Youth differences are stored as fractions.
