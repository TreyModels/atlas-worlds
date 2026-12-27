# MASSMECH — follow-up on all 28 leads

The numbered tables link each result to its question, sample and limit. The three archive checks follow rules committed before scoring, after earlier findings were known. Several are recalculations from published estimates. Country-level sensitivity tests and refits are identified separately. There is no single denominator for a discovery rate across these questions.

| Leads | Rule | Findings | Numerical ledger |
|---|---|---|---|
| 1–10, order and progression | [rule](rule-01.md) | [findings](findings-01.md) | [results](results-01.csv) |
| 11–19, fees, distribution and economic outcomes | [rule](rule-11.md) | [findings](findings-11.md) | [results](results-11.csv) |
| 20–28, demographic mechanisms, forecasts and groupings | [rule](rule-20.md) | [findings](findings-20.md) | [results](results-20.csv) |

## Additional tests from country records

The [eleven sign tests](country_record_scores.csv) follow the [country test rule](rule-country-checks.md). The wealth contrast was positive in 52/79 countries and 39/59 with stable ages and grade definitions. Higher rural or national access should be distinguished: here the exposure was national electricity access. Its tertiary result was positive in 15/22 disjoint pairs. Later growth advantages widened in 3/10 disjoint total-budget pairs and 1/11 tertiary-budget pairs. None of the eleven passed Holm. [Selected country records](country_record_cases.csv).

The [paired rank rule](rule-paired-ranks.md) required direct comparison in both directions on 267 common windows in 134 systems. Lower- and upper-secondary attainment ranked against productivity ten years later more strongly than the reverse after adjustment. The tertiary and mean-years differences remained uncertain. The jackknife conditions on the available historical periods; it uses countries as clusters. Rank persistence and a return to investment are different questions. [Paired estimates](paired_ranks.csv).

## What data actually limit the next test?

- Origins (1–5): missing early histories or ties prevent dating a first mover. Funding dates cover 18 of 98 bounded 20% primary crossings. Administrative implementation, household decisions and employer demand were seldom measured together. Some modern indicators count enrolment at any level for a given age; changing the statistical method cannot recover stage-specific attendance from that count.
- Progression (6–10): the reported-data staffing forecasts lacked eligible training/test windows. Four national graduate/first-entrant directions lack verified fresh, compatible paired targets under their frozen rule. For the earlier admissions rule, independent registers were absent for 63 predicted rises and 14 predicted falls. The Canadian observations exist and give mixed results. The existing national roll forecasts ran and missed. Those misses are scoreable.
- Employment and the state (13–16): repeated firm surveys and named electricity and budget pairs exist. The missing measures for stronger causal claims include dated job requirements for the same occupation, long service histories before take-off, and plausibly independent variation in school spending. Tax-share tests address a ratio; total real tax receipts are a different outcome.
- Economic outcomes (17–19): the correlations and masking exercises scored. The true ECI-linked school observations in the actual missing years are unknown. The limited number of eligible forecast origins blocks ten-year worker-productivity growth forecasts under the separate forecast rule. Paired rank inference is feasible and included here.
- Fertility (2, 20–24): cohort-level associations and reverse-timing tests are scoreable. Linked mothers, children, actual household inputs and local provision would distinguish household allocation from demographic pressure on schools. Only six schooling series qualified for the early-warning test, against 25 required. The fertility warning and proposed hard ceiling were scoreable and missed.
- Forecasts and groups (25–28): outcome leakage, dates, measurement disagreements and failure against simple benchmarks remain in the ledger. Some forecast cells lack scores; 388 future-year cells supplied them. Grouping failed the joint trend criterion with 400/400 partitions available. A new claim about a particular group requires an independently specified group, outcome and unexamined period.

Eurostat's verified 2025 tables are documented in the [release check](entrant-release-check.md). Additional OECD SDMX queries of the version 1.1 STUD_TOTALS, RAW_AGE and RAW_FIELD feeds with startPeriod=2025 returned NoRecordsFound. A 2023 control query on STUD_TOTALS also returned that response, so this exercise does not verify absence from OECD. The missing item is a verified, definition-compatible target.

To reproduce from this directory, run test_01.py, test_11.py, test_20.py, test_country_records.py and test_paired_ranks.py sequentially with Python, pandas, NumPy and SciPy in a checkout containing the referenced Git history.
