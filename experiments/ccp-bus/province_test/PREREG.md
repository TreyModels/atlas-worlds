# Provincial property-collapse test. Written 8 Dec 2026 before any provincial fiscal data were collected.

Honest status: ccporg investigation records were already scraped and clustering by province had been seen
(not their relation to land revenue). Local, not externally timestamped.

Hypothesis (owner): provinces whose land revenue fell harder since 2021 have higher investigation rates in 2025-26.

- Exposure: percentage fall in provincial government land-sale revenue (国有土地使用权出让收入), 2021 to the latest
  full year available for all provinces (2025, else 2024). If unavailable, provincial government-fund revenue
  (政府性基金收入), same years, labelled as a proxy. One measure for all 31 provinces; no mixing.
- Outcome: people investigated (被查) 2025-01-01 to 2026-12-07 per province / people in ccporg attributed to
  that province (ccporg ids, any event or career node).
- Primary test: Spearman rank correlation, one-sided permutation p-value (10,000). Support requires rho > 0 and p < 0.05.
- Counts against: rho <= 0. Inconclusive: rho > 0 with p >= 0.05 (31 units; low power: rho below about 0.3 is undetectable).
- Secondary (reported, not decisive): exposure measured on investigations alone (count, controlling log denominator);
  senior ranks only; dropping the four municipalities and Tibet.
