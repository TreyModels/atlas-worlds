# Infrastructure, health and schooling trajectories

The five-year scan covers 499 country-windows in 167 countries with electricity access, DTP3 coverage, secondary gross enrolment, under-five mortality and fertility measured at both endpoints. It uses the archived panel and WHO/UNICEF DTP3 series listed in the historical source manifest. A low-coverage stall means a starting value below 80 and an endpoint gain of at most two percentage points, with at least one other service gaining ten or more points. Electricity access, DTP3 and GER refer to different populations; GER can exceed 100. An observation can be modeled or revised. An absent observation is excluded from the matched comparison.

| Stalled measure | Windows | Distinct countries | Both other measures gained ≥10 points | Stalled measure fell ≥5 points | Median under-five mortality change per 1,000 | Median fertility change |
|---|---:|---:|---:|---:|---:|---:|
| Electricity access | 10 | 10 | 1 | 0 | −22.45 | −0.167 |
| DTP3 coverage | 10 | 8 | 1 | 2 | −17.40 | −0.517 |
| Secondary GER | 14 | 14 | 2 | 2 | −12.15 | −0.247 |

These are 34 service-window flags. Windows can overlap across services, and there is no estimate of the effect of the missing progress on mortality or fertility. The definition targets uneven progress among national measures; baseline saturation, source changes, changing population denominators and missing years can affect membership. Exact case records and two threshold-sensitivity variants are in the accompanying files.

- **Bangladesh, 2000–05.** Electricity access rose 12.2 points and DTP3 rose 11.0. Secondary GER fell 1.55 points while mortality fell 22.5 per 1,000 and TFR by 0.43. The flagged schooling measure is combined-sex secondary GER.
- **Nepal, 2000–05.** Electricity access rose 16.2 points and secondary GER rose 10.68. DTP3 rose just one point while mortality fell 18.7 per 1,000 and TFR by 0.87. DTP3 captures a single vaccine series, so this episode does not imply a freeze in public health.
- **Bolivia, 2000–05.** Recorded electricity access fell 1.7 points while DTP3 rose 10.0 and secondary GER rose 14.67. The two electricity endpoints require source verification before interpreting the change as a real loss of access.
- **Ghana, 1995–2000.** Secondary GER fell 0.68 points while electricity rose 11.25 and DTP3 rose 18.0; historical country context is in the separate case report.

## Roads and next tests

The archived World Bank Africa Development Indicators extracts include road density for 52 mapped countries, but only **four** five-year windows match all five measures, one each in Morocco, Mauritania, Niger and Seychelles. Paved share provides 15 matched windows and total length 17; these measure different aspects of the road network. The raw API response puts the country code in its nested country identifier and leaves the convenience ISO field blank. The audit uses the nested identifier and excludes World Bank aggregates. Raw downloads are retained locally pending source-specific redistribution review.

A complementary 2,000-draw model stress test freezes one input at a time and checks the unconstrained model on held-out countries. See the separate development stress report for results and its substantial extrapolation warning. Roads were excluded from that simulation.

The outstanding calculations with the clearest empirical payoff are onset and slope-break comparisons on independently dated source series; rolling holdout evaluation across multiple source vintages; a road-access panel with consistent definitions; and sensitivity to missing-not-at-random histories and propagated uncertainty in stage order. For measures with reliable intervention dates and comparable regions, pre-trend and placebo tests can assess whether a historical quasi-experimental design is credible. Related observations from the matrix do not require refitting.

Method references: Hyndman and Athanasopoulos, Forecasting: Principles and Practice §5.10 (rolling origins); van Buuren, Flexible Imputation of Missing Data §§2.5.2 and 3.8 (evaluation and nonignorable missingness); Simonsohn, Simmons and Nelson, Specification Curve Analysis (transparent specification sensitivity).
