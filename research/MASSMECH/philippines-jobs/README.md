# Did Philippine employers move the minimum from Grade 10 to Grade 12?

**MASSMECH · 29 December 2026 · Exploratory analysis**

A school leaver could meet the educational requirement for some customer service jobs with the old ten-year high school diploma. In the same advertisement an applicant educated under K–12 needs to finish Grade 12. The employer can keep asking for a high school graduate while the family has to finance two more years of school. Employers differ in how they treat the two curricula. The Philippine civil service explicitly kept Grade 10 as an entry route for some posts.

## What employers said

A [January 2018 Teleperformance recruitment notice in Cagayan de Oro](https://www.cagayantoday.info/2018/01/teleperformance-is-hiring-in-cdo.html) asked for high school graduation. Customer service experience was optional. In [January 2025 the same employer in the same city](https://philjobnet.gov.ph/job-vacancies/job/customer-service-assistant-1128093) accepted the old high school diploma or the new senior high diploma for a permanent customer service job, again allowing applicants without experience. The first notice is a local account without a client name. It appeared before the first general senior high graduating class. I cannot verify an unchanged assignment, client, recruiting policy or set of duties. The 2025 advertisement alone makes the distinction between curricula explicit.

A [Pasig vacancy](https://philjobnet.gov.ph/job-vacancies/job/call-center-agent-1324383) makes the same distinction. A [Cebu staffing advertisement](https://philjobnet.gov.ph/job-vacancies/job/call-center-agent-1230690) also does so in the text, although the education field at the top specifies college. In the Cagayan de Oro advertisement the field was left unspecified. The [2018 PIDS employer study, Table 5](https://pidswebs.pids.gov.ph/CDN/PUBLICATIONS/pidsrp1904.pdf) explains why searching just the old portal categories is unreliable. These examples came from searches for explicit requirements. They give no estimate of the proportion of employers applying this rule, its date of adoption or how recruiters treated actual applicants. The [evidence register](evidence.csv) records the matches and their limitations.

[CSC Memorandum Circular 7 of 2025](https://www.csc.gov.ph/phocadownload/userupload/irmo/mc/2025/MC%20No.%2007%20s.%202025.pdf), effective 13 June 2025, accepts Grade 10 for covered first-level government posts that required high school graduation. Other positions previously requiring two years of college now admit Grade 12 graduates. There are separate vocational provisions and exceptions. The new diploma opened some occupations to applicants who had never been to college.

## Wages and the kinds of jobs people entered

The [PIDS 2023 analysis, Figure 4 and accompanying text](https://pidswebs.pids.gov.ph/CDN/document/pidspn2315.pdf#page=5) uses exposure to the reform by birth cohort. Its labour outcome comparison concerns 19–22-year-olds out of school who had completed junior high or its equivalent and never attended postsecondary or tertiary education. For those induced to attend senior high, the authors estimate 18.6% higher daily pay among workers and a 16.2 percentage point greater chance of being in a medium-skill occupation among those employed. They did not detect a clear change in unemployment or the probability of being a wage worker. Some of the earnings difference could arise from entering different occupations. An [earlier PIDS study, Table 7](https://pidswebs.pids.gov.ph/CDN/PUBLICATIONS/pidsdps2040.pdf) reports a 20.91 peso daily pay advantage for Grade 12, with lower employment among labour force participants. These studies use different samples and methods. Neither estimates a wage difference for the same employer and task.

I ran a separate comparison of employees in the Philippine Labour Force Survey as classified in [ILOSTAT](https://ilostat.ilo.org/data/). Its education categories are broader than the named Philippine diplomas. The published series has a break in 2021. I used the three subsequent years with unflagged observations. Average hourly pay in nominal pesos was as follows.

| Year | Lower secondary | Upper secondary | Upper relative to lower |
|---|---:|---:|---:|
| 2022 | 79.46 | 85.71 | +7.9% |
| 2023 | 88.99 | 94.89 | +6.6% |
| 2024 | 88.41 | 97.71 | +10.5% |

These are differences among people who already had paid jobs. The tables do not let me compare pay within an individual vacancy. The [national comparisons](ilo_comparisons.csv) also report employee shares among workers by broad age group. The archive contained no Philippine rows in [30 annual informality tables broken down by education](coverage.csv). An employee can work informally. A [Philippine informal economy study, Table 4](https://edcom2.gov.ph/media/2024/12/28_Bersales_Understanding-Labor-Market-Outcomes_271124-1.pdf) uses own-account and unpaid family work as proxies for informality, without a direct Grade 10 comparator.

### Comparing a common mix of occupations

Of workers classified as lower or upper secondary in eight broad occupations, the proportion employed for wages in 2024 was 70.1% for lower and 72.1% for upper secondary. Giving each education group the same distribution across those occupations reduced the gap from 2.05 to 0.43 points. Holding the mix at the 2022 distribution of employees gave a gap of −1.22 points. [View the denominators and alternatives](composition.csv). The comparison holds occupational shares fixed, although access to a different occupation could itself be a benefit of schooling.

The share with upper secondary among employees with one of the two secondary levels increased in six of eight groups between 2022 and 2024. With occupations weighted by their 2022 employee counts it rose from 22.15% to 23.38%. In clerical support it barely changed, from 47.76% to 47.64%. The growth of educated cohorts can change the composition of the workforce without any employer changing a rule. These figures cannot identify hiring thresholds. ISCO-08 groups 1–9 were screened. Group 6 lacked a reliable 2023 cell and was left out of all three years. The [full tables](matched_occupations.csv) use employees as a subset of employed workers. No survey standard errors are supplied with these extracts.

## Three educational groups in the 2022 Philippine National Demographic and Health Survey

I used the [survey questionnaire and recode labels](https://www.dhsprogram.com/pubs/pdf/FR381/FR381.pdf) to distinguish last completed grade. The table below gives equal weight to every combination of age in years and sex among 20–24-year-olds. It includes students and people outside the labour force. The two rows refer to different types of coverage.

| Reported by the household | Grade 10 / fourth year (204) | Old high school graduate (205) | Grade 12 (all tracks) |
|---|---:|---:|---:|
| SSS or GSIS coverage | 22.3% | 33.5% | 33.3% |
| Paying PhilHealth member | 15.6% | 33.3% | 26.6% |

The two diploma groups look similar on the first measure. Neither measure tells us who paid contributions or whether a particular employer registered the worker. [Self-employed people can pay PhilHealth](https://www.philhealth.gov.ph/members/formal/continuing.php). For Grade 12 versus code 204, the 11.0-point difference in paying membership just passed the planned correction (Holm p = 0.046). A second variance method, deleting one sampling unit at a time within each stratum, gave adjusted p = 0.117. None of the 20 planned contrasts passed under both methods.

Code 204 means Grade 10 or fourth year. It does not itself tell us which curriculum a pupil followed. Code 205 explicitly identifies old graduates. Of people aged 20–22 in either ten-year category, 54.9% were coded as old graduates. This is unexpectedly high given the rollout. For the [age 23–24 check](overlap.csv) the difference in SSS or GSIS coverage between Grade 12 and code 204 fell to 4.3 points (95% interval −13.7 to 22.3). The direct comparison between old graduates and code 204 was also imprecise. A respondent could be older because of late entry or repetition, or could have left to start work. I would not interpret either category as random assignment to a curriculum. Usual progress through school and thus length of work experience may differ even at the same age.

For women aged 20–23 I could compare reported work more directly. Year-round work for someone outside the family, paid partly or entirely in cash, was reported by 16.4% in code 204 and 17.6% in Grade 12. The difference was 1.2 points (pointwise 95% interval −8.3 to 10.7). Too few cases met the additional insurance condition for this planned comparison. A separate check using women's own education answers instead of household answers also gave a wide interval. The surveys do not establish improved access to formal jobs.

## Replication

The [design record](protocol.md) was locally hashed after reading prior studies, some national indicators and advertisements, before the household comparisons. These are exploratory tests. The occupational reweighting of employee rates, self-report audit, two ten-year groups compared directly, narrower age checks and jackknife are follow-ups. The common population weighting and the fixed 2022 weighting answer different questions. The additional calculations have no independent confirmatory status.

From this directory use Python 3 with numpy, pandas, scipy and pyreadstat. Run the first command with the included national series. To re-extract them, supply the full directory of the archived ILO files to ilo.py. The [retrieval manifest](../ilo-matrix/retrieval.csv) and [codes](../ilo-matrix/labels.csv.gz) identify those inputs. Country PHL, source BA:629, both sexes, ISCED 2011 levels 2 and 3. Counts are thousands. The occupation weights use only these two groups. No interpolation was used across missing classifications or the series break.

    python3 ilo.py
    python3 survey.py /path/to/authorized/2022
    python3 verify.py /path/to/authorized/2022

The last two commands require authorized access to PHPR82FL and PHIR82FL, with their release subdirectories. No survey records or cluster estimates are included. The script survey.py retains positive weights, links the two files in memory for interviewed women and outputs group summaries only. The household analysis uses HV005, HV021, HV022, HV103 and HV105. The women's analysis uses V005, V021, V022 and V012. SH17B codes 302, 304, 306 and 308 mark Grade 12. People whose highest completed grade was later are outside these categories. HV121 identifies any school-year attendance, SH20A identifies paying membership, and SH20B plus SH20CA/B identify SSS or GSIS coverage. V731 includes those with a job on leave. V719, V732 and V741 identify year-round work for someone else with cash earnings. The file classification.csv compares SH17B against S115B for women. Agreement on codes does not certify graduation dates.

[NDHS results](ndhs.csv) use common ages with at least 20 observations per age and sex cell per group. Fewer than three common ages, 100 respondents, 20 sampling units or ten events or nonevents suppresses a contrast. The status code support indicates suppression. Counts are rounded to tens. Standard errors combine the influence of the equally weighted domain estimates across clusters within sampling strata. Pointwise intervals use the number of sampling units less the number of strata. The secondary stratified jackknife rescales the remaining units within the affected stratum. The script verify.py checks the full age and sex estimates and jackknife standard errors independently using aggregate weighted totals in memory. Holm adjustment covers 20 slots, with suppressed contrasts assigned p = 1. The 20 comparisons do not adjust earlier searches. No legal formality variable or missing hiring rule was imputed.
