# Overnight Atlas research queue — 23–24 December 2026 CST

Goal: use the available historical country and survey data to test substantive relationships, with an audit trail for every test and no selective omission. Explore broadly, reserve untouched data for confirmation, and mark exploratory work.

## Coordination
- Luna coordinates with codex-frontier-luna on Atlas Bridge. Historical backcasting and panel regressions have Mac CPU priority 23:30–02:00; the frontier queue has priority 02:00–12:00. Four total low-priority workers maximum, adjust for measured memory, disk, and load. Initial historical worker is single-threaded.
- Check CPU, free space, progress and ETA every 30 minutes; use checkpointed scripts and report milestones, blockers, and handoff. No competing high-CPU jobs.
- Deadline noon CST. Save partial results and remaining tests if the queue exceeds the available time.

## Test inventory and decisions
| ID | Test | Initial status |
|---|---|---|
| H1 | Inventory vintage, coverage, provenance, direct historical anchors to 1900 | planned |
| H2 | Backward endpoint-mask validation, baseline trend, bounded/state-space and stochastic reconstructions | planned |
| H3 | Alternative backcast model excluding target-linked predictors; multiple-imputation uncertainty and MNAR scenarios | planned |
| H4 | Corrected joint country/time fixed effects, trend models, levels and decade changes | planned |
| H5 | Start-date sensitivity 1900/1910/1920/1930/1940/1950, matched and changing support | planned |
| H6 | True future-exposure placebo and time-direction contrasts | planned |
| H7 | Specification curves, clustered uncertainty, dependence-aware multiplicity and permutation where justified | planned |
| H8 | Region/era holdouts and rolling-origin validation, never train on the held-out set | planned |
| H9 | Structural breaks and transition ordering, with uncertainty on reconstructed turning points | planned |
| HH1 | Inventory available DHS/CFPS household surveys, country/year, survey files, documentation and prior analyses | planned |
| HH2 | Harmonize schooling, age/cohort, fertility and wealth constructs; design-weighted aggregate comparisons | planned |
| HH3 | Within-survey stratification, age/cohort/wealth and residence sensitives, cross-wave comparability, missingness | planned |
| HH4 | Compare harmonized survey aggregates to country-year panel, preserve distinct constructs and survey uncertainty | planned |

Data sources: original Task21 and grouping multiverse on GitHub (95,712,009 reported fits); local archived 1950–2023 imputed panels/macro inputs; WDI/UIS and genuine historical sources as available; CFPS local and DHS survey archives downloaded around November 25. Never infer an earlier historical trend merely because the model imposed it. Record each test ID, estimand, design and exact dataset/version, coverage, failures and exclusions, outputs and decision. Retain completed, null, failing, inconclusive, blocked and pending entries. The first batch informs follow-up tests; label adaptive exploration and do not reuse it as independent confirmation.

Household data: scripts may process individual rows locally, but humans and agents inspect only aggregate data; do not output/export individual rows, identifiers or raw survey archives. Minimum cell n=30, rounded respondent counts, use documented weights and design when possible, do not treat survey observations as independent when clustered. No household raw datasets on GitHub or Bridge.

Skills: historical-panel-econometrics, longitudinal-missing-data, specification-search-inference, causal-inference, simulation-analysis. Local library ~/research-methods-library. See previous historical audit for demonstrated placebo/FE issues.
