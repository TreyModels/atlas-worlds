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
