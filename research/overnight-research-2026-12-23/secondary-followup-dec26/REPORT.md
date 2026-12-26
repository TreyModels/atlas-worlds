# What a stalled enrolment ratio can conceal

Zimbabwe enrolled 711,094 secondary pupils in 1995 and 844,183 in 2000. Over those five years the official secondary-age population grew from 1.77 million to 2.11 million. The gross enrolment ratio moved from 40.18% to 40.02%. A study of the share of children reached and a study of how many pupils schools had to teach would classify those five years differently. The gross ratio counts pupils of every age and cannot by itself establish the share of children attending at the appropriate level. Zimbabwe’s government report gives the same 2000 pupil and teacher counts as UIS. The series likely share administrative records. [Government report, table 2](https://www.maputoprotocol.up.ac.za/images/files/countries/state_reporting_english/Zimbabwe.%207th%20to%2010th%20Periodic%20Report%2C%201996-2006.pdf#page=70)

## The result from the original regressions

The two November archives record 57,291,101 and 38,420,908 executions. The first repeatedly repartitioned the same countries. The second compared substantive country groupings with random partitions. The corrected grouping analysis also depends on the statistical model. With joint fixed effects, country-clustered standard errors and the small-sample correction, 23 links passed the Benjamini–Hochberg screen without country trends and 22 with trends. The stricter test requiring significance in the same group under both models produced zero adjusted discoveries. These screens concern how results vary by grouping. They do not establish whether schooling affects fertility. [Corrected grouping analysis](../historical/grouping_full/REPORT.md)

The more informative comparison holds country-years fixed and changes the question. In two nonoverlapping calendar periods, 67 of 84 schooling specifications related higher schooling indicators to lower contemporary fertility in both periods. Only three of the 84 related higher schooling to a larger subsequent ten-year decline in both periods. Fifty-nine changed sign. Some schooling measures concern enrolment, others completion, attainment or gender parity. The specifications overlap. An additional check with the future schooling measure shifted into its intended position produced 992 nominally significant negative associations out of 1,767 comparable specifications across six measures. Current schooling produced 1,022. National series can carry information about where a country stands without revealing which change set the others in motion. [Matched specifications and disjoint eras](../historical/specification_battery/REPORT.md) · [Time-direction check](../historical/REPORT.md)

The distinction matters beyond fertility. Eight countries crossed the fertility threshold before the under-five mortality threshold under all 16 combinations of the four historical thresholds. This is evidence against a fixed order for those particular milestones. A country can cross a mortality threshold years after mortality starts falling. Modern net enrolment rates introduce a separate measurement problem. The series labelled by primary and secondary *age* in the earlier work measure participation at any level. Stage-specific progression requires its own observations. [Sequence sensitivity](../sequence-robustness/REPORT.md) · [Indicator audit](../astra-review/universal/README.md)

## Did pupils stop arriving?

The earlier analysis identified 17 pairs of countries with similar starting secondary gross enrolment ratios and dates. One member gained at least ten points over five years, the other gained at most two points or declined. The present calculation reuses that selection, then reads the enrolment count, official age population and published ratio from the February 2026 UNESCO Institute for Statistics archive. At both ends of each period, 100 times pupils divided by population had to reproduce the published ratio within 0.25 percentage points. All 17 stall cases and 16 of 17 rise cases passed. The exception was Côte d’Ivoire. [Original selection](../astra-review/bundle/REPORT.md) · [All 34 cases, including the discrepancy](paired_headcounts.csv)

Twelve of the 17 stall countries added pupils. Among all 17, the median pupil increase was 11.6% and median school-age population growth was 14.9%. These medians describe separate distributions. Of the 11 countries whose gross ratio actually fell, six still added pupils. Eleven of the 15 with unchanged official entry age and secondary duration at the two endpoints added pupils. In the 16 usable rise countries, all added pupils, with a median increase of 49.8%. Headcounts alone cannot distinguish additional entrants, improved retention, repetition, expanded reporting or a reclassification of grades. [Country figure](secondary_stalls.png)

The same calculation on available UIS five-year windows starting in 2000, 2005, 2010 or 2015, with a starting ratio of 30% to below 70%, yielded 99 eligible windows. Thirteen of 20 stalls added pupils. Counting only the earliest stall in each country gives 12 of 18. These windows overlap the earlier sample. The figures describe the available records and give no estimate of the worldwide prevalence of such stalls. [Broader window table](all_headcounts.csv)

Tanzania shows how far a numerical identity takes us. The UIS count falls from 1,825,956 to 1,774,383 in 2010–15. Tanzania’s National Bureau of Statistics reports an increase from 1,638,699 to the same 1,774,383 for **mainland** secondary schools, and reports another 86,973 pupils in Zanzibar in 2015. The UIS metadata name the country questionnaire in both years and WPP 2024 for the population series. Matching a published ratio confirms its arithmetic. Geographic and programme coverage still need reconciliation before the apparent contraction can enter a national history. Excluding Tanzania leaves 12 pupil-count increases among 16 stall cases across the remaining UIS records. [Tanzania statistical abstract, tables L.7–L.8](https://nbs.go.tz/uploads/statistics/documents/en-1705577178-Statistical_Abstract_2016.pdf#page=163)

## What can schooling and fertility predict about one another?

I compared five-year forecasts across 348 country-periods in 140 countries and territories. At each of four origins from 2000 to 2015, each test region was excluded from fitting, and all training outcomes were dated by the forecast origin. Models predict the next five-year change. Each fitted series enters as its level and its previous five-year change, with training-only standardization and a fixed ridge penalty of one. All models use the same complete observations. The table gives root mean squared error, weighting each country equally after averaging its squared errors. [Scores by region](forecast_scores.csv) · [Country-period predictions](forecast_predictions.csv)

| Five-year target | Carry last value forward | Continue previous change | Target’s own history | Add the other series | Add under-five mortality | Add both |
|---|---:|---:|---:|---:|---:|---:|
| Fertility, births per woman | 0.296 | 0.253 | 0.214 | 0.208 | 0.205 | 0.206 |
| Secondary gross enrolment, percentage points | 10.53 | 13.47 | 9.45 | 9.15 | 9.01 | 9.00 |

Adding schooling to fertility history modestly improved average error, as did adding fertility to schooling history. Under-five mortality carried at least as much predictive information by this measure. Once mortality entered, adding schooling slightly worsened the fertility forecast. Adding fertility to the schooling forecast reduced error by 0.012 points. The published series contain retrospective estimates and revisions. Researchers have used these countries before, the regions vary greatly in size, and the table gives descriptive errors on these dates. It supplies little reason to choose one causal account over another. The forecast design draws on Hyndman and Athanasopoulos, section 5.10. [Forecast evaluation](https://otexts.com/fpp3/tscv.html)

## Where to take the numbers

Start with the pupils a system had to teach. For each apparent stall, recover entrants, pupils by grade, repeaters, completers and teachers against the size of the cohort approaching secondary entry. Keep geographic boundaries and grade coverage fixed across the two dates. Zimbabwe offers a case where pupils and teachers both grew by roughly a fifth as the ratio stood still. Tanzania offers a test of whether one can even assign the direction of pupil growth. Those distinctions change the interpretation of any subsequent comparison of spending, school construction or policy.

For the fertility question, date a school opening, fee change or eligibility rule by district and school-entry cohort. Check whether exposed cohorts actually attained more schooling, then follow their age at first birth and later fertility against comparable cohorts. The national regressions motivate the question. Their temporal resolution cannot tell which women gained which years of schooling before they had children.

## Reproduction

Run the three scripts below from this directory with NumPy, pandas and Matplotlib. The local Atlas research environment at `~/overnight-research-local/historical/.venv/bin/python` has those dependencies. The scripts read the archived national panel, the saved 17-pair selection and the local UIS release. Source hashes are in `forecast_inputs.json` and `headcount_inputs.json`. No missing cells were filled for these checks.

```sh
python headcounts.py
python forecast.py
python figure.py
```

The paired CSV includes the change in the ratio attributable arithmetically to each component. Each contribution averages the two orders for changing pupil counts and population between endpoints. Their sum equals the change in the reconstructed ratio. This allocation describes the arithmetic and has no causal interpretation.
