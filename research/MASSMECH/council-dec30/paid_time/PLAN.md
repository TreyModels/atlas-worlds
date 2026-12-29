# Did pupils from better-off families spend more time in classes their parents bought?

PISA 2012, OECD Table IV.3.28 (web), [workbook and coding](SOURCES.md). We know coverage and question wording. No socioeconomic differences in the selected columns have been scored. Retrospective descriptive study of 15-year-old pupils. Countries, economies and subnational samples are separate reporting systems.

## One comparison with two rival scales

A general difference in how much time pupils spend studying could account for a gradient in purchased class hours. Test two precise versions. Use mean hours per week for the top and bottom quarters of the national student index of economic, social and cultural status. C is a parent-paid class run by a commercial provider. H is study set by teachers. T is work with a personal tutor, paid or unpaid.

* The equal multiplier hypothesis predicts C_top H_bottom − C_bottom H_top = 0. A positive value means a larger proportional gradient in paid class hours when the homework and paid class denominators are positive. Do not divide by uncertain denominators. Report the cross-product and its sign even when a ratio is unavailable.
* The equal hours hypothesis predicts (C_top − C_bottom) − (H_top − H_bottom) = 0. Classify positive and negative differences separately. Report each top-minus-bottom gap for C, H and T. T alone cannot identify private purchases.

Neither hypothesis allows us to say who chose a lesson, why, what it cost, or whether the reported groups would have differed without commercial classes. Time measures can overlap. No addition of hours across activities.

## Inclusion and uncertainty

Use only original Excel rows 16–49 and 52–82. Require all 12 means and their 12 standard errors at the native precision for the activities in SOURCES.md, numeric, finite, hours in [0,168] and strictly positive errors. Preserve every exclusion, mark any error and stop if fewer than 30 systems remain. No estimate for an absent payer or a missing survey estimate. Do not pool with 2025 or treat OECD membership as an income group.

Allow for all 65 × 6 = 390 top and bottom means, including the unavailable slots. Use a 95% Bonferroni rectangle of marginal normal intervals, clipped to [0,168]. No independence assumption across estimates. For each contrast take the minimum and maximum over that rectangle. Products of two nonnegative means are increasing in each mean. Call a direction clear only if its entire interval lies on that side of zero. Show raw signs, pointwise 1.96-style marginal bounds as an unadjusted sensitivity, and adjusted signs. The unadjusted rectangle is not a 95% interval for a contrast. Tabulate counts for all systems and the OECD and partner rows separately, with median estimates. Preserve cases with opposite raw signs under the two scales. Report the minimum and maximum number of positive contrasts compatible with the simultaneous intervals for eligible rows. No independent-system tests or claims about a global population. Stop after these comparisons.
