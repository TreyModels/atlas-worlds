# Independent checks on the saturation comparison

I selected the earliest and latest years with all three measures from the [earlier public tables](https://github.com/TreyModels/atlas-worlds/tree/9a17b1be6e2ea1ff148b271985c33cefad666f7a/research/MASSMECH/dhs-wealth-transitions) and recovered the same 33 countries. All 1,188 published rates used here matched the April 2026 WIDE file. Each underlying count passed the minimum of 50.

The main calculation uses each country's final midpoint to set the amount of expansion. How much does this tell us about the gap? I exchanged the final rates of the two wealth groups and recalculated the observed change. This reverses the ending gap and leaves the midpoint unchanged. The production code gave exactly the same calibrated predictions. So the calculation can use the observed expansion without fitting the final difference. It still uses final information from both groups.

## A direct check on the logistic calculation

Let a and b be starting rates among poorer and richer people, measured as fractions. Let m be the final midpoint. Apply the same adjustment e + (1 − 2e)p to all three fractions. Call the adjusted values A, B and M. A common change in log odds preserves the odds ratio between the groups. Substituting M minus and plus half the adjusted gap into that ratio gives the following solution.

    z = (B − A) / (A + B − 2AB)
    h = 4M(1 − M)
    final gap = z h / [(1 + √(1 − z² h)) (1 − 2e)]

All 99 main solutions fell inside the rate bounds. With a positive starting gap the expression increases as the final midpoint approaches 50%. Each predicted direction therefore follows from whether the midpoint moved closer to 50% or further away. The starting gap also matters for the size of the change.

This identity explains why judging a model by its direction count alone can mislead. The common logistic shift got 91 of 99 directions right, including 31 of 33 in higher education. It predicted a wider higher education gap everywhere and missed both countries where it narrowed. In Jordan it predicted an increase of 3.3 points in the higher education gap. The observed increase was 21.6 points. The middle quintile provides a separate measure of expansion. Using it gave 85 correct directions, but the mean absolute error was 11.62 points, against 10.69 for an unchanged gap.

## Reproduction

Run `python3 qc.py ../dhs-wealth-transitions/wide/cells.csv /path/to/wide_apr2026.csv` after creating the model tables. Omit the second argument to skip rechecking the original public data. The script independently reconstructs all 1,485 predictions or direction calls, checks the score and pattern tables, and repeats the 71 country resampling summaries. It then calls the production code for the exchange of final group rates. The 20,000 draws vary the representation of countries and hold each country's fitted results fixed. They cannot supply survey sampling errors or distinguish competition from other causes of expansion.
