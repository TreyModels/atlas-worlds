# How much does the expansion rule determine the distance result

The earlier finding survives in direction across two alternative initiation rules: equalizing the distance supplied to expansion decisions reduces the China–Europe gap in years under one government under both threat profiles. Its magnitude depends substantially on the rule. These are results for the twelve-district model, whose unity outcome means one government owns all twelve districts. They are not million-km² formation or hegemonic-authority estimates.

The finite design comprises 192 histories over 2,000 years, with fresh seeds 109–116, two regions, concentrated and distributed severe pressure, three decision rules and natural versus equalized attempt distance. Candidate selection, conditional victory, conflict resolution and all other spatial channels retain their archived rules. Each alternative matches the archived natural-map expected first-year attempt volume, using only pre-decision quantities, separately by region and threat profile. Parameters remain fixed under equalization and throughout the history. Equal initial totals do not imply equal distributions across candidates or equal subsequent attempt rates.

| Threat profile | Initiation rule | Natural China–Europe mean unity-duration gap | Equalized gap | Change |
|---|---|---:|---:|---:|
| Concentrated | Archived multiplicative access | 743.4 years | 188.4 | −555.0 |
| Concentrated | Smooth logistic distance cost | 824.6 | 229.3 | −595.4 |
| Concentrated | Margin only, no extra access multiplier | 451.6 | 270.4 | −181.3 |
| Distributed | Archived multiplicative access | 150.9 | −83.6 | −234.5 |
| Distributed | Smooth logistic distance cost | 168.5 | 5.1 | −163.4 |
| Distributed | Margin only, no extra access multiplier | −19.4 | −98.6 | −79.3 |

Each gap compares the means of eight histories in each region; the paired CSVs preserve individual-seed changes. Positive gaps favor the China map. The margin-only alternative still lets distance affect projected advantage, but removes the additional multiplication of initiation probability by access. Its concentrated-pressure gap reduction is about one third of the archived rule's reduction. Under distributed pressure its natural-map ordering already favors Europe. The logistic alternative retains the concentrated-pressure reduction, but under distributed pressure equalization leaves a near-zero positive gap rather than reversing it. Regional ordering is therefore less stable than the directional effect of this intervention.

The test does not show that distance historically affected attempts more than victory. Candidate selection still uses the archived projected-power margin, conditional winning still follows its archived formula, and only initiation distance is manipulated. We have tested the structural sensitivity of one earlier channel claim, holding the surrounding model fixed. The full initialization distribution, diplomatic alternatives and strategic willingness to risk war are not independently estimated. Matching first-year volume controls one obvious level difference; it does not calibrate either alternative's behavioral response to historical evidence.

The archived rule was replayed for China seed 1007 under concentrated pressure and Europe seed 1007 under distributed pressure. Every saved result field matched, including attempts, wins and eligible opportunities. Three automated tests cover default-hook equivalence, probability bounds and calibration, and the complete Chinese replay. The separate European replay and the 192-output cardinality and probability-order checks are recorded in `VALIDATION.json` and the summarizer's assertions. Existing catchment inputs were recovered from the prior retained review workspace and copied only into this directory; original model files were not edited.

The batch ran sequentially with one process at nice 10 and BLAS/OpenMP thread limits of one. No additional seed sweep was run. Wall time was not instrumented and is left missing in the validation record.

## Reproduction

From the repository root, use the existing environment with SciPy:

```bash
/Users/treymenefee/code/ooa-coast-vs-herds/.venv/bin/python -m unittest discover -s research/frontier-atlas/mechanism-tests/route-robustness
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 nice -n 10 /Users/treymenefee/code/ooa-coast-vs-herds/.venv/bin/python research/frontier-atlas/mechanism-tests/route-robustness/run.py --region china
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 nice -n 10 /Users/treymenefee/code/ooa-coast-vs-herds/.venv/bin/python research/frontier-atlas/mechanism-tests/route-robustness/run.py --region europe
/Users/treymenefee/code/ooa-coast-vs-herds/.venv/bin/python research/frontier-atlas/mechanism-tests/route-robustness/summarize.py
```

`PLAN.md` gives the declared formulas and calibration. `china.csv` and `europe.csv` retain every history; calibration JSONs retain initial expected probabilities and volumes by seed; `paired.csv` contains natural-to-equalized changes. `regional-gaps.csv` retains the seed-level China–Europe contrasts. No preferred decision rule is selected from the results.
