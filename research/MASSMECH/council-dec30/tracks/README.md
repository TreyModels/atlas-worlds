# When vocational enrolment rose, what happened to the rest of upper secondary?

Between 2015 and 2018 Malaysia reported about 63,400 more pupils in vocational programmes and 187,300 fewer in general programmes. Upper secondary enrolment fell by 123,949. In the opposite direction, Chile gained about 123,900 pupils in general programmes over the same years and lost 135,200 in vocational programmes. The total fell by 11,365.

How often did enrolment in one route grow while the whole stage shrank? We checked three periods in 217 education systems. We could compare both routes and the total in 278 periods across 118 systems. Each period lasted three years. The [programme counts](periods.csv) come from the published percentages and total enrolment. National totals come directly from UNESCO.

| What changed in three years | Total rose | Total fell | All periods |
|---|---:|---:|---:|
| Both routes grew | 98 | 0 | 98 |
| Vocational grew and general fell | 20 | 24 | 44 |
| General grew and vocational fell | 41 | 23 | 64 |
| Both routes shrank | 0 | 72 | 72 |
| All | 159 | 119 | 278 |

**Both routes grew together in 98 of the 159 periods of expansion.** In the other 61, a gain in one route outweighed a loss in the other. Looking only at periods of vocational growth would have counted 24 contractions as expansions. Looking only at general growth would have made the same mistake 23 times.

The two sets of exceptions covered 21 systems each. The vocational cases occurred in all seven regions. Europe and Central Asia accounted for 20 of the 23 cases where general enrolment grew but the total fell. The regions have very different numbers of usable records. The [coverage table](support.csv) gives the denominators.

## What survived the checks?

| Period | Comparable systems | Vocational grew | Of which total fell | General grew | Of which total fell |
|---|---:|---:|---:|---:|---:|
| 2015–18 | 93 | 38 | 6 | 50 | 9 |
| 2018–21 | 93 | 53 | 8 | 53 | 10 |
| 2021–24 | 92 | 51 | 10 | 59 | 4 |

* With the same 64 systems in all three periods, the total fell in 14 of 91 vocational gains and 19 of 106 general gains. Requiring comparable enrolment and both shares in the intervening years left 23 of 138 and 22 of 155, respectively.
* For large gains, exceeding 2% of initial enrolment across both routes, these counts were 7 of 68 and 7 of 120. Varying the shares and counts within the [specified rounding limits](PLAN.md) changed no directions.
* Giving each system equal weight among those with at least one increase in the route, the mean proportion of gains accompanied by total contraction was 17.6% for vocational and 13.2% for general education. Across single-system omissions those proportions ranged from 16.7% to 17.8% and from 12.3% to 13.4%.
* In the 178 periods with both staff and age figures, 97 saw total enrolment rise. Teacher numbers and enrolment per person of official age both rose in 45. In 22 only teacher numbers rose. In another 22 only enrolment relative to the age group rose. In eight both fell. A national teacher count cannot tell us which route hired teachers.

Direction could change within one system. Among 76 systems comparable across the first two periods, vocational enrolment changed direction in 33 and general enrolment in 26. Across the last two periods the counts were 34 and 31 of 78. Adjacent comparisons share an endpoint. A one-year reporting change could produce a reversal. The middle period also includes the pandemic.

## How to interpret the records

At both dates the two routes had to cover the whole stage within rounding, with the same named source across all six entries. We checked official entry ages and durations in each intervening year. Two windows in Tuvalu failed the share sum check. We excluded missing routes even when the other route was recorded as 100%. An unchanged source label cannot guarantee an unchanged programme classification. The [definitions](DEFINITIONS.md) describe this problem. A change in the age group, a change in programme coding or a shift in how long pupils stayed could all change the numbers. We cannot tell whether individuals switched programmes.

[Coverage](coverage.csv) records exclusions. [Directions](directions.csv) gives counts for observed combinations at printed precision and under the rounding check. [Conditional comparisons](conditional.csv) and [age and staff results](age_staff.csv) split by region and date. In those files v denotes vocational, g general and large the 2% test. [Ratios](ratios.csv) give the gross ratio for the stage. [Adjacent periods](adjacent.csv) and [reversals](reversals.csv) retain both directions. The records include publicly reported age estimates. We added no estimates for absent routes.

## Reproduction

Use Python 3.10 or later with assertions enabled. Keep [the system list](../guarantees/systems.txt) and [region assignments](../stage_aid/flags.csv) in the neighbouring directories. The input is the [November 2026 OPRI archive](https://download.uis.unesco.org/bdds/202611/OPRI.zip). Run from this directory. The preflight inventory covers 2013–24. The three comparisons start in 2015.

```sh
python3 -B inventory.py OPRI.zip >inventory.txt
python3 -B measure.py OPRI.zip >results.txt
python3 -B summarise.py >summary.txt
python3 -B check.py OPRI.zip >check.txt
```

[Independent checks](check.txt) use the original archive. Derived UNESCO Institute for Statistics tables are available under [CC BY-SA 3.0 IGO](https://creativecommons.org/licenses/by-sa/3.0/igo/). UIS has not endorsed the analysis.
