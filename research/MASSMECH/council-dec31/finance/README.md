# Education payroll and teacher stocks during tax declines

In 47 of the 80 primary-school episodes in which teacher numbers were already rising before tax receipts fell, the stock grew again in the year of the fall and in the following year. In stable tax years the equivalent count was 23 of 59. The main finding is the frequency of continued expansion. The controlled comparison gives little precision on whether a fall changes the pace of that expansion.

## What was already known

The government persistence analysis followed national education totals through prolonged tax declines. The fifteen-test study included education budgets and teachers, and the council's growth analysis traced the funding of spending rises. Here we follow a wage bill and the remainder of the same education budget through a one-year tax decline, using health wages as a comparison. A separate, larger sample tests quantities directly.

## Education accounts

Among 33 tax declines in 23 systems, real education wage spending per resident rose in 19 cases, and real total wages rose in 22. There were 27 and 29 such rises, respectively, in 43 stable years in 19 systems. Wages per resident exceeded the initial level both during and after the fall in 14 of 33 cases, against 22 of 43. In five falls the wage share rose even as real wages per resident fell.

Averaging within each country first, tax receipts per resident fell by 15.45 log points in the decline group and rose by 0.16 in the stable group. Total public spending per resident rose by 3.66 and 3.52, respectively. The tax contraction seldom amounted to a comparably deep average contraction of the spending envelope. Education wages per resident grew by 1.40 and 0.85, respectively. Other education spending per resident fell by 7.22 in the decline group and rose by 3.30 in stable years.

With common calendar years and country weights, the difference in wage growth during the fall was +3.02 log points (95% interval −9.96 to +16.01). The difference in wage growth relative to nonwage education spending was +13.33 (−4.15 to +30.81). Subtracting the prior year's gap gives +11.51 (−16.58 to +39.59). Relative to health wages the contemporaneous gap was +3.19 (−27.79 to +34.16). The two-year difference in other education spending was −27.12 (−53.06 to −1.18) before correction. The joint correction leaves no statistically clear result.

The matched check retains 18 falls in 17 countries with eight distinct controls. The estimated wage advantage over other spending is larger in these pairs, but repeated controls limit the information in the comparison. Only eight countries with tax falls have complete overlapping primary teacher data in the EFW sample, so the quantity check uses national series separately.

## Teacher stocks

| Level | Tax falls with growth | Stable years with growth | Adjusted two-year difference in log points (95% interval) |
|---|---:|---:|---:|
| Primary | 73/124 | 60/99 | +1.30 (−2.15 to +4.75) |
| Lower secondary | 25/43 | 19/32 | −4.97 (−12.31 to +2.36) |
| Upper secondary | 23/37 | 28/35 | +0.64 (−3.88 to +5.15) |

The comparison uses the two-year change from the last pre-event year through the next year. At primary, the unadjusted difference of +3.38 log points (0.03 to 6.74) falls to +1.30 with prior controls and +0.25 (−3.89 to +4.39) with country and year effects. Screening out implausible pupil–teacher ratios gives +1.42 (−1.91 to +4.74). Among the 80 primary declines following teacher growth, 52 had growth during the decline. Among the 59 stable episodes following growth, 39 did. More of the difference in three-year persistence comes from the following year.

These counts are national stocks across providers. They cannot identify public appointments, replacement hiring or salary changes. The payroll series covers education workers more broadly and may have a different reporting perimeter from the WDI tax series. A tax fall can accompany borrowing, grants or other financing. The tests do not establish the reason staffing continued.

## Reproduction

The archived EFW 2024 ZIP is identified by its checksum in coverage.py. The default path points to the local source archive. Supply its location explicitly as the second argument if needed. The files under the MASSMECH root are council-dec30/growth/input.csv, did-fifteen/national.csv.gz, and did-economy/structure.csv. Run from this directory with pandas, numpy and R clubSandwich installed.

```sh
python3 coverage.py /path/to/MASSMECH /path/to/efw.zip > coverage.txt
Rscript finance.R
Rscript teacher.R /path/to/MASSMECH
```

The original protocols are PLAN.md and teacher-plan.md. The extra check appears in reporting-plan.md. The original hashes are in design.sha256 and teacher-design.sha256. The wage script was amended to omit a year dummy when only one year was available in the descriptive secondary overlap. The teacher script was extended for the reporting check. The final script hashes appear in implementation.sha256.

The two sets of estimates are estimates.csv and teacher-estimates.csv. The annual inputs and analytic windows are national aggregates. Each sample uses a fall exceeding five log points in estimated real tax receipts per resident and a stable comparison within two log points either way, unless a sensitivity specifies otherwise. A window spans five consecutive years. The controls, levels, intervals and support are documented in the protocols and support tables. There are 265 wage-family and 570 teacher-family p-values. Holm adjustment across all 835 leaves none below .05. The joint correction is in the teacher table. For the wage table it can be calculated by applying Holm to the concatenated p-values from both tables, excluding missing values.
