# V8: system identification of four purge theories

Built 8 December 2026 from the Atlas CCP Bus handoff (Bridge attachment `20261208022742-db543c6f`). v1–v7 are untouched. **Every simulation output is synthetic.** No agent represents a real official, and nothing here estimates real corruption or anyone's motives.

## Why v8 (code review of v7)

1. `D_chatgpt_v7_identification/model.py:164-168`: at the end of every call, `policy()` overwrites network targeting, performance targeting, protection and obligations with zero, for every scenario. `memory.py:configure` zeroes them a second time. v7 investigations are therefore driven only by complaints plus noise, and its 15 scenario switches have no effect.
2. As a result, v7's "bus" family is just the social trap plus inherited ties. The "bus = social trap" result (0.1898 vs 0.1896) compares the social trap with itself.
3. In the v7 memory test, misconduct is redrawn every step. The starting level only enters through the first step's peer term, so finding "no memory" was close to built in.
4. Capacity in v7 is an external ramp with no 2024 change, so no family could have produced the 2024–25 surge. The miss tells us nothing about which family is right.
5. v3's faction targeting (F2–F4, F7) is a Stalin-style factional purge, and it runs inside every v3 variant. In v3 the bus and the purge are never tested against each other.

## Design

- **Shared world** (`model.py`): 1,200 officials, 40 organisations, 4 sectors (land, finance, defence, admin), 3 ranks, the leader's core faction, 4 rival factions, patrons, and organisational delivery. Misconduct is generated the same way under every rule. Land opportunity follows the MoF land-receipt series. Obligations are boom-era claims that persist, so when rents fall, unpaid obligations drain delivery budgets. This can be switched off.
- **Four enforcement rules.** Each one is an aggregate intensity g(t) multiplied by a within-year allocation w(i,t):

| Rule | Who (allocation) | When (intensity) |
|---|---|---|
| `null` | accumulated misconduct | follows prevalence |
| `bus` (owner) | misconduct punished mainly where the unit failed to deliver; delivery gap; patron fell; protected by an incumbent top-rank core patron | follows share of failing units |
| `paranoid` (Torigian, FA 7 Dec 2026) | noisy loyalty signals (the noise grows with fear); top rank before successions; corruption weak; own faction not protected | rising temperature × succession |
| `stalin` | rival factions while they remain; leader's faction protected; denunciation cascades along any tie | front-loaded, fades as rivals are removed |

- **Tests** (`tests.py`) use observable data only. Columns prefixed `_` are latent and are never read.
  - **WHO falls:** logistic hazard with year fixed effects. Held-out years are scored by the within-year conditional likelihood, measured in bits per event. A richer model is "called" only if it beats the rank+timing model by more than 1.96 paired SE. Otherwise the call is Torigian, because he predicts that nothing beyond rank and timing can be predicted.
  - **WHEN:** binomial model of the yearly rate, with the campaign ramp as an offset.
  - Training years 2013–2022, test years 2023–2026.
- `check_invariants.py`: 24 checks: reproducibility, bounded hazards, unique identities, purged officials leave office, obligations switch, no future information, no latent leakage.

## Results so far

### Synthetic recovery: what the design can tell apart (40 runs per true rule)

| Setting | WHO accuracy | Bus recovered | Notes |
|---|---:|---:|---|
| 1,200 officials, good data | 0.70 | 35/40 | Stalin 34/40, paranoid 40/40, **null 3/40** |
| 5,000 officials | 0.76 | 38/40 | Stalin 40/40 |
| 1,200, weak data (delivery noise 0.3, 20% of ties observed, 40% faction error) | 0.47 | **5/40** | bus is called Torigian in 30/40 |

- **The null can't be identified at the individual level.** Its signal is misconduct, which isn't observed before an investigation. Null and Torigian look alike from outside, and only the WHEN test separates them, and only partly (24/40).
- **Your bus hypothesis is recoverable only with decent delivery data and patron-tie data.** With poor data, a bus world looks exactly like Torigian's "unpredictable" world. Organisation-level delivery measures have the highest value of information. That includes project failures, fiscal stress, and missed priority targets dated before each purge.
- Recovery v1, kept in `results/recovery_v1_n1200_r40`, used rent-drop and gap×rent features. Those extrapolated badly once land collapsed and recovered the bus in only 9/40 runs. The features were changed once after that run, during design development on synthetic data only, and the change is recorded in `tests.py`.

### Real aggregate timing: CCDI national filings (`real_aggregate.py`, retrospective)

| Train | Test | flat | tor (trend+succ) | bus (land drop) | stalin (front-loaded) |
|---|---|---:|---:|---:|---:|
| 2013–19 | 2020–25 | 0.41 | 0.29 | 0.44 | **0.17** |
| 2013–21 | 2022–25 | 0.43 | **0.18** | 0.57 | 0.22 |

The figures are held-out log RMSE.
- Land receipts barely fell before 2022, so the bus model has no rent-contraction variation to learn from in training. Its coefficient is unidentified, and **this aggregate test can't evaluate the bus yet.**
- National filings are mostly low-level cases, not the senior population these theories describe.
- **Frozen forecasts (trained on all data through 2025):**
  - 2026: tor 0.90M, bus 0.93M, stalin 0.77M.
  - 2027: tor 0.96M, bus 1.17M (assuming land receipts of 2.2tn), stalin 0.78M.
  - Jan–Sep 2026 already shows about 0.80M cases filed, so 2026 is not a clean test. The full-year figure in the January 2027 CCDI report will very likely exceed the stalin forecast.

## Run

```bash
python3 -I check_invariants.py
python3 -I recovery.py --reps 40 --n 1200 --workers 8
python3 -I recovery.py --reps 40 --n 1200 --tag weakdata --override '{"obs_deliv_noise":0.3,"obs_tie":0.2,"obs_faction_err":0.4}'
python3 -I real_aggregate.py
```

Python 3.10 with numpy and pandas; no other dependencies. Results, seeds, parameter draws and source hashes are in `results/`.

## Next

1. Run the WHO test on ccporg person-year data (`../../sna_ccporg/data/person_year.csv`, in progress), using the same `tests.py` features. The delivery and patron-tie columns are the bottleneck.
2. Confirm the owner's mechanism assumptions; see the open questions in the chat and in the Bridge post.
3. Before scoring any new outcome (the 2027 Congress, the January 2027 CCDI report), freeze and timestamp the forecasts.

## v8b to v13 (see `../../FINDINGS.md` for the findings and caveats)

| Files | Round |
|---|---|
| `model_v8b.py`, `sweep.py`, `abc_fit.py` | v8b: five rules, threat-triggered bus (cloud run results in `results/sweep_main/`) |
| `model_v9.py`, `sweep_v9.py`, `abc_v9.py` | v9: Mao rule, shielded bus, fundamentals, leader age |
| `model_v10.py` ... `abc_v10.py` | v10: detection-capacity rival |
| `model_v11.py` ... `abc_v11.py` | v11: senior-official timing statistics |
| `model_v12.py` ... `abc_v12.py` | v12: backlog of retired officials |
| `model_v13.py`, `sweep_v13.py`, `abc_v13.py` | v13: trust-collapse rule, CCDI knowledge and manpower |
| `make_v9.py` ... `make_v13.py` | one-off generators that derived each version from the last |
| `rounds_summary.py` | builds `results/ROUNDS.md` (needs every round's sweep chunks; only v8b and v13 chunks are committed, to keep the repo small, so rerun the sweeps for the others) |
| `run_v9.sh` ... `run_v13.sh` | the exact commands each round ran |
| `real_targets.py`, `real_aggregate.py` | real calibration patterns; `real_targets.py` needs ccporg person-level tables that are NOT in this repository (its aggregate output is in `results/real_targets*.json`) |
| `DESIGN_v8b.md`, `EVIDENCE_LOG.md`, `data/` | design note, evidence log, senior-filings series |
| `diag_trust.py`, `summarize_v11.py` ... | diagnostics used in the rounds |

Notes on each round's results are in `results/sweep_*/V*_NOTES.md`. `results/sweep_v13_inert/` is the first, inert version of the trust rule, kept as a record of a mistake (summaries only).
