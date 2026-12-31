# How much of education payroll persistence comes from the public budget?

When tax receipts fell, the public budget often kept growing. When the budget itself fell, education wages usually took a larger share. These two facts explain why the payroll can survive a revenue loss without growing in every episode.

This analysis expands the previous wage test to all accounts with the required payroll and sector data. The previous analysis required reporting on the source of funds. We can observe how wages move even when the foreign share is missing. The new results cover 856 annual changes in the 2009–22 Education Finance Watch BOOST ledgers. There were 111 tax declines with two consecutive years of reporting for both payrolls and the wider budget.

## A tax decline can coincide with a bigger budget

| Change in spending per resident during a tax fall | Episodes | Real education wages per resident rose | Real health wages per resident rose | Education wage share rose |
|---|---:|---:|---:|---:|
| Fell by more than five log points | 29 | 11 | 8 | 21 |
| Fell mildly | 12 | 4 | 7 | 8 |
| Within two log points of unchanged | 16 | 9 | 8 | 10 |
| Rose by more than two log points | 54 | 35 | 43 | 13 |
| All | 111 | 59 | 66 | 52 |

Of the 59 tax declines in which education wages rose, 35 came during an expansion of public spending. In 23, payroll rose despite its share of spending holding steady or falling. Across the 29 episodes in which tax receipts and the budget both fell sharply, the education wage share rose in 21 and real wages per resident rose in 11. The share rose without a corresponding increase in education payroll in ten.

After averaging within each country, the median change in education wages per resident across the 22 countries with double cuts was −4.25 log points. The corresponding median for health wages was −8.09. The mean for education was +7.47, but it fell to −4.24 without Mongolia, where reported education wages jumped from 0.48% to about 6.56% of the total budget during 2016. The IMF expenditure series did not show a matching government contraction there. The 22 episodes with a contraction under both spending definitions had an average education wage decline of 1.63 log points and a median decline of 5.02.

For the double cuts the unweighted mean across countries of the contribution to real budget growth was −0.06 percentage points for education wages, −1.14 for other education spending, −0.19 for health wages, −0.76 for other health spending and −11.85 for the rest of government. The contributions are percentage changes relative to the initial total budget. They sum to −14.00%, allowing for rounding. Large movements in individual wage categories can be important to payroll while contributing little to overall spending.

## Did education wages hold up particularly well?

On a common five-year sample with annual overlap and checks for extreme changes in the accounts, education wage spending per resident rose in 50 of 94 cuts and 54 of 93 stable years. Its budget share rose in 80 of 94 cuts and 49 of 93 stable years. Wage growth exceeded growth in the remainder outside education and health in 79 and 50 cases respectively.

The table shows the difference between the cut and stable groups in the gap between education wage growth and growth in the rest of government outside education and health. Each annual comparison uses the same countries, dates and weights for all outcomes. The three definitions of the spending shock give different samples. Intervals are pointwise 95% intervals, with inference clustered by country.

| Spending measure used to define cuts | Earlier year | Year just before | Year of cut | Following year | Holm p during cut |
|---|---:|---:|---:|---:|---:|
| BOOST | −1.94 | −0.08 | +15.93 [9.73, 22.13] | −0.34 | .003 |
| BOOST and IMF agree | +7.54 | −1.73 | +17.51 [10.62, 24.40] | +0.84 | .009 |
| IMF alone | +2.46 | +3.51 | +8.86 [2.73, 14.99] | −0.77 | 1.000 |
| BOOST excluding education wages | −2.14 | −1.57 | +17.19 [11.22, 23.15] | +2.23 | .00035 |

The education wage share rose 1.45 points more in cuts defined using the budget outside education wages than in stable years. This was 1.80 points more than the previous year's gap, with an adjusted p-value of .013. The year-of-cut difference in wage growth relative to health was +6.99 log points, against +6.46 the year before. Neither measure establishes an advantage over health wages after correction. The gap against the rest of the government also lacks a clear prior-adjusted result after correction. Stable or growing real education payroll is quite consistent with a declining total budget when the cuts are elsewhere.

These are accounting comparisons. A decline in spending can originate in the remainder outside education and health, so a larger budget share by itself says little about what an education ministry did. The alternative definition excluding education wages reduces the mechanical link to the outcome. It still cannot distinguish protected wages from cuts to unrelated programmes. Payroll records cover education workers, and the figures do not isolate teacher appointments.

## Household payments

The separate OECD direct-payment accounts produced 116 three-year intervals across 23 systems with the necessary tax data and full sector coverage. Nine tax declines occurred in six systems. Governments paid more per resident in seven of nine primary intervals, four secondary and seven tertiary. Households covered none of the two primary or five secondary cuts. They covered one of two tertiary cuts. There are too few cuts to compare mechanisms. A household payment may include a government transfer, so these amounts do not identify the original payer.

## Methods and reproduction

See PLAN.md for the initial design and review.md for the post-result checks. The full file comes from [Education Finance Watch 2024](https://world-education-blog.org/wp-content/uploads/2024/10/EFW2024_Data_1021.zip). The SHA-256 is checked by prepare.py. The data from MASSMECH are did-fifteen/national.csv.gz, council-dec30/growth/input.csv and spending-offsets/accounts/oecd_panel.csv. Run the scripts from this directory with pandas, numpy, R and clubSandwich.

```sh
python3 prepare.py /path/to/MASSMECH /path/to/efw.zip > coverage.txt
Rscript smoothing.R
python3 households.py /path/to/MASSMECH
Rscript review.R > review.log
python3 audit.py
```

The first run flagged a precision inconsistency in the two equivalent budget formulas. The final implementation computes log spending for every component in R, including the total. The only change to the original design hash was this arithmetic correction. The initial and final hashes are in design.sha256 and implementation.sha256. The independent Python audit verifies all 856 main observations, country weights and ten headline estimates.

The files accounts.csv, checks.csv and trajectories.csv summarize the accounting groups. The original 122 tests appear in estimates.csv. Their jointly corrected results are in joint.csv. review.csv contains the sensitivity checks. There were 542 tests in total, of which 19 passed joint Holm adjustment. They are related specifications of the same associations. review-counts.csv provides the raw counts for the five-year samples. The codes ew, hw, eo, ho and other denote education wages, health wages, other education spending, other health spending and the rest of government. The earlier-year column compares the change between three and two years before the focal year. The next column is the change between two years before and the year immediately preceding the cut. Each sample uses one unit of weight per system across all windows, calendar-year effects and country-clustered CR2 intervals. The methods distinguish changes in real amounts, growth relative to another budget category, and changes in share.
