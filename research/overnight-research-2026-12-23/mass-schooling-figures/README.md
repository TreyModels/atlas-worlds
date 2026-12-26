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

Figure 1 uses global-history-dec26/regional_history.csv. Figure 2 uses threshold_cases.csv. Figure 3 uses cross-level-dec26/estimates.csv and transforms a log–log slope b to the percentage difference in the later growth factor for a 10% larger earlier growth factor, 100 × (1.1^b − 1). Figure 4 uses seven-systems-dec26/matched_stage_systems.csv. Figure 5 uses economic_intervals.csv. Figure 6 uses spending-growth-dec26/pairs.csv. The actor comparison uses surplus-actors-dec26/modern_estimates.csv. Model definitions and source manifests are in the respective sibling directories.

## Additional comparisons in the literature revision

Run `python3 review_checks.py --historical-data /path/to/LeeLee_v1.dta` with pandas, NumPy and SciPy. The historical match code accepts the sex series as an input. The regional models reuse the original cross-level estimator. All-sex cases, sex-series summaries, regional population-adjusted estimates and descriptive budget contrasts are versioned here. National spending contrasts omit Ukraine, Lebanon and Iran jointly on either side of the original matches in a reviewer-suggested, retrospective sensitivity check. This is neither an exhaustive shock classification nor a rematch. The additional results distinguish 2004 and 2009 anchor years, preceding, concurrent and subsequent annual income growth, and overlap with total-budget pairs.

The original November counts come from the [57,291,101-fit battery](https://github.com/TreyModels/atlas-worlds/tree/9363079cb4d89b073de708ee520ef3b1c3affb22/research/records/2026-11-23-corr-battery) and [38,420,908-fit grouping archive](https://github.com/TreyModels/atlas-worlds/tree/1152cec669e9de6db03d2b326fc95e8e2fda05de/research/records/2026-11-23-grouping-multiverse-400). Their sum is 95,712,009 original regression fits. The corrected reanalysis in ../historical/grouping_full completed 38,420,319 of 39,047,776 potential slots and revisits the same grouping data. It is reported separately. Counts include repeated partitions and resampling across a broader development panel.

## Referee sensitivity checks

Run `python3 final_checks.py --raw /path/to/overnight-research-local --package /path/to/massification-2026-11-20` with NumPy, pandas and SciPy. The first three checks use the existing versioned tables. Region omissions additionally read the SDG National release and region membership in comparative-transitions-dec26/sdg202611.zip, the historical/anchors Maddison income file and the package's 09_relations/raw/eci_growth_proj_rankings.csv. The scripts verify the full-sample economic coefficients, windows and lower endpoints, and the adjusted enrolment result against the earlier release.

* funding_provenance.csv records the full 33-policy-history denominator, original threshold bracket, confirmation year, source tokens and a wider bracket restricted to named sources in the contiguous below/above spells. Two named high observations are required. Ten funding dates precede this wider bracket, one falls inside and seven of the original eighteen lack a bounded comparison. Source names identify compilations and do not certify direct observations.
* threshold_common_cases.csv compares the same twenty crossings per level under global and within-region matching at the five-point tolerance.
* flow_weights_staff.csv compares equal-window and equal-system estimates on identical demographic support and adds corresponding results for teacher counts. The reported percentage is the ratio of later three-year growth factors minus one, multiplied by 100, for a ratio of earlier intake growth factors of 1.10.
* fiscal_common_windows.csv compares three horizons for identical system-year anchors. Multiply each slope and interval endpoint by ten for ten log points of prior spending growth. The tax-per-person measure multiplies tax/GDP by PPP GDP per person.
* economic_region_omissions.csv compares the two positive upper-secondary correlations after omitting each broad SDG region in turn. These are retrospective sensitivity checks, with pointwise system-clustered intervals.
