# Measuring the foreign contribution to spending growth

I fixed the [plan](PLAN.md) after the cross-sectional audit and before measuring growth. The Atlas Bridge record is c7fe5ac3-d0f5-4c13-bf4a-49a20130d965. The study uses revised annual aggregates. None of the source tables records a set of independently assigned funding offers, so the proposed causal comparison was unavailable.

## Coverage and prices

The [EFW 2024 archive](https://world-education-blog.org/wp-content/uploads/2024/10/EFW2024_Data_1021.zip) contains the full Stata file, metadata and compilation scripts. I used the same annual [checks](../first-round/accounts/PLAN.md) on total, education, foreign and remaining expenditure as in the earlier account comparison. Of 524 observations in 52 systems, 14 came from São Tomé and Príncipe. I excluded them because the authors identify a possible scaling problem in the second numbered compilation script. I required all four annual records from the first date through the last. The [coverage file](results/coverage.csv) shows gaps for each possible three- or nine-year span in these 52 systems. The earlier [audit](../first-round/accounts/audit.csv) includes the systems with no qualifying year.

I divided all spending in current local currency by the same positive GDP deflator and multiplied by 100. For the primary series I used deflator_wdi, for the implicit series 100 times current over constant local GDP, and for the WEO series NGDP_D. All three come from the same EFW release. The IMF series is missing for 23 of the 510 retained observations. The weo_common rows restrict all prices to periods with complete WEO data before applying the growth threshold. Tunisia's 2009–12 education expenditure grew by 8.20% under the primary measure and 2.61% under the implicit one. The threshold can change eligibility. A higher wage bill can represent more teachers or higher real pay.

In the [annual checks](results/annual_checks.csv), total expenditure relative to GDP never more than doubled or fell by over half between adjacent eligible years. The all and primary rows therefore coincide. Available exchange rates stayed within the same bounds, with the 2022 rate for Mauritania missing. The presence of a separate subnational education amount changed in Costa Rica and Georgia in 2015, the Dominican Republic and Timor-Leste in 2017. These checks cannot establish constant government coverage or verify every currency convention. Only the planned budget-to-GDP rule determined exclusions.

## Computation

In [windows](results/windows.csv) T is total spending within the indicated budget, F is the recorded foreign component, and R is the remainder. The suffixes 0 and 1 denote the two endpoints. Changes in all three amounts use starting T as their denominator. The foreign share of growth uses the rise in T as its denominator and is shown only for periods reaching at least the lowest threshold of 1%. Do not add local amounts across systems. Changes smaller than one millionth of initial T count as zero for direction and offset categories. When F falls, same_or_flat means R also fell or held steady. A more_than_full response then means R rose by more than F fell.

[Components](results/components.csv) averages the country means. Each median summarises country medians separately, so only the means add up. [Growth shares](results/growth_shares.csv) gives the distribution of country medians after selecting growth of at least 5%, 1% or 10%. Negative and over100 count individual periods. Columns starting with systems count countries. Minimum refers to qualifying periods per system. The median education contribution remained zero with at least two periods, with disjoint periods and before 2020. For all government spending it was zero with at least two periods, 0.88% for disjoint periods and 6.21% before 2020.

I used three adjacent three-year periods in each [history](results/sequences.csv). Changes in each funding source use total spending at the start of the middle period as their common denominator. I averaged each change within systems on exactly the same dates, then calculated Pearson correlations across systems. I repeated the comparison with the two funding sources reversed. The disjoint check starts at each system's earliest eligible date and allows a shared endpoint. It uses three-year spans before selecting growth thresholds and nine-year spans after checking school coverage. The pre2020 check requires the final date to precede 2020.

The [school series](../../trajectories/METHODS.md) come from the February 2026 UIS OPRI archive. The [changes](results/school_changes.csv) use 100 times the natural log of the final count divided by the starting count for pupils, teaching staff and the population of official age. I retained source flags, left gaps unfilled and measured gross enrolment changes in percentage points. The level comparison requires all four endpoints for each measure. Four_levels requires that measure at every level. Joint requires every measure at every level. Annual also requires intermediate school observations for that measure at the indicated level. The fiscal histories always require all ten annual accounts.

| Level | Systems with pupils | Staff | Age population | Gross ratio |
|---|---:|---:|---:|---:|
| Primary | 22 | 18 | 28 | 22 |
| Lower secondary | 19 | 8 | 28 | 19 |
| Upper secondary | 14 | 8 | 28 | 14 |
| Tertiary | 10 | 4 | 28 | 10 |
| Same dates at all four levels | 8 | 2 | 28 | 8 |

All intervals use the 2.5th and 97.5th percentiles of 10,000 resamples of entire systems, seed 3012030. Correlation differences use paired draws of the same systems. Undefined draws are omitted and the retained counts are shown. Below 12 systems I flag the sample as small and omit intervals. With just two systems a nonconstant pair necessarily has correlation +1 or −1. The intervals describe sensitivity to the systems represented. They leave shared shocks, selected reporting and the number of comparisons unresolved.

## Reproduction

I used Python 3.10.2, pandas 2.3.3 and NumPy 1.24.3. From this directory in the repository, run `python3 -B verify.py --replay`. The code checks source hashes and uses one numerical thread. For a panel outside the default location at `../../trajectories/data/panel.csv.gz`, supply its path with `--panel`.

This checks the accounting identities, category counts, country medians and intervals, 36 timing comparisons and a paired interval separately from the main calculation. It rebuilds all ten results tables in a temporary directory and compares the bytes. Add --zip /path/to/EFW2024_Data_1021.zip to verify [input.csv](input.csv) against the original download. The extracts use the 217 economy codes in the trajectories panel. Where available, the code also checks the fiscal inputs against the earlier audit. To rebuild the extract and replace the result tables explicitly, run the following.

```sh
python3 -B prepare.py --zip /path/to/EFW2024_Data_1021.zip
python3 -B ordering.py
```
