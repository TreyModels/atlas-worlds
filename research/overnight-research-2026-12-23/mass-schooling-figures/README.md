# Quantitative exhibits for the global mass schooling comparison

The analysis uses the existing country and system aggregates at parent commit d04294b99887ca6d01b5b88d8e81ca8cc2fc5c84. There are no individual records here. Each figure has a vector PDF. figures.py regenerates those PDFs and higher-resolution PNGs for inserting into the manuscript.

Run from this directory with Python 3, pandas, NumPy and Matplotlib.

    python3 analyze.py --historical-data /path/to/LeeLee_v1.dta
    python3 figures.py

The original public Lee–Lee historical enrolment panel is linked in ../global-history-dec26/inputs.json. analyze.py checks the original file hash. The precomputed CSVs allow the figures to be regenerated without reacquiring the Stata file. Country labels and region membership come from ../global-history-dec26/historical_membership.csv.

## New checks

* Historical comparisons. For each bounded, sustained female crossing of 50% at secondary or tertiary level, find contemporaries still below the sustained threshold over the following two observations. Match the starting level and prior five-year gain within 3, 5, or 10 percentage points each. Repeat worldwide and within the study region. For each crossing, compute its prior enrolment at the preceding level minus (i) the nearest system's prior enrolment, (ii) the unweighted mean of all eligible comparators. The second comparison gives every crossing equal weight regardless of how many controls it has. Wider calipers and geographic restrictions change support. Global five-point nearest-neighbour results are checked against every archived case, comparator and contrast. threshold_cases.csv contains the comparisons and threshold_summary.csv reports their medians. Repeated controls, historical reconstructions, and selection on later threshold attainment prevent a causal interpretation.
* Economic estimates. economic_intervals.csv contains all 64 combinations of four schooling measures, four economic outcomes, two temporal directions and two anchor spacings for the five-to-ten-year country-and-year model. Sample sizes and pointwise country-clustered intervals come from ../global-goals-dec26/economic_directions.csv. includes_zero and within_tenth classify each reported interval relative to zero and to an illustrative band of ±0.10 partial correlation. These summaries do not correct for multiplicity or constitute formal equivalence tests.
* Budget influence. Omit each distinct country in turn from the already matched pairs at each stage, excluding it on either side in every year, then recompute the median later ten-year annual income-growth difference. budget_influence.csv records every omission. Holding matches fixed answers whether a country drives the reported sample median. It leaves confounding and policy selection unresolved.

## Existing evidence plotted

Figure 1 uses global-history-dec26/regional_history.csv. Figure 2 uses threshold_cases.csv. Figure 3 uses cross-level-dec26/estimates.csv and transforms a log–log slope b to the associated percentage change for a 10% increase, 100 × (1.1^b − 1). Figure 4 uses seven-systems-dec26/matched_stage_systems.csv. Figure 5 uses economic_intervals.csv. Figure 6 uses spending-growth-dec26/pairs.csv. The actor comparison uses surplus-actors-dec26/modern_estimates.csv. Model definitions and source manifests are in the respective sibling directories.
