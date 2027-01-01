# v9 toy: economic fundamentals, leader age, Mao rule, shielded bus (8 Dec 2026, local run)

7 rules x 1,000 draws x 1 seed; 6,942 valid simulations; 10 minutes. Synthetic. Calibration against patterns known in advance.
The fundamentals series (growth shortfall vs a 7.2% promise + land-receipt drop) was chosen after a first definition missed the 2024-26 downturn, with the 2024-25 surge already known.

## Five comparably measured statistics (xi_ratio, months_median, seq_rr, growth_25_19, surge)
- Weights: bus_delivery 0.59, mao 0.25, null 0.04, bus_threat 0.04, bus_shield 0.03, paranoid 0.03, stalin 0.01.
- Misfit percentile 0.61: the real data now sit inside the normal simulated range.
- Leave one statistic out: bus_delivery 0.39-0.52, mao 0.14-0.33. Dropping surge lets paranoid rise to 0.26.
- ABC self-test accuracy 0.49 (chance 0.14); mao is recovered only 15/61. Identification is weak.

## All eight statistics
- Weights: bus_delivery 0.28, stalin 0.23, mao 0.15, null 0.15, bus_threat 0.10, bus_shield 0.07, paranoid 0.03.
- Misfit percentile 0.99: still no rule reproduces the three mismatched statistics.

## Other findings
- The shield did NOT fix bus_threat's problem with post-2012 promotees: xi_ratio <= 0.9 in 4% of bus_shield runs (bus_threat 3%, stalin 51%).
- Mao accepted settings are close to the prior (n=17): the data do not pin down the response to fundamentals.
