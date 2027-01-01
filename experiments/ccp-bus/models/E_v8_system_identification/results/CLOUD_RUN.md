# CCP v8b cloud run (synthetic)

Everything here is synthetic: prior-predictive simulations, no real officials.

| Item | Value |
|---|---|
| Core count (`nproc`) | 4 |
| Workers | 3 |
| Wall time (sweep, first log write to `sweep done`) | 13.8 min |
| Valid simulations | 19832 (of 20000) |
| Failed simulations | 0 |
| ABC self-test accuracy | 0.637 (0.6366…) |

Rule weights (from `abc_results.json`, `rule_weights`):

| Rule | Weight |
|---|---|
| null | 0.2222 |
| bus_threat | 0.1111 |
| bus_delivery | 0.4545 |
| paranoid | 0.0253 |
| stalin | 0.1869 |

Notes on the numbers above:
- 20000 simulations were run and none failed, but 168 rows were dropped at load time because their `seq_rr` statistic is NaN. That gives 19832 valid rows.
- The first `abc_fit.py` run crashed in the PRCC step (`LinAlgError`) because each rule's group included parameters that rule never uses (all NaN). `abc_fit.py` now excludes all-NaN parameters per rule and lists them in the report. The fit was then rerun with the same command: `python3 -I abc_fit.py --tag main --accept 0.01 --pseudo 300`.
- Some PRCC cells are NaN in `ABC_REPORT.md` and in the `accepted_ranges` section of `abc_results.json`. These are parameters that have no usable rank variation within a rule. They are reported as NaN, not filled in.
