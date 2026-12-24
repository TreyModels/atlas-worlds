# Full corrected Task21 transport battery

13,800 partitions; 1,026 pair/mode combinations. Status counts: `{'corrected_complete': 74908666, 'negative_CR0': 14644911, 'negative_CR1t': 13466876, 'legacy_eligible': 56078111, 'legacy_negative_CR0': 9546934, 'corrected_nonidentifiable': 8942396, 'corrected_small_sample': 1101734, 'corrected_invalid_se': 4}`.

The grid has 84,952,800 corrected fit slots (342 pairs × 3 modes × 6 groups × 13,800 partitions), plus up to 56,635,200 legacy fits over two modes. These are potential slots; compare eligibility counts to the archived 56,077,352 executions rather than treating totals as interchangeable. The original six-group assignment seeds and weighting are preserved. Original-level and change models have legacy and corrected estimates on the same underlying input rows; matched-level uses change-compatible rows. Estimability can differ, so denominators must be inspected. The two MYS series use a newer vintage. Values are descriptive shares of negative-significant group fits, not causal effects or population transport probabilities. Monte Carlo SE measures only the partition algorithm, conditional on the observed data. CR1/t uses country clusters; common time shocks remain unresolved.


Outcome-control screen: 72 level pair/modes have outcome identical to an included control. Their 5,630,394 numerically complete fits have zero exact outcome residual and are not valid significance tests; screened CSV suppresses these shares. After screening, 69,278,272 corrected complete fits remain. The original unscreened counts are preserved.

- original_level: 342 pairs; 272 legacy/corrected comparisons, median corrected-minus-legacy share -0.0010, range -0.0480 to +0.0000; 240 old-vintage archive shares checked, maximum absolute difference 0.000495.
- matched_level: 342 pairs; 0 legacy/corrected comparisons.
- change: 342 pairs; 306 legacy/corrected comparisons, median corrected-minus-legacy share -0.0165, range -0.1785 to +0.0000; 272 old-vintage archive shares checked, maximum absolute difference 0.000500.

The screened per-pair CSV contains counts, shares, conditional Monte Carlo standard errors and the archive values. Full status counts include estimability exclusions and any exceptions. Results for the same countries and repeated partitions are dependent.

Source: `full_summary_screened.csv`, `outcome_control_screen.json`, unscreened `full_summary_final.csv`, `full_summary_final.json`, `full_run.py`; prior focal validation `summary.json`.

Methods references: Huntington-Klein, *The Effect*, [Fixed Effects](https://theeffectbook.net/ch-FixedEffects.html); Thulin, *Modern Statistics with R*, [multiple testing](https://modernstatisticswithr.com/basicstatistics.html); Simonsohn, Simmons and Nelson, [Specification curve analysis](https://faculty.wharton.upenn.edu/wp-content/uploads/2016/11/33-Simonsohn-Simmons-Nelson-2020.pdf), pp. 4–7. These references do not validate this specific randomization design.
