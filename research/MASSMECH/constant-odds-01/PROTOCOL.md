# How often would a constant odds ratio give us the same comparison?

Paper 01, follow-up plan, 29 December 2026. I know the observed counts and the reviews. This plan precedes the new simulations. It cannot make the original choice of five percent, the direction of the comparison or the decision to examine this outcome prospective.

## Surveys and measures

Use only published UNESCO WIDE April 2026 wealth aggregates (SHA-256 0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798). Measure upper-secondary completion at ages 20–29. Exclude the Philippines. Require exactly one nonmissing estimate and a reported base of at least 50 in each of quintiles 1, 2, 4 and 5. In MICS use each system's first and last qualifying dates (29 systems). Repeat within the 23 outside the original DHS sample using the same draws. Separately recover the 33 DHS pairs in inputs/changes.csv (SHA-256 d5035ea647e3f08047e83dda29fefdfae0e5335c51f96308d02874973db33785), checking the common dates for primary, upper secondary and higher education. Hold missingness and bases fixed. These determine eligibility and dates once for all draws. Stop on discrepancies in the selected pairs or observed comparisons.

At each date average Q1 and Q2 for the poorer group P and Q4 and Q5 for the richer group R. Each system counts once. Keep all pairs for changes in R minus P. For odds comparisons require 0 < P,R < 1 at both dates. Count a reversal only if R minus P strictly increases and the ratio of richer to poorer completion odds strictly decreases. In every draw classify systems afresh by whether initial P is below .05. Reapply the boundary rule to group means, allowing individual quintile zeros.

## Fitting the comparison

In each system fit a logistic model with a separate intercept at each date and one richer-group coefficient common to both dates. Use equal weights on the four group proportions. Match the two observed date means (P+R)/2 and the sum of R across dates. This preserves expansion or contraction in the standardized average and removes the change in log odds ratios. Nepal's MICS endpoint of four zeros stays zero as a limiting case. Only the initial date supplies odds information there. Niger's initial DHS poorer-group zero can become positive in the fitted model.

To recover probabilities for each quintile pair, set the difference in their logits (higher minus lower quintile) to the difference computed from pooled rates across dates. For each quintile pool as (sum of n times rate + .5)/(sum of n + 1), with reported bases n. Choose a common shift to reproduce that date's fitted group mean. Use exact zeros at the all-zero date. Check fitted means and finite log odds contrasts to 1e-9. Publish the fitted cells and margins.

## Generating estimates

Use binomial draws in each quintile at its fitted probability, divide by the effective base and round to four decimals (nearest, ties to even) as a model for published rates. Use independent systems and dates. In scenario order, compare independent cells with effective bases n/2 (primary), n and n/4, rounded to nearest integer with halves up. Add three checks at n/2.

1. Use the first observed group odds ratio at both dates, matching both date means. Use the main fit where that initial ratio is undefined. Keep independent draws.
2. Under the main fit use a Gaussian copula with latent correlation .30 across all four cells in a survey. Apply the standard normal CDF and binomial inverse CDF.
3. Repeat 2 with the common normal component reversed in sign for the richer pair (correlation −.30 between pairs, +.30 within). These are hypothetical patterns of common survey error and opposing errors across wealth groups.

For each scenario run 40,000 independent whole panels in 20 blocks of 2,000. Use NumPy PCG64 seeded with [291201, scenario, block, programme], numbering from zero in the stated order, MICS then DHS. Compare block results and report software versions. No stopping based on results. Worst-case Monte Carlo standard error for a probability is .0025 with all draws.

## Comparison

The single primary statistic is the reversal frequency below five percent less the frequency at or above five percent among finite MICS pairs (observed 7/11 minus 1/17), under the first scenario. Report the share meeting or exceeding the observed difference, including ties. Call it unusual under that model if the share is below .05, flagging numerical uncertainty if a 95% Wilson interval crosses .05. Leave differences undefined when either denominator vanishes and report the loss.

For each sample and scenario report the same comparison, counts of reversals below five percent and overall with inclusive upper tails, band sizes before and after boundary exclusions, and country probabilities of inclusion, low starts and reversal. Report means, standard deviations, medians and central 95% simulation ranges, Monte Carlo errors of means and tail shares, and Wilson bounds on tail shares. Only the one primary comparison has a decision rule. The others are descriptive, with no search for another threshold or pooling of programmes.

These frequencies condition on fitted rates and hypothetical errors. They cannot reproduce survey weights, clusters, strata, changes in household wealth ranks or coding failures. They cannot establish population changes, causes or family motives. Record any departures separately.
