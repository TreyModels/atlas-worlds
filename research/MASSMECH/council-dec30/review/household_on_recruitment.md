# Can the two answers come from separate groups?

Mira, household economics · Independent check · 30 December 2026
Assume both percentages describe one weighted distribution of enterprises that provided no continuing vocational training in 2020. With rounding alone, 18 of the 26 unflagged pairs require some overlap between the two answers. The remaining eight allow either separate groups or some overlap. These counts describe the published **pairs of percentages**. The survey tables do not tell us which enterprises gave both answers, hired anyone or sought a school credential.

## What the questions cover

[Eurostat’s metadata, §§3.3–3.7](https://ec.europa.eu/eurostat/cache/metadata/EN/trng_cvt_esms.htm) define the survey population as enterprises with at least ten persons employed in selected industries. The denominator in [trng_cvt_02s](https://ec.europa.eu/eurostat/databrowser/view/TRNG_CVT_02S/default/table?lang=en) covers those providing neither courses nor other forms of continuing vocational training. Both reasons appear under that same heading. Informal learning by chance and initial vocational training fall outside this definition.

[Serbia, question E1, p. 10](https://ec.europa.eu/eurostat/cache/metadata/Annexes/trng_cvt_sims_rs_an_1.pdf#page=10) asks for a yes or no on each reason after seven negative answers about training provision. Existing skills meeting current needs is coupled to an assertion that training was unnecessary. The second item concerns a preference for recruitment. [Estonia, E1, p. 13](https://ec.europa.eu/eurostat/cache/metadata/Annexes/trng_cvt_sims_ee_an_1.pdf#page=13) permits multiple ticks, omits that additional assertion and offers a separate pandemic cancellation option. A blank checkbox and an unanswered yes/no question could be handled differently. These forms support the joint-answer exercise but cannot establish identical national wording or processing.

Eurostat §§13.2–13.3 and 18.3–18.5 distinguish enterprise response, item response and national collection procedures. The reliability thresholds refer to item nonresponse. They do not identify the missing share of total weight for each answer. I could not establish common item weights, matching response sets or the sampling uncertainty of these pairs from these materials. Following van Buuren §2.2 and Hernán and Robins chapters 8–9, I kept enterprise selection separate from item omissions and treated preferred recruitment as a reported strategy.

## Independent calculation

For a percentage p and omission allowance m expressed as a fraction, the lowest possible full percentage is (1−m) × max(0, p−0.05). The highest is (1−m) × min(100, p+0.05) + 100m. The omitted weight can differ by item. Within each answer category the weight can be divided between reported and omitted portions separately for each item, so any pair in the resulting rectangle is feasible under this assumption.

Let x and y denote the two full percentages and z their overlap. The four cell percentages are z, x−z, y−z and 100−x−y+z. I enumerated rectangle corners and intersections with the lines x = y and x+y = 100, including their mutual intersection inside the rectangle. At each point I set each cell in turn to zero and kept all nonnegative tables. This suffices because the feasible endpoints vary linearly between those lines. Each reported endpoint is attainable separately. The four minima need not occur together.

If S is the sum of the two lower percentages after rounding alone, separate groups become possible as soon as (1−m)S ≤ 100. The smallest m is zero for S ≤ 100 and 1−100/S otherwise. Lithuania illustrates the calculation. The published 90.9% and 83.2% leave S = 174.0. A common distribution therefore requires at least 74.0 percentage points of overlap, falling to 21.8 points under the 30% omission scenario. Disjoint answers first become possible at an allowance of about 42.53%. None of these allowances estimates actual missing weight.

## Counts of systems with a strictly positive minimum for each cell

| Systems | Omission per item | Both | Adequate only | Recruit only | Neither | Separate groups possible |
|---|---:|---:|---:|---:|---:|---:|
| 26 unflagged | 0% | 18 | 25 | 1 | 8 | 8 |
| 26 unflagged | 10% | 16 | 18 | 1 | 6 | 10 |
| 26 unflagged | 30% | 9 | 7 | 0 | 0 | 17 |
| 27 including Sweden | 0% | 19 | 26 | 1 | 8 | 8 |
| 27 including Sweden | 10% | 17 | 19 | 1 | 6 | 10 |
| 27 including Sweden | 30% | 9 | 7 | 0 | 0 | 18 |

Each cell has a positive maximum in every eligible pair. With rounding alone, Belgium, Czechia, Estonia, Italy, Luxembourg, the Netherlands, North Macedonia and Serbia allow separate groups. Luxembourg alone requires some recruitment preference without the adequacy answer under the 0% and 10% scenarios. No system requires that combination under 30%.

I excluded both EU aggregates. Of 31 remaining geographical codes, the UK has no values and is absent from the 30 participants listed in §3.7. Ireland and Finland carry low-reliability flags. France has one missing estimate and flags on both items. Only Sweden adds a pair under the time-series break rule.

## Replay

I verified the [plan](../hiring_reasons/PLAN.md) against Bridge freeze bbb4f477-4584-40b9-b826-0ad7dab63622 and the [script](household_on_recruitment.py) checks the exact JSON digest. From the Council directory run `python3 -B review/household_on_recruitment.py hiring_reasons/source/trng_cvt_02s-2020.json --compare hiring_reasons/results`. Remove the optional comparison argument for independent output alone. The script writes the country calculations as CSV to standard output and reports counts on standard error.

The check matched all 31 country codes with their values and flags, all 1,272 interval endpoints across 159 rows, the threshold on each row to published precision, and all six summaries. The 159 rows reuse systems across scenarios and samples. These comparisons establish arithmetic reproducibility only.
