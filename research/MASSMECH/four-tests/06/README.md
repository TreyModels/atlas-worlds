# Which Countries Belong Together? | Paper 06

Run in this directory with Python 3.10 or later, NumPy, pandas, SciPy, Matplotlib and Tectonic. The frozen plan is PROTOCOL.md. Its SHA-256 is fcf012bcfbdb1bdfeac57b2e0924ca26bccd0333ef24de9fc3632a8adf4ff83f, recorded on Atlas Bridge as 892590f7-4a5a-4db3-a44b-06cbc55abcd0 before the additional simulations. The historical panel and previous experiments had already been examined.

    python3 -B run_new.py > new_run.txt
    python3 -B plot_new.py
    python3 -B validation.py
    tectonic --only-cached main.tex

A first Tectonic installation without cached fonts and packages can use tectonic main.tex. Keep series.tex beside the manuscript.

## Simulation and screening

run_new.py reads data/panel.csv through replay.py and uses only national aggregates. replay.py also initializes its own older sign draws, which the new calculations do not use. The sparse linear maps implement separate country slopes and a training-only control fit by partial regression. The code checks a direct least-squares fit and rank, group support and finite outputs. All 80 blocks completed. The random generator is PCG64 with seed vector [629061, block, key], zero-based blocks. Keys 0 and 1 draw the split and signs, 2 and 3 draw null country and shared shocks, and 4 and 5 draw evaluation shocks. Each pair of disturbance designs shares the country innovations. The same signs recur across doses in a given draw.

* new_splits.csv records training membership by country code and block. The historical design is fixed throughout.
* new_blocks.csv records the 80 independent block summaries. Each block has 1,999 calibration and 250 evaluation panels per disturbance design. Counts for each procedure use the same 250 evaluations. The four prediction methods use the weighted mean of the 97 training slopes as the benchmark.
* new_results.csv gives means, Monte Carlo standard errors and block deciles. Frequencies are percentages. The primary row is shared / binary / 2 / Asia - learned / reject. The paired difference is 7.835 points with MCSE 0.344. For Table 1 take the shared / reject rows, in the figure order, rounding ties up. A gain is benchmark loss minus prediction loss. Multiply gain, true_gain and their arithmetic difference target_gap by 10,000 for the squared log points in Figure 2. The difference follows from the two frozen measures. The figure highlights the observed sign reversal after inspection. Its interpretation is descriptive.
* audit_bounds.csv reconstructs the 272 same-group plus-one probabilities from data/archive.csv and checks the archived BH adjustments. It gives simultaneous exact binomial bounds under independent repartition draws, followed by the BH calculation on each endpoint vector. audit_resolution.csv gives the minimum draw count per rank if there are no exceedances. No extra rearrangements or screening regressions are claimed.

## Earlier results and provenance

    python3 -B analysis.py > summary.txt

analysis.py and replay.py are unchanged. The first replays 10,000 wild signs on 197 systems (191 with trends) and the earlier fixed-split, known-controls experiment. The latter is retained for comparison only. The random roster contains 217 slots. Historical data, script provenance and output inventories are in Atlas Worlds, under research/MASSMECH. National panel and paired results come from surplus-motor/checks, archive and grouping from injection-dec29, splits from diagnostics-dec29 and confusions from recovery-four. The descriptive school finance comparison also uses aggregate data/fiscal_overlap.csv, copied from eight-studies/05/results.csv. Its rows Tax share, Completion overlap and Receipts with overlap are from the separate study, with country and year effects, baseline controls and prior completion change. No new historical regressions were fitted for that application.

The corrected search is documented in research/overnight-research-2026-12-23/historical/grouping_full/REPORT.md and run_outcomes.py. This package does not rerun the 95,712,009 original fits or establish historical effects. For the literature see main.tex and references.bib.

## Second-history diagnostic, Table 2

After the initial reversal was seen, VALIDATION_PROTOCOL.md was recorded as Bridge message 4788b083-adc0-4b9a-a524-773f46fe71d1 before fresh draws. The SHA-256 is 30624bc1924f987565c4f8696f719fbeeb40e7b4a6552329b53637799065b233. This diagnostic is distinct from the prespecified primary comparison. Running validation.py independently selects the partition by exhaustive loss minimisation, verifies it against the original implementation and checks the exact gain identity. The 80 blocks retain the same country splits, with 250 new pairs of histories per split. validation.csv gives the mean gain against the simulated estimates A and B and the assignment, the paired differences, Monte Carlo standard errors and approximate 95% Monte Carlo ranges. validation_blocks.csv gives the corresponding block means. B_shared_controls keeps the first history's control fit with the second history's direct disturbance. Units are already squared log points. No fresh observations on actual countries were used.
