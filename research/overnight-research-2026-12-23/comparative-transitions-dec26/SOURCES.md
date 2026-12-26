# Evidence inventory and analysis ledger

The Atlas Bridge audit identifies the original 57.29 million specification and transport fits and 38.42 million grouping fits. The present work uses the saved source data and the completed corrections. It adds no additional random country partitions. The data discovery covered the historical research directory, the existing Atlas worktrees, older project archives and the November massification package. This inventory describes the collections relevant to the present questions.

| Collection | Information available | Use and limitation |
|---|---|---|
| Lee–Lee adjusted enrolment, 1820–2010 | 111 systems, five-year dates, primary through tertiary, sex-disaggregated | Dates sustained increases in enrolment volume. Some history is reconstructed. |
| Barro–Lee v2.2, 1950–2010 | Attainment by five-year age group and sex in 146 systems | A common age band, 25–29, for successive cohorts. Uses estimated stocks and shares historical inputs with Lee–Lee. The primary-or-higher calculation adds completed primary and all secondary and tertiary attainment. Secondary-or-higher adds completed secondary and all tertiary attainment. |
| UNESCO UIS SDG, November 2026 | National 4.1.2 completion with sex and wealth, source metadata, tertiary gross enrolment and adult attainment | The archived ZIP and a fresh official download have the same SHA-256. Completion uses CR.1, CR.2 and CR.3 and corresponding subgroup codes. Published national and wealth-group cells must have identical nonempty source text in the equity analysis. Some historical surveys have no wealth breakdown. The milestone ledger uses national or sex-specific point estimates even when a wealth breakdown is missing. |
| UNESCO UIS OPRI, February 2026 | Primary pupils, teachers, official school-age population and gross ratios | Four dated reform windows. Differences in rules, sector coverage, reference year and enumeration remain possible. Count growth in percent and ratio growth in percentage points. |
| Atlas country panel and longer-run reference series | Total fertility, under-five mortality, Maddison income and employment/service indicators | Historical context and selected matches. Revised estimates, common time trends and uneven early coverage. Fertility, mortality and income have different country support. |
| November six-system massification package | Policy chronology, economic complexity, fiscal and staffing proxies, Philippine classroom expansion and Hong Kong Education Bureau enrolment and spending | Leads for implementation histories. The policy register includes duplicates, partly verified dates and an explicitly unverified migration entry. Country-level counts of schools built and some fiscal series are missing. Simulated reforms and calibrated mechanism contrasts require separate validation. |
| Household evidence and attendance checks | Cambodia, Vietnam, Indonesia, Philippines and CFPS, with survey-specific populations | Existing aggregate results distinguish children ever born, ideal family size, attendance and co-resident children. The Philippine 1993 safe-motherhood sample has a selection restriction. These series do not form a common longitudinal fertility outcome. No household records were inspected for this analysis. |
| Individual policy studies | Nigerian UPE, Ghana scholarship lottery, Philippine nurse migration and Colombia college aid | Published estimates with different populations, interventions and outcomes. Colombia’s eight published aggregate rates allowed an arithmetic check. The Ghana Dataverse metadata request returned HTTP 403. The Ghana estimates in the report are published results and were not re-estimated. |

The methods skill index pointed to Hernán and Robins on defining the intervention and time zero, Huntington-Klein on what fixed effects can remove, and van Buuren on selection in incomplete data. These choices determine how the results may be read. Enrolment thresholds represent descriptive transitions; the Uganda and Malawi figures compare dated policy environments; scholarship assignment in Ghana identifies an offer effect for eligible students. None of the empirical series received a new imputed value in this analysis. [What If](https://miguelhernan.org/whatifbook) · [The Effect](https://theeffectbook.net/ch-FixedEffects.html) · [Flexible Imputation of Missing Data](https://stefvanbuuren.name/fimd/ch-mi.html)

## Local sources

The long-run input is in `~/overnight-research-local/education-onset/history/`, with Maddison GDP in `~/overnight-research-local/historical/anchors/`. The original OPRI release is `~/overnight-research-local/astra-inputs/OPRI-202602.zip`. The SDG archive and three age-group CSVs are in `~/overnight-research-local/comparative-transitions-dec26/`. The older project data are under `~/massification_package/massification-2026-11-20/{04_data,10_massification/data}/`. Hashes for the files used by the scripts are saved in this directory. The matching scripts and summary tables are local to this worktree.

The SDG download is saved as `sdg202611.zip`. The Barro–Lee CSVs keep their official names, `BL2013_MF_v2.2.csv`, `BL2013_F_v2.2.csv` and `BL2013_M_v2.2.csv`. The local historical and household reports contain additional provenance and limits for the previously analyzed collections. [Official SDG archive](https://download.uis.unesco.org/bdds/202611/SDG.zip) · [Barro–Lee by age group](https://barrolee.github.io/BarroLeeDataSet/Data.html) · [Historical provenance](../HISTORICAL_SOURCE_PROVENANCE.md) · [Household aggregate audit](../household/REPORT.md)

## Reproduction

Use `~/overnight-research-local/historical/.venv/bin/python` on this Mac. Run these commands in the analysis directory. The scripts read aggregate national or age-group data and write their outputs alongside the source. The design note records which follow-ups were added after viewing results. The age-specific tertiary follow-up was also added after seeing the national gross-ratio and age-25-plus results.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python transitions.py
python compare_histories.py
python completion.py
python survey_changes.py
python fee_reforms.py
python cohorts.py
python colombia_contrast.py
python figure.py
```

Historical named-source observations are five-year estimates. A first observation already above a cutoff is left-censored, even if later observations recross. Below-threshold periods following a previously observed transient high are excluded from the matched historical comparison when that high precedes the candidate baseline. Where enough comparison countries are available, the match minimizes the sum of the squared starting-level and prior-growth differences. Calendar year must agree exactly. Outcomes never enter the distance calculation; comparison status is defined by future crossing behaviour. The two-year fee comparison uses the year before and the year after the named reform; a two-year pre-period and a three-year rollout sensitivity are saved separately. The same countries need not contribute to each outcome’s comparison.

Completion milestones are first sustained crossings in the available record. Sample selection, changing grade structures, survey revisions and sampling error can change which countries qualify. A numerical threshold is not evidence of a statutory or behavioural turning point. Wealth comparisons use relative fifths within the reporting source; they do not track the same adolescents or the same households over time. Estimates near 0% and 100% have asymmetrical room to move. The repeated-survey sensitivity keeps both groups within 5–95% at baseline and records how sample size changes.

The analysis makes descriptive comparisons across multiple levels, cutoffs and groups. No family-wide significance claims are made. Country-level estimates of necessity, the causal effect of a country's massification on fertility, and present-day worldwide tertiary cohort completion remain unresolved.
