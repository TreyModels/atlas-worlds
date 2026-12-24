# MASSENG engineering decision: repair the measurement before fitting

**Decision:** Keep the running simulator as a mechanism sandbox, but pause country calibration and causal ranking. Spend the next empirical effort on the country trajectories, data definitions and independent observations. This decision is conditional: the current pilot is too small and the Cambodia series too uncertain to demonstrate that agent-based simulation is generally unhelpful. It does show that adding more parameters now would not resolve the underlying problem.

## A model-versus-persistence check

The recorded design in [DESIGN.md](DESIGN.md) used the unanchored Cambodia pack with three borrowing values and three lower-level gates: nine candidate settings, two simulation seeds each, plus an independent synthetic-truth seed per setting. The two model indicators are any-level enrolment at primary and lower-secondary ages, not level-specific rates. Training used the five available 2000, 2005 and 2010 country-indicator observations; 2015 and 2020 were scored but were already examined in earlier work. The country pack includes paths and policy events after 2010, so this is retrospective and **not a blind forecast**.

The selected candidate's equally indicator-weighted training RMSE was **19.87 percentage points**. On four later observations its RMSE was **11.27 points**, versus **3.24** for carrying forward the 2010 observation. Primary-age estimates for 2015/2020 were 89.92/93.13 against 91.71/90.57 observed; lower-secondary-age estimates were 64.75/75.08 against 86.58/79.71. Two observations per series and two training-seed simulations are not a general comparative forecast evaluation. The country pack is informed by history, and simulated fixed-size cohorts differ from the observed population.

## An apparent break in the training data

The UIS archive labels Cambodia's total lower-secondary-age enrolment as 15.00% in 2000, 28.46% in 2005 and 85.23% in 2010. The [published Cambodia 2005 Demographic and Health Survey, Figure 2.2](https://niph.org.kh/niph/uploads/library/pdf/RP002_CDHS_2005.pdf#page=43), describes national attendance at **any school level**, and its chart shows approximately 82–94% for each sex at ages 12, 13 and 14. These are approximate chart readings, not computed survey microdata. Attendance differs from administrative enrolment and has a household sampling frame and uncertainty, but the size of this conflict makes a homogeneous time series doubtful.

In the same 2005 report, Table 2.5 reports 28.3% for net attendance **in secondary school** among 13–18-year-olds. The similarity to UIS's 28.46 is suggestive of a construct or reporting break, not proof of a particular cause or an interchangeable measure. The UIS archived metadata for the 2000, 2005 and 2010 NERT.2 rows names the same national submission and WPP 2024 population source; it does not explain the discrepancy. Do not infer a 57-point 2005–2010 jump in genuine any-level participation from this series without further verification. The UIS short name is still NERT, and the source was faithfully matched; matching a source label and value does not establish that each historical row used the same construct.

This concern limits the first MASSENG comparison, not just the model. As a **post-discovery sensitivity**, exclude the questionable 2000 and 2005 lower-age observations while retaining primary-age 2000/2010 and lower-age 2010. The same candidate is selected; training RMSE is 19.80 and later RMSE remains 11.27. Selecting on 2010 alone also selects the same setting and gives the same later RMSE. Neither sensitivity establishes that the remaining data, simulation or inputs are correct, and these are not independent tests. All settings are saved, so this calculation does not rerun the simulator.

## Can the procedure recover the model's own settings?

Each of the nine candidate settings generated one synthetic truth with a fresh random seed; its exact generating simulation was not in the training bank, although the correct discrete parameter value was an eligible candidate. Under the original five-cell screen, the selection recovered the exact combination in **4 of 9**, borrowing category in **6 of 9** and gate category in **6 of 9**. Three and two training-cell sensitivities recover the exact setting in 5/9 and 4/9. These are tiny, conditional simulations with one truth seed per setting and only two candidate seeds. They do not prove nonidentifiability, but they do not support confident claims about the true borrowing and gate mechanisms from a national enrolment curve. Truths between grid points, fresh structures, additional seeds, measurement error and demographic mismatch are untested.

## Verification and record

`run.py` completed 27/27 histories, 6.24 seconds reported engine-loop time, one thread, zero warnings and zero exceptions. It records the data and engine hashes, all aggregate trajectories, candidate losses, selection and the full recovery table in [results.json](results.json). [sensitivity.py](sensitivity.py) reads that saved result; [sensitivity.json](sensitivity.json) preserves its post-discovery alternatives. Three focused unit checks pass for scoring, non-use of test values during scoring, and complete saved runs. Existing engine unit tests from the stand-up are separate. No individual household records were read or exported; the survey comparison uses the published national report.

Reproduce from the worktree root with the environment and command below, choosing a new output path. The source snapshot remains local; test values and country scenario had prior exposure.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 nice -n 10 \
  ~/overnight-research-local/historical/.venv/bin/python \
  research/overnight-research-2026-12-23/masseng-standup/decision-pilot/run.py \
  --out /tmp/masseng-decision-new.json
```

The next useful evidence is an independent survey or administrative series with documented school-age, level, reference period and attendance/enrolment definitions; independent dates for school supply and cost changes; and a genuinely uninspected country/time comparison against persistence and drift. More simulations of this uncertain series do not by themselves resolve its construct, and a good fit would not identify a mechanism. A simulation could earn further work by matching a specific independent policy response, including outcomes and heterogeneity that simpler statistical comparisons miss.
