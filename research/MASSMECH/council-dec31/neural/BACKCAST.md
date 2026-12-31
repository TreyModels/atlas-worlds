# Reconstructing earlier national histories

The network recovers some earlier labour market and school statistics from later observations. The most consistent result is the share of employment in agriculture. At all four distances the network beat the three benchmarks for that outcome. The improvement also held in low- and middle-income countries. The results for youth unemployment were weaker.

I trained a separate network at each distance. The target is the earlier value minus the value at the anchor date. For three, five and ten years the inputs include the anchor year and the change over the following three years where observed. For twenty years the network uses the anchor year alone. I excluded lagged births, constructed birth cohorts and entry pools that could directly carry earlier observations into the inputs. The rest of the [national panel](panel.csv.gz) is the same as in the [forecast analysis](README.md). The model needs an observed value of the outcome at the anchor date. It uses the same 20-unit network, missing-data rules and separate validation countries.

## How well did it work?

I withheld entire countries and earlier years together. The first three tests reconstruct 1998–2004 using training and validation targets from 2005 onward. The twenty-year test has seven possible target years. It reconstructs 1998–2000 from 2018–2020 and learns from 2001–2004 paired with 2021–2024. Each country appears in one test fold. The benchmarks are no change, reversing the next three years of change at a constant annual rate, and ridge regression with the network's inputs. The trend benchmark uses no change when the subsequent observation is missing.

| Years back | Outcomes beating all three benchmarks | Farm employment error | Best benchmark error |
|---:|---:|---:|---:|
| [3](backcast_scores_3.csv) | 9 of 52 | 1.22 | 1.33 |
| [5](backcast_scores_5.csv) | 8 of 52 | 1.78 | 1.95 |
| [10](backcast_scores_10.csv) | 7 of 52 | 3.05 | 3.59 |
| [20](backcast_scores_20.csv) | 5 of 48 | 5.06 | 5.83 |

Errors are mean absolute deviations in percentage points, averaged first within countries. The count requires a lower error and an adjusted p-value below .05 against each benchmark. The adjustment covers all eligible outcomes separately for each benchmark, horizon and sample. Scores require at least five test countries. The twenty-year sample differs from the others.

For tertiary gross enrolment ten years back, the network missed by 7.94 points across 95 countries. Ridge missed by 11.07, no change by 12.40 and the reversed trend by 14.33. For modelled upper-secondary completion the reversed trend did better than the network at every distance. For youth unemployment the network missed by 4.96 points at ten years, compared with 4.85 for no change.

China illustrates the limits. With the country held out, the network estimated its 1998 tertiary gross enrolment at 9.32% using 2008 and the subsequent three years. The recorded value was 6.26%. Using 2018 alone, it estimated 33.47%. A rapid expansion can leave a very different starting point from the one the model infers.

## Using the model

Run `python3 backcast.py 10 --country CHN --year 2008` to estimate 1998 values with the saved model. It uses a refit that includes earlier years and can differ from the held-out estimates above. To repeat a test, run `python3 backcast.py 10` with the desired distance. The [three](backcast_predictions_3.csv.gz), [five](backcast_predictions_5.csv.gz), [ten](backcast_predictions_10.csv.gz) and [twenty](backcast_predictions_20.csv.gz) year prediction tables give the held-out estimates. Add the column named network to base for a reconstructed level. Add actual to base for the recorded level. The reported errors describe observed pairs in the frozen data. Some published series use information from nearby years. The tests do not establish accuracy where the original statistics were never collected or before 1998.
