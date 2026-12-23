# Guangzhou exploratory experiments — 23 December 2026

These calculations supplement, and do not replace or alter, the frozen Guangzhou baseline. They are conditional simulations, not empirical causal estimates or a posterior analysis.

## Completed runs

The planned run finished 52,608 evaluations in 1,516 seconds on four workers: 50,688 for Sobol and 1,920 for coalitions. It recorded zero model errors and zero nonfinite outcome values. A further 192 coalition evaluations added three cohort seeds for one setting, for a total of 52,800 evaluations. The 40,000-pupil cohort is the simulation unit; it is not 40,000 independent replications. `runs.jsonl` contains task identities and outcomes. Source versions and environment are in `manifest.json` and `source_checksums.txt`.

## Sensitivity and numerical convergence

The total-effect analysis uses the archived independent uniform ranges for 42 inputs, three independent random A/B designs of N=128, and the same three cohort seeds crossed with each design. Indices are conditional on each fixed realization of the cohort. They do not estimate sensitivity of the seed-averaged model. The nine values form a crossed design, not nine independent experimental replications; ranges below are descriptive, not confidence intervals.

HOME ranked first in all nine combinations for T (total effects 0.572–0.781) and S* (0.477–0.555). For S, the leading factor changed across combinations: DECAY led four, DYN_COMP three, and NOISE and TAL_WEALTH one each. The observed variation across independent N=128 input matrices is substantial: for the same cohort seed, HOME's T index was 0.781 in one design and 0.619 in another. The archived N=4096 design estimated HOME at 0.634 for T and 0.498 for S*. HOME's dominance for these two outputs is robust in this limited screen, while precise small-sample estimates and rankings among nearby factors are not.

Nested prefixes of the archived N=4096 design give a separate numerical check, but are neither independent nor different cohort realizations. At N=128, S ranks DYN_COMP 0.232 ahead of DECAY 0.197; at N=4096, DECAY 0.231 ranks ahead of DYN_COMP 0.184. More independent randomized designs and larger N are needed for quantified rank uncertainty.

## Repeated coalition Shapley

Five retained settings were selected by spacing draw IDs, not through probability sampling. For each, six independent cohorts ran all 64 coalitions with the same seed shared across coalitions within a replicate; these seeds align initial stochastic inputs but cannot guarantee that subsequent assignment-dependent draws remain aligned. Four outcomes are recorded; efficiency discrepancies never exceeded 1.1e-14 in outcome units. Contributions allocate the modeled all-on minus all-off contrast; they are not variance-based Shapley effects or real-world causal effects.

Before examining the coalition results, illustrative precision flags were set at MCSE <= 0.5 percentage points per gap contribution and <= 0.02 T units per T contribution. They are not established substantive minimum effects. At six seeds, 29/30 gap contributions and 30/30 T contributions met these flags. HOME at setting 20325 had gap MCSE 0.585 points, so three extra independent cohort seeds were added for that setting. At nine seeds, its HOME mean contribution was 19.120 points, SD 1.218, and MCSE 0.406 points. All 30 gap and 30 T contributions now meet the provisional flags. This was an adaptive precision check: the flags and small-sample SDs do not guarantee interval coverage, and these five settings do not establish precision for all retained settings. `analysis.json` includes per-seed outcomes, contributions, and summaries.

## Calibration identifiability

The original archive's 342 retained settings are conditional on its search ranges and screening rules, not posterior samples. Four calibration outputs were scaled by their acceptance interval widths; a post hoc Euclidean distance below 0.1 defined close targets. There were 31 matched pairs. The pair with the largest RMS distance across normalized inputs, draws 9576 and 9461, has target distance 0.0576 but input RMS distance 0.460 of prior-range widths. Their pre-participation rates are 0.2088/0.2153, post-participation 0.3815/0.3860, R² 0.1480/0.1507, and pre-participation ratios 3.166/3.142. One cohort per archived setting and arbitrary matching thresholds limit this demonstration; it supports a need for further identifiability analysis, not proof of a specific parameter tradeoff.

## Archived replicate convergence

For restriction removal, the median within-setting SD of the paired T contrast was 0.03462 across 64 settings with nine 40,000-pupil cohorts; the median MCSE of the nine-cohort mean was 0.01154. For delayed boarding, the corresponding values were 0.00496 and 0.00157 across 342 settings with ten 151,000-pupil cohorts. These are different interventions and cohort sizes. Nested-prefix differences from the full replicate mean are diagnostic, not independent estimates of error; details are in `repeat_convergence.json`.

## Reproduction

See `README.md`, `experiment.py`, `extend.py`, `analyze.py`, `summarize.py`, `calibration.py` and `repeat_convergence.py`. The extra three seeds were added after inspecting the precision pilot, and only for setting 20325. The first attempt to launch `extend.py` failed before completing any additional model evaluations because the macOS process-spawn entry-point guard was missing; this was corrected and the run completed. No paid services, publication, push, or baseline modification was involved.
