# Reproduction

Run from this directory with Python, NumPy, pandas, SciPy and Matplotlib. The adjacent comparative-transitions-dec26 directory supplies its committed aggregate wealth, attainment and milestone ledgers. All student outcomes in this package are aggregates.

```sh
raw="$HOME/overnight-research-local"
package="$HOME/massification_package/massification-2026-11-20"
python3 analysis.py "$raw"
python3 checks.py
python3 parity.py "$raw"
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 economy.py "$raw" "$package"
python3 figure.py
```

The historical enrolment input is education-onset/history/LeeLee_v1.dta under the raw directory. Country codes come from episodes.csv beside it. The SDG November 2026 archive is comparative-transitions-dec26/sdg202611.zip and the February 2026 OPRI archive is astra-inputs/OPRI-202602.zip. The Maddison/OWID GDP CSV is under historical/anchors. Harvard SITC and HS92 index levels come from the existing 09_relations/raw/eci_growth_proj_rankings.csv inside the massification package, restricted to economies in the rankings. The earlier study is 10_massification/extensions/edu_eci_2026-11-20/FINDINGS.md in the same package. [Lee–Lee](https://barrolee.github.io/BarroLeeDataSet/LongTermData.html) · [UIS SDG](https://download.uis.unesco.org/bdds/202611/SDG.zip) · [Maddison series](https://ourworldindata.org/grapher/gdp-per-capita-maddison-project-database) · [Harvard Growth Lab](https://doi.org/10.7910/DVN/XTAQMC)

Four public files were refreshed in the global-goals-dec26 directory under raw. The following retrieves current releases. Compare contents with hashes before interpreting any numerical differences.

```sh
mkdir -p "$raw/global-goals-dec26"
cd "$raw/global-goals-dec26"
for series in GC.TAX.TOTL.GD.ZS IC.BUS.NDNS.ZS SL.EMP.WORK.ZS
do
    curl -fL --retry 2 "https://api.worldbank.org/v2/en/indicator/$series?downloadformat=csv" -o "$series.zip"
done
curl -fL --retry 2 'https://rplumber.ilo.org/data/indicator/?id=SDG_0831_SEX_ECO_RT_A&type=code&format=.csv.gz' -o informal.csv.gz
```

The economic direction ledger labels the schooling-to-economy direction s_to_e and the reverse e_to_s. Read the countries, origins and forward_years columns together. The lag column is the length of the preceding change. Each regression controls the outcome's preceding change, initial levels of both variables, and origin-year indicators. Country_year rows also absorb country indicators and require at least two observations per country. The coefficient is a correlation between residualized changes. Clustered intervals treat standardized scales as fixed and assume independence between countries. Common shocks with different exposures, measurement error in shared endpoints and short dynamic panels can distort estimates. Annual origins share many endpoint years. Sparse rows are retained with blank estimates. Intervals across this exploratory set have no multiplicity adjustment. GDP and trade series can share upstream inputs with historical reconstructions. These tables cannot estimate a return to schooling.

The ILO check uses the total economy and both sexes, survey source prefixes BA and BB, nonflagged observations, and the same source for every endpoint within a comparison. Where more than one complete series exists, the first source in sorted order is used. Survey definition and coverage can still change. No forward-filled or interpolated country values are added by the scripts. UIS modelled completion and historical reconstructions inherit the original providers' smoothing and imputations. Ratios can exceed 100 for gross enrolment. Recent completion and historical enrolment are separately labelled throughout.

The textbook choices were to compare changes within systems, vary calendar origins on fixed support, distinguish absence of a global untreated group from an estimated null, and evaluate pre-2015 group descriptions against a forecast using each country's own previous rate. [Huntington-Klein, fixed effects](https://theeffectbook.net/ch-FixedEffects.html) · [Hernán and Robins, chapter 3](https://miguelhernan.org/whatifbook) · [Hyndman and Athanasopoulos, time-series validation](https://otexts.com/fpp3/tscv.html)
