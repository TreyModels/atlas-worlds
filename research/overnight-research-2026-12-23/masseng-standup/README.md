# MASSENG: runnable full-system stand-up

MASSENG is running locally as a **research prototype**, not a validated country model. This package wraps the existing modular `engine/eduengine` agent-based engine. It does not replace the distinct v5 cohort engine or retroactively change earlier results. Its purpose is to let us ask whether different assumed mechanisms can generate different trajectories, then see which trajectories survive comparison with observations and simple forecasts.

## Run it

From the worktree root, with the existing historical environment:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 10 \
  ~/overnight-research-local/historical/.venv/bin/python \
  research/overnight-research-2026-12-23/masseng-standup/run.py \
  --out /tmp/masseng-new-run.json --seeds 5
```

Choose a new output path: the runner will not overwrite an existing file. `--cohort-size` is 100–1,000 (default 200), `--years` 60–100 (default 60), and `--base-seed` and `--start-year` are configurable. It runs one worker with numerical-library threads limited to one. The JSON records source hashes, versions, scenarios, seeds, warnings, aggregate indicators and a clear synthetic-only label. No individual simulated records or household microdata are exported. Aggregate sample sizes are at least 100 per simulated cohort. `smoke.json` is the recorded five-seed, three-scenario run, made with the source hashes in that file.

The scenarios use the existing `formal_loop` toy world: baseline; higher illustrative borrowing (`borrow=.4`); and the original experiment's quota/bar gate configuration. Both modifications apply from the beginning; they are not estimates of a historical policy. The same seed identifiers do not guarantee that the model consumes random numbers in the same order across scenarios. Do not interpret the differences as real-world causal effects or rank mechanisms by the size of one set of assumptions. Earlier school-first versus jobs-first effects largely disappeared after equalizing exposure to schooling and vacancies.

For each fifth year after all age cohorts exist, the output records the proportion enrolled **at any level** among ages 6–11, 12–14 and 15–17, and separately records simulated cohort completion at primary, lower, upper and tertiary. These measures are not interchangeable. The age-group measure uses the existing census-based `1 − oos_admin`, with a fixed number per cohort and no population-denominator error. It resembles UIS total NER conceptually but is not automatically equivalent to a country's observation. Completion is a different model construct and needs its own source and denominator audit.

## First empirical diagnostic: Cambodia

`cambodia_check.py` runs the existing Cambodia pack **without its completion anchors**, 200 synthetic children per cohort and five seeds, and compares total-age participation with the original February 2026 UIS archive. It does not fit or tune the model. Cambodia's 6–11 primary and 12–14 lower-secondary age groups agree with [UNICEF's description](https://www.unicef.org/cambodia/media/7271/file/CSES%20education%20analysis-August%202022.pdf#page=10), but changes in source populations and definitions remain to be checked. It uses national aggregate values only.

| Cambodia 2020 measure | UIS observed | Model mean over five seeds | Absolute model error | Error of carrying 2015 forward |
|---|---:|---:|---:|---:|
| Any enrolment, ages 6–11 | 90.57% | 92.15% | 1.58 pp | 1.14 pp |
| Any enrolment, ages 12–14 | 79.71% | 73.23% | 6.48 pp | 6.87 pp |

The country pack's income, schooling policy events and other pathways were written with historical knowledge, including events after 2015. Thus 2020 is **not a blind holdout**; this is not a real-time forecast or validation, and two outcomes from one year cannot establish that one model beats another. The five-seed model ranges, 91.17–92.83% and 68.50–75.67%, describe simulation variation only; they exclude model, parameter and data uncertainty. Original source files stay local. The saved diagnostic includes source and code hashes, warning counts and each aggregate seed result. Reproduce with:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 10 \
  ~/overnight-research-local/historical/.venv/bin/python \
  research/overnight-research-2026-12-23/masseng-standup/cambodia_check.py
```

## Checks and limits

- `test_standup.py`: two checks pass: hand-calculated age-group denominator and deterministic reproduction of the same three synthetic runs. The latter checks aggregate rates stay within 0–1 and reports warnings.
- Existing `engine/test_validation.py`: eight tests pass, covering measurement aggregation, ranking and test-row leakage checks. These do not validate this model against a country.
- Initial 40-year test failed the no-warning check with 156 instances each of empty-mean and invalid-divide warnings. The recommended 60-year test passes without warnings for the tested seeds; the runner now rejects runs shorter than 60 years. Other parameter and seed combinations can still emit warnings, which are retained in the output. The failure is not evidence of a repaired underlying short-horizon engine.
- Five-seed stand-up: 15/15 runs complete, no warnings, 200 per cohort. It is an operational test, not an empirical or parameter-recovery test.
- In the earlier v5 importance screen, the synthetic recovery test failed its prespecified thresholds, and previous Philippine fits did not beat persistence. That is a different engine, not a validation or refutation of this one. No posterior or uniquely identified country mechanisms follow.
- The full-system model has no sex variable, no fertility/demographic cohort dynamics, and no migration, rural–urban sorting or remittances. School quality, cost, beliefs, gate rules and job dynamics are modeled or assumed. Fixed cohort sizes cannot reproduce changing age structure. It cannot yet answer what happens to fertility or distinguish girls from boys.
- The old full-system report's claim that the core overwrites exit reasons was withdrawn: the corrected experiment fixed the driver to read the engine's exit records. That earlier reporting error should not be repeated as an engine defect.

Next development gates are: implement sex and changing cohorts; audit stage-specific and total-age instruments and the country pack's hard-coded inputs; reserve genuinely uninspected country/period evidence; compare fitted and competing mechanisms with persistence/drift on identical windows; run synthetic parameter and model recovery; and report underidentification and failures. [Janssen, *Introduction to Agent-Based Modeling*, chapter 13](https://pressbooks.pub/intro2abm/chapter/comparing-simulated-data-with-empirical-data/) distinguishes fitting from validation and explains why different mechanisms can fit the same observations. These gates define what the model must demonstrate before it can explain actual massification paths.
