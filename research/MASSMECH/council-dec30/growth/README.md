# How much of the increase in public spending came from abroad?

Between 2009 and 2022, governments in 46 systems increased education spending by at least 5% in real terms over 214 three-year periods. Foreign funding rose in 94 of these periods, fell in 96 and remained unchanged in 24. I divided the change in foreign funding by the increase in spending, took the median for each system and then the median across systems. In 20 systems the median contribution was negative, in 22 it was positive and in four it was zero.

| Spending that rose by at least 5% | Systems | Periods | Median foreign contribution to the increase | Middle half of systems | 95% bootstrap interval for the median |
|---|---:|---:|---:|---:|---:|
| Education | 46 | 214 | 0.00% | −2.46% to 7.10% | −0.50% to 1.12% |
| All government | 47 | 243 | 0.87% | −5.48% to 14.93% | −1.00% to 8.57% |

[Guinea-Bissau](results/windows.csv) experienced both extremes in six years. From 2010 to 2013 real public spending on education rose by 41.15%, with foreign funding adding 41.82 percentage points and the remaining funds falling by 0.66 points. Over the following three years spending rose a further 10.12%. This time foreign funding fell by 25.48 points and the rest rose by 35.60 points. Each comparison uses the education budget at the beginning of its own period.

Across all 347 periods in 48 systems, including 87 in which education spending fell, real education spending grew by an [average](results/components.csv) of 14.59% over three years. Foreign funding accounted for 0.60 percentage points and other recorded funding for 14.00, after rounding. Each system has equal weight. The corresponding figures for government as a whole were 15.87%, 1.23 and 14.65 points.

## Did governments spend less of their other funds?

Foreign education spending rose in [147 periods](results/offsets.csv). Other spending rose or held steady in 109, fell by less than the increase in nine and fell by more in 29. When foreign spending fell, other spending more than made up the difference in 116 of 164 periods. A government might have redirected funds after receiving a grant. A donor might equally have responded to a cut already under way.

For the 29 systems with ten consecutive years of accounts I compared changes in foreign education funding in the middle three years with changes in the remaining funds in the preceding and following three years. The correlations were −0.08 before and −0.27 after. The interval for the difference ran from −0.62 to 0.50. Keeping one history per system gave correlations of −0.03 and −0.01.

In 22 systems the correlation between changes in foreign education funding and changes in the primary gross enrolment ratio went from −0.38 before to 0.41 after. The ratio actually fell by an average of 1.32 percentage points before and 3.31 points after. The interval for the difference in correlations included zero when I kept one history per system or ended the comparison before 2020. For pupil numbers the correlations were −0.26 and 0.10.

Only eight systems reported pupil numbers across all four levels on the same dates. Two reported teaching staff across all four. The [timing comparisons](results/timing.csv) cannot tell us which schools received the money.

The [public accounts](../first-round/accounts/README.md) come from [Education Finance Watch 2024](https://world-education-blog.org/wp-content/uploads/2024/10/EFW2024_Data_1021.zip). [BOOST](https://www.worldbank.org/en/programs/boost-portal/about-boost) records can include foreign borrowing and omit projects paid for outside the budget. A recorded zero may reflect a reporting convention. Even a complete record of payments would leave open what a ministry would have spent without them.

[Plan](PLAN.md) · [Sources, coverage, checks and replication](METHODS.md) · [Contributions by system](results/system_shares.csv)
