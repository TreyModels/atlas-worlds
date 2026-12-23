# Historical cross-country regression audit

23 December 2026. Exploratory local audit; archived results and repositories were not changed.

## Project identity and execution counts

The best match is Atlas of Education commit `9363079cb4d89b073de708ee520ef3b1c3affb22`, `research/records/2026-11-23-corr-battery/`, Task 21, combined with commit `1152cec669e9de6db03d2b326fc95e8e2fda05de`, `research/records/2026-11-23-grouping-multiverse-400/`. The first reports 57,291,101 regression executions: 936,657 estimable battery regressions, 56,077,352 within-group transport regressions, 171,000 bootstrap regressions, 6,000 threshold regressions, and 100,092 placebo regressions. The second reports 38,420,908. Their reported total is **95,712,009**. This explains both remembered orders of magnitude. These are archived execution counts, not 95 million independent datasets or confirmed unique specifications. The preceding 74-group run shares the first 74 random groupings of the 400-group run; do not add it as independent evidence. Task 21 logs also report 10,447,698 aggregated result rows; rows and model executions are different counts. Both projects reuse historical country data.

## Findings requiring correction

1. **The future-placebo time direction is wrong.** In archived Task 21 `battery.py`, `PRE_PLACEBO[p] = build_rows(y, x, 10, "L")`, and `build_rows` places the predictor at t and the outcome at t+10. `task_P` uses those rows unchanged. The preregistration and report describe x(t+10) against y(t); the executed model is x(t) against y(t+10). The archived placebo finding therefore does not test the stated future-exposure diagnostic. Correct it and rerun before relying on that finding. Neither direction establishes causality.
2. **The imputed-matrix fixed effects are not generally the specified joint effects.** In the historical `imputed-matrix` branch (`5e4602be8f1a482b9ce452106531bfab6344e26f`), `matrix_ext.py` removes country and then decade effects once. On an unbalanced panel a single pass is generally not the joint projection. The trend extension has the same issue. Task 21's country-trend implementation similarly removes country trends from outcomes and covariates but adds undetrended decade indicators, so it is not generally the joint country-trend/decade estimator. The grouping multiverse also applies sequential projections. An independent synthetic dummy-variable regression matched our iterative joint projection to machine precision, while its single-pass result differed (`projection_check.py`). This establishes a coding issue, not the size of changes in every cell.
3. **The missing-data model can induce relationships that the downstream analysis studies.** Education imputations use other socioeconomic variables, including fertility and income, smoothed trajectories and, for some terms, future information. Such information can be appropriate for retrospective reconstruction under stated assumptions, but it makes the imputed association conditional on a model containing related variables; it would be leakage for a real-time forecast. Validate key associations on observed cells, common support and models excluding the focal outcome/predictor from the imputation equation; report sensitivity to plausible missing-not-at-random assumptions. The kappa and horizon choices used the same validation exercises used to assess them; preserve a genuinely untouched temporal/country holdout. The deterministic WPP/PWT source splices do not vary across the 20 draws, so their uncertainty is not represented by between-imputation variance.
4. **Scope of the schooling–fertility transport claim is overstated.** The eight archived shares are female mean years .913, total mean years .914, secondary .979, lower secondary .986, primary completion .989, tertiary .715, secondary parity .962 and tertiary parity .811. The report's blanket “91–99%” does not cover tertiary or tertiary parity; tertiary also fails the preregistered .80 descriptive threshold. Thousands of random partitions repeatedly reuse the same countries and cannot independently establish transport to new countries.
5. **Multiplicity, dependence and preregistration deviations limit inference.** The 400-group report's BH guarantee depends on dependence assumptions that were not established; its later revision `2fb55c66` reports no groups passing the more conservative BY procedure. These searches are exploratory, and nominal cellwise p-values are not familywise or false-discovery controlled. The preregistered bootstrap grid planned about 4.104 million regressions; the executed grid used one FE/control/sample cell per pair, 171,000 bootstrap regressions. The preregistered 5th–95th percentile interval is 90%, not 95%. Task 21 increased its partition count from 800 to 13,800 to fill the available run time. Record these deviations rather than implying the planned grid was fully executed. Its group construction uses evenly sized random groups, rather than literal observed region-size distributions. Random splits quantify variation conditional on this dataset, not independent replications.

## Corrected placebo experiment

Using the original Task 21 estimator, we ran all feasible combinations of four FE specifications, three control sets and 49 strata for the six available education inputs (`sec`, `lsc`, `prm_cmp`, `ter`, `gpi_sec`, `gpi_ter`). For each cell, current x(t)→y(t), original forward x(t)→y(t+10), and actual future x(t+10)→y(t) share rows requiring all four x/y values and current controls. In 1,860 estimable matched cells, nominal negative coefficients with |t| > 1.96 occurred in 1,060 current (57.0%), 964 forward (51.8%), and 990 true future (53.2%). The future/current ratio is 93.4%, exceeding the old descriptive 80% warning on this altered grid. This supports concern that temporal ordering does not distinguish the association, not a causal conclusion or a calibrated significance test. These are dependent, selected cells with unadjusted CR0 country-clustered errors and the original FE implementation.

The original six-predictor summary included female and total mean-years-of-schooling and omitted the two parity inputs. Those two archived OWID input files are unavailable locally. We cannot recreate its exact focal set, its 52.9% figure, all eight focal measures, or the entire 100,092-cell published grid from the preserved inputs. The six-measure run itself took about one second once data were loaded; arithmetic extrapolation suggests the complete grid is computationally practical locally, but the historical input-vintage gap, not CPU, blocks a faithful full rerun. Do not replace the missing vintage with current downloads without documenting and validating the change.

For full-sample common support, secondary schooling→fertility current/forward/future coefficients are −.02612/−.02323/−.02568 (n=3,407); lower-secondary coefficients are −.02550/−.01875/−.02559 (n=1,932). These comparisons use country and decade effects and country CR0 standard errors, and are descriptive rather than estimated counterfactual effects. Details and standard errors are in `task21_checks.json`. In the archived full sample, secondary levels −.021349 and lower-secondary change +.006422 reproduce the archived headline estimates. Replacing the latter's trend FE with joint projection gives +.006672; the comparable secondary change is +.002856 versus +.003001. These two checks do not bound changes elsewhere.

## Imputed-matrix reproduction and correction

We reconstructed all 20 draw-specific fits for five prespecified edges from the saved draws, and reproduced archived pooled coefficients and standard errors to floating-point precision. Outcome is ten-year change, with lagged outcome and the archived controls; coefficients are in source indicator units. The original Rubin variance formula is correctly implemented: T = mean(within-draw variance) + (1 + 1/20) × between-draw variance. We retain its country CR0 covariance, use iterative joint FE, and show normal 95% intervals for comparability:

| Predictor → outcome | Archived coefficient (SE) | Joint FE coefficient (SE) | Consequence |
|---|---:|---:|---|
| Secondary → tertiary | .10382 (.09998) | .08851 (.08696) | Both intervals include zero |
| Wage employment → tertiary | .50268 (.31810) | .50005 (.31775) | Both include zero |
| Fertility → lower secondary | −6.23013 (.98612) | −5.52894 (.98928) | Both negative |
| Secondary → under-five mortality | .17139 (.08215) | .19757 (.13941) | Normal interval changes from [.010, .332] to [−.076, .471] |
| Urbanization → secondary | .73495 (.12487) | .59167 (.12578) | Both positive; magnitude changes |

This is a targeted demonstration, not a representative audit of all 272 directed pairs. For secondary→tertiary the imputation variance fraction is .941 in the legacy fit and .921 with joint FE. With 20 imputations, normal critical values understate uncertainty when this fraction is high: the original Rubin degrees of freedom for the former is approximately 21.5, giving a two-sided 95% t critical value around 2.08. Additional small-sample/cluster adjustments are not included here. These corrections do not cure misspecified imputation, measurement error or confounding. `reproduction.json` includes observed-cell-only fits, but those use a different coverage window and row population, so their difference from imputed fits is not a clean causal effect of imputation. A useful next analysis is to fit observed and imputed models on explicitly matched country-year support, with observed/imputed indicator breakdowns and fixed source vintages.

## Recommendations and reproducibility

Prioritize (1) correct placebo direction and disclose the original error; retrieve exact missing archived inputs before reproducing the full original grid; (2) replace sequential demeaning with validated joint projections and rerun the material claims and grouping summaries; (3) prespecify a manageable set of estimands, held-out countries or periods, and dependence-aware multiplicity adjustments; (4) test imputation-model dependence and uncertainty with independent vintage-pinned validation, alternative missingness assumptions and all relevant source uncertainty; (5) distinguish association, prediction and causal inference. Document source versions, units, samples, direction of time, controls, FE, clustering, uncertainty, model exclusions, failed cells, selection and all deviations.

From this directory, with Python, NumPy, SciPy and pandas and the preserved local archives in their original paths, run:

```
OPENBLAS_NUM_THREADS=1 python3 projection_check.py
OPENBLAS_NUM_THREADS=1 python3 task21_checks.py
OPENBLAS_NUM_THREADS=1 python3 focal_placebo.py
OPENBLAS_NUM_THREADS=1 python3 reproduce.py
```

Scripts and JSON outputs in this directory document the inputs, model definitions and results. `original_battery.py` is a workspace copy of the archived source, not a modification to the canonical repository. The preserved Task 21 source JSONs are read from `~/atlas-work-2026-11-23/lead_verify/mirror/data/data`, and the 20 saved imputed panels and original matrix outputs from `~/atlas-work-2026-11-23/server_backup/`. These historical directories were read as archives, not used as development checkouts. Results depend on their availability; no new historical vintage has been substituted. The original audit did not rerun all 95.7 million reported executions.

## Additional imputation sensitivity checks

The following exploratory checks use the same joint country/decade FE and controls as above, with 20 draws, pooled Rubin variance and normal 95% intervals. A row is “observed-flag” only if every required x(t), y(t), y(t+10), and control cell has the archive's direct-observation flag; “reconstructed-containing” means at least one required cell is flagged as a long-run source or modelled. We checked the macro auxiliary arrays: where original observations and long-run values are both present, the values agree. The analysis values on observed-flag rows are exactly the same across all 20 saved draws, and the estimated coefficient is identical on those same rows across draws. This is expected because the pipeline copies observed education values into every draw; it does not identify how the model would impute those values if masked.

| Edge | Observed-flag rows: coefficient [95% normal CI], n | Reconstructed-containing rows | All rows |
|---|---|---|---|
| Fertility → lower secondary | −3.172 [−5.788, −0.555], 1,845 | −6.218 [−8.540, −3.895], 5,453 | −5.529 [−7.468, −3.590], 7,298 |
| Secondary → under-five mortality | .375 [.230, .521], 4,276 | .174 [−.092, .439], 4,422 | .198 [−.076, .471], 8,698 |
| Secondary → tertiary | .174 [.049, .299], 2,395 | .076 [−.097, .248], 4,731 | .089 [−.082, .259], 7,126 |
| Urbanization → secondary | .585 [.225, .945], 3,323 | .580 [.304, .856], 5,586 | .592 [.345, .838], 8,909 |

Coverage can materially affect magnitude and nominal interval conclusions. These groups have different country-year composition, covariate distributions, and fixed effects; a comparison between them does not isolate the effect of replacing missing cells. Nor are the subgroup estimates additive contributions to the combined FE estimate. The observed-flag group remains an association, not a gold-standard causal estimate. Full results, including countries, draw ranges and variance components, are in `coverage_sensitivity.json`.

We also refit the archived lower-secondary imputation model after removing its **direct fertility predictor**, generated 20 draws, and reran fertility → lower-secondary on the identical 7,298 shared country-year rows in each baseline/alternative draw pair. Baseline was −5.529 (SE .989; normal CI [−7.468, −3.590]); without direct fertility it was −5.698 (SE 1.042; CI [−7.740, −3.656]). Thus this targeted exclusion does not eliminate the negative association. It does not settle the broader imputation question: correlated predictors and schooling proxies remain, the original kappa and horizon were reused without independent revalidation for the changed model, and the alternative and archived draw streams were not paired. The model refit uses observed values reconstructed from rounded saved output, so it is a sensitivity experiment, not a bit-exact recreation of the original fit. The original source scripts are copied locally as `common.py` and `implib.py`; `exclusion_sensitivity.json` records the results. The 20-draw imputation fitting and analysis took approximately five seconds on the available local CPU.

Reproduce the additions from this directory with:

```
OPENBLAS_NUM_THREADS=1 python3 coverage_sensitivity.py
OPENBLAS_NUM_THREADS=1 .venv/bin/python exclusion_sensitivity.py
```

The local `.venv` supplies SciPy for the archived imputation code. These are exploratory analyses and do not change any archived result.
