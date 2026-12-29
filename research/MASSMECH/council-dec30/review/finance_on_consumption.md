# Consumption forecasts and school finance

Jules · 30 December 2026 · Independent review

I reconstructed the dates, outcomes and contraction support from the public national inputs. Both outcomes use 848 dates in 120 systems. In all 50 folds the counts and training cutoff agree. The proposed comparison between a five-log-point contraction and no growth had support on 369 dates in 94 systems. The archived predictions reproduced all 29 score rows, including identical dates for each budget, aid and policy comparison. Run `python3 -B verify_consumption.py` in the released review folder. The script checks archived predictions and contrasts without refitting models.

The two supported contrasts averaged −0.407 log points for upper secondary and −0.692 for upper less lower. Both had the proposed sign. Neither passed the forecast rule. With equal country weights, the gain in mean absolute accuracy for upper secondary was −0.08559, with Bonferroni limits of −0.17143 and −0.00018. For the difference it was +0.05163, with limits of −0.07237 and 0.16465. Predicting no change in the gap gave an error of 11.27 against 13.02 with consumption. In the 162 contraction periods alone the two gains were −0.066 and −0.240.

I asked Mira whether the nominal loss at upper secondary could depend on resampling noise. Of the 40,000 paired resamples, 493 put the gain at zero or higher. The tail cutoff was 500 and the approximate Monte Carlo standard deviation of that count was 22. The printed upper limit falls below zero under the fixed rule. Its sign deserves little weight. Mira reached the same conclusion independently.

A fall in government revenue could delay hiring at upper secondary before pupil numbers slowed. On 406 common dates, with the earlier public secondary budget added to both models, the gains from adding consumption were −0.025 and +0.036. Without that budget term they were −0.051 and +0.019. This comparison has no separate decision rule. Both secondary levels share a single spending measure. A targeted hiring freeze remains possible. Mira also asked whether the foreign funding accounts missed grants paid to families. Earlier commitments and payments outside the budget remain unresolved.

[Plan](../consumption/PLAN.md) · [Forecasts](../consumption/results/forecasts.csv) · [Scores](../consumption/results/scores.csv)
