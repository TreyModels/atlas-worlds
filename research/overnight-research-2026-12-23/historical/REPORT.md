# Historical cross-country follow-up, 24 December 2026

This is exploratory, country-level analysis. None of the findings identifies a causal effect. Earlier frozen outputs are unchanged. `MANIFEST.md` records the source snapshots, rights and analysis scripts. The full test ledger and earlier run checkpoints remain in the original workspace listed there.

## How much early data exists?

The archived 33-variable source series have no rows before 1950. Separate 2026-12-23 public snapshots provide historical schooling, life expectancy, GDP and limited fertility estimates, but these are reconstructed or processed indicators, not a verified global set of directly observed values. Among 1900–1949 matched rows requiring both present and ten-year-ahead schooling/fertility and current GDP, only 36 rows in eight countries qualify: 28 Europe/Central Asia, eight North America. The 1900-start pooled matched model contains 1,396 rows versus 1,360 from 1950 onward, so it is dominated by the later data.

## Historical endpoint and period sensitivity

Using 1950–1970 to train a country-specific constant or linear trend, the 1900 benchmark errors are substantial. Historical schooling (109 countries) has median absolute errors 1.83 years constant and 1.55 linear; the 90th percentile is 3.98 and 3.75 years. Historical life expectancy (35 countries) has median errors 22.44 and 10.91 years. Historical GDP (47 countries) has median errors 1,872 and 8,982 source GDP units. These benchmarks are themselves reconstructed and may incorporate later information; country selection is highly uneven.

On countries represented at both horizons, a 90th-percentile radius calibrated to 1940 linear-schooling errors covered 33.0% of 1900 errors (109 countries; country bootstrap percentile range 24.8%–48.6%). A short-horizon uncertainty rule therefore did not transfer reliably to this 50-year backcast. The bootstrap itself does not measure shared source or model errors.

Per-country linear slopes changed between 1900–1949 and 1950–1970: mean schooling slope difference +.0281 schooling-years per calendar-year, country bootstrap 95% [.0217,.0347] across 109 countries. Historical GDP also rose more rapidly; life-expectancy slope difference had an interval spanning zero; fertility yielded only four qualifying countries. The paired-period comparison is descriptive and does not identify a specific break. An exploratory candidate-knot scan found a schooling median best in-sample knot of 1945 (109 countries), with 44 selecting 1955. Candidate search necessarily improves in-sample fit and is not a selection-adjusted test or verified turning date. See `structural_breaks.json` and `turning_points.json`.

## How backcast assumptions affect the focal result

As an explicitly speculative scenario, two fertility-only backcasts use each country's 1950–1970 data and either a constant or linear trend for missing 1900–1949 values, retaining available historical estimates. Values are clipped to [0,12]. On the same 1,884 rows, including 488 with at least one modelled fertility cell, the joint country/decade FE schooling–fertility coefficient is −.283 (CR0 SE .051) under constant backcast versus −.404 (.080) under linear. The future-schooling placebo is −.319 (.045) versus −.447 (.073). A paired 200-country bootstrap of the model difference yielded percentile interval [−.197,−.025], conditional on deterministic backcasts. These standard errors and interval omit backcast/source uncertainty and use later information; modelled values are not observations. Scripts and outputs for this specific scenario are in the earlier workspace.

## Imputation-model exclusions

Refitting the education imputer without the direct focal predictor produced the following joint-FE coefficients, baseline → exclusion, on identical rows in each draw:

| Relationship | Baseline (SE) | Exclusion (SE) |
|---|---:|---:|
| Fertility → lower-secondary | −5.529 (.989) | −5.698 (1.042) |
| Urbanization → secondary | .5917 (.1258) | .5878 (.1269) |
| Log income → lower-secondary | 3.106 (2.041) | 2.860 (1.919) |
| Under-five mortality → secondary | −.0922 (.0192) | −.0845 (.0166) |

These are targeted sensitivity checks, not proof that imputation is harmless. Correlated proxies remain, alternative random draws are not paired to archived draws, and the earlier model's kappa and horizon were reused without revalidation. Source and model uncertainty are not fully represented. See `imputation_exclusion_grid.json`.

## Full archived matrix and placebo checks

The archived 272-edge imputed matrix was rerun for 20 draws with joint country/decade effects: 5,440 fits, zero failures. The legacy one-pass results reproduced archived pooled coefficients and standard errors to about 1e−12. Ten corrected coefficients changed sign; 19 links lost and seven gained nominal normal 1.96 significance. In a post-hoc 272-test family using Rubin's original finite-M t degrees of freedom and infinite complete-data degrees, old/corrected counts were 126/114 nominal, 100/89 BH and 70/66 BY. Cluster small-sample, imputation-model and measurement uncertainties are unresolved. A separate 272-edge country-trend matrix (20 draws) had three near-zero sign changes and no nominal significance switches; its archived trend baseline was compared as saved.

The complete corrected-time Task21 grid comprises all 342 directed pairs, with two MYS inputs from a newer OWID vintage and all other data from the archive. The initial matched-support run retained the original FE and had 92,777 estimable cells; this is not directly comparable to the original 100,092 placebo executions. Exact country-trend/decade FWL residualization with rank checks was then run on all 342 pairs. All pairs completed with zero model exceptions. Of 92,777 old-eligible cells, 91,235 were eligible under both implementations; 1,542 were old-only after corrected rank and finite-positive-SE eligibility checks. On the common cells, current negative-nominal counts changed 19,742 to 19,514, forward 18,665 to 18,565 and true-future 18,883 to 18,635. Only country-trend uses the new rank screen in this full grid; other archived FE variants retain their original eligibility rules. The user-facing focal identified subset is available: for original six schooling–fertility predictors, among 1,767 common cells, contemporaneous negative nominal counts were 1,022 before and after the correction, and true-future counts were 1,016 before versus 992 after. Cells reuse countries and are not independent; no causal interpretation follows.
