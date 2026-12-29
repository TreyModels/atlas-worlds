# Sources, calculations and checks

The [main plan](protocol.md) and its [SHA-256 digest](protocol.sha256) record the comparison rules before the new estimates. The earlier [motor study](https://github.com/TreyModels/atlas-worlds/tree/285304aedf52c1e374888959be6417537e7403be/research/MASSMECH/motor-test) had already compared three-year endpoint movements and private enrolment. This follow-up uses the same historical sources, asks a different timing question and retains the countries with unobserved spending in the denominator. It cannot serve as independent confirmation of claims selected in the earlier work.

## What qualifies as a fall?

Let P be 100 times the natural logarithm of the ratio of employee earnings in the two education groups. The premium in percent is 100 × (exp(P/100) − 1). The baseline B is the average of P in years −1 and 0. It must be at least 5 and P in year 0 must be positive. The ratio in year 1 must fall by at least five log points from year 0. Each of years 1 to 3 must have P ≤ B − 5. A change of −5 log points multiplies the pay ratio by 0.95123. It need not leave a small gap in earnings.

The script selects the first qualifying year 0 by country and definition without consulting any spending variable. It resolves simultaneous qualifying sources by their identifiers. Every spell must keep the same source and the same classification, indicator and source notes for both groups, positive pay and no observation flags. The broader annual series can cover different sources at different dates, but no individual episode combines them. A source code cannot guarantee unchanged survey practice. This rule discards many countries before the expenditure data enter. It can also exclude a valid spell after an earlier one lacked spending coverage.

* [Premiums](premiums.csv) and [all five-year windows](eligible.csv) include the source, classification and education codes. In [events](events.csv), t is year 0. The columns m3 to m1 are P before year 0 and p0 to p6 give P thereafter. First, first2000 and annual distinguish three selection rules. The [coverage counts](coverage.csv) separate blocked and supported definitions.
* [Outcome records](outcomes.csv) preserve all eligible and missing endpoints. For each three-year comparison I use 100 × (end/start − 1) on the original positive amounts after the indicated population adjustment. The pre, during and after fields cover −3 to 0, 0 to 3 and 3 to 6. Gap means 4 to 7. Short means 3 to 5. Acceleration subtracts the pre change from the after change, in percentage points. In [summary.csv](summary.csv), contraction and retention columns apply to changes in spending. For acceleration use the sign, median and observed counts only.
* The [first broad monthly cases](main_cases.csv) include flags, date-specific outcomes and the ratio to the pre-decline level. [Retention](retention.csv) adds the earlier spending and pay expansion conditions. Follow_gain_fraction measures (spending in year 6 − spending in year −3) divided by (spending in year 0 − spending in year −3) where the initial increase was at least 5%. A pay round trip requires an increase of five log points or more between −3 and 0, and P at year 3 within five points of P in year −3, with a continuous pay series.
* In [matches](matches.csv) and [paired histories](matched_histories.csv) the same country and source must offer an alternative history with the same education coding and reporting notes. The two year 3 premiums must differ by at most five log points. Year 0 dates differ by five to ten years. This keeps the five-year pay paths disjoint. Of several possible matches I take the closest premium, then the closest year and then the earliest date. Relative_level divides spending at the depressed confirmation date by spending at the other confirmation date. Growth_difference subtracts the matched three-year percentage change.
* [Pay histories and spending](pay_paths.csv), [path counts](pay_path_summary.csv) and [same dates for both payers](same_dates.csv) are descriptive audits added after seeing the first results. In the follow-up a recovery means that at least one measured year reached B − 2. A partial rebound cleared B − 5 but no measured year reached B − 2. These labels can be assigned from an observed crossing even if other years are missing. Low_all requires all three pay observations at or below B − 5. Low_all_four_spending additionally requires all four spending observations from year 3 to year 6. Other paths with missing pay are incomplete. A missing country-year cannot establish continued weakness.

## What can be measured at each level?

[ILOSTAT classification](https://ilostat.ilo.org/methods/concepts-and-definitions/classification-education/) and the archive's classification dictionary distinguish no schooling (X) from early childhood education (0). The main measures are [mean monthly earnings](https://rplumber.ilo.org/data/indicator/?id=EAR_EMTA_SEX_EDU_NB_A&type=code&format=.csv.gz) and an alternative [mean hourly measure](https://rplumber.ilo.org/data/indicator/?id=EAR_EHRA_SEX_EDU_NB_A&type=code&format=.csv.gz). Both use SEX_T and years through 2024. The broad ratios are BAS/LTB, INT/BAS and ADV/INT. The exact alternatives use 1/X, 1/LTB, 2/1, 3/2, ISCED 2011 level 6/3 and ISCED 1997 level 5/3. The two versions of the classification are kept separate. In 1/LTB only the denominator is the wider aggregate. The level-specific comparisons use fewer countries.

| Monthly definition | First declines | Eurostat purchases observed at 3 and 6 | UIS household funding per student | Government spending |
|---|---:|---:|---:|---:|
| ISCED 2011 primary / no schooling | 3 | 0 | 0 | 1 |
| Primary / less than basic | 5 | 1 | 1 | 3 |
| Lower secondary / primary | 3 | 0 | 0 | 1 |
| Upper / lower secondary | 3 | 0 | 1 | 2 |
| Bachelor's / upper secondary | 3 | 0 | 0 | 0 |
| ISCED 1997 primary / no schooling | 4 | 0 | 0 | 2 |
| Primary / less than basic | 6 | 2 | 0 | 1 |
| Lower secondary / primary | 4 | 0 | 0 | 2 |
| Upper / lower secondary | 3 | 0 | 0 | 2 |
| First tertiary stage / upper secondary | 1 | 1 | 0 | 0 |

The [household account extract](household.csv) uses Eurostat nama_10_co3_p3, annual chain-linked volumes in millions of 2015 national currency units, multiplied by one million. The three education purposes are CP101, CP102 and CP104. Their definitions combine pre-primary with primary and both secondary stages together. The [Eurostat series](https://ec.europa.eu/eurostat/databrowser/product/view/tec00134) came through the [DBnomics mirror](https://api.db.nomics.world/v22/series/Eurostat/nama_10_co3_p3). The separate [Eurostat metadata](https://ec.europa.eu/eurostat/cache/metadata/en/nama_10_cp18_esms.htm) explain domestic coverage in the newer classification. I kept the earlier classification throughout. No current currency or exchange-rate conversion enters the comparisons. The flags e and p identify estimated and provisional values. School-age denominators are from UIS, with the primary ages alone for CP101. Denominators are proxies for the population to be served.

[Initial household funding per student](student.csv) uses XUNIT.PPPCONST.1, 2T3 and 5T8 with suffix .FSHH.FFNTR, from the [November 2026 UIS SDG archive](https://download.uis.unesco.org/bdds/202611/SDG.zip). I excluded nonpositive and combined or unavailable values and preserved UIS_EST and NAT_EST flags. The [government source note](government/README.md) gives the corresponding spending series, population and price basis. All UIS extracts and adaptations retain the [CC BY-SA 3.0 IGO licence](https://creativecommons.org/licenses/by-sa/3.0/igo/). UIS has not endorsed this work. I made no interpolations of spending or wage observations. Agency estimates can remain.

The [private institution enrolment check](private.csv) counts students, irrespective of who pays. I multiplied the earlier roll by the private share and required both secondary stages for a secondary count. Among the first broad monthly spells with observations at years 3 and 6, private counts rose in 7/10 primary, 14/21 secondary and 3/7 tertiary comparisons. This series cannot identify expenditure by parents.

## Statistical checks

In the [nine planned tests](tests.csv) the unit is the country. Conditional on observed endpoints, the two-sided reference test compares spending changes above and below −5% with equal sign probabilities. Exact ties at −5% would be excluded from the test. There were none in these nine cells. The pointwise 95% binomial intervals describe the observed sign share under independent countries. Shared shocks and nonrandom coverage limit that interpretation. The worst-case bounds instead retain all eligible first spells, with missing outcomes counted first as failures and then as successes. I reserved the seven cells with fewer than ten observations at p = 1 for Holm's adjustment. They have no estimated p-value. This comparison does not test whether the typical change is positive. The [separate fiscal plan](government/protocol.md) specifies a different family.

I used Huntington-Klein, [*The Effect*](https://theeffectbook.net/ch-FixedEffects.html), §§10.1 and 16.3.1, in choosing the country as the unit and distinguishing the measured sample from a wider population. Thulin, [*Modern Statistics with R*](https://modernstatisticswithr.com/basicstatistics.html), §3.7.1, explains the family-wide adjustment. Simonsohn, Simmons and Nelson, [*Specification curve analysis*](https://doi.org/10.1038/s41562-020-0912-z), motivated showing the timing and definition alternatives together. These checks do not correct for the earlier search through other data.

## Reproduce the release

The package contains all aggregate inputs used to select pay paths and calculate the results. Python 3.10, NumPy 1.24.3, pandas 2.3.3, SciPy 1.15.3 and Matplotlib 3.10.9 were used. In a working copy run the following. Verify the supplied files before recreating graphics, whose bytes can depend on the platform.

```sh
shasum -a 256 -c SHA256SUMS
export OPENBLAS_NUM_THREADS=1
python3 spells.py
python3 outcomes.py
python3 accounting.py
python3 country_table.py
python3 plot.py
python3 government/fiscal.py
python3 government/alignment.py
python3 qc/audit.py
```

The [audit](qc/QC.md) independently reconstructs spells, outcome windows and both sets of adjusted tests. To regenerate the input tables using the historical local archive, supply the following paths. Source snapshots can be revised by providers. [Source hashes](sources.sha256) identify the exact files used. The new CP101 extract used the same mirror as the other two categories with dimensions freq A, unit CLV15_MNAC, coicop CP101, observations 1 and limit 1000.

```sh
python3 government/prepare.py "$ATLAS_ROOT" "$OPRI_ZIP"
python3 government/source_check.py "$OPRI_ZIP"
python3 prepare.py "$CACHE" "$ATLAS_ROOT/research/MASSMECH" "$CP101_FILE"
python3 qc/audit.py --research "$ATLAS_ROOT/research" --cache "$CACHE"
```

The cache paths are surplus-actors-dec26/ilo.bin, surplus-actors-dec26/eurostat.json, massmech-ilo/EAR_EHRA_SEX_EDU_NB_A.csv.gz and comparative-transitions-dec26/sdg202611.zip. The prior repository input is motor-test/aggregate.csv.gz. There are no survey respondents or household records in these inputs or outputs.
