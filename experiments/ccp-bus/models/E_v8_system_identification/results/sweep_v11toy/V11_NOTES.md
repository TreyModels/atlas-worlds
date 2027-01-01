# v11 toy: timing measured on senior officials (8 Dec 2026). Synthetic; calibration only.

Senior series: data/senior_filings.csv (mostly secondary sources; 2022 unused). Targets: 2025/2019 = 4.02; (2024+2025)/(2021+2023) = 1.82.
15,860 valid simulations.

- No rule reproduces the senior surge: senior growth >= 3 in 7% of capacity runs and about 1% or less of every other rule.
- Five comparable statistics: capacity 0.78, bus_delivery 0.13, null 0.04, others <= 0.02; misfit percentile 0.90 (poor fit). ABC self-test 0.43.
- Without the two timing statistics: mao, paranoid, bus_delivery, capacity, stalin all 0.14-0.19. The ccporg cross-section carries little information about which rule is right.
- All eight statistics: capacity 0.51, misfit percentile 1.00.

## Likely missing mechanism (not yet built)
The simulation only investigates serving officials. In the ccporg events, about half of 2025-26 investigations name the post as former (原), which covers retired or moved officials. A backlog of past exposure that can be reopened could produce a surge that incumbent-only models cannot.
