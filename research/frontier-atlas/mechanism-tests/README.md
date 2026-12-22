# Bounded mechanism tests

Read [REPORT.md](REPORT.md) for findings and qualifications, [PLAN.md](PLAN.md) for the design declared before the batches, and [citation-review/REVIEW.md](citation-review/REVIEW.md) for verified prior work. The [uploaded-paper comparison](citation-review/UPLOADED-PAPER.md) identifies the NBER version and its overlap with this project. The [published-version audit](published-audit/README.md) corrects the scope of the earlier 2014 equilibrium counterexample. Earlier experiment directories are unchanged.

From the repository root:

```bash
python3 -m unittest discover -s research/frontier-atlas/mechanism-tests -p 'test_*.py'
python3 research/frontier-atlas/mechanism-tests/published-audit/audit.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 nice -n 10 python3 research/frontier-atlas/mechanism-tests/coverage.py --workers 1
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 nice -n 10 python3 research/frontier-atlas/mechanism-tests/collapse_components.py --workers 1
```

Existing output files are reused. To rerun simulations, move this directory's corresponding generated output folders aside first. The coverage script intentionally reuses full-authority trajectories from `macroregions/recurrence-experiments/initialization/runs/`; it does not recreate them. Both fine-grid scripts need NumPy and pandas plus the preceding experiment's inputs and dependencies. See [the route report](route-robustness/REPORT.md#reproduction) for that model's separate commands and SciPy dependency. Its existing local environment is referenced for convenience, not supplied as a portable environment.

The fine-grid caches check file existence, not source compatibility. Any implementation change requires a fresh output directory or explicit cache invalidation; the manifest records the source used for this completed batch.

The coverage folder contains 320 metadata records and 208 new trajectories, plus outcomes and paired contrasts. The collapse-components folder contains all 128 trajectories, government-identity observations, transfer diagnostics, metadata and final states. Route-robustness retains all 192 histories, calibration records, copied input hashes and tests. Source PDFs remain external; source locations and hashes are recorded rather than redistributing the papers.

`COLLAPSE-VALIDATION.md` and `COVERAGE-VALIDATION.md` record independent checks. `VALIDATION.json` records unit checks, frozen manifests and the environment. `manifest.sha256` hashes this directory's deliverables, excluding itself and Python caches. The finite design was not extended after observing results.
