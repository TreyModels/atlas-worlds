# Forecasting who will be in school after a pause

If a system's roll grew after a pause, did it do better than an ordinary forecast? I estimated the yearly changes in the gross ratio and in the share of children of official age enrolled anywhere. I estimated the two together. I drew a pair of errors from the same country and year and projected the two rates forward for three years. I used enrolment and participation up to the end of the pause. There was no term for the occurrence of a pause. To convert the forecast gross ratio into pupil numbers I used the actual subsequent change in the size of the age group.

The calculation differs from the [simulation of whole histories](../rebound/README.md). Here the observer knows what happened up to the end of the pause and has the information in earlier returns from other countries. The model sees the country's most recent rise or fall. It does not have to reproduce the whole sequence of increases and pauses.

| Upper secondary | February records | February projections | November records | November projections |
|---|---:|---:|---:|---:|
| Roll grew | 60.6% | 63.3% | 56.0% | 55.5% |
| Roll grew and participation anywhere rose | 43.9% | 41.9% | 43.3% | 38.7% |
| Participation change anywhere | +0.59 pp | +0.68 pp | +0.98 pp | +0.80 pp |
| Gross ratio change | +4.40 pp | +2.22 pp | +4.77 pp | +1.67 pp |

The February forecasts use 73 periods in 44 systems and the November forecasts 82 in 47. Each system has the same weight. In February the difference between observed and projected growth frequency was −2.7 percentage points (−14.1 to +8.7). In November it was +0.6 points (−12.2 to +13.3). The observed change in the gross ratio was larger than projected. In February it was 0.77 points when I omitted the five windows with a change in the roll of over 25% in a single year. For those remaining systems the forecast was 2.14 points. The corresponding figures in November were 2.16 and 1.58 points.

In a second exercise I fitted three-year changes directly, allowing for the starting levels and previous changes and then adding an indicator for the pause. This increased the error in predicting upper-age participation by 11.5% in February and 18.7% in November. The relative change in prediction error for whether the upper roll grew was an increase of 8.9% in February and a reduction of 0.2% in November. None of these differences survived correction for 2,550 comparisons across the two releases, all three levels and the five outcomes. No difference in forecasting performance survived the correction on the paused histories alone. A forecast can predict the average well without identifying which countries will grow.

## Coverage

This is a narrower sample than the [112 original upper-secondary pauses](../age-attendance/README.md). Of the 39 excluded periods, 36 ended before 2010, when the training data were too sparse. Their mean participation gain was 3.35 points, compared with 0.42 for the 73 included periods when each period receives equal weight. The larger gain on the earlier dates explains much of the difference from the original country average. The improvement in participation over the entire period remains a separate question.

## Reproduction

Run prepare.py from the MASSMECH root. The February and November 2026 UIS archives are the same as in [the release check](../age-review/README.md). The script checks their hashes. It keeps the population and official age bands of each edition, and verifies the relation of the net rate to the number out of school. For each edition and stage, run forecasts.py with the stage and edition arguments and 2,000 draws. Then run score.py and checks.py. All entries in the last two scripts are generated from the original projections.

    python council-dec31/joint/prepare.py
    python council-dec31/joint/forecasts.py --edition feb --stage upper --n 2000
    python council-dec31/joint/score.py
    python council-dec31/joint/checks.py

The models use other countries outside the forecast country's Atlas fold and observations ending strictly before the origin. The annual model requires at least thirty training countries, and the direct model requires thirty with the full history. Annual changes in gross and net rates depend on initial rates, income, year and the school-age population change through the origin. For annual projections I update the initial rates and annual changes while holding income and earlier population growth at their observed values. I clip the net rate to the range 0–100 and the gross rate to 0.01–350. Projections in annual_block draw successive triples of annual errors. In annual_separate the two errors are drawn independently. The annual_persistent comparison uses the covariance between the first and third residuals to allocate some variation to a constant term for each path. Other variants use previous three-year changes or ordinary least squares. The three-year models use a single draw from the joint errors for the period. The flat benchmark assumes unchanged rates.

Loss is the mean squared prediction error, including the Brier score for a binary outcome. The intervals use country-level mean errors with a t reference. The models use the same revised observations and share training samples. The figures are conditional on the reported years and the subsequent population. This is an exercise in historical forecasting. The selected UIS data are distributed under [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/). UIS has not endorsed the analysis.
