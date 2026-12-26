# Which changed first, formal employment or schooling?

Do larger changes in formal employment precede larger changes in schooling? Reverse that question on exactly the same country-years. Include all employment trajectories and ask it separately for primary, lower-secondary and upper-secondary completion and tertiary gross enrolment. Use two consecutive five-year periods as the main comparison. Three- and ten-year periods check timing. Condition on country and anchor-year effects, starting job and school levels, and starting income. Compare formal headcounts with formal employment per resident aged 15–64 on the same rows. Check preceding movement in the outcome, the period ending in 2019 and estimates excluding each country. This is exploratory timing evidence. A causal effect of job creation or schooling would require additional variation.

## Additional questions

Can a school system train its own future teachers? Test two steps on the same records. First, did a rise in upper-secondary completion precede a rise in lower-secondary teachers per school-age resident? Second, did that rise in staffing precede another rise in lower-secondary completion? Use three successive periods of five years. Check three-year periods as well. National records can show the order of the changes. They cannot show which graduates became teachers.

## Results

The main test uses two consecutive five-year periods. It covers 45 countries for school completion and 41 for tertiary gross enrolment. Each row compares both directions on the same country records. A positive number means that larger gains in the first period went with larger gains in the next period. The numbers are partial correlations, not percentage changes.

| Education measure | Jobs first | Schooling first |
|---|---:|---:|
| Primary completion | +0.22 | −0.30 |
| Lower-secondary completion | +0.14 | −0.41 |
| Upper-secondary completion | +0.09 | −0.17 |
| Tertiary gross enrolment | +0.03 | −0.01 |

Larger increases in lower-secondary completion came before slower growth in formal employment. This was the only result to pass a Holm adjustment across the eight comparisons. Its correlation was −0.41, with a country-clustered 95% interval of −0.70 to −0.11. The estimate was −0.39 when formal employment was divided by the population aged 15–64. Equal weight per country also gave −0.39. Excluding Ecuador reduced the correlation to −0.14. In Europe and Central Asia, the estimate was −0.10 across 32 countries. Outside that region it was −0.79 across 13 countries. These samples do not support a claim about jobs lost because of schooling. A country can add jobs at a slower rate in the second period and still end with more jobs.

For the other direction, the primary estimate of +0.22 had a pointwise 95% interval of +0.03 to +0.41. Its adjusted p-value was 0.69. Five-year school completion comparisons used 288 overlapping windows. Europe and Central Asia contributed 223 of those windows. The sample includes just two East Asia and Pacific countries. Five countries had enough records to fit both ten-year periods for school completion and one for tertiary enrolment. We did not estimate those correlations. The archived three-year tests and the published-headcount checks are also in the results file.

### Why the earlier test had ten countries

The earlier question required formal employment to stay within 5% of its starting headcount. It also required comparable observations of workers’ education within the same occupation groups, and later schooling data. There were 43 countries with comparable counts in that design, 19 with a flat period, 14 with sufficient occupational coverage, ten with upper-secondary completion and five with tertiary follow-up. The broader version reached 21 secondary and 16 tertiary countries. The new test uses a different source selection, time grid and eligibility rules. It needs no occupational breakdown and includes countries where employment grew or fell. [Earlier rules and country ledger](relational-floor-metrics.md)

## A possible feedback through teachers

The UNESCO series permit a check on one proposed loop. In 59 countries, the five-year rise in upper-secondary completion had a correlation of −0.03 [−0.21, +0.15] with subsequent growth in lower-secondary teachers per school-age resident. That staffing change had a correlation of −0.05 [−0.25, +0.16] with lower-secondary completion growth in the following five years. The three-year results were also close to zero in 86 countries. Each estimate removes country and year effects and adjusts for the starting levels of schooling and staffing. Both steps use the same country windows. The data count all teachers, including those hired long before the period. They do not record the share of graduates who trained as teachers. These are two partial tests of a longer loop.

Two other questions have distinct observations that could support them. When public secondary schools fill, does private enrolment grow first, and does public provision later increase for the next cohort? Separate public and private pupil counts and public staff counts would help distinguish added capacity from pupils changing sectors. When more students pass a school-leaving exam than can enter the next level, do repeat attempts rise and persist until admissions expand? This would require counts of unique applicants, repeat applicants, places and admissions. Standard enrolment totals cannot distinguish extra years spent preparing for an exam from progress through school. Neither question was tested here.

## Replication

Formal employment is a headcount of workers, in thousands. It is not a count of vacancies. Use the ILO published count when one survey supplies all three dates. Otherwise recover it from the number in informal employment and that survey’s informal share, using the same source throughout. The rate must be at least 1% for a reconstruction. For a given window pick the published series first, then the first eligible source in code order. Different windows can use different sources. The World Bank population series provides the denominator in the sensitivity test. Formal workers and the denominator can cover different ages. Treat the resulting ratio as jobs per working-age resident, not as the employment rate. Use the UNESCO modelled completion indicators and tertiary gross enrolment ratio. Enrolment can include students outside the usual age range. Use the log change for job counts and the percentage-point change for schooling.

The comparisons remove country and calendar-year effects and adjust for initial income and the initial levels of schooling and employment. Intervals allow for correlation between observations from the same country. The Holm adjustment covers the main eight tests only. Country and year effects can absorb common trends. Changes in national policy and economic conditions can still affect both series. The employer, pupil and job never share a record. These data cannot estimate how many formal jobs education created.

Run the commands from this directory. Archived mode uses the published country observations. To rebuild from the raw files, omit the archive flag. Population is the World Bank indicator SP.POP.1564.TO. Save the World Bank CSV zip as `relational-floor/working_age.zip` under the raw root. The local file `relational-floor/formal-series.gz` contains the ILO **informal** headcount series EMP_NIFL_SEX_ECO_NB_A. Inputs for teacher counts and age-group sizes are in the existing cross-level annual panel. Most of the variation in the tertiary outcome concerns enrolment rather than graduates entering employment.

```sh
python jobs_order.py --from-archive
python teacher_cycle.py --from-archive
Rscript order_checks.R
```

[Country windows](order_windows.csv.gz) · [Job estimates](order_estimates.csv) · [Regional coverage](order_regions.csv) · [Country influence checks](order_lower_checks.csv) · [Timing script](jobs_order.py) · [R verification](order_checks.R) · [Source hashes](order_inputs.json) · [Teacher cycle code](teacher_cycle.py) · [Teacher windows](teacher_cycle_windows.csv) · [Teacher results](teacher_cycle_estimates.csv) · [UNESCO and ILO source notes](relational-floor-metrics.md) · [Population data](https://data.worldbank.org/indicator/SP.POP.1564.TO)
