# How much does revision change growth after a pause?

The November UIS release leaves the main finding intact. Among upper-secondary systems, the share adding pupils within three years of a pause was **62.04%**, compared with 63.52% in February. The revised data yield 216 pauses in 103 systems, up from 197 in 98. The corresponding changes in the roll were +5.39 versus +5.89 log points, and the gross ratio rose 3.46 versus 3.51 percentage points.

The average frequency of renewed growth is sensitive to the benchmark used to decide what would have been ordinary. A simulation of annual changes predicts 54.77% of systems adding pupils, while a model trained on observed three-year changes predicts 63.08%. The latter closely matches the actual frequency. Neither comparison establishes that the pause caused growth.

## Independent selection from the two releases

I computed the gross enrolment ratio from pupils of any age and the official-age population. Four dates were required, t−6, t−3, t and t+3, with annual stability of entry age and duration. The end of the pause, t, must fall in 2004–19. The first change must exceed three points. A second change within ±3 points defines a pause, while another increase greater than three points defines a further rise. Other cases are retained for classification checks. The selection uses no net enrolment or completion data. The February code reproduces all original dates and group assignments in did-dec31/pause_windows.csv and all main frequencies in rebound for the three levels with both releases.

| Level | Release | Supported windows | Pauses | Further rises | Growth after pause | Growth after rise | Mean log growth after pause |
|---|---|---:|---:|---:|---:|---:|---:|
| Primary | February | 1,793 | 153 | 185 | 56.52% | 66.68% | +1.40 |
| Primary | November | 1,935 | 174 | 192 | 53.18% | 66.20% | +0.69 |
| Lower secondary | February | 1,524 | 244 | 302 | 55.20% | 60.81% | +0.91 |
| Lower secondary | November | 1,619 | 253 | 326 | 56.52% | 60.20% | +1.43 |
| Upper secondary | February | 1,287 | 197 | 353 | 63.52% | 53.77% | +5.89 |
| Upper secondary | November | 1,384 | 216 | 381 | 62.04% | 52.67% | +5.39 |

Supported windows precede selection on previous changes. The table uses the rebound weighting, which gives each country equal weight within each group before adjusting the comparison years to match the pause group. It excludes no country for missing income. The joint archive has three school levels. Tertiary is outside this comparison.

## What changed on the same dates?

| Upper-secondary comparison | February pauses | November pauses | February growth frequency | November growth frequency | February mean log growth | November mean log growth |
|---|---:|---:|---:|---:|---:|---:|
| All available histories | 197 | 216 | 63.52% | 62.04% | +5.89 | +5.39 |
| Both releases have support | 188 | 191 | 63.75% | 62.22% | +5.98 | +5.86 |
| Same classification in both | 181 | 181 | 63.37% | 62.33% | +6.07 | +5.99 |
| February membership with all four dates present in both | 193 | 193 | 63.49% | 62.46% | +5.90 | +5.82 |

The final row keeps the February labels even when the November age structure changes. Among those 193 pauses, 192 retain the same sign of growth. In the British Virgin Islands the 2013 count was revised from 713 to 655, equal to the 2010 count. This one revision accounts for the one-point fall in the common sample. The two releases show different endpoint counts in 14 of the 181 common pauses and different age populations in 19. Most count differences are small.

Of 35 new pauses, 24 lacked four dates in February, six had a decline beyond three points, two had too little prior growth, two were previously further rises and one lacked a stable structure. Sixteen February pauses leave the sample. Four lose a date, five fail the structure check, six become further rises and one fails the first growth threshold. Of 353 February further rises, 346 retain their classification. The remaining seven include two that become pauses.

Mozambique's 2012–15 gain remains +70.73 log points. New data also give pauses in 2016 and 2018. In the revised series, pupils rose from 225,835 in 2016 to 405,202 in 2017 and fell to 313,983 in 2018. Those changes warrant checking the source coverage. Excluding the nine November pauses with an observed one-year multiplicative change exceeding 25% in either direction leaves 207 pauses in 98 countries, 60.44% adding pupils and +3.94 log points. The comparable February figures are 190 pauses, 61.56% and +3.95. The rule retains a date with no observed adjacent pair, Panama 2017, because the endpoint change is observed. Removing one country at a time moves the November frequency between 61.67% and 62.65%.

## Why the comparisons differ

The original did-dec31 approach requires income at t−3 and gives every control in a given year equal weight. It gives 63.27% growth after upper-secondary pauses and 60.92% after further rises in November, compared with 63.80% and 63.41% in February. On the same income-complete sample, changing only the weights for the further-rise dates moves the November comparison frequency from 54.21% to 60.92%. Indonesia, Costa Rica, Mexico and India contribute 13, 11, 12 and 10 further-rise dates respectively. They receive more weight when the comparison assigns equal weight to all dates in a year. Under both approaches the pause frequency is close to 63%, while the difference between groups depends on the comparison weights.

## Replaying the annual simulations

I reran the original upper-secondary simulator with the November panel, the original seeds and 2,000 draws for each model. I also compared the revised statistics with the stored February draws. The latter comparison holds the original support fixed. The new simulations re-estimate the parameters on the revised annual series and reselect pauses on each simulated path.

| Training and test dates | Observed growth | Model | Mean simulated growth | Draws at least as high as observed |
|---|---:|---|---:|---:|
| Full | 62.04% | Serial | 54.77% | 3.3% |
| Full | 62.04% | Extra reporting noise | 58.79% | 18.3% |
| Full | 62.04% | Resampled innovations | 54.65% | 3.0% |
| Through 2006, test 2012–19 | 63.73% | Serial | 51.19% | 0.7% |
| Through 2006, test 2012–19 | 63.73% | Extra reporting noise | 54.76% | 2.6% |
| Through 2006, test 2012–19 | 63.73% | Resampled innovations | 53.69% | 3.0% |

The strict comparison has 111 pauses in 68 countries. The observed differences between the pause and further-rise frequencies were less unusual. The serial simulations reached the observed difference in 27% of full-history draws and 13% of the later tests. The revised observations are not independent replications of the original histories.

## Empirical check using observed growth

I estimated a logistic probability of adding pupils over three years using actual histories in other countries, omitting pauses from training. Each country's contribution is constant regardless of its number of windows. The inputs are the gross ratio with breaks at 50%, 80% and 100%, the preceding change or changes, income and growth in the age group. The model uses a small ridge penalty. The past-age version uses only information through t. A second version conditions on observed age growth through t+3, as the simulation does.

| Training and test dates | Observed after pause | Predicted after pause | Observed after further rise | Predicted after further rise | Excess difference |
|---|---:|---:|---:|---:|---:|
| All dates, hold out country | 62.04% | 63.08% | 52.67% | 56.15% | +2.44 pp |
| Through 2006, test 2012–19 | 63.73% | 72.40% | 48.33% | 58.85% | +1.84 pp |
| Through 2014, test 2015–19 | 63.99% | 55.28% | 50.10% | 40.21% | −1.18 pp |

The table uses past age growth and the calendar-balanced comparison weights. The intervals for the excess differences span zero in all three comparisons. The first is −6.99 to +11.86 points and the second −11.31 to +15.00. The early training period uses one prior change because six years of prior data are unavailable. It includes 251 windows across 117 countries. The earlier test overpredicts both groups, while the later test underpredicts both. Conditioning on future age growth predicts 62.68% for the full set of pauses. The three-year models are a different empirical benchmark. They condition on the observed starting point and prior changes rather than simulating the path to that point.

## Reproduction

Run from research/MASSMECH with pandas, NumPy and SciPy. The joint and rebound directories must be alongside vintages. The replay script reads the original simulator, substitutes the revised data and restricts output to the main sample. It saves the adapted script and the new draws locally.

    python council-dec31/vintages/compare.py
    python council-dec31/rebound/simulate.py --stage upper
    python council-dec31/rebound/simulate.py --stage upper --cut 2006
    python council-dec31/vintages/replay.py
    python council-dec31/vintages/validation.py

The diagnostic files are windows.csv.gz, classification.csv, upper_changes.csv, decomposition.csv, sensitivities.csv and control_weights.csv. Simulation summaries are in simulation.csv. The country-level prediction diagnostics are in validation_cases.csv, validation.csv and validation_contrasts.csv. PLAN.md records the design. The two training dates, the empirical model form and the group-specific checks were chosen for this follow-up.
