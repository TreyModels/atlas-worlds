# Replay this continuation

Run from the repository root. The published parent checkpoint is c12e41e7637222258e84d26e6a497219a9d61a77. All new source, data and figures live under `macroregions/recurrence-experiments`; the parent outputs are not overwritten. The two existing economic cell NPZs contain the processed geographic and population inputs. No new download, API access or paid computation is required.

The scripts require Python 3.10 or later, numpy, pandas and matplotlib. `RUN.json` records the versions used, input hashes and execution sizes. Three local worker processes were used. Map realizations are deterministic graph partitions; per-run cell draws are shared by dynamic seed and elapsed year. Ruler-level draws are keyed to numeric IDs, whose meanings can diverge after different initialization or fragmentation. Pairing therefore shares exogenous cell streams without claiming identical secession histories.

```bash
python3 -m unittest discover -s macroregions/recurrence-experiments
python3 macroregions/recurrence-experiments/measurement.py
python3 macroregions/recurrence-experiments/initialization.py --workers 3
python3 macroregions/recurrence-experiments/collapse.py --workers 3
python3 macroregions/recurrence-experiments/validate.py
python3 macroregions/recurrence-experiments/figures.py
```

Existing per-run CSVs are cached. For a complete rerun, use a separate checkout or move the `initialization` and `collapse` output directories elsewhere before invoking their drivers. Do not delete the published `macroregions/economy` inputs. To recompute only aggregate tables from saved runs:

```bash
python3 macroregions/recurrence-experiments/initialization.py --summarize-only
python3 macroregions/recurrence-experiments/collapse.py --summarize-only
```

`measurement/runs.csv` contains each seed and definition, `measurement/losses.csv` contains each observed loss and its censoring, and `measurement/summary.csv` separates counts, exposure and fixed-horizon eligibility. Fixed-horizon fractions require sufficient possible follow-up for every included loss. Descriptive Kaplan–Meier values are left missing beyond the largest observed interval. Repeated events receive no independence-based uncertainty interval.

`initialization/maps` contains numeric political assignments. `maps.csv` records actual coverage and realized sizes; the 20k and 60k labels are partition targets, not realized medians. `runs` holds five-year regional trajectories. `snapshots` holds the first qualifying original-map states, with metadata. Eight dynamic seeds are used per region and map; three maps are sensitivity dimensions, not 24 independently reconstructed histories.

`collapse/runs` holds regional and frozen-footprint trajectories every five years. `polities` records same-ID area and overlap at the same cadence. `metadata` records the selected state, four-way split and immediate successor IDs; `endstates` permits further branches. The frozen footprint covers all cells in the selected state's simulation domain, but overlap and receipts in the results count only the reporting-window land shares. Institutional recovery applies only on that frozen domain while immediate successor IDs govern it. Later secessions create other IDs and do not automatically inherit the network. The undisturbed branch's qualifying footprint is maintenance, so `recovered` is missing for controls.

`figures` contains standalone PNG and PDF charts. `REPORT.md` discusses the results, limitations and next experiment. `PLAN.md` preserves the declared design, including the spatial-bisection implementation clarification made before branch execution. The same-ID footprint outcome is distinct from the region-wide scale measure in the first two stages.
