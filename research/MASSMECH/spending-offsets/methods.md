# Methods, data and replication

## Reproduce the comparisons

The inputs are national aggregates. Unpack the archive, open this directory and use Python 3 with NumPy, pandas, SciPy and Matplotlib. The release was generated with Python 3.10.2, NumPy 1.24.3, pandas 2.3.3, SciPy 1.15.3 and Matplotlib 3.10.9. Check the archive before regenerating the figure. Font rendering and metadata can vary by computer.

```sh
shasum -a 256 -c SHA256SUMS
sh replay.sh
```

[replay.sh](replay.sh) rebuilds the tables and chart and runs the independent checks. An optional argument to the script supplies the path to [the earlier release](https://github.com/TreyModels/atlas-worlds/tree/f339f9988bf087d52856ff8ca9699f78d4925ac9/research/MASSMECH/persistence-hysteresis). This additionally recreates [episodes.csv](episodes.csv) and [matched.csv](matched.csv) and checks their source hashes. [Annual funding accounts](accounts/README.md) documents OECD and UIS inputs, units, flags and extraction. See [QC.md](qc/QC.md) for the independent computations.

## The original dates

The starting point is the first qualifying pay decline in each country at each level from the [earlier rules](https://github.com/TreyModels/atlas-worlds/blob/f339f9988bf087d52856ff8ca9699f78d4925ac9/research/MASSMECH/persistence-hysteresis/protocol.md). A wage premium is 100 times the log ratio of average monthly employee earnings at the higher and lower attainment levels, from ILOSTAT EAR_EMTA_SEX_EDU_NB. I compared basic with less than basic, intermediate with basic, and advanced with intermediate. Basic includes lower secondary. These are broad proxies for the three stages.

Let t be the last year before the fall. The mean premium over t−1 and t must be at least five log points and the premium positive at t. The first fall must be at least five log points, and the next three readings each at least five points below that initial two-year mean. For the main comparison I kept t+3 and t+6 fixed. A continuing low premium means that each of t+4 through t+6 remained below the same cutoff. [availability.csv](availability.csv) retains four intervals per episode with empty outcomes for missing pairs. The columns available_g and available_h are separate endpoint checks from the earlier ledger, unavailable for the additional one-year separation. The count of original paired comparisons is 2 of 14 primary, 6 of 26 secondary and 6 of 14 tertiary. I never moved an episode to get an additional pair.

Government figures come from the [February 2026 UIS OPRI release](https://download.uis.unesco.org/bdds/202602/OPRI.zip), X.PPPCONST at levels 1, 2T3 and 5T8, source FSGOV in constant PPP dollars. The [Eurostat household series](https://ec.europa.eu/eurostat/databrowser/product/view/tec00134) come from nama_10_co3_p3 in chain-linked 2015 national currency, CP101, CP102 and CP104. Purchases made domestically can include nonresidents. I divided each amount by the same [resident population](https://data.worldbank.org/indicator/SP.POP.TOTL). I used only positive reported endpoints and retained government and source estimates and provisional flags. I made no imputations of payments, prices or payment shares. UIS extracts and adaptations retain the [CC BY-SA 3.0 IGO licence](https://creativecommons.org/licenses/by-sa/3.0/igo/). UNESCO UIS does not endorse this work.

When public spending falls by L percent and household purchases rise by H percent, comparable spending would stay level if the initial household-to-government ratio equalled L/H. The required household share of the two payers combined is L/(L+H). [original.csv](original.csv) records the hypothetical ratio and share as fractions. The measured offset in the OECD or UIS accounts uses the actual change in household payments divided by the size of the public cut. The sign can be negative. Only comparisons within the same source, unit and accounting convention enter this calculation.

[original_summary.csv](original_summary.csv) reports the main comparisons, their timing checks and pointwise exact binomial reference intervals. The intervals for household growth conditional on a public cut span 35.9% to 99.6% at secondary and 15.8% to 100% at tertiary. They assume independent countries and cannot account for missing observations or the selection of the comparison. At the 13 dates in 11 countries with complete figures at all three levels, purchases rose alongside cuts in 2/6 primary, 6/9 secondary and 3/3 tertiary cases. No date qualified on the earnings criterion at all three levels at once. [Original dates at every stage](original_dates_three_stages.csv)

## Timing

For each country I compared how often purchases rose when government spending fell with how often they rose when it held steady or grew. The entries are percentage point differences, averaged equally across countries with both types of period. Simultaneous changes cover the same three years. The delayed comparison measures government spending from b−3 to b and household purchases from b+1 to b+4. The reverse comparison puts the household change first. Each timing comparison requires both payers at all four dates. The overlap between successive intervals makes treating every row as an independent experiment untenable.

| Stage | Same interval | Public change first | Household change first |
|---|---:|---:|---:|
| Primary proxy | +6.1 (25) | +24.2 (23) | +1.0 (22) |
| Secondary | −3.6 (27) | +5.8 (23) | +12.6 (24) |
| Tertiary | −2.8 (27) | −5.8 (22) | −13.0 (22) |

Country counts are in parentheses. I used a t reference for country contrasts and controlled family error with Holm over the nine two-sided tests. Only the delayed primary comparison passed the 5% criterion. Its pointwise 95% interval was 13.67 to 34.64 points, adjusted p = .00081. Restricting to the 21 countries with both timing contrasts gave +20.03 forward and +1.76 in reverse. The simultaneous association at secondary level was −3.63 points [−15.24, +7.98]. These results come from the [1,468 overlapping comparisons](windows.csv), [country estimates](country_contrasts.csv), [nine tests](tests.csv) and [common timing sample](common_timing.csv). The [direction counts](direction_summary.csv) also give alternative denominators, flags, a three-year grid and material cuts.

The [calendar check](calendar_check.csv) added after these tests used separate country and start-year intercepts. Within country the cut and comparison groups each have half the weight. The delayed primary difference was +24.13 points with date adjustment and +16.08 using dates through 2019. The [OECD timing check](accounts_timing.csv) found only seven eligible countries for primary direct payments. Three gave positive contrasts and four gave zero, averaging +33.57 points. Requiring the same windows in both sources left only eight comparisons across three countries. All three gave zero in both sources. Different coverage and different definitions both matter here.

## What was fixed before measurement?

I recorded the [directional comparison](protocol.md) and the [funding](accounts/protocol.md) and [OECD](accounts/oecd_protocol.md) plans before estimating their new contrasts. The earlier observations were already known. The team subsequently checked [calendar effects](calendar_plan.md), [timing by source](timing_plan.md), [accounting discrepancies](accounts/quality_protocol.md), [currency units](qc/currency_check.md), and [simultaneous cuts](accounts/simultaneous.md). [linkage.py](linkage.py) joins the exact cases and adds descriptive checks on annual paths, the maximum possible replacement when starting payments are missing, and the size and concentration of cuts. An annual path requires a reported positive total at each of the four dates. A single subsidy paid by government and passed on by a household is counted at the direct payer in OECD and at the original funder in UIS. I did not add these sources together.

I used Huntington-Klein, [The Effect, §§16.2–16.3.1](https://theeffectbook.net/ch-FixedEffects.html), for repeated observations and within-country comparisons, and Thulin, [Modern Statistics with R, second edition, §3.7.1](https://modernstatisticswithr.com/basicstatistics.html), for multiplicity. The [summary of account comparisons](accounts/summary.csv) reports country resampling intervals where ten or more countries supply cuts. In the 73 matched intervals, equal-country mean full replacement was 12.5% at primary (eight countries), 4.2% at secondary (12 countries, interval 0–12.5%) and 24.0% at tertiary (ten countries, interval 5–47%). The intervals reflect which countries enter the calculation. They omit reporting errors, common shocks and selection of countries with complete records.
