# What happened to education spending when tax receipts fell?

Ninety systems had a sustained fall in estimated real tax receipts per resident. We could observe education spending at both ends of the following three years in 27 systems for primary, 26 for secondary and 27 for tertiary education. These are different samples. Five of the 90 episodes ended too recently for three more years of follow-up. Missing spending records account for the rest of the shortfall.

The comparison starts after receipts have stayed low for three years. Spending is government expenditure in constant PPP dollars per resident. A country can keep nearly all its earlier spending even if it stops increasing the amount. The table distinguishes an increase from keeping at least 95% of the amount at the third year.

| Level | Spending rose | Median change | Kept at least 95% | Possible share keeping 95% across all 90 |
|---|---:|---:|---:|---:|
| Primary | 14/27 | +0.16% | 16/27 | 18–88% |
| Secondary | 15/26 | +1.74% | 17/26 | 19–90% |
| Tertiary | 19/27 | +8.94% | 19/27 | 21–91% |
| All levels | 24/36 | +4.52% | 26/36 | 29–89% |

The last column assigns every missing outcome first to a loss greater than 5%, then to retention. The all-level account covers other education too, including provision outside the three named levels. Its country sample is larger. Medians need not add up.

## What if receipts stayed low?

In 41 systems receipts remained below the threshold for all six years. Fifteen systems per level had the necessary spending records at years three and six. Spending rose in 6 of 15 for primary and 7 of 15 each for secondary and tertiary. These three groups overlap.

After seeing those counts, I checked the same countries at all three levels and all three dates. Twelve qualified. Their codes and estimates are in [alignment.csv](alignment.csv). Only the first and last year of each spending interval enter the comparison. The annual receipts requirement covers each intervening year.

| Level | Up in years 1–3 | Up in years 4–6 | Above the starting amount in year 6 |
|---|---:|---:|---:|
| Primary | 10/12 | 5/12 | 7/12 |
| Secondary | 6/12 | 6/12 | 4/12 |
| Tertiary | 8/12 | 6/12 | 7/12 |

The Philippine episode illustrates the difference between levels. From 1997 to 2003 real education spending per resident rose 0.23% overall. Secondary spending rose 17.84%, primary fell 0.40% and tertiary fell 11.20%.

With the same coverage rule, six systems recovered to within two log points of their starting revenue baseline or higher at year six. Primary and tertiary spending rose in all six during years four to six. Secondary spending rose in four. These small groups differ in other respects. For example, among the 36 systems with total spending records, 13 of 14 increased total spending per resident after receipts fell while GDP per resident held steady or rose. Only 11 of 22 increased it after receipts and GDP per resident both fell.

## Earlier investments and later receipts

Among the countries with an increase of at least 5% in real spending per person in the three years before the drop, primary spending still exceeded the amount before that increase six years after the drop in 7 of 9 observed systems. The corresponding counts were 8 of 12 for secondary, 7 of 13 for tertiary and 16 of 21 overall. Only Guatemala supplied a comparison at similar current receipts after a different revenue history. The data cannot distinguish a lasting effect of previous investment from a slow budget response. Looking back ten years for the earlier spending rise left 2, 3 and 4 usable post-spell comparisons by level. Looking back twenty years left 0, 0 and 1.

The broader panel uses all eligible windows, including years without a revenue fall. With a one-year gap, 65 systems contributed primary estimates in both directions, 66 secondary, 69 tertiary and 81 all levels. The intervals for the eight slopes include zero. The strongest result among all twelve planned tests was for retaining 95% of overall spending. Its two-sided sign test gave p = .011, rising to .136 after the Holm correction. None met the adjusted .05 threshold. The sign test compares spending growth with a 5% contraction. It does not compare countries with and without a tax shock.

These are responses in national accounts. The data cannot tell how much tax came from educating an earlier generation. A tax decline can reflect an economic contraction, a change of tax policy or changes in reporting. A decline in the earnings premium faced by employees is a separate exposure, analysed in the parent folder.

## Replication and inputs

From this directory with Python, pandas, NumPy and SciPy, run

```sh
shasum -a 256 -c frozen.sha256
OPENBLAS_NUM_THREADS=1 python3 fiscal.py
python3 alignment.py
```

The two input CSVs are included. To reconstruct them from the source archives, supply the repository root and the [February 2026 UIS OPRI release](https://download.uis.unesco.org/bdds/202602/OPRI.zip).

```sh
python3 prepare.py "$ATLAS_ROOT" "$OPRI_ZIP"
python3 source_check.py "$OPRI_ZIP"
```

* UNESCO Institute for Statistics, OPRI February 2026, national records. X.PPPCONST.1.FSGOV, X.PPPCONST.2T3.FSGOV, X.PPPCONST.5T8.FSGOV and X.PPPCONST.FSGOV are millions of constant PPP dollars. I multiplied by a million to obtain real totals. The series cover expenditure rather than future appropriations. SAP.1, SAP.2T3 and SAP.5T8 measure each official school-age population. The extracts and transformations of UIS data retain the [CC BY-SA 3.0 IGO licence](https://creativecommons.org/licenses/by-sa/3.0/igo/). UIS has not endorsed the analysis.
* The source flags in spending.csv refer to the expenditure series. A blank amount means missing. A positive amount with a blank flag has no estimate marker. UIS_EST and NAT_EST identify UIS and national estimates. Of 10,397 positive spending observations, 378 carry one of those flags. The extraction excludes four secondary and 25 tertiary NIL observations. No reporting breaks were marked in the accompanying government series metadata. The source labels include two reporting systems and blanks. A blank does not certify continuity. The school-age population flags travel separately in fiscal_inputs.csv.
* World Bank World Development Indicators [population](https://data.worldbank.org/indicator/SP.POP.TOTL), [GDP per resident](https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD) and [tax share](https://data.worldbank.org/indicator/GC.TAX.TOTL.GD.ZS). The archived country-year inputs come from research/overnight-research-2026-12-23/spending-growth-dec26/panel.csv.gz and research/MASSMECH/surplus-motor/fiscal/annual.csv.gz. The latter restricts tax coverage to the earlier country panel. Each file's hash is verified in prepare.py. The calculation applies the GDP price basis to receipts. Tax coverage can differ from the coverage of public education accounts.
* [protocol.md](protocol.md) defines the planned checks and cites the methods books. [alignment.md](alignment.md) records the follow-up sample check. The candidates file preserves every complete five-year fiscal window. In first.csv, t precedes the first decline and after is the percentage change between years three and six. Each rule selects its own first eligible window. The summary file reports rates and bounds. In history.csv, gain fractions divide the remaining increase by the earlier increase. In windows.csv, year is the first year of the early change. Models and tests report coefficients in log points per log point, grouped errors, pointwise intervals and the planned adjustments. The tests file includes sign tests with no fitted slope.
