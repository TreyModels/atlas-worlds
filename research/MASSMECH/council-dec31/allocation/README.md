# Did lower-secondary graduates lose access to high-skilled work?

In the earlier analysis the share of employed people with lower secondary schooling holding a high-skilled job fell by 3.26 percentage points for every ten-point increase in the share of adults educated beyond lower secondary. The interval was −5.61 to −0.90. This was a comparison of three-year changes in 26 low- and middle-income countries. It could arise even if the relative odds of getting a high-skilled job by education never changed.

I took the education distribution and share of high-skilled positions in the second year of each comparison as given. For each education group I shifted the log odds of holding a high-skilled position by the same amount until the predicted number of people in such positions matched the published total. This leaves the earlier relative odds intact. The comparison uses workers with lower secondary, workers with upper secondary, and all other workers. Education is the highest level completed. The skill category refers to the occupation.

| Change for each ten points of additional schooling spread | Three years | Five years |
|---|---:|---:|
| Observed high-skilled share among lower-secondary workers | −3.26 | −0.71 |
| Expected with only the education mix changing, averaged over both orders | −0.96 | −0.38 |
| Expected with only the share of high-skilled jobs changing, averaged over both orders | −0.48 | +0.50 |
| Total expected at fixed relative odds | −1.44 | +0.13 |
| Observed less expected | −1.82 | −0.84 |

The three-year residual was −1.82 (−3.87 to +0.24). The five-year residual was −0.84 (−1.15 to −0.53). The latter passed the correction across 5,168 tests. There is little evidence of a similar change in the relative position of these two credentials by themselves. Restricting the exercise to lower- and upper-secondary workers gave residuals of −0.12 and −0.16 respectively.

## How much depends on unusual changes?

In Tonga, one survey series recorded a rise in the share of adults educated beyond lower secondary from 20.27% in 2016 to 71.84% in 2021. In the Philippines the corresponding share fell from 65.12% in 2017 to 34.91% in 2022. In Mauritius it rose from 15.26% in 2005 to 45.36% in 2006. The classification continuity check in the earlier study retained all three. Shifts of this size invite a check on comparability. The returns alone do not establish their cause.

Retaining changes of at most ten points both in the exposure and in the individual education shares leaves 137 three-year and 106 five-year comparisons. The residuals become −0.53 (−2.40 to +1.33) and −0.89 (−3.43 to +1.64). Requiring an observation in every intervening year and changes of no more than five points in the recorded education categories in each year leaves estimates of +0.27 and +0.89. Both intervals span zero. The five-year estimate is especially sensitive to the combination of Tonga and Mauritius. Removing both gives −0.74 (−1.54 to +0.06). The ordinary country bootstrap supports a negative residual in the unrestricted sample but leaves the sign uncertain under the tighter screens.

In the 125 three-year comparisons with a rise in the share educated beyond lower secondary, the high-skilled share among workers with lower secondary fell in 74. In 58 of those 74, the number of such workers in high-skilled occupations also fell. In 50, the total number of high-skilled employees and other workers combined rose. These are changes in stocks. A fall can arise when the group shrinks or changes composition. There were 143 three-year periods with adequate age information. In two, the bounds for ages 25–54 imply a decline for every feasible allocation of these workers across age groups. The margins do not reveal the occupation of each worker by age and schooling.

## Replication

Run extract.py, allocation.py, tests.py, audit.py and bootstrap.py from the MASSMECH root with Python, pandas, NumPy, SciPy and statsmodels. The input files are in the local ILOSTAT archive specified by sources.sha256. The original [occupational panels](../../progression-dec30/README.md) supply the age and population measures. The three-group comparisons use both credential groups on the same dates. Combining everyone outside the target group in a single comparison reproduces the earlier slopes and sample counts. In the three-group sample the five-year comparison drops one of the 120 earlier windows. For the estimates at upper secondary the three-group comparison treats lower secondary as the adjacent alternative. Directly summing all higher credentials gives inadequate support because some rare categories are missing. The two-group and adjacent comparisons are distinct.

The employee, informal and formal checks use their own denominators, with the formal count calculated as the difference between the total and informal employment. The common sample is small. For 70 periods in 17 systems at three years the formal residual is −0.03 (bootstrap interval −9.21 to +20.53). The 20,000 country resamples keep each country's observations together. The standard results use the original weights, initial conditions and year trend, with country-clustered uncertainty. The later [audit](audit-plan.md) is exploratory and has its own adjustment. Rate changes, differences in log odds and changes in headcounts are reported in separate units. No result identifies a change in the rules employers use to select applicants.
