# v8b cloud sweep: robustness of the ABC verdict (Opus, 8 Dec 2026)

The run: Anthropic cloud session session_01UgTU4AHeUDTF1tMnijcebd, branch claude/ccp-v8b-sweep @ f56e08bd. 19,832 valid simulations, 0 failed. The cloud agent changed abc_fit.py in one way: parameters a rule never uses are now excluded from the PRCC. I reviewed that change and it is correct.

## Headline (all 8 statistics, 1% acceptance)
- Rule weights: null 0.22, bus_threat 0.11, bus_delivery 0.45, paranoid 0.03, stalin 0.19.
- ABC self-test accuracy is 0.64. Null is often confused with stalin (28/70).

## Fit check: does anything reproduce the real patterns?
- Measure: the mean distance from the real targets to their nearest 1% of simulations, compared with the same distance for 300 random simulated points.
- With all statistics, the real data are further away than **99%** of simulated points. **No rule reproduces the observed pattern set.** The weights therefore say which rule is least bad, not which one fits.
- Dropping the three statistics with known definition mismatches (neigh_ratio, rank_gradient, phd_ratio) lowers the misfit percentile to 0.74.

## Stability (leave one statistic out)
- Dropping rank_gradient moves the top weight from bus_delivery (0.45) to **bus_threat (0.45)**.
- Dropping all three mismatched statistics gives bus_delivery 0.77, null 0.13, stalin 0.05, paranoid 0.04, bus_threat 0.02.
- **The verdict depends on which imperfect statistics are included.**

## Statistics no rule reaches
The value given for each statistic is the share of simulations below the target.
- rank_gradient, target 0.34: 0.00 under every rule. This is a definition artefact: ccporg ranks are known only for people with an event, and those are mostly top-rank appointments.
- phd_ratio, target 1.98: 1.00 under every rule. Only 46 PhDs are identifiable from the text, so this is very noisy.
- neigh_ratio, target 2.05: 0.95 to 1.00. The real measure uses the co-service graph; the simulation uses same-organisation colleagues.
- growth (1.63) and surge (1.55): 0.80 to 1.00. No rule produces a 2024-25 surge this large.

## Statistic that separates the rules: xi_ratio
- The real value is 0.81: post-2012 promotions are investigated somewhat less often. That uses ccporg's keyword heuristic.
- Within each rule, the target sits at these percentiles: bus_threat 0.01, paranoid 0.04, bus_delivery 0.09, null 0.22, stalin 0.41.
- In bus_threat as coded, Xi's own appointees are unprotected and visible, so the rule over-purges them.
- If the heuristic is right, this is the main point of evidence against bus_threat as specified. Owner question: are Xi's own appointees really unprotected, or only once they become visible as heirs?

## Status
Calibration against patterns that were known in advance; not a test. Before the weights can be read as evidence:
1. Fix the three definition mismatches.
2. Add a rule mechanism able to produce the 2024-25 surge.
3. Improve the promoted_after_2012 measure.
