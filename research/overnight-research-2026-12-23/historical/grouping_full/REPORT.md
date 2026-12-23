# Full corrected 400-seed grouping multiverse

Random partitions 400/400 plus real partition; draw IDs validated: True. Model slots: 39,047,776. Statuses: {"complete": 38420319, "small": 627412, "zero_residual": 30, "rank": 15}.

Each grouping is averaged within its family and families are averaged equally, following the archive. With 400 random partitions, the smallest plus-one p value is 1/401: in a 272-test BH family at 0.05, any BH rejection entails at least 14 rejections; in a 544-test family, any rejection entails at least 28. This limits resolution and should not be confused with evidence for or against a particular null. Each partition permutes the same fixed data; Monte Carlo precision of the conditional exceedance probability does not quantify data, imputation or model uncertainty. Plus-one empirical p values and BH/BY should not be read as calibrated scientific discoveries without the exchangeability and dependence assumptions.

The pooled reference sign changes in 33 of 544 edge/model specifications. The paired fixed-reference analysis below fixes direction at its archived sign and pairs cell eligibility; it separates this direction change from the fitted-group and standard-error changes.

## Paired, fixed-reference scores

- legacy paired CR0: fixed-reference BH / BY counts 70 / 0 across the two separately adjusted 272-test families.
- joint paired CR0: median difference from legacy paired score -0.0031, range -0.4493 to +0.2874; fixed-reference BH / BY counts 58 / 0 across two separately adjusted 272-test families.
- joint paired CR1 t: median difference from legacy paired score -0.0319, range -0.4767 to +0.2193; fixed-reference BH / BY counts 52 / 0 across two separately adjusted 272-test families.

## Model-specific reference scores

- legacy all eligible CR0: separate-FE BH/BY counts 35/0; trend BH/BY counts 35/0; same-group both-model BH/BY counts 0/0.
- legacy paired CR0: separate-FE BH/BY counts 35/0; trend BH/BY counts 35/0; same-group both-model BH/BY counts 0/0.
- joint paired CR0: separate-FE BH/BY counts 19/0; trend BH/BY counts 28/0; same-group both-model BH/BY counts 0/0.
- joint paired CR1 t: separate-FE BH/BY counts 23/0; trend BH/BY counts 22/0; same-group both-model BH/BY counts 0/0.
- joint all eligible CR1 t: separate-FE BH/BY counts 23/0; trend BH/BY counts 22/0; same-group both-model BH/BY counts 0/0.

For matched variants, eligibility is common across legacy and corrected models; the all-eligible variants have different denominators. The original legacy-all pooled direction and saved archival group statistics are reused to preserve floating-point behavior. Corrected variants use exact joint fixed effects, country clustering and CR1 with a country-count-minus-one t reference. Their model-specific pooled direction may differ from the archived one.

The archive and rerun share the same grouping data, so archive agreement is a reproduction check, not independent validation. Q/flip legacy and corrected series use different eligible sets. Country-only clustering does not handle common time shocks; the separate exploratory focal time-cluster checks have limited year and especially decade counts.

## Verification

Archive column `emp_p_flip_le` is mislabeled: its source uses the upper tail, despite the field name and the separate count using <=. We compare it to the upper tail and provide both tails in the new output. Full numerical comparisons and any exceptions: `verification_final.json`. The archived share, p-value and multiplicity columns are printed there with maximum absolute differences; use those measured differences rather than assuming exact equivalence. Saved cell bitfields retain group eligibility and significance but not coefficients or standard errors. Reconstruct a group with `decode_outcomes.py`.

## Methods references

Huntington-Klein, *The Effect*, ch. 16, [Fixed Effects](https://theeffectbook.net/ch-FixedEffects.html), for within-unit estimands and assumptions; Thulin, *Modern Statistics with R*, ch. 3.7, [multiple testing](https://modernstatisticswithr.com/basicstatistics.html), for error criteria and p-value adjustment; Simonsohn, Simmons and Nelson (2020), [Specification curve analysis](https://faculty.wharton.upenn.edu/wp-content/uploads/2016/11/33-Simonsohn-Simmons-Nelson-2020.pdf), pp. 4–7, for specification selection, dependence and joint inference. These sources do not validate this specific randomization design.
