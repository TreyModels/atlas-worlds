# Non-iCloud follow-up ledger

Earlier ledger: `/Users/treymenefee/Documents/Codex/2026-12-23/look-up-atlas-bridge-look-at/overnight-research/historical/TEST_LEDGER.md`. Sources: `MANIFEST.md`. Country-level analyses are exploratory and noncausal.

| Test | Status and output |
|---|---|
| Four-indicator 1900–49 anchor availability | Complete; early fertility support sparse, historical source estimates reconstructed (`REPORT.md`, `anchors/`). |
| Paired 1900–49 versus 1950–70 slopes | Complete; country bootstrap; break date not identified (`structural_breaks.json`). |
| Country-specific candidate turning points | Complete exploratory in-sample search (`turning_points.json`). |
| Short-to-long-horizon backcast error | Complete; transfer poor; calibrated prediction intervals remain inconclusive (earlier workspace `benchmark_uncertainty.json`). |
| Held-out-region model selection | Complete limited retrospective comparison; independent prospective validation inconclusive (earlier workspace `heldout_regions.json`). |
| Direct imputation predictor exclusion | Complete, four links × 20 draws, matched support; original calibration reused, RNG unpaired (`imputation_exclusion_grid.json`). |
| 272-link nontrend matrix | Complete, 20 draws, zero failures; archived results numerically reproduced; joint FE and post-hoc multiplicity (earlier workspace `matrix_summary.json`, `matrix_multiple_testing.json`). |
| 272-link trend matrix | Complete, 20 draws, zero failures; independently recreated legacy per-draw baseline subsequently verified in `legacy_trend_verification/summary.json` (earlier corrected outputs `trend_matrix_summary.json`, `trend_multiple_testing.json`). |
| 342-pair matched placebo | Complete 342/342 pairs, 0 exceptions; 91,235 common cells, 1,542 old-only after rank/SE checks; new-vintage MYS (`full_placebo_grid_joint_exact_summary.json`). Earlier iterative attempt stopped for convergence failures and is superseded. |
| Focal all-FE rank check | Complete 2,390 cells, 0 exceptions; no full-grid rerun solely for other-FE screening (`focal_allrank.json`). |
| Independent preregistered outcome validation; fully propagated historical uncertainty | Pending. |

## Subsequent corrected specification and transport lane

| Test | Status |
|---|---|
| Full 342-pair same-support levels vs changes | Complete 89,080 paired cells; all exclusions enumerated in `specification_battery/summary.json`; exact FE/rank guard, CR0/CR1/t, BH/BY. Pilot first failed due to wrapper namespace errors; corrected before full run; pilot outputs preserved separately. |
| Synthetic dummy regression and CR1 rank | Complete, coefficient and SEs agree within 1.3e−15 (`specification_battery/validate_grid.py`). |
| Original era windows / overlap | Complete; early endpoints overlap later baselines (`era_overlap.json`). |
| Calendar-disjoint eras | Complete 360 tests, 24 small-sample exclusions; not independent sealed holdout (`disjoint_eras.json`). |
| Region exclusions and region-held-out associations | Complete 1,536 exclusions / 480 paired region specs per outcome; unadjusted and not prediction (`region_exclusions.json`, `region_holdout_pairs.json`). |
| 13,800 Task21 six-group transport partitions | Complete all seeds for 8 focal predictors, both original and matched support, zero exceptions, two small-sample group fits; legacy six archived inputs reproduced within table rounding (`transport_battery/summary.json`). Pilot originally bound the corrected function as legacy; corrected and rerun separately before full run. |
| 400 grouping partitions | Complete 12 selected edges × 2 FE × 10 of 50 group schemes; 345,552 paired group cells, 20,160 small/ineligible; 0 exceptions. Legacy pooled 24 t stats reproduce archived table rounding (`grouping_sensitivity/summary.json`). |
| Full 50-group × 272-edge corrected grouping | Complete, 401 partitions; see completed section below. |
| External sealed validation; fully reliable common-shock inference | Pending; exploratory country/year and country/decade sensitivities are documented below, with few-cluster limitations. |

## Full 50-group × 272-edge rerun: execution history

`grouping_full/run_final.py` processes 544 trend/no-trend specifications across all 50 historical grouping schemes, real groups and original 400 random seeds, with compact per-draw `draws_final/*.npz` checkpoints. Variants record original archived z-scores on all eligible cells, original on cells paired with corrected fits, exact joint FE paired CR0, exact joint FE paired CR1/t, and exact joint FE all-eligible CR1/t. The same-group both-FE-and-trend metric is retained. Original saved Q/flip flags cover all legacy-eligible groups; corrected Q/flip flags use paired eligibility. Full country partitions are repeated draws of the same data and do not establish external transport.

Pilot 0 completed: 95,169 corrected fits, 2,162 small, 15 nonidentifiable and 30 effectively zero-residual fits. All 50 actual grouping memberships match archived metadata; 544 old real significance shares, 272 both-model shares, 272 Q and 272 flip rates reproduce published table values to displayed rounding. 240 selected grouping/specification comparisons match the earlier independent corrected slice. The first 18 random-draw legacy score vectors reproduce the archived null-score CSV within four-decimal rounding. A prototype recomputed legacy values and exhibited a near-zero residual numerical discrepancy in one FE edge; original saved z/Q/flip values now supply the baseline. A second prototype omitted the both-model intersection and was stopped after four draws, which remain preserved separately. Final output is `draws_final/`.

`legacy_trend_verification/`: independent full-imputation legacy trend check prepared; synthetic dense-dummy and sparse-FWL coefficients/CR0 SE agree to <5e−16. Archived-data pilot and all 20 draws subsequently completed and verified; see independent baseline section below.

Full grouping output completeness refinement: initial `draws_final/` was stopped after 34 saved draws because its grouping-level totals did not retain subgroup/tag-level outcomes. All 34 checkpoints remain preserved. `run_outcomes.py` adds a bit-packed 179-group × 544-spec outcome matrix per draw (eligibility and same-sign or positive/negative significance flags), labels/tags in metadata, plus unchanged group-level counts, both-FE/trend outcomes and heterogeneity/flip flags. Pilot validates every reconstructed grouping numerator/denominator and all prior aggregate arrays exactly; 80 KB per compressed draw. Three single-thread low-priority workers completed `draws_outcomes/`; the full 400-seed results and reconciliation are recorded below.

## Country/year inference sensitivity

Complete: 32 matched-support focal fertility models, eight indicators × levels/change × country FE with/without country trends, all additionally include decade FE, income and urban controls (`specification_battery/two_way_cluster.{py,json}`). Two-way country/year inclusion-exclusion CR1 with minimum-cluster t gave 19 nominal, 14 BH and 10 BY discoveries versus 20, 19 and 14 with country-only CR1/t, among the 32 exploratory tests. This is a sensitivity, not proof of causal or population robustness; calendar-year clustering may not capture more persistent shocks and one indicator has only 11 year clusters. All 32 completed; no failures. Synthetic dense-dummy two-way sandwich verification passed for both model types (`validate_two_way.py`).

The grouping score's model-specific pooled direction differs across legacy and corrected estimates in 33/544 specs. A supplemental paired analysis uses the archived reference direction for all variants (`grouping_full/summarize_fixed_reference.py`); the partial-file validation exactly reproduces the legacy paired actual scores. Full seed results pending.

Additional persistent-shock stress test: two-way country/decade clustering yielded 11 nominal and zero BH/BY discoveries out of 32, but only 3–6 decade clusters make conventional cluster/t approximations highly unstable; this is not evidence of no association. All 32 variance estimates were positive. Independent synthetic dense-dummy calculations agree within 3e-8 in the worst ill-scaled synthetic case (`validate_two_way.py`).

## Completed full grouping multiverse

Complete 401/401 real/random partitions, 50 group schemes, 272 directed pairs and both FE variants: 39,047,776 slots, with 38,420,319 complete, 627,412 small/ineligible, 30 effectively zero residual and 15 rank exclusions; no exceptions. Seed IDs and slot accounting verified. See `grouping_full/REPORT.md`, `verification_final.json`, and per-draw bit-packed outcomes. Paired CR1/t model-specific pooled-reference BH counts dropped from legacy 35 to 23 for FE and 35 to 22 for trend; BY counts are zero in all four separately adjusted 272-test families. This is conditional random-partition inference, not external validation, and 33/544 pooled reference signs change. Fixed archived-reference paired comparison is also provided. Archived scores and p/q values reproduce to displayed rounding; source's `emp_p_flip_le` p-value field is mislabeled (upper tail), while its adjacent count is <=. Null means differ up to 2.1e-5; preserve measured discrepancy. Full per-group outcome bitfields retained; coefficients are not. The first prototype and subsequent stopped 34-draw aggregate-only run remain preserved, as described above.

## Independent archived trend baseline

Complete 20 draws × 272 edges = 5,440 comparisons; no exceptions, availability discrepancies, or numerical/sample mismatches. Maximum absolute coefficient difference 2.51e-10; maximum absolute country-CR0 standard-error difference 6.38e-12; every row and country count matched exactly. `legacy_trend_verification/run.py`, synthetic dense-dummy check `validate.py`, per-draw outputs, and `summary.json`. Ten-edge pilot took 0.16 seconds excluding loading; 20 full draws took 116 summed worker seconds on three single-thread workers. This verifies reproduction of the legacy algorithm, not its validity as a joint fixed-effects estimator.

## Full Task21 transport battery (in progress)

`transport_battery/full_run.py` extends the validated focal transport wrapper to all 342 directed pairs, original 13,800 random six-group partitions, three level/matched/change modes, corrected CR0 and CR1/t plus archived-compatible legacy where applicable. First generated wrapper had a syntax error before any fits; fixed. The actual 342-pair ×10-partition pilot completed in 17.6 s and all 240 focal comparisons against the prior validated pilot matched exactly. Three single-thread low-priority workers launched at approximately 05:39, saving atomic ten-partition gzip checkpoints in `full_chunks/`; first 30 partitions completed by 05:40, about 19 s per 10 per worker, projecting roughly 2h26m plus summaries. MYS uses the newer vintage; all findings exploratory and household microdata excluded. Full test results pending.

## Focal timing follow-up, prepared

`specification_battery/focal_directional.py` is queued until full transport compute ends. Per indicator it compares x(t−5), x(t), x(t+5) and x(t+10) on identical rows for fertility levels and decade change, using country+decade FE with/without country trends, income and urbanization controls, and a defined 128-test BH/BY family per clustering procedure. Future schooling is a timing diagnostic, not causal identification. Original source `cea80114:research/records/2026-11-22-massification-panel/scripts/sweep.py` maps `sec` to secondary GER `SE.SEC.ENRR`, `ter` to tertiary GER `SE.TER.ENRR`, and `lsc` to lower-secondary completion `SE.SEC.CMPT.LO.ZS`; parity indices are female/male ratios. Female MYS is a separate UNDP age-25+ series; total MYS is ages 15–64, so they are not comparable sex-specific measures. Secondary NER `SE.SEC.NENR` was a distinct original predictor, but its data file has not been located; tertiary NER is not assumed to be a comparable standard measure. Relevant definitions: https://databank.worldbank.org/metadataglossary/jobs/series/SE.SEC.ENRR and https://databank.worldbank.org/metadataglossary/africa-development-indicators/series/SE.SEC.NENR.

Secondary NER inventory update: located three transcribed WDI country series at `gatejobs/research/masseng-v6/model/countries/{HKG,PHL,KHM}/wdi_series.json`, 2026-11-21 vintage. They match 33, 18, and 10 annual fertility years, respectively (`focal_direction/ner_inventory.{py,json}`). Three countries fail the predefined minimum eight-country clustered regression threshold, so cross-country NER inference is inconclusive, not null. The full original sweep NER panel remains missing.

Three-place secondary NER/GER description complete on identical available years (`focal_direction/ner_describe.py`, `ner_description.json`): contemporaneous fertility correlations NER/GER HKG +0.756/+0.807 (18 years), PHL −0.788/−0.935 (18), KHM −0.942/−0.953 (10). Forward 10-year fertility-change correlations were negative for HKG and PHL and positive for KHM. These are sparse, selected, irregular, overlapping and trend-confounded series; three jurisdictions cannot support the planned clustered panel inference, and they do not establish temporal causation.

## Completed full transport and school–wage timing follow-up

Full 342-pair ×13,800-partition transport completed in 10,121 seconds wall time (slowest worker), 1,380 atomic blocks and 13,800 unique partitions; no exceptions. Raw corrected fit slots 84,952,800, including 74,908,666 numerically complete, 8,942,396 nonidentifiable, 1,101,734 small and 4 invalid-SE. Post-run algebraic screen identified 72 level pair/modes in which outcome equals an included GDP/urban control: 5,630,394 numerically complete fits have exact zero outcome residual and are invalid for significance. After screening, 69,278,272 corrected complete fits remain. 240 old-vintage level shares outside this issue reproduce archive within 0.000495 and 272 change shares within 0.000500; 64 focal comparisons exactly match prior run. Full details `transport_battery/FULL_REPORT.md`, screened CSV and `outcome_control_screen.json`; original unscreened files preserved.

School–wage timing complete: 50/50 thresholds only 4/162 GER and 3/144 completion countries have both crossings observed, with many left-censored; country intervals overlap or differ in direction. Exploratory knots and bootstrap described in `timing_school_work/REPORT.md`; narrow bootstrap intervals do not include knot-selection uncertainty. Schooling-only masked reconstruction stress test completed for six selected countries, Vietnam missing; original historical source reconstructions are not independent observed anchors. Historical wage anchor verification is blocked/pending. Focal schooling–fertility 128 timing specifications also completed; all estimable, sensitivity in `specification_battery/focal_directional.json`.

Verified historical wage-status anchor: US 1940 Census Table X, 33,726,151 wage/salary employees divided by 45,166,083 employed excluding public emergency workers, age 14+, gives 74.6714%; source numerator, denominator, period and comparability caveats recorded in `timing_school_work/usa_1940_anchor.json`. This is not yet a directly harmonized modern-ILO observation or an independent validation of a wage backcast; historical schooling source remains reconstructed.

Verified additional primary schooling anchor: 1940 US Census Table VI, median completed years for population 25+ = 8.4 (men 8.3, women 8.5); `timing_school_work/usa_1940_school_anchor.json`. This is not equivalent to the reconstructed ages-15–64 mean or to GER, and the aggregate schooling and labor tables have different universes.
