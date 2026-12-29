# What happens to the application without a certificate?

An employer receives four applications from a research team. In one group of vacancies only one application carries a certificate showing the applicant’s skills. In the other group three do. Did applicants who sent no certificate lose out when more of their competitors sent one?

[Carranza, Garlick, Orkin and Rankin (2022)](https://doi.org/10.1257/aer.20200961) randomly varied the number of certificates in the four applications. They found that the advantage of an application with a certificate over another in the same group shrank as certificates became more common. The employer could narrow that gap by replying to more applicants without certificates. To check this possibility, I compared applications without a certificate across the two groups of vacancies. I then repeated the comparison for applications with a certificate.

| Employer action and application | One report in four | Three in four | Change in percentage points | Uncertainty check, points |
|---|---:|---:|---:|---:|
| Reply, without report | 13.00% | 16.58% | +3.58 | −5.87 to +13.02 |
| Reply, with report | 14.50% | 15.38% | +0.88 | −6.76 to +8.51 |
| Offer interview, without report | 8.70% | 9.35% | +0.65 | −6.29 to +7.59 |
| Offer interview, with report | 9.60% | 8.65% | −0.95 | −6.61 to +4.71 |

The estimated reply rate rose more for applications without certificates. For interviews, the estimates moved in opposite directions. The uncertainty in each comparison still allows a loss for either group.

## Which comparisons did the experiment permit?

Consider an opening where only one applicant sent a certificate. That applicant faced no other study applicant with a certificate. Each applicant without a certificate faced one. When the researchers sent three certificates, the corresponding numbers were two and three. To see what one applicant gained by adding a certificate while keeping the number of rivals with certificates fixed, we would need both kinds of application at the same count of rivals.

The [examples](examples.csv) show what this missing comparison costs. For replies, a model in which adding a certificate has no effect at any fixed rival count reproduces all four estimates. A model in which the applicant gains 7.25 percentage points at every count also reproduces them. The [full ranges](compatible.csv) describe constant differences consistent with the four point estimates and the limits of a probability. I constructed each outcome separately. These examples describe possible averages, with no claim about the joint distribution of replies and invitations.

The team sent 3,992 applications based on 717 jobseekers to 998 openings. They excluded jobs that required a university education or prior work experience. We know neither how many other people applied nor who got the job. A shift in diploma requirements would call for evidence about the qualifications an employer accepted for the same job over time.

## Reproduction

The [source table](https://www.harambee.co.za/wp-content/uploads/2023/10/job-search-AER.pdf#page=25) is Table 4, p. 3571. This is a separate experiment from the [jobseeker follow-up](../job_reports/README.md). I saw the published patterns before I [fixed the calculation](PLAN.md). The [inputs](estimates.csv) use columns 1 and 3 in both panels, with the mean response across the four applications in panel B. The authors also report adjusted comparisons in columns 2 and 4. The [derivation](INVENTORY.md) uses the unadjusted differences because each application contributes equally. The [two checks](audit.csv) on the mean when only one applicant has a certificate agree within printed precision.

The table omits the covariance between estimates. I used a Bonferroni adjustment across six reported coefficients, widened their margins for rounding and propagated the extremes to each [difference](contrasts.csv). The last column is a sensitivity calculation based on nominal joint coverage of 95% under a normal approximation. Panel A allows for repeated résumés and vacancies. Panel B reports robust errors across vacancies. Reuse of candidates across vacancies could affect this calculation. I cannot verify coverage from the table.

Run from this directory with Python 3.9 or later. The optional PDF argument checks the source version. Both scripts use public aggregate estimates. The independent check uses proportions. The main tables use percentages and percentage points.

```sh
python3 -B compare.py /path/to/job-search-AER.pdf
python3 -B check.py /path/to/job-search-AER.pdf > replay.json
cmp check.json replay.json
```
