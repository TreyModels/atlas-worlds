# Modernization and educational expansion simulation

## Purpose
Test whether alternative interacting mechanisms can generate observed joint trajectories of fertility, women's schooling, secondary enrollment, child mortality, income and wage employment, including the timing of educational expansion and eventual universalization. The initial model represents countries, with aggregate demographic and educational stocks. A later cohort model can explicitly represent age, sex, schooling progression, births and occupational transitions once age-specific measurements are available.

## First executable experiment
Use the existing six-series panel and benchmark. At five-year intervals countries have fertility F, female adult schooling E, child mortality M, secondary gross enrollment S, log real income Y and wage-employee share W. Use source-compatible transformations (log positive quantities; bounded shares; GER may exceed 100; schooling years nonnegative). Fit a training-only scaler. Initialize every trajectory from its first supported observed state. No future observed driver values during recursive simulation. Baseline is persistence and a regularized unrestricted lag model; include univariate drift where support permits.

Compare prespecified rival transition structures using regularized fitted equations for changes, with lagged state and own-state terms in each equation. A common autonomous baseline contains own-state terms only. Add mechanism blocks:
- Demographic: mortality→fertility; fertility→school participation (resource dilution hypothesis).
- Education: enrollment→female adult attainment (lagged accumulation proxy); female attainment→fertility.
- Economic: income→enrollment and mortality; education→wage employment; wage employment→income and enrollment.
- Full interacting system: all three blocks, with the same self terms and fitting budget.
Fit every combination of the three blocks (eight structures). Retain signed coefficients in an empirical version; separately test theory-constrained signs if feasible and declare before examining results. These are competing reduced-form transition systems; the causal reading is a hypothesis. Define update as simultaneous lagged transitions in transformed space, then inverse-transform with transparent physical constraints. Avoid silently clipping plausible GER values at 100. Explicitly report boundary behavior.

## Calibration and checks
Fit only earlier training years and training countries. Freeze structures, preprocessing and penalty selection before held-out predictions. Compare five-year and recursive ten-year (longer if coverage permits) predictions on identical rows, with future-era and country-disjoint evaluation. Report per-variable errors and signed bias, scaled joint error, crossing order and timing with interval censoring; stage bins are enrollment proxies, not universalization. True universalization needs age-appropriate net enrollment/completion and population denominators. Track complete-case selection and revised/interpolated source provenance.

Estimate residual covariance on training data and simulate correlated innovations with documented regularization; compare deterministic and stochastic distributions. Use seeded common random numbers across structures, pilot replication count, report Monte Carlo error and trajectory coverage. Country-block bootstrap or repeated held-out partitions for sampling variability when feasible. No pseudo-independent country-year inference. Report instability, absolute fit, and whether simpler rivals outperform the complete system. Do not tune to held-out errors or present ablation as identification of historical causal effects.

## Experiments after fitting
Compare removal of each block and paired perturbations of initial states/parameters. Report which structures can generate schooling expansion, fertility declines and occupational transitions jointly within empirical tolerances. Quantify parameter tradeoffs, failure cases, heterogeneous regional paths and sensitivity. Distinguish independent historical measurements from derived/reconstructed series. No individual household data in outputs; future micro-level calibration must use design-aware aggregates only.

## Deliverables
Versioned Python, frozen design, source manifest, seeds, aggregate calibration and held-out results, failure ledger, concise report. Use low CPU concurrency and checkpoint. Literature review may motivate a separately versioned second model, preserving this exploratory pilot. Method references: Janssen, Introduction to Agent-Based Modeling, chapters 10 and 13; Hessling, Challenges of Uncertainty Quantification, sections 1.3–1.4.
