# Did households cover cuts in government payments?

The OECD accounts record who paid an education institution. A student can pay a fee with a government grant. The accounts record the student as the direct payer. The UIS accounts offer a second comparison that assigns the grant to its original funder. These are different questions. This folder never combines amounts from the two sources.

## The same systems and dates at every level

I found 73 three-year intervals in 16 systems with direct payments by government and households, plus a reported total from all sources at all three levels. Both endpoints had to meet the reporting criteria. The same 73 intervals enter each row. Real spending per resident comes from constant-price accounts and a common resident population. A cut means a decrease per resident. Each level can have a different set of cuts within those 73 intervals.

| Level | Reported total rose, all 73 | Government cut, intervals (systems) | Household payment flat or down | Replaced part | Replaced all | Reported total rose during a cut | Reported total rose without a cut |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary | 60 | 15 (8) | 6 | 8 | 1 | 3/15 | 57/58 |
| Secondary | 48 | 30 (12) | 15 | 14 | 1 | 5/30 | 43/43 |
| Tertiary | 55 | 30 (10) | 11 | 10 | 9 | 15/30 | 40/43 |

Household payments had to rise by at least as much money as government payments fell to count as full replacement. The government and household subtotal grew in 1, 1 and 9 cut intervals respectively. Overlapping intervals reuse some of the same years. Estonia in 2013–2016 supplies both school-level full replacements. The nine tertiary cases came from Austria (2), France (1), the UK (3) and the US (3). Giving countries equal weight, the average full replacement frequencies among countries with cuts were 12.5%, 4.2% and 24.0%.

A government can spend more money nationally and still spend less per resident. Measuring whole national amounts over the same 73 intervals yielded 16, 24 and 21 cuts. Household payments covered part of the cut in 9, 14 and 5 cases and all of it in 1, 1 and 7. Reported all-source totals rose in 4, 2 and 9 cut intervals.

### Simultaneous cuts

After seeing the separate counts I restricted the comparison to the eight intervals when public spending per resident fell at every level. These came from Luxembourg, Latvia, Slovenia and the United States. Households raised payments in four of eight primary and four of eight secondary comparisons. All eight increases covered only part of the cut. At tertiary level household payments rose in all eight intervals. Six increases covered part and two covered all of the public decrease. Both full replacements occurred in the United States in overlapping intervals, 2008–2011 and 2009–2012. All-source totals rose in one, three and four intervals respectively. Requiring continuous data and no observed accounting failure leaves only the four US intervals. See [simultaneous.csv](simultaneous.csv) and [balanced_dates.csv](balanced_dates.csv).

### Do the reported totals add up?

The [UOE Manual, §§5.3–5.4](https://ec.europa.eu/eurostat/documents/d/education-and-training/uoe-manual-2026-final#page=101) separates direct international payments from transfers to domestic payers. A direct payment to an institution enters once. The private aggregate includes households and other private entities. I compared each reported total with direct government, private and international payments. Of 717 system-level-years with all required entries and normal flags, 401 differed by more than two million constant PPP dollars. The private subtotal differed from households plus other private payments by more than 1.5 million in 5 of 803 checks. The files carry fractional millions despite the zero-decimal display label. The thresholds allow for display rounding. The [independent currency check](../qc/units.csv) found a discrepancy above 1% for 252 of 716 positive complete all-source totals in constant PPP dollars and 249 in current national currency.

The first table excludes reported totals smaller than government plus household payments by over 1.5 million. Some included totals still fail the wider identity. Use reported totals with caution. An unexplained difference is insufficient evidence that another payer made up the shortfall.

* Requiring continuous positive normal-status amounts for both payers and total at every level, with no observed identity failure in any intervening or endpoint year, leaves 37 intervals in nine systems. Government payments fell in 5 primary intervals (2 systems), 16 secondary (7) and 15 tertiary (4). Households covered part of the reduction in 0, 8 and 5 respectively, and all of it in 0, 0 and 6. Reported totals rose in 0, 1 and 10. The six tertiary replacements came from Austria (2), the UK (1) and the US (3).
* Some international or private items were missing in those 37 intervals. A separate check requires both source equations to be observable and pass at all six stage endpoints, plus normal-status government, household and all-source data in intervening years. That leaves 21 intervals in five systems. There were no primary cuts, four secondary cuts and five tertiary cuts. Full replacement occurred once, at tertiary level. This check has too little variation to estimate differences between levels.

A larger public contribution is itself part of a larger total. These comparisons measure how much of a shortfall other payments covered. They cannot show how households would have behaved without the cut.

## The six earlier secondary comparisons

The earlier study identified years when the employee earnings premium narrowed. This table keeps the exact dates after each three-year spell. Only three of the six have both direct payment series for both dates. The OECD and earlier household purchase and government budget series have different scopes. Whether a cut occurred can therefore differ.

| System | Dates | Government change | Household change | All-source change | What the accounts show |
|---|---|---:|---:|---:|---|
| Austria | 2016–2019 | −39.70 | +0.067 | −4.08% | The tiny household increase covers 0.17% of the cut. Its sign is sensitive to display rounding. |
| Estonia | 2013–2016 | −7.04 | +11.70 | +2.00% | Household payments covered the direct public cut. |
| Germany | 2010–2013 | −10.34 | Missing | Missing | The household series is unavailable or combined. |
| Ireland | 2015–2018 | +92.31 | +3.40 | Missing | Both direct payments rose. |
| Iceland | 2008–2011 | Missing | Missing | Missing | In the separate UIS per-student account both sources fell. |
| Lithuania | 2009–2012 | −147.38 | Missing | −22.17% | No initial household amount, so replacement is unknown. |

Government and household changes are constant 2015 PPP dollars per resident. The all-source column uses the OECD total independently of whether household data exist. Slovenia, outside those six cases, shows a secondary subtotal fall of 49.64% in 2009–2012. Primary was bundled elsewhere in 2009 and secondary included other categories in 2010 and 2011. The ledger preserves the endpoint calculation. The continuous three-level check excludes it because a reclassification could explain that apparent cut.

## The wider evidence and reproduction

Across all paired dates, 578 OECD intervals had usable direct payments. Households fully replaced 3 of 46 primary, 3 of 62 secondary and 17 of 75 tertiary cuts per resident. These samples differ by level. In a separate 1,238 paired UIS intervals, initial household funding per student covered the entire drop in initial government funding per student in 14 of 126 primary, 19 of 130 secondary and 26 of 172 tertiary comparisons. There is no all-funder series by level in this UIS release. The [UIS indicator 4.5.4 definition](https://tcg.uis.unesco.org/wp-content/uploads/sites/4/2023/09/metadata-4.5.4.pdf) counts transfers at the original source. I used the [November 2026 UIS SDG release](https://download.uis.unesco.org/bdds/202611/SDG.zip), under [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/). UNESCO UIS does not endorse this analysis.

The [OECD direct expenditure extract](https://sdmx.oecd.org/public/rest/v1/data/OECD.EDU.IMEP,DSD_EAG_UOE_FIN@DF_UOE_FIN_SOURCE,1.0/EXP..ISCED11_1+ISCED11_2_3+ISCED11_5T8.S13+S14+_T+S1D_NON_EDU+S1D_NON_EDU_O+S2.INST_EDU.DIR_EXP+INITIAL.Q.USD_PPP?format=csvfile) returned only direct expenditure, through 2021. See [OECD metadata](https://sdmx.oecd.org/public/rest/v1/dataflow/OECD.EDU.IMEP/DSD_EAG_UOE_FIN@DF_UOE_FIN_SOURCE/1.0?references=all). Keep A (normal), screen for B (break), and exclude W and K combined categories and O and M missing entries. The national amount is the source's millions times one million. Per-resident results use [WDI population](https://data.worldbank.org/indicator/SP.POP.TOTL) from the earlier release. UIS uses its own student denominator. The intersection file reports government percentage changes where all three comparisons are available.

Use Python, pandas and NumPy from this directory. The two input tables and event identifiers are included.

```sh
python3 compare.py
python3 summaries.py
python3 simultaneous.py
```

To regenerate the inputs, use the earlier MASSMECH persistence-hysteresis directory and the archived SDG zip. The supplied OECD archive is a gzip copy of the source CSV. The script checks all vintage hashes.

```sh
gzip -dc oe_data.csv.gz > "$TMPDIR/oe_data.csv"
python3 prepare.py "$PRIOR_RELEASE" "$SDG_ZIP" "$TMPDIR/oe_data.csv"
```

Read [protocol.md](protocol.md) and [oecd_protocol.md](oecd_protocol.md) for the frozen design and [quality_protocol.md](quality_protocol.md) and [simultaneous.md](simultaneous.md) for the later diagnostics. In the CSV files, g, h and z refer to government, household and all-source amounts. Suffixes 0 and 1 mark first and last years. The first letter d denotes the amount of change. The offset is the signed increase in household funding divided by the public loss, with no cap. In summary.csv the sample allfunds_three identifies the first table. The strict_three and complete_three rows give the two different accounting checks. A blank observation never stands for zero.
