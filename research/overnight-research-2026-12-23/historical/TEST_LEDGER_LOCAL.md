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
| 272-link trend matrix | Complete, 20 draws, zero failures; archive trend baseline compared as saved, not independently recreated (earlier workspace `trend_matrix_summary.json`, `trend_multiple_testing.json`). |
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
| Full 50-group × 272-edge corrected grouping; external sealed validation; time-shock-robust inference | Pending; selected analysis is not a substitute. |
