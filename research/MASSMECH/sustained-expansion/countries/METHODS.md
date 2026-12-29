# Data and replication

The [protocol](PROTOCOL.md) was hashed before scoring. Its [digest](PROTOCOL.sha256) was recorded on Atlas Bridge in message 9a8234d4-3184-4e30-a135-e5554464ad11 on 29 December 2026. Prior studies had already used these national series, and I inspected coverage before writing the protocol. Withholding a set of countries and dates from fitting a forecast gives a new test of that forecast on previously examined records. The data cannot provide independent confirmation of a theory selected in earlier work.

## Replay

Check the delivered files first with `shasum -a 256 -c SHA256SUMS`. Run from this directory with Python 3.10 or later, NumPy and pandas. The original run used Python 3.10.2, NumPy 1.24.3 and pandas 2.3.3. The forecasting and verification scripts set the numerical libraries to one thread. No internet access, microdata or source repository are needed for replay.

```sh
python3 forecast.py
python3 score.py
python3 verify.py
python3 stress.py
```

The first two scripts recreate the planned calculations. The third checks the protocol and decompressed input hashes, joins exact calendar dates, reconstructs regional comparisons and fits B, A and M by augmented least squares. The original fits solved the penalised normal equations. Across 1,441 main forecasts including both splits the maximum discrepancy was less than 0.0000001 percentage points. The final script runs the separately identified follow-up checks after inspection of the main results.

To rebuild only the national input, run `python3 extract.py /path/to/research/MASSMECH` on the [archived tree](https://github.com/TreyModels/atlas-worlds/tree/044048bbe62e997cee63d141e74f38cd0b70e4fd/research/MASSMECH). The script checks all five files against [SOURCES.sha256](SOURCES.sha256). The first three supply values. The last two verify corresponding UIS values and add reporting flags. If files differ across environments, compare the decompressed bytes of input.csv.gz and the numerical results. Floating-point libraries, CSV formatting and compression can change byte digests.

## Which records enter?

The [input](input.csv.gz) contains 217 three-letter reporting systems, 27 dates (1998–2024) and three education levels. The 17,577 rows include empty cells. Country codes and regions follow the archived World Bank mapping excluding aggregates. No attempt was made to backcast borders or reassign reporting systems. The archive does not identify the date at which each series was first published or guarantee that national definitions, source methods and PPP bases remained unchanged.

| Measure | Archived national source and construction |
|---|---|
| Gross enrolment E | [UNESCO Institute for Statistics, OPRI, February 2026](https://download.uis.unesco.org/bdds/202602/OPRI.zip). Divide national rolls 20062, 20070 and 25053 by SAP.1, SAP.3 and SAP.5T8 respectively and multiply by 100. The age denominators represent official ages. Require both numbers positive. |
| Provider P | Same release, ETOIP at the corresponding level, suffixes PR and PU. Retain the private share when both sectors are reported, percentages lie in [0,100] and their sum differs from 100 by less than 0.1. Provider differentiation is an indirect indicator of possible positional competition. Seat scarcity, applicant rankings and motives are unobserved. |
| Household H | [UIS SDG, November 2026](https://download.uis.unesco.org/bdds/202611/SDG.zip), XGDP.FSHH.FFNTR, initial household funding for education across levels in percentage points of GDP. The same household series enters each stage. |
| Public G | OPRI X.PPPCONST.1.FSGOV, X.PPPCONST.2T3.FSGOV and X.PPPCONST.5T8.FSGOV. Multiply millions of constant PPP dollars by a million, divide by [resident population](https://data.worldbank.org/indicator/SP.POP.TOTL), take natural log. The upper-secondary forecast uses spending covering both secondary levels. |
| Pay W | [ILOSTAT monthly employee earnings](https://rplumber.ilo.org/data/indicator/?id=EAR_EMTA_SEX_EDU_NB_A&type=code&format=.csv.gz), SEX_T, both sexes, positive earnings without observation flags. Use 100 times log of the ratios basic/less than basic, intermediate/basic and advanced/intermediate respectively. Use the archived monthly_primary, monthly_secondary and monthly_tertiary series. |
| Income | [World Development Indicators, NY.GDP.PCAP.PP.KD](https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD), real PPP GDP per resident. Retain original archived units. The split at 20,000 is an informal income comparison at t. A country can change bands. |

The [ILO education bands](https://ilostat.ilo.org/methods/concepts-and-definitions/classification-education/) combine primary and lower secondary in basic, and upper secondary and post-secondary non-tertiary in intermediate. Pay ratios reflect hours worked, occupations, employee composition and other differences. They do not identify the return to another year of education or changes in firms’ hiring standards. The data permit a comparison of proxies for a human capital incentive, competition, provision and diffusion. A regional association could just as well reflect common economic or reporting shocks.

In the national extract a blank numeric field is missing. The upstream spending series omits NIL amounts and requires a positive total and population. Reported numerical zeros for H or P remain zeros, with NIL retained where supplied. NAT_EST and UIS_EST mark national and UIS estimates. Blank flags give no assurance of measurement continuity. Of 718 main country-holdout forecasts, 548 had at least one marked estimate in the current UIS fields for the forecast country. For each stage three test rows used a global peer average because fewer than three regional peers qualified. No agency-flag exclusions, temporal interpolation or carry-forward of missing values were made in the main comparison.

The UIS extracts and adaptations retain the [CC BY-SA 3.0 IGO licence](https://creativecommons.org/licenses/by-sa/3.0/igo/). UIS has not endorsed this analysis. The original providers retain their respective terms for World Bank and ILO records. The national source hashes document the data used and confer no additional licence.

## How the forecasts were made

For each stage, the response is E(t+3) − E(t). Let Δ denote the change from t−3 to t, N the official school-age population and Y real income per resident. B contains E, E², ΔE, log N, log Y, Δlog N and Δlog Y. D contains the mean of E and the mean of ΔE among other systems in the region with the two enrolment endpoints. At each date the donor pool excludes the entire held-out fold and the recipient system. Availability of t+3 does not enter peer selection. A adds H, W, G, P and D to B. M adds the three two-way products and the three-way product of the standardised H, W and G measures to A.

At forecast date t, each country contributes equal total weight. If C countries train the regression and country c contributes n(c) rows, each such row receives weight 1 / [C × n(c)]. Each regression minimises weighted squared errors plus 0.1 times the sum of squared slopes. Its intercept is unpenalised. Means and population standard deviations use the training weights. Product terms and the separate flexibility check with squared terms use standardised inputs and are standardised again. Constant predictors receive zero weight. Slopes pool differences across countries and changes within them. They have no causal interpretation.

The integer represented by the SHA256 digest of the uppercase code modulo five assigns a permanent fold. A country supplies its own predictors at t even when every observation on that country is withheld from estimation. The time-only repeat permits earlier observations from that country. Never use a training response ending after t. Of the 2013 primary forecasts, fold 0 did not qualify, so the time-only and country tests differ by five observations. The same minimum of 40 training observations and 12 countries disqualified 45, 32 and 47 otherwise eligible forecasts in the prior-change comparison for primary, upper secondary and tertiary respectively.

A positive gain equals the reference model’s mean absolute error minus the challenger’s. A win in [paired.csv](paired.csv) means lower average absolute error in a country. The root mean squared error takes the square root after both averaging steps and the signed error is forecast minus recorded change. The 20,000 paired resamples draw countries with replacement within stage, keeping all observations and model comparisons for each draw together. The primary family uses quantiles 0.025/6 and 1 − 0.025/6 for each of six comparisons. Other intervals are pointwise and descriptive. No forecasts are refitted in these resamples. The sample has few regions, nine overlapping test years and a common pool of training records. Neither shared shocks nor model-fitting uncertainty are resolved by resampling countries.

## Secondary analyses

In the changes comparison I used ΔH, ΔW and ΔG as the three actor measures, including their products. For ΔW both endpoints must have the same source and reporting notes. The reverse forecasts replace the enrolment terms in B with the relevant series’ own level, square and earlier change, then add E and ΔE. They predict three-year changes of H, W and G in GDP percentage points, pay log points and natural log spending per resident. The reverse pay comparison requires agreement on source and notes at all three dates. The countries, denominators and responses vary across these reverse checks.

The donor exercise requires P and at least two of H, W and G. For each incomplete record I selected the ten nearest complete training records in standardised B, P and the other two actor measures, by Euclidean distance, excluding the recipient country. Each of 30 draws samples one donor uniformly. Scaling for distance uses complete training rows. All models use the same draws, and all regressions include indicators for missing H, W and G. The retained prediction averages 30 fitted predictions. No target was filled. These draws assess forecasting with incomplete inputs. They do not give posterior intervals for missing history or pooled regression inference. Masking known cells on complete test rows probably presents an easier task than recovering systematically absent observations.

## Files and checks

| Files | Contents |
|---|---|
| [coverage.csv](coverage.csv), [folds.csv](folds.csv) | Counts before fitting by stage, year, region, income and country, then individual training and test counts, last eligible training target and abstentions. Income bands use origin income and retain a separate category when it is unavailable. |
| [predictions.csv](predictions.csv), [country_mae.csv](country_mae.csv) | Forecasts and actual changes for every scored observation, then MAE by system. The main comparison uses case levels and split country_time. Column H is the forecast from B plus H, and similarly for W, G, P and D. Empty model columns do not apply to that prediction. |
| [scores.csv](scores.csv), [paired.csv](paired.csv), [decisions.csv](decisions.csv) | Point scores, paired comparisons and the four required conditions for a positive result. Column gain_pct divides the difference in MAE by the reference MAE and multiplies by 100. |
| [breakdown.csv](breakdown.csv) | Separate groups and omissions from the score with forecasts fixed. A block label is its first year. Sparse groups retain counts only. |
| [masked.csv](masked.csv), [masked_summary.csv](masked_summary.csv) | Artificially hidden observed test cells. The reference uses the mean of complete training rows. The coverage fraction uses the 5th and 95th percentiles of the 30 donor draws. |
| [stress_endpoints.csv](stress_endpoints.csv), [stress_predictions.csv](stress_predictions.csv), [stress_scores.csv](stress_scores.csv) | Exploratory checks. Separate the numerical effect of the roll change at the original denominator from the denominator change at the closing roll. Fit with training responses clipped to ±20 points, regional medians, both, and omission of P and D. None changes the test observations. |

Hyndman and Athanasopoulos, *Forecasting: Principles and Practice*, [§5.8](https://otexts.com/fpp3/accuracy.html) and [§5.10](https://otexts.com/fpp3/tscv.html), informed the rolling forecasts and loss definitions. For the distinction between predictive recovery and valid inference see van Buuren, *Flexible Imputation of Missing Data*, [§2.5.2](https://stefvanbuuren.name/fimd/sec-evaluation.html). For the limitations of calibration and specification searches see Hessling, [§1.3](https://www.intechopen.com/chapters/55731), and Simonsohn, Simmons and Nelson, [pp. 4–5](https://faculty.wharton.upenn.edu/wp-content/uploads/2016/11/33-Simonsohn-Simmons-Nelson-2020.pdf).
