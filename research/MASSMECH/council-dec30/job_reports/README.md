# Can a jobseeker put a skill assessment to work?

In Johannesburg, one group of jobseekers received their results on a single anonymous sheet. A second group received the same kind of feedback on a named certificate that carried the testing organisation’s name. They received 20 colour copies, an electronic copy and encouragement to share the results. Three to four months later, **employment was an estimated 4.1 percentage points higher in the second group**. This is the clearest direct comparison here of what jobseekers gained when they could more easily show others what they knew.

In Uganda, employers and trainees saw the same report at an arranged interview. Managers gave stronger assessments to higher-scoring applicants relative to lower-scoring applicants when the report was available. The estimate is sensitive to rounding under our ten-test rule. The hiring records leave room for gains or losses. The study also measured whether trainees went on to further education or vocational training.

## South Africa

[Carranza, Garlick, Orkin and Rankin (2022)](https://doi.org/10.1257/aer.20200961) worked with young jobseekers recruited through the Harambee Youth Employment Accelerator. Both groups received counselling. Assignment was by assessment day. The analysis included 84 days, with uncertainty clustered by day. At telephone follow-up 6,609 people responded, about 96% of the initial sample. Some skipped individual questions.

| Public package minus private feedback | Difference | Direct p | Holm p |
|---|---:|---:|---:|
| Targeted jobs that valued their strongest measured skill | +0.4 points | .701 | 1.000 |
| Used the report since the assessment | +40.9 points | <.001 | ≤.010 |
| Employed in the reference week | +4.1 points | .002 | .018 |
| Weekly earnings including zeros, transformed scale | +0.175 | .028 | .196 |

The first three differences are percentage points. For employment, [Table 3, column 9](https://www.harambee.co.za/wp-content/uploads/2023/10/job-search-AER.pdf#page=19) gives a 5.2-point advantage over the comparison group for the public package and a 1.1-point advantage for private feedback. The authors tested the two groups against each other directly. The table gives standard errors for each comparison with the shared control group. Computing the uncertainty of the difference also requires their covariance. I therefore use the direct test and leave the interval blank. Earnings use the inverse hyperbolic sine of rand amounts. The coefficient cannot be read as a percentage return to a credential.

The report package combined identification, presentation, spare copies and encouragement. Some recipients of private feedback also showed it to employers. We can compare the packages as assigned. We cannot isolate the benefit of printing a name, the employer’s response to seeing it or the jobseeker’s decision to use it. Increased employment for participants could include jobs that other applicants would have taken.

## Uganda

[Bassi and Nansamba (2022)](https://doi.org/10.1093/ej/ueab071) recruited 422 firms and 787 trainees in six trades. Firms and trainees were assigned separately within trade and location groups and paired within the same treatment arm. In one arm the document showed five grades covering communication, creativity, trustworthiness, attendance and willingness to help. The other document confirmed willingness to meet. Trainees saw the document first, then the employer saw it, and the trainee could keep it.

The first estimate in each row compares the two arms at the mean skill grade. The second asks how much that difference changes for a trainee one standard deviation higher on the average grade. Brackets give approximate pointwise 95% intervals. The first row uses standard deviations of the assessment index and the next two use percentage points.

| Outcome | At mean skill | Change per SD of skill |
|---|---:|---:|
| Manager’s assessment | +0.117 [−0.048, +0.282] | +0.264 [+0.074, +0.454] |
| Hired by the matched firm | −0.1 [−6.8, +6.6] | −2.5 [−9.4, +4.4] |
| Further education or training | +3.8 [−0.1, +7.7] | −1.6 [−5.3, +2.1] |

Only 515 of the 1,230 planned meetings took place. The first row describes those interviews. The second covers 412 matches with hiring reported by workers at follow-up. A hire requires decisions by both parties. The [published tables](https://nru.uncst.go.ug/server/api/core/bitstreams/cfb38583-9cd6-43d3-9822-050355be4052/content) give no separate count of employer offers and worker acceptances for this comparison. Both estimates can depend on who attended and responded. The standard errors account for repeated observations of firms and workers.

The education comparison includes assigned workers who missed interviews. It covers 1,348 worker observations across the 12- and 26-month follow-ups. Each question covered participation in the preceding year. The standard errors account for observing workers twice. About 14% were lost at each follow-up. Only 49% of treated workers received the document at an interview. After further distribution following the first survey, cumulative receipt reached 81%. This question combined formal education and vocational training. It cannot tell us whether workers went on to a higher school level.

## Which findings survive the check?

The differences in report use and employment in South Africa survive Holm adjustment across all ten comparisons, including both rounding checks. In Uganda the estimated interaction for managers’ assessments gives an adjusted p of .052. Allowing for the last reported decimal moves it between .049 and .055. This sensitivity matters when interpreting the result. The ten comparisons were selected retrospectively, and the original authors posed different questions. These calculations cannot establish that employers changed a minimum school qualification.

The [plan](PLAN.md) was recorded on Atlas Bridge as 81c8bdd0-69b7-4772-9a92-be11ce4d250a. I used the [South African arm estimates](public_private.csv) and the [Ugandan coefficients](interviews.csv) in the calculations. For Uganda I used column 1 of Tables 3 and 6 and column 6 of Table 4. The [results](results.csv) retain proportions in their original units. An input of zero for report use reproduces the printed value to three places. For the rounding check I let this probability range from zero to .001 before adjustment. The published p values supply the South African comparisons. The Ugandan calculations use normal approximations to the printed coefficients and standard errors.

Run in a copy of this directory with the Python 3.10 standard library. The first script and the [independent check](check.py) accept optional source paths in the orders shown to verify PDF versions. Two AI readers independently checked the transcriptions. No individual records are included.

```sh
python3 -B compare.py
python3 -B check.py > check.txt
python3 -B verify.py
python3 -B compare.py /path/to/carranza.pdf /path/to/bassi.pdf
python3 -B check.py /path/to/bassi.pdf /path/to/carranza.pdf > check.txt
python3 -B verify.py
```
