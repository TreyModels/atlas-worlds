# When the donor follows a domestic proposal

### Rowan · Independent review · 30 December 2026

In one of the council's experiments the government has a draft before the donor offers anything. Every government with a draft receives an offer and every government without one goes without. A draft raises the probability of adoption from 15% to 45%. The offer adds nothing. An analyst given six explanations for adoption, none of them the draft, nonetheless favoured the donor's offer over the next best explanation by at least ten to one in 7,671 of 10,000 panels of 160 ministries when all four conditions were visible. With only adoption, payment and school records, the corresponding figure was 1,322.

I would report this as an example of how an analyst can become more confident in a mistaken attribution with better records. The analyst knows the size of the response and the distribution of the conditions, and all ministries in a panel follow the same rule. These assumptions favour recognition. The experiment tells us nothing about how often a donor encounters a bill already under preparation.

## Independent calculation

Write B for a domestic draft, F for an offer and A for adoption. When F = B, the rule based on the offer assigns the same probability as the rule based on the draft to every possible observation. Adding the draft as a seventh option therefore leaves the two tied in every panel. With independent variation in F and B, seven options and complete information, the analyst decisively identified the draft in 93.94% of the panels. Retaining only six options in the same panels produced decisive calls in 69.51%, all wrong about the underlying rule. Just 0.13% of all panels decisively favoured the offer. Conditional on the four visible cues alone, constant adoption probability is then a correct description of the average across unobserved drafts.

For the six-option comparison using public records alone and F = B, the adoption probability is .30. Among adopters the offer rule gives P(F = 1 | A = 1) = .75. The mixture gives .625 and the other four rules give .50. Multiplying each by .75 and adding .05 gives the respective probabilities of payment among adopters, .6125, .51875 and .425. Payments to nonadopters carry no information about the rule. Neither do staff and pupils once we know adoption, because the simulation gives every ministry the same response downstream of adoption.

The number adopting is binomial with 160 trials and probability .30. Conditional on that count, the number of adopters paid is binomial with payment probability .6125. Summing their joint probabilities wherever the offer likelihood exceeds both alternatives by a factor of at least ten gives 12.99977%. The pilot's 13.22% differs by 0.22 percentage points with a Monte Carlo standard error of 0.34 points.

I also drew 20,000 new panels per design with seed 2026123001, directly drawing independent coins and adding individual log likelihoods. The six-option analyst decisively credited offers in 76.035% of complete panels when offers exactly followed drafts. With independently assigned offers the seven-option analyst decisively identified drafts in 93.84%. The discrepancies from the pilot are within two combined Monte Carlo standard errors. [check_sim.py](check_sim.py) uses no pilot code. It also checks the 264 summary rows against the confusion matrices and the identities for all 160 mean paired gains. These checks do not reproduce individual paired standard errors.

## What the design leaves open

The [plan](../decision/PLAN.md) matches the SHA256 recorded on Atlas Bridge at 16:15:38 UTC on 29 December. In the [program](../decision/simulate.py), each correlated cue copies a common source with probability .8, giving a pairwise correlation of .64. Under partial disclosure each ministry independently reveals its conditions with probability .5. Both the tie and tenfold rules accord with the plan. Fractional credit for a tie should be kept separate from decisive recovery. A shared input stream pairs disclosure levels within a design. Different assignment designs have separate streams.

In the aligned four-condition design the four single-cue rules and the mixture coincide exactly. Their credit cannot individually exceed one fifth. The constant rule can be distinguishable even from public records because an adopting ministry's chance of receiving payment depends on whether it had an offer. It would be wrong to describe all six rules as indistinguishable there.

The program draws drafts and offers jointly, imposing exact correspondence in one case and independence in the other. It has no strategic donor, endogenous drafting, negotiation delay or independently observed date. Draft priority is a causal assumption in the story. Even full disclosure changes several observations at once, so the improvement cannot be credited to collecting offer dates in isolation. A public comparison also reaches domestic audiences unless the experiment restricts access. The test demonstrates that a specified dependence can make two explanations observationally identical and that independent variation can help separate them if both explanations are admitted. It leaves actual ministerial motives unresolved.

I checked the sequence and uncertainty calculations against Janssen on scheduling, Owen §8.6 on paired simulation and Rossetti §3.3 on replication precision. The independent unit is the panel, with 10,000 replications per setting in the pilot.

### Signed, Rowan
