# Independent check of spending after a fall in relative pay

In Croatia, real household purchases of secondary education per resident fell 46.5% during the three years in which the pay ratio declined and stayed below its earlier level. Over the next three years those purchases rose 42.4%. The smaller base matters. At the end households were still spending only 76.2% of the original amount per resident.

## Three comparisons in the same data

These are descriptive follow-ups to the frozen comparisons. Call the last year before the decline *t*. The premium met the criterion for three years by *t* + 3. I compared household spending at *t* + 6 with spending both at confirmation and at *t*.

* Of 26 countries with a qualifying fall in the intermediate-to-basic pay ratio, 11 had the required Eurostat figures. All 11 were in Europe. Household purchases per resident rose after confirmation in ten. In five the final level reached or exceeded the level before the fall.
* In six of the 11, relative pay stayed at least five log points below its original two-year average in **every** follow-up year. All six spent more at the end than at confirmation. Three had regained or exceeded their original spending level. None of those six had a pay ratio at or below parity at confirmation.
* A different set of six countries had both household purchases and government expenditure at the same dates. Between confirmation and follow-up the household measure rose in five. The government measure fell in all six. Germany and Iceland appear in both sets of six. These accounts do not tell us whether families took over costs that governments had previously met.

For the sign test in the first group, the outcome is retaining more than 95% of the amount at confirmation. The pointwise probability of a result this extreme under equal chances in either direction is 0.0117. Allowing for the nine planned tests raises the adjusted probability to 0.1055. Across all 26 countries, the fraction meeting that threshold could range from 10/26 to 25/26 if all missing outcomes went one way or the other. Neither figure measures families’ educational plans.

## Measurement and timing

The [ILO classification](https://ilostat.ilo.org/methods/concepts-and-definitions/classification-education/) groups primary with lower secondary, and upper secondary with postsecondary non-tertiary education. The detailed checks separate the two ISCED versions and distinguish no schooling from early childhood education. The household primary series includes pre-primary purchases. Per-resident and per-student amounts can change in opposite directions when participation changes. Private enrolment alone gives no information about who paid.

A fall in the ratio of mean employee earnings need not reduce either group's absolute pay. It can reflect shifts in occupations and who works for wages. Official survey notes permit a check for marked breaks. Changes in composition can persist within one source. A comparison of different histories at similar current pay also requires dates with observed spending. Across the broad monthly contrasts only three household purchase comparisons and four public expenditure comparisons had complete growth outcomes for both a decline and a stable history. Time trends and common shocks remain plausible explanations for differences. The calculations cannot establish that a past payoff changed later spending independently of current conditions.

The separate fiscal check uses implied tax receipts per resident. Conditioning on GDP growth removes the GDP component of receipts growth algebraically. It cannot show what a cohort of former pupils added to the tax base. For repeated measurements and changing circumstances see Huntington-Klein, [The Effect, §§16.2–16.3](https://theeffectbook.net/ch-FixedEffects.html) and Hernán and Robins, [Causal Inference: What If, §19.6](https://miguelhernan.org/whatifbook).

## Replay

From the release directory run `OPENBLAS_NUM_THREADS=1 python3 -B qc/audit.py` with NumPy and SciPy. No individual data are required. The script derives events and spending changes independently from the packaged aggregate series. It checks all 1,359 qualifying pay windows across rules, first dates, 216 main country and outcome combinations over five intervals, the nine-test adjustment and 960 history comparisons including missing ones. The fiscal replay checks 329 dates across definitions, 1,316 spending comparisons, eight adjusted slopes and their country-clustered errors by alternating country and year demeaning, and the separate twelve-test adjustment.

With the earlier releases available, add `--research /path/to/research` to compare 10,397 government spending amounts per resident with the earlier panel. The optional `--cache /path/to/overnight-research-local` uses the two original aggregate ILO earnings snapshots identified in `sources.sha256`. It checks all 9,798 ratios and source notes. Both optional checks passed on the archived extracts.
