# A neural network for MASSMECH

The strongest result concerns the number of children in school. A network trained on the national histories predicted primary and upper-secondary rolls better than three benchmarks in countries and years held out of training. The same result held for the share of employed people in wage and salaried work. The improvement was much less consistent for unemployment and access to skilled occupations.

![How forecast error changed](accuracy.png)

## What went into the model?

I assembled 5,832 country-years in 216 countries from 1998 to 2024, excluding the United States. The [panel](panel.csv.gz) contains 328 numeric measures, alongside country, year, region and income group. The [input ledger](inputs.csv) records the sources and hashes. It includes the economic and school matrices, revised Grade 1 series, age-specific enrolment, staffing and qualification measures, births and expected cohort flows, public finance and aid, labour surveys, occupational skill, unemployment, earnings, education and student status. It uses the common national calendar. A school survey about a particular pupil, a provincial Chinese series or a single vacancy announcement cannot be treated as another national observation.

The inputs include current values and changes over the previous three years, with indicators for missing information. The [feature list](features.csv) identifies the economic, schooling, employment, finance and demographic groups. Some columns are alternative measures of the same quantity. There are 657 potential numeric inputs before adding missingness indicators. The final three-year model uses 1,248 inputs including those indicators. It uses 4,152 training rows from 173 countries and 43 countries for validation. A missing predictor is set to its training mean after standardization. Missing outcomes contribute no loss. Variables observed fewer than 30 times in training are excluded. The three-year and five-year changes each have 61 outcomes with enough observations. The two candidate education budget breakdowns for wages and capital lacked the required 40 changes. Other spending and aid measures are included.

## What did it predict?

I first fitted a network with two hidden layers of 64 and 32 units. In countries held out of training, ridge regression performed better on all 61 three-year outcomes. I then fitted a smaller network with one layer of 20 units, dropout and early stopping on separate validation countries. Each of the 61 changes has its own output. All share the hidden layer. I used a bounded gradient for large errors, standardized targets and weights to give the less frequent targets some influence. The [training records](training_3.csv) report the stopping epochs. The second design followed inspection of the first results. Its comparisons are exploratory.

The compact model had lower country-weighted mean absolute error than ridge regression on 51 of 61 three-year outcomes, than no change on 53 and than repeating the previous change on 56. Fourteen outcomes passed the multiple-testing checks against all three benchmarks. At five years three did. The [three-year](compact_scores_3.csv) and [five-year](compact_scores_5.csv) scores include low- and middle-income comparisons. There are separate [earlier model scores](scores_3.csv) and [five-year scores](scores_5.csv).

The more demanding test holds out countries and time together. In each fold I trained on other countries, with outcomes ending no later than 2016. I used ages and schooling data at the forecast date and earlier. Test intervals started in 2017–21. The model had lower error than ridge for 52 of 59 outcomes, lower than no change for 32 and lower than the previous change for 53. Three outcomes passed the correction in all three comparisons.

| Three-year change | Countries | Network | No change | Repeat previous change | Ridge |
|---|---:|---:|---:|---:|---:|
| Primary pupil count | 133 | 5.50 | 6.31 | 7.14 | 6.08 |
| Upper-secondary pupil count | 113 | 12.47 | 13.99 | 17.13 | 14.15 |
| Wage share of employment | 186 | 0.95 | 1.02 | 1.30 | 1.13 |
| Youth unemployment | 174 | 2.84 | 2.80 | 4.38 | 3.19 |
| High-skilled jobs, ages 25–29 | 100 | 3.60 | 3.68 | 4.41 | 4.35 |
| High-skilled jobs, intermediate education, all ages | 96 | 3.38 | 3.48 | 4.29 | 3.94 |
| High-skilled jobs, upper secondary, all ages | 12 | 2.85 | 3.04 | 4.56 | 4.05 |

The first two rows use 100 times the change in the natural log of the pupil count. Other rows use percentage points. Both pupil results survive the same comparisons in [low- and middle-income countries](transfer.csv). The error on upper-secondary pupils is still substantial. Across the 413 test intervals it averages 12.47 log points, with a root mean square error of 23.43. The age-specific high-skilled outcome covers all qualifications. The education-specific outcomes cover all ages. There is no directly observed target for the intersection. See the [age and qualification analysis](../youth-access/README.md).

The [history comparison](history_3.csv) estimates a separate linear prediction for each outcome using its initial value, previous change and date. In held-out countries, the full network reduced three-year upper-secondary roll error from 14.85 to 12.88. In the later years it fell from 13.81 to 12.57. A [retraining exercise](ablation.csv) removed one group of inputs at a time. Demographic variables helped predict school-age populations and lower-secondary pupil counts. Removing the entire employment group raised error for high-skilled work among intermediate workers by 0.13 points. That group includes the outcome's own history. This test cannot identify a causal effect.

## Using the trained network

Use Python with NumPy, pandas and SciPy. The saved weights, training means, scales, input names and target names are in [compact_3.npz](compact_3.npz) and [compact_5.npz](compact_5.npz). The final fit holds back one country fold for stopping. To obtain the three-year model estimates from China's 2024 observations, run

    python3 predict.py CHN 2024 3

The final argument takes 3 or 5. Use `--output file.csv` to save the output. The script returns changes in the units of the input panel for outcomes with a recorded starting observation. For log counts, convert a change d into percentage growth using 100 × (exp(d/100) − 1). The script reports mean absolute errors from the later-period test alongside the forecast. These are historical errors, not forecast intervals. A predicted value can exceed the feasible range for an individual outcome. The model is exploratory and unconstrained.

To reproduce the exercises from the supplied panel, run

    python3 model.py 3
    python3 model.py 5
    python3 regular.py 3
    python3 regular.py 5
    python3 history.py 3
    python3 history.py 5
    python3 transfer.py
    python3 plot.py

The first two commands produce the original network, the ridge benchmark and the prediction tables. The next two add the compact model to those tables. Rebuild the panel with `python3 build.py` from this directory in the Atlas tree. The [three-year predictions](predictions_3.csv.gz), [five-year predictions](predictions_5.csv.gz) and [joint holdout predictions](transfer_predictions.csv.gz) are included. The chart uses Matplotlib.

The [plan](PLAN.md) defines the scope. The geographic tests split whole countries into five folds. The later-period test uses earlier observations from the same countries. The combined test holds out both. Modelled completion and other reconstructed series can borrow information from nearby years. This is a retrospective comparison using frozen releases, with no claim that all input values were available to a ministry at the time. The uncertainty calculations compare paired errors averaged within country. Benjamini–Hochberg adjustment applies within each benchmark, horizon, sample and test. These comparisons share training data and the final design was chosen after seeing early results. The estimates require fresh validation before operational use.

## Reconstructing earlier years

The [backward tests](BACKCAST.md) cover three, five, ten and twenty years. The most consistent improvement was for the share of employment in agriculture.

The [council review](COUNCIL.md) compares the predictions after a pause, audits the available training histories and proposes the next model.

## Historical extension and budget correction

The [longer national histories](../long-history/README.md) include observations before 1998 and new fits using them. The original builder overwrote its expenditure denominator before calculating budget shares. None of the affected columns reached the original 30-observation input threshold or the 40-change outcome threshold. The original network and its backward models excluded these columns. The historical extension uses the corrected shares.
