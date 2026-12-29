# What the two comparisons measure

In Bangladesh, upper secondary completion in the two poorest quintiles rose from 1.06% to 12.21% between 2004 and 2022. In the two richest it rose from 16.95% to 42.10%. The difference widened by 14.01 percentage points. At the outset the odds of completing upper secondary in the richer group were 19 times those in the poorer group. By 2022 the ratio had fallen to 5.23.

## Checking the scale and dates

Each group rate in the WIDE comparison is the simple mean of two published quintile rates. Let T and B denote the richer and poorer rates as proportions. The point gap is 100(T − B). At either date the log of the odds ratio is D = log(T/B) + log((1 − B)/(1 − T)).

At upper secondary the first term fell in 27 of 32 comparisons and the second rose in 29. Of the 26 countries where the point gap widened and both ratios were finite, 19 saw D fall. The relative gains in completion among poorer people could be considerable even when richer people gained more percentage points.

At upper secondary, D fell in 24 of 32 countries. Requiring all four group rates at the two dates to fall between 5% and 95% retained nine countries, with declines in four. Changing the scale while retaining the 32 countries also mattered. Transforming the same rates to standard normal quantiles before taking the difference gave 16 declines. In the 21 countries with a comparable later starting date, 16 declines over the original interval became 14 from the second eligible survey to the last. The later comparison also shortens the observation period.

One upper secondary and ten higher education comparisons had a reported zero for the poorer group at the start. Cross multiplication gives a decline in each case if the reported rates are taken literally. A survey zero cannot establish that no one in that population had attained the level. Counting these directions as unknown gives 24–25 declines out of 33 at upper secondary and 16–26 at higher education.

## Checking conditional progression

For each group in a household member survey, p is the fraction reaching the earlier level. Among those adults, q is the fraction reaching the next. The fraction reaching the next level among all adults is y = p q. Take G to mean the difference between groups, M the simple mean of groups and Δ the change between dates. Expanding the products gives two exact identities.

    Gy = Gp Mq + Gq Mp
    ΔGy = mean(Mq) ΔGp + mean(Gp) ΔMq + mean(Mp) ΔGq + mean(Gq) ΔMp

Here mean() takes the average across dates. Terms one and four together give the contribution from changing attainment at the earlier level. Terms two and three give the contribution from changing conditional progression. Calculating the two contributions with the earlier level changed first or last preserved both signs in all 16 comparisons.

In the Philippines at ages 25–34, the 1993–2022 contribution of conditional progression to the widening gap in reaching higher education was 7.16 points. Of these, 4.29 points came from an increase in average progression in a population where the richer group already completed secondary school more often. The estimated contribution from a growing disparity in progression was 2.87 points, with a simultaneous interval from −3.59 to 9.33. As more people complete secondary school, the composition of the group eligible for this comparison changes. Repeated cross-sections cannot establish who faced a new barrier.

## Reproduction and references

Run `python3 qc/qc.py` from the release directory in the repository. To use a different location, pass the folder containing the prior `dhs-wealth-transitions` and `dhs-saturation` releases as the first argument. The script uses only aggregate tables. It verifies input hashes, reconstructs the 99 WIDE changes using exact rational cross-products, counts binomial sign probabilities and checks the three-test Holm adjustment, later windows, scale checks and 14 country resampling summaries. The draws vary the mix of countries and give no survey sampling errors.

For the household survey comparison the script checks all 28 published covariance matrices against the earlier gap standard errors. Each contribution is linear in any one proportion with the rest fixed, up to a constant. Evaluating it at one and zero and subtracting gives its partial derivative exactly. These evaluations serve only to calculate derivatives. The check reproduced all 144 estimates, their standard errors, the Holm adjustment and the simultaneous intervals. Uncertainty remains conditional on the supplied covariance matrices and independence of survey rounds.

Hernán and Robins, [*Causal Inference: What If*](https://miguelhernan.org/whatifbook), §§1.3 and 8.1, discuss differences, ratios and selection. I use those distinctions here for descriptive comparisons. Thulin, [*Modern Statistics with R*](https://modernstatisticswithr.com/basicstatistics.html), §3.7.1, discusses Holm adjustment. The comparisons across defensible choices follow the descriptive step in Simonsohn, Simmons and Nelson’s [*Specification curve analysis*](https://doi.org/10.1038/s41562-020-0912-z). The product identities follow directly from the definitions above.
