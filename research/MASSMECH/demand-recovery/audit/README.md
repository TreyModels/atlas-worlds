# How I checked the results

The [pilot methods](../pilot/METHODS.md) document the first experiment. I kept the original training and test sets separate and checked the following points against the local methods library.

| Reading | Decision and check |
|---|---|
| Janssen, *Introduction to Agent-Based Modeling*, chapters 10, 12 and 13, PDF pp. 145, 173 and 181–182 | Record how actors interact and compare competing explanations. Treat a synthetic history as one observation. The whole experiment uses one illustrative set of equations. No comparison with independent historical outcomes has been made. |
| Rossetti, *Simulation Modeling and Arena*, §§1.7 and 3.2.2, PDF pp. 27 and 172–174 | Distinguish software checks from external validation. Use independent replications within each ordered assignment. Do not multiply the test sample by 187 countries, 26 years or three levels. |
| Owen, *Monte Carlo Theory, Methods and Examples*, §§8.4 and 8.6, PDF pp. 10–12, 17 and 20 | Each ordered pair has its own variance. For two methods evaluated on identical worlds, compare the two results within each world before computing the standard error. Report when pairing helps and when it does not. |
| van Buuren, *Flexible Imputation of Missing Data*, §§2.5–2.7 | Vary reporting separately from the simulated social processes. Preserve the actual gaps for one comparison and reveal the known synthetic values in another. This is a test of what an observer could know. It does not evaluate any particular imputation method. |
| Hessling, “Challenges of Uncertainty Quantification”, §§1.2–1.4 | Separate numerical precision from uncertainty about modelling choices. A different link between wages and demand, a different mixture, or heterogeneity among systems could change the results. |

The data contain no record of willingness to enrol or the value a government puts on state capacity. Filling missing observations for reported variables cannot supply these missing constructs. No household records or unpublished survey data are used. A later analysis that estimates historical effects would need its own missing-data model. The latent enrolment variable here is capped below one, unlike empirical gross enrolment ratios. The four-year initial intervention and the continuing later one differ in duration. Comparing accuracy across the two periods cannot isolate duration, timing, initial enrolment or reporting quality.

## Verification

* The source check reconstructed 4,862 annual income changes and 58,344 availability flags independently. A change requires comparable observations at both endpoints. The observer uses the available countries and dates for each correlation. It does not require all five variables in the same year. Coverage in [observation_counts.csv](observation_counts.csv) describes the stricter intersection for reference.
* Direct Pearson calculations verified all 216 test features on deterministic inputs. Changing masked cells had no effect. With identical shocks and no intervention all seven labels led to identical histories. Assigning all labels an identical mixture did the same. A change to the later intervention did not change earlier observations.
* I reconstructed the original scores from saved predictions, checked the formulas against hand-calculable cases and reran both experiments in separate folders. The original and repeated predictions, effect tables and result tables matched byte for byte. Test-world results for the original and fresh samples must remain separate.
* Accuracy is the share of held-out histories where the observer chose the assigned explanation. Recall refers to the share correctly identified among cases assigned a particular explanation. A forced choice compares household and state scores only on the balanced subset of 448 histories of each kind, with any of seven assignments in the other period. There were no exact ties. The public files record all hits and misses. These are descriptive performance checks. I did not run a search for a significant coefficient.
* For each of K equally weighted ordered pairs, take the sample variance of the 64 outcomes. The squared Monte Carlo error of the grand mean is the sum of those variances divided by 64 K². The forced choice uses K = 14. Actor-specific results use K = 7. For paired differences the outcomes are the two success indicators subtracted within each world. The error estimate conditions on the training sample and can equal zero for a perfect observed score. A perfect score in a finite run does not guarantee perfect performance in a new run.

## Replay

From a fresh copy of the demand-recovery directory, use Python 3.10, NumPy 1.24.3 and pandas 2.3.3. The first group checks the archives, the second repeats both simulations, and the third optionally checks the aggregate source files against the parent research repository. All numerical simulations use one computational thread. Run the checksum command before regenerating any files. Across library versions the numerical results may agree while the file hashes differ.

```sh
shasum -a 256 -c SHA256SUMS
(cd pilot && python3 -B audit.py --verify && python3 -B checks.py)
python3 -B audit/test_core.py
python3 -B audit/verify_features.py
python3 -B audit/verify_limits.py
python3 -B audit/verify_scores.py
python3 -B audit/check_mix.py

python3 -B pilot/pilot.py
python3 -B pilot/audit.py --verify
python3 -B audit/verify_scores.py
python3 -B audit/mixed_training.py
python3 -B audit/check_mix.py

python3 -B audit/verify_design.py ..
python3 -B feasibility/check.py ..
```

For the last two commands, replace the final argument with the path to the archived research/MASSMECH folder if running outside the repository. The portable ZIP includes all six source tables in their original directory layout. The pilot uses the bundled design and does not require the larger tables.

The files [PAIR_PLAN.md](PAIR_PLAN.md) and [MIX_PLAN.md](MIX_PLAN.md) distinguish the original two-way diagnostic from the later check suggested by the pilot errors. In mixed_predictions.csv.gz labels 0 through 6 follow the numbered list in [the pilot](../pilot/PROTOCOL.md). In [mixed_scores.csv](mixed_scores.csv) the family and state rows are actor-specific results of the forced choice. The seven row permits all explanations. The two row compares only household and state scores. All three kinds of comparisons use the seven-way fit. The word historical denotes the reporting pattern, not the simulated outcomes.
