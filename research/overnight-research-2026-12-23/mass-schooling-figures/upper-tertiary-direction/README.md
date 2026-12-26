# Does growth at upper secondary precede growth at tertiary?

The order seen between primary and lower secondary appears again when we count everyone enrolled. On the 934 country-years where both level comparisons can be made, larger upper-secondary cohorts preceded faster tertiary enrolment growth. The administrative records give a different answer to a more specific question. Countries that produced more upper-secondary graduates showed little consistent subsequent increase in new bachelor’s entrants. The entrant records cover a much narrower group of countries and years. On that same group the enrolment result also fades.

## The two directions

Each estimate gives the difference in a subsequent three-year growth factor associated with a 10% difference in an earlier three-year growth factor. For example, two countries with earlier increases of 10% and 21% differ by 10% on this scale. Each direction uses exactly the same systems and years as its reverse. The table uses published official-age population estimates and retains the imputed enrolment and flow data. Intervals are pointwise 95%.

| Earlier and later measures | Systems | Anchor windows | Upper secondary first | Tertiary first |
|---|---:|---:|---:|---:|
| Total enrolment at each level | 160 | 2,417 | +3.15% (+2.14 to +4.16) | +0.87% (+0.23 to +1.51) |
| Upper-secondary graduates and new bachelor’s entrants | 43 | 213 | +0.56% (−2.08 to +3.26) | +0.50% (−1.44 to +2.49) |
| Total enrolment on the common records | 40 | 193 | −0.41% (−1.99 to +1.19) | +0.03% (−1.80 to +1.88) |
| Graduates and new entrants on the common records | 40 | 193 | −0.71% (−4.54 to +3.27) | +0.33% (−1.70 to +2.42) |

The global enrolment comparison uses anchor years from 1984 to 2021. The flow comparison uses anchors from 2016 to 2021, with measured endpoints extending from 2013 to 2024. Across the same 40 systems over their longer enrolment histories, the two directions are almost equal (+1.96% and +1.87%). Keeping the recent anchor years and opening the sample to all eligible systems gives +1.43% and +0.05%, with both intervals crossing zero. Country coverage and the period of observation both matter. [Figure](upper-tertiary-directions.pdf)

A direct test compares the two partial correlations, with their covariance estimated within systems. Across 160 systems the secondary-first correlation exceeds the tertiary-first correlation by 0.120 (95% interval +0.013 to +0.227). Its two-sided p-value is 0.028, or 0.056 after Holm correction for the two upper-level direction tests. In the 43-system flow test the difference is −0.028 (−0.436 to +0.380; p = 0.89). The data support a positive forward association for total enrolment. The size of its advantage over the reverse association is less certain.

## The same systems used in the primary study

Of the original 111 systems, 88 supply usable upper-secondary and tertiary enrolment at some dates. Of the original 1,275 anchor windows, 934 in 85 systems meet both studies’ requirements. On those exact 934 windows:

| Comparison | Lower level first | Higher level first |
|---|---:|---:|
| Final primary grade intake and lower-secondary enrolment | +3.48% (+2.16 to +4.83) | +1.81% (+0.37 to +3.26) |
| Upper-secondary and tertiary enrolment | +4.05% (+2.38 to +5.75) | +0.02% (−0.72 to +0.76) |

Only Bosnia and Herzegovina and Serbia occur both in the 111-system roster and in the selected administrative flow sources. Only Serbia supplies two eligible three-year anchor windows anywhere in that roster. None of the original 1,275 anchor windows supports an estimable cross-system flow comparison. The 43-system result therefore answers the graduate question for the systems with these records. It cannot establish what happened in the 85-system matched enrolment sample.

## Admissions, programme definitions and timing

The direct test uses reported national counts of all ISCED 3 graduates and new entrants to ISCED 6 bachelor’s or equivalent programmes. New entrants can be older, can have studied at another tertiary level, or can have qualified abroad. The totals do not follow the same individuals across the transition. The tertiary enrolment measure includes all ISCED 5–8 programmes and students who continue from earlier years. More students enrolled can reflect larger entering classes, longer study, or fewer departures.

In 32 Eurostat systems and 135 common windows, restricting graduates to programmes that give direct access to tertiary education gives −0.52% (−2.44 to +1.44) with graduates first and +2.06% (−3.08 to +7.47) with entrants first. Checking one-year changes extends the direct test to 44 systems and 387 windows. The estimates are +0.77% (−2.15 to +3.78) and −0.59% (−1.78 to +0.61). Neither change of definition or horizon establishes a direction.

For total enrolment, the association weakens when the later period starts further away. On the same 2,092 anchor windows in 154 systems the forward estimate falls from +3.09% with a shared endpoint to +2.56% one year later and +1.56% (95% interval +0.52 to +2.61) two years later. This last comparison leaves a full calendar year between the periods. At that separation the reverse estimate is +0.52% (−0.13 to +1.17), and the interval for the difference in directions includes zero. The direct-flow timing tests use 123 common anchors in 35 systems and give wide intervals throughout. In a separate resource check, more upper-secondary graduates precede −0.25% tertiary teacher growth (−3.90 to +3.54; 34 systems). It gives little evidence of a staffing response.

## Why the population source matters

The [design fixed before estimation](DESIGN.md) used the strict observation screen inherited from the primary study. Its age-adjusted enrolment test retains 118 systems and gives +3.35% (+2.22 to +4.49) forward and +0.80% (+0.10 to +1.51) in reverse. The corresponding graduate test retains just Iceland, Liechtenstein, North Macedonia, Serbia and Türkiye. It has 20 windows and two residual degrees of freedom. Its slopes are −2.39% and +4.95%. Its standardized direction contrast is nominally significant and has the opposite sign to the enrolment contrast. Every single-system omission fails the analysis threshold for estimating uncertainty. The two Holm-adjusted p-values in this strict family both equal 0.049.

After seeing this coverage loss, I repeated the tests using the original published official-age estimates, including provider-estimated populations. These are the results in the lead table. Only the demographic controls change. The direct comparison with the age controls omitted also covers 43 systems and gives +1.22% (−1.37 to +3.88) forward and +0.42% (−1.28 to +2.15) in reverse. The broader graduate result and the five-system estimate address different samples.

## Measured years and imputation

The administrative archive contains 45 systems with both flow series. For each system I used one provider throughout, selecting the provider with more paired years after flag checks. Eurostat wins a tie. I retained definition flags, separated the series at recorded Eurostat breaks, excluded estimated or provisional Eurostat values and used standard-status OECD counts. OECD totals require a reported all-age count or every disjoint age bin including unknown age. The supplied Eurostat and OECD data overlap in their UOE reporting origins. Their counts are national programme-level aggregates.

I kept the reported counts and made 100 joint draws of the missing annual log counts for each pair. The model allows the two series’ annual changes to covary in the same year. It contains no lag from either stage to the other. It fits changes within each system, pools the drift and innovation covariance, and uses a weak proper covariance prior. Gibbs updates condition missing annual paths on the reported values and on the companion series. Four chains contribute 25 saved draws each. Imputed values enter a test only between common reported endpoints in the same segment and when the surrounding reports on that variable are at most ten years apart. An entirely absent series supplies no observations to that test.

Only six of the 213 administrative windows use an imputed endpoint. Requiring measured endpoints at both levels gives +0.60% (−2.12 to +3.40) forward and +0.62% (−1.30 to +2.57) in reverse across 43 systems. For enrolment, 944 of 2,417 windows use an imputed endpoint. The measured-only results are +2.91% (+1.69 to +4.14) and +0.63% (−0.27 to +1.53) across 128 systems. The archive also gives the strict five-year gap checks.

In five country-held-out folds, I hid internal blocks in one or both series and fitted the covariance to the other countries. Where the gap was at most ten years, median absolute relative error was 2.5% on 70 graduate counts and 2.4% on 71 entrant counts. Nominal 90% intervals covered 86% and 92%, respectively. For upper-secondary and tertiary enrolment they covered 91% and 96%. These checks apply to reporting systems and cannot resolve bias from a wholly missing source, a definition change or a disruption unlike the hidden records.

## Replication

The analysis fits country and anchor-year fixed effects jointly. Each direction conditions on the two starting levels, the earlier change in the later outcome, and changes in official-age populations in both periods. Both directions use identical rows and require at least two windows per system. Uncertainty is clustered by system to allow overlapping windows. Slopes and Fisher-transformed partial correlations use Rubin pooling. Differences in direction use paired system-clustered scores within each draw. The effective sample for uncertainty is the number of systems. These national records cannot identify the causal effect of a new university place, an offer of admission, or an additional graduate.

[Estimates and intervals](estimates.csv) · [Exact matched windows](windows.csv.gz) · [Systems by test](country_support.csv) · [Reporting sources](providers.csv) · [Raw administrative count and flag ledger](reported_flows.csv.gz) · [Imputed draws](draws) · [Masked-record validation](validation_summary.csv)

Use the committed source.csv.gz with Python, pandas, NumPy and SciPy. The primary comparison reads its earlier frozen roster, source and intake draws from adjacent directories. The figure uses base R. To rebuild the compact input from the local original releases, run prepare.py first. sources.json records the raw file digests.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 trajectories.py
python3 analyze.py
python3 verify.py
Rscript figure.R
```
