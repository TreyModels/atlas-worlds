# What should the network learn next?

At upper secondary a simple extrapolation did better than the [network](README.md) after a pause in enrolment. The network missed the subsequent change in the number of pupils by 11.67 log points on average, compared with 10.79 if we simply repeated the last three years of growth. At primary the order was reversed, with errors of 3.31 and 5.58. I would start with the difference between these two results.

## Where does the growth come from?

A ministry can have more pupils because the age group got larger, because there were more pupils per child of school age, or both. These two changes in logs sum to the change in the log of the roll. The network already estimates the three quantities separately, so I used its estimates of population growth and the change in gross enrolment to reconstruct the change in the roll. This reduced the error at primary and tertiary after a pause. It increased the error at upper secondary.

| Level | Periods | Systems | Network | From the two components | Prior growth | Blend |
|---|---:|---:|---:|---:|---:|---:|
| Primary | 21 | 14 | 3.31 | 3.20 | 5.58 | 3.60 |
| Lower secondary | 35 | 23 | 7.65 | 7.09 | 6.67 | 6.94 |
| Upper secondary | 35 | 25 | 11.67 | 11.84 | 10.79 | 11.09 |
| Tertiary | 22 | 17 | 14.64 | 13.76 | 14.69 | 14.05 |

The [comparison](council_errors.csv) uses the [existing country and time holdout](transfer_predictions.csv.gz) and the [earlier definition of a pause](../../did-dec31/pauses.py). The gross ratio had risen by more than three points in three years and then changed by at most three points in either direction over the next three years. The forecast starts at the end of the pause. I used the same periods for all methods, averaging absolute errors within each country first. The blend gives half the weight to the network and a quarter each to ridge regression and zero growth. Across all 59 outcomes in the holdout, the blend reduced error relative to the network in 45. These are exploratory comparisons using previously inspected data.

The first experiment should train the network to predict both components and penalize errors in their sum. The [panel](panel.csv.gz) has 8,370 complete three-year changes across the four levels. These intervals overlap, but they give us enough observations to train on the full histories and use the 113 pauses here as a specific test. I would add teachers as a separate outcome, then ask what predictive information comes from earlier births, the number completing the preceding level and the number of teachers already employed. The population and enrolment changes over the forecast interval would both be outcomes. The accounting identifies where the growth occurred, while the incremental predictions would tell us which earlier observations helped anticipate it.

## What else could we train on?

The [historical series](../../sustained-expansion/history/series.csv.gz) give us 3,502 additional three-year pairs of positive primary rolls in 191 systems and 2,305 tertiary pairs in 170 systems before 1998. There are only 80 pairs for secondary across 33 systems. I would train a smaller model on the variables recorded in both periods, then compare it with the same model trained on the later years alone. This gives us a way to see whether the earlier expansions help predict the later ones.

A larger gross ratio can coincide with more years in school for the same children. The [age-specific records](../age-attendance/source.csv.gz) allow a second question about how many young people of the relevant age are in education anywhere. At upper secondary there are 1,978 three-year pairs across 181 systems with observations for both sexes. I would use the same release throughout and estimate changes in participation for girls and boys separately. The [DHS and MICS records](../../did-review/wealth_input.csv.gz) allow another comparison. There are 425 survey rounds with all five quintiles and 81 countries with at least three such rounds. Each survey supplies a single set of five outcomes. The interval between surveys varies and the comparison should allow for this and for changes in survey programme.

## How much larger?

The three-year network has 26,261 parameters. For each outcome I took the smallest number of training examples across the five folds. The median of these counts was 646, with as few as 44 for some labour outcomes. I would compare 20, 40 and 80 units with three initializations each, using the same training examples. A second comparison would let the network learn the error in a simple prediction based on the starting level and recent trend. A third would give it five annual observations and ask for one-, three- and five-year changes jointly.

The choice among these models should use separate validation countries. I would compare the selected model with the original network, the blend and the best simple benchmark chosen on validation data. The comparison should use common outcomes, equal country weights and uncertainty calculated by resampling whole countries. Later releases would provide a fresh test. The [audit script](council.py) reproduces the comparisons and counts from the Atlas research tree.
