# Could a pause be followed by expansion even with no response to the pause?

I simulated annual histories of school enrolment. In each system the rate could increase with a drift that depended on initial participation, income, the size of the generation and the date. A system could grow unusually fast for years. The rate could also change abruptly. There was no rule that a pause would make the system grow afterward.

I selected the same episodes in the artificial histories as in the actual ones. The gross ratio had first to rise by more than three points in three years. The second three years had to show a change within three points of zero. I then counted the systems in which the pupil roll grew over the following three years. I averaged within each system before averaging across systems. The comparison systems had a further rise during the second interval. Each group had the same mix of years. I kept the original candidate dates and the observed school-age populations. The reconstructed dates match all four sets of original episodes.

| Level | Observed growing after a pause | Serial growth model | Model with extra reporting noise | Empirical changes |
|---|---:|---:|---:|---:|
| Primary | 56.5% | 55.9% | 58.0% | 53.5% |
| Lower secondary | 55.2% | 54.8% | 57.6% | 54.6% |
| Upper secondary | 63.5% | 54.4% | 58.4% | 54.7% |
| Tertiary | 63.6% | 62.0% | 69.8% | 67.1% |

The ordinary models reproduce the frequency of continued growth in primary and lower secondary schooling. The upper-secondary difference is worth examining. The model with serial growth produced a rate at least as high as the observed 63.5% in 1.0% of its 2,000 histories. With the additional reporting noise this happened in 8.4%. The annual data gave little reason to estimate a separate reporting error. I therefore used a large assumed one as a sensitivity. Replacing the shared measurement at the end of the pause by another measurement of the same underlying level reduced the average growth frequency by 1.06 points. The common date alone explains little of the difference in this version.

For a separate comparison I used only data through 2006 to estimate the parameters and studied pauses ending in 2012–19. The observed upper-secondary growth frequency was 64.6%. The serial model gave 52.8%, the high-noise model 56.9% and the empirical version 54.7%. Even with the extra noise the observed frequency was reached in only 4.8% of the simulated histories. These probabilities are conditional on the models. They describe how often the simulations reproduced the result. They cannot tell us the probability that a given explanation is true.

## How good is the comparison?

The serial model averaged 193 upper-secondary pauses, close to the actual 197. The average rise before the pause was 8.58 points against 8.77 observed. The model produced a standard deviation of 7.76 points in subsequent growth against 9.66 in the data. With parameters estimated through 2006 the difference was wider still. The model gave 7.08 against 11.41 observed. This matters for the frequency of unusually large movements. The empirical version generates greater dispersion in the full sample and has a different problem. It gives too much weight to very large individual changes. The fitted models cannot rule out some other pattern of continued growth unrelated to the pause.

The [earlier analysis](../../did-dec31/README.md) gave a slightly different frequency because it required income and weighted controls separately for each treated observation. Here I include all candidate dates and use country weights within both groups before standardizing controls to the calendar years of the pauses. The observed upper-secondary difference is 9.75 points under this rule. In the serial model it was 6.09 points. The test of the difference between the groups is distinct from the frequency of growth in the first group.

## Replication

Run simulate.py from the MASSMECH root with Python, NumPy and pandas. Use each of primary, lower, upper and tertiary for the stage. Repeat each with and without the cutoff and run summarize.py last. The annual departures were fitted excluding the target country's fold, using a robust regression and the covariance in annual residuals. The mean residual covariance at lags two through four gives a persistent country component, within a nonnegative range. The excess of this component over the lag-one covariance gives the estimated level error, constrained to be nonnegative. In the high-noise version half of the remaining variance comes from the difference in two level errors. I used independent draws for each system, and the same draws for corresponding terms across the scenarios. The empirical version uses annual residuals drawn with replacement and no separate country component.

    python council-dec31/rebound/simulate.py --stage upper
    python council-dec31/rebound/simulate.py --stage upper --cut 2006
    python council-dec31/rebound/summarize.py

The simple constant-growth case gave too few eligible episodes to compare. The script records the number of simulations with at least ten systems per group. The results tables give means, simulation errors and the central 95% of the simulated distribution. Use paired.csv for the differences between runs with shared and separate measurements. The script regenerates the full draws, which are omitted from the release. The protocol also proposed a model for the net rate. That needs a joint model with selection on gross enrolment. This first study covers the gross rate only. The [net study](../age-benchmark/README.md) makes the comparison directly on observed records.
