# What moved the wealth gap at the next level?

This analysis extends earlier exploratory DHS work. Researchers had seen the endpoint gaps and the two-part midpoint estimates before freezing these additional calculations. Only the four-part accounting, joint uncertainty checks and related inference are new. This is a prospective record of an exploratory extension. It cannot make the previous selection independent of the results.

## Eligible comparisons

Reproduce the published DHS survey rules and dates in MASSMECH/dhs-wealth-transitions. Use the four countries and standard DHS only. The Philippines suggested the comparison. Retain the original start and end for each country, age and pair of levels. Require both cumulative outcomes and the conditional share at both dates for the same age and group. Use ages 25–34, then 30–39. Keep the earlier Indonesia 2007–2017 check because of geographic coverage changes. Omit a comparison when a required cell failed the original survey screen. Publish the omissions. Do not move the dates or estimate absent values.

Compare the two highest asset quintiles with the two lowest. At each date and in each group define p as the share completing the earlier level, y as the share reaching the next threshold and q as y divided by p. For primary to secondary, y is completed secondary or more. For secondary to higher, y is any higher education. Use the same positive-weight de facto adults with known attainment for p and y and restrict q to the subset reaching p. These are repeated cross-sections. The conditional share compares adults who reached the prior threshold in the same survey, without tracing a cohort through time.

## Decomposition and checks

Compute three changes in the gap (top minus bottom) for p, q and y. Within each group divide the change in y = p q between p and q by averaging their contributions across both possible orders of replacement. Subtract bottom contributions from top ones. Report the two orders as a sensitivity check on the split.

At a date, write G for a top-minus-bottom gap and M for the simple mean across the two groups. The exact identity is Gy = Gp Mq + Gq Mp. For each product average across the two orders of replacement. Contributions are midpoint(Mq) ΔGp, midpoint(Gp) ΔMq, midpoint(Mp) ΔGq and midpoint(Gq) ΔMp. The midpoint uses the two survey dates. Check all 16 combinations and 24 permutations of the four algebraic inputs. This is an identity on group summaries, with no assumption that every intermediate combination describes a feasible population. The p contribution adds terms 1 and 4, and the q contribution adds terms 2 and 3. Report signed percentage points, never fractions of a possibly small net change.

## Uncertainty

Reuse the earlier survey code to compute a joint linearized covariance matrix of p and q in both groups per survey. Construct PSU scores under the original strata, cluster and sparsity rules. Retain covariance within a wave and treat distinct surveys as independent. Verify published group rates, gap standard errors and the product identity, including its variance. Use the multivariate delta method with gradients checked numerically. Use the smaller of the two survey design degrees of freedom for approximate two-sided t inference. Report pointwise 95% intervals, Holm-adjusted p-values and conservative simultaneous 95% Bonferroni intervals over a single family of all nine quantities per available contrast (three changes, two broad contributions and four detailed contributions), including both overlapping age ranges and the Indonesia sensitivity. Do not count the repeated tests as independent evidence. An interval spanning zero does not establish no change. Do not generalize beyond the sampled countries.

Release aggregate covariance and rates for rerunning the decomposition without private records. No household or cluster identifiers, individual records, private paths or small cell counts.
