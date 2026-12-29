# When foreign funding fell, did education need a larger share of the budget?

Public education spending rose in both Bhutan and The Gambia as the recorded foreign contribution fell. In Bhutan the rest of the public budget grew enough to cover the loss at education’s previous share. In The Gambia the same calculation leaves a shortfall.

| Change over three years, as a percentage of initial education spending | Bhutan, 2017–20 | The Gambia, 2015–18 |
|---|---:|---:|
| Change in recorded foreign funding for education | −13.07 | −11.77 |
| Growth of the remaining budget at education’s starting share | +17.76 | +4.43 |
| **Change at that share** | **+4.68** | **−7.34** |
| What the change of share added | +4.19 | +18.20 |
| **Actual change in real education spending** | **+8.87** | **+10.86** |

Both governments spent a larger share of the remaining budget on education. The share rose from 21.24% to 22.18% in Bhutan and from 12.30% to 14.72% in The Gambia. The two examples show why it matters to ask what the government could have maintained at its earlier allocation. Figures are rounded after calculation.

## How often did the earlier allocation suffice?

The [earlier analysis](../growth/README.md) found 164 three-year periods when recorded foreign spending on education fell. In 116 of those periods, other funds more than covered the loss. **In 103 of the 116, education spending could have grown at its initial share of the remaining public budget.** In the other 13 periods, spread across 11 systems, education needed a larger share to avoid a cut at the observed budget size.

| When foreign funding for education fell | Spending rises at initial share | Spending falls at initial share | Total |
|---|---:|---:|---:|
| Actual education spending rose | 103 | 13 | 116 |
| Actual education spending fell | 20 | 28 | 48 |
| Total | 123 | 41 | 164 |

Of the 103 periods with room for growth at the old share, education gained share in 47 and lost share in 56. In 20 other periods, spending fell despite room for growth. Looking in the reverse direction, foreign funding rose in 147 periods. Total education spending fell in 29 of them. In 17 of these 29, holding the old allocation would have given a gain. Another 36 of the 347 periods had no material change in recorded foreign financing under the rounding rule.

The arithmetic cannot identify a deliberate response. If an accountant moved an expense from a foreign category to an unspecified source, education’s share of remaining funds could rise with no change in what the government bought. In the 13 cases of a shortfall at the old share, education also gained share of **all** public spending in 11. It lost share on this second measure in Afghanistan in 2013–16 and Mauritania in 2014–17.

## What changes the count?

The 116 periods come from 38 systems. Giving each equal weight, education needed a larger share in an average of 13.1% of its qualifying periods. The middle 95% of whole-system resamples ranged from 6.1% to 21.3%. Omitting one system at a time gave 10.7% to 13.4%. The intervals describe variation across these reporting systems. Several periods in the same country share years, and international shocks could affect many systems at once.

| Sample with falling foreign funds and rising education expenditure | Periods | Shortfalls at initial share |
|---|---:|---:|
| All, World Bank GDP deflator | 116 | 13 |
| No change in subnational reporting and no small denominator | 113 | 13 |
| Ended before 2020 | 86 | 13 |
| Foreign decline at least 1% of initial education spending | 59 | 9 |
| Earliest periods without shared years | 33 | 3 |
| Both price series available, World Bank deflator | 107 | 12 |
| Same 326 candidate periods, IMF deflator | 106 | 13 |

The last two rows differ because the choice of price index changes which periods qualify. We also held education spending in proportion to spending on all other purposes, after removing the recorded foreign component from each. This yielded 16 shortfalls among the same 116. Lesotho in 2018–21 illustrates how close the calculation can be. At the initial share, spending could have risen by 0.007%. Using spending on other purposes gives a fall of 0.55%. The two calculations rely on the same accounts.

## Sources and reproduction

The [Education Finance Watch 2024 database](https://www.worldbank.org/en/topic/education/publication/education-finance-watch) supplies expenditure recorded in public accounts. The [input audit](../growth/METHODS.md) explains inclusion, deflators and fiscal coverage. After subtracting the amounts explicitly recorded as foreign, the balance may still contain unclassified funding. Projects paid for outside the budget can be absent. We cannot infer who first sought the money, when a government committed it, how the authorities would have reacted to a different grant or which school level benefited.

The [plan](PLAN.md) gives both identities. In the [period records](periods.csv), T is total education spending, F its recorded foreign component, G all public expenditure and H its recorded foreign component. E and B are T minus F and G minus H. The initial fraction E/B multiplied by the change in B gives the amount attributed to the size of that budget. The change in the fraction multiplied by ending B gives the share component. The second calculation uses the ratio E/(B−E) at the start. Columns ending in pp are changes per 100 units of initial education spending. Signs treat changes smaller than one part per million of that spending as ties.

The [eligibility ledger](coverage.csv), [all directions](summary.csv), [comparisons within each cell](compared.csv), [system counts](system_counts.csv), [resampling results](weighted.csv) and [price changes](prices.csv) retain the additional checks. Keep the neighbouring growth folder. Run `python3 -B decompose.py >results.txt` and `python3 -B check.py >check.txt` here using Python 3.10 or later and NumPy 1.24.3. Both programs check the earlier results before computing the new comparisons. The [second calculation](check.txt) uses an independent implementation.
