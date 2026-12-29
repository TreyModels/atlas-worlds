# Comparing the observed reversals with constant odds ratios

In the Multiple Indicator Cluster Surveys (MICS), seven of eleven systems starting below five percent and one of seventeen starting higher saw a wider point gap and a smaller odds ratio. This gives a difference in the frequency of the two changes together of 57.75 percentage points. How often would the difference have been as large had the richer group's odds advantage in each system stayed constant? The observed comparisons were known when I chose the question and the direction of the test. I fixed the simulation plan before drawing any new estimates.

## What is held constant?

The two dates refer to surveys within the same programme. The survey, ages, dates and reported bases stay fixed throughout. In `selection.csv` a date may qualify without entering the comparison. The system may have only one usable survey, or the date may fall between two others. I checked the first and last eligible dates and all four group means per system against the published comparisons in paper 01. The 62 pairs supplied all 496 quintile estimates and bases, with minimum bases of 150 in MICS and 582 in the Demographic and Health Surveys (DHS).

Let P and R denote the unweighted means for the two poorest and two richest quintiles. At each date t I fit P as the inverse logit of a date intercept and R as the inverse logit of the same intercept plus b. Both dates share b within a system. For any given b there is a single intercept that reproduces the survey mean (P + R)/2 when it lies between zero and one. Increasing b raises the fitted R and lowers the fitted P at that mean. I therefore solve for the value of b at which the two fitted R values sum to the two recorded R values. The fitted P values then sum to the recorded P values as well. This gives each of the four group proportions the same weight in fitting the logistic model, consistent with the comparison of standardized rates. The survey mean used here excludes the middle quintile.

Nepal's 2025 MICS supplies no odds information. To preserve the reported zero average, all four probabilities at that date must be zero. Only Nepal's 2010 MICS contributes to b. Niger's 2006 DHS has zero completion in the poorer group and positive completion in the richer group. The fit allows a positive poorer rate there. In the alternative calibration I take b from the first survey alone where possible, retaining the main fit in Niger. The final survey still determines the final average.

For each pair of quintiles I hold the difference between their logits constant at its pooled estimate across dates and solve the same two-rate problem for their fitted group mean. The half-event adjustment in the protocol applies only to this pooled contrast. Recombining the fitted quintiles reproduces the survey means and the finite fitted group log odds ratios with absolute errors below 0.000000001. These restrictions apply to the probabilities used to generate estimates. Individual simulated surveys can depart from them.

## What changes between draws?

Within a scenario each draw gives a complete set of rounded estimates. The independent simulations draw binomial counts directly. The two dependent simulations combine a shared survey normal variate with independent cell normals, with coefficients √0.30 and √0.70, respectively. In the opposing case the richer quintiles take the negative of the shared component. Mapping the resulting normal variates through the normal cumulative distribution and the inverse binomial distribution retains each cell's binomial law. The correlations refer to the underlying normal variables. I have no estimate of these correlations for the surveys.

In the Democratic Republic of the Congo, for instance, the initial poorer rate in MICS was 4.82%. Holding the odds ratio constant and fitting both dates gave 5.68%. With half the reported bases, 10.99% of the simulated estimates for this group fell below five percent. In Belize the corresponding figures were 4.50%, 4.91% and 53.91%. Both the fit and variation around it affect which systems enter each denominator. On average, 9.62 of the 29 MICS systems began below five percent and 9.50 remained there with finite odds at both dates. The higher group averaged 19.38 before and 18.38 after this exclusion. In every panel at least one system remained in each group.

The two quintile estimates in a group enter as integer ten-thousandths, so every group proportion has a common denominator of 20,000. I compare odds ratios by cross multiplication. A tie on either change rules out a reversal. A tie on the difference in reversal frequencies counts toward the upper tail. The latter comparison also uses integer products, allowing the two denominators to change in every draw.

## Reading the simulations

Under the primary assumptions, the difference in reversal frequencies averaged 30.31 percentage points. Of 40,000 panels, 1,388 gave a larger difference than observed and 65 gave exactly the same difference. The resulting share of 3.6325% meets the plan's criterion for an unusual concentration. The share varied from 2.65% to 4.60% across the twenty blocks. For all 40,000 draws the Monte Carlo standard error was 0.094 percentage points and the 95% Wilson interval was 3.45% to 3.82%. The interval measures the precision of the calculation under this model.

| Assumptions | MICS, 29 | MICS outside DHS, 23 | DHS, 33 |
| --- | ---: | ---: | ---: |
| Half bases | 1,453 | 2,222 | 3 |
| Full bases | 947 | 1,686 | 0 |
| Quarter bases | 2,910 | 3,442 | 9 |
| Initial odds ratio, half bases | 1,914 | 1,709 | 3 |
| Shared errors, half bases | 1,749 | 2,465 | 4 |
| Opposing errors, half bases | 1,772 | 2,500 | 1 |

Each entry counts panels out of 40,000 at least matching that sample's own observed difference. Only the first entry has a decision rule. The 23 MICS systems contribute to both MICS columns. A zero count still allows a small positive probability. At a quarter of the reported bases, 7.275% of panels gave at least the observed MICS difference. The assumed size of sampling errors therefore matters to the judgment about how unusual the concentration was. WIDE's published bases cannot resolve that choice. The simulation also leaves out uncertainty in the fitted probabilities, wealth rankings, survey design and coding, including the suspect Nepalese zeros.

## Files and checks

The `pooled` and `first` calibrations in `fit.csv` and `margins.csv` correspond to the two choices of b. The files give probabilities as proportions. In `country.csv`, each probability is unconditional across all panels. For instance, `p_reversal_low` is the probability that a system both starts low and shows a reversal. The `outside` results in `summary.csv` use the MICS draws after removing the six systems also represented in DHS.

In `summary.csv`, `low` and `high` count systems before boundary exclusions, `finite_low` and `finite_high` give the denominators, and `difference` subtracts the high group's reversal frequency from the low group's. Multiply the latter by 100 for percentage points. The 2.5th, 50th and 97.5th percentiles use the empirical inverse distribution. The Monte Carlo standard error of each mean is the sample standard deviation divided by the square root of the number of defined panels. For a tail share p based on N draws the estimated numerical error is the square root of p(1−p)/N. Use the Wilson bounds when the count is zero.

The twenty independent blocks appear in `blocks.csv`. The joint distribution of band sizes and reversal counts in `joint.csv` permits a separate calculation of the tails. Run `python3 verify_main.py` to check those counts using exact fractions, reconcile the country probabilities with the panel means and test rounding, boundary cases and ties. The run followed the frozen plan without deviations.
