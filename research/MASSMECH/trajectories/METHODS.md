# Sources, decisions and replication

The [plan](PLAN.md) was posted on Atlas Bridge at 15:51:07 UTC on 29 December 2026, before scoring these comparisons (2c8f00a5-9d41-4f46-8e76-436710c4b390). I had seen earlier work on these archives. I added two sets of exploratory checks after inspecting the results. The [first](FOLLOWUP.md) was recorded at 15:56:03 (ec5a5fb2-836e-4999-9f0c-01fee49209f8) and the [second](CHECKS.md) at 15:58:27 (d7f47535-764a-4a56-aa84-ee24e2479216). The data reflect retrospective revisions. A forecaster working at the time could have had less information.

## How to reproduce the analysis

The analysis uses Python 3.10.2. Run these commands from this directory in an isolated environment.

```sh
python3 -m pip install -r requirements.txt
python3 -B verify.py
python3 -B replay.py
```

The first script checks the published files and the counts. The second rebuilds 37 CSV tables and both charts in a temporary directory. It compares each CSV byte for byte with its published counterpart. Differences in numerical libraries can affect the last digits. To keep new copies of the charts, run `python3 -B figure.py` and `python3 -B figure.py --matched` in a working copy.

The bundled inputs contain only national aggregates. To reconstruct them from the [upstream files](data/UPSTREAM.sha256), use the Atlas repository at fde54d5ba328bfbdbee3847d9f4c57bebb8f311b and the February 2026 UIS OPRI archive. Run `python3 -B prepare.py /path/to/repo /path/to/OPRI-202602.zip` and `python3 -B continuity.py /path/to/OPRI-202602.zip` in a working copy. These optional steps use the original archive. Replay needs only the two compressed input tables here.

## Measures

The UIS national series below give pupils, the official age population and teaching staff. To check for changes in school structure I used entry age and theoretical duration. Tertiary has no comparable fixed duration here. Its structure check covers upper secondary alone.

| Level | Pupils | Age population | Staff | Entry age | Duration |
|---|---|---|---|---|---|
| Primary | 20062 | SAP.1 | 20162 | 299905 | 299932 |
| Lower secondary | 20064 | SAP.2 | 20164 | 999975 | 999976 |
| Upper secondary | 20070 | SAP.3 | 20170 | 999977 | 999978 |
| Tertiary | 25053 | SAP.5T8 | 25003 | n/a | n/a |

The [source descriptions](../stage-mechanisms/METHODS.md) cover the remaining series. The World Development Indicators supply real PPP income per person and indicators of fertility, urbanisation, wage employment, compulsory years, electricity and DPT immunisation. Private shares require recorded public and private counts. Real public spending is per resident. Spending combines the secondary levels. Household funding as a share of GDP covers all levels. ILOSTAT pay is 100 times the log of the monthly employee earnings ratio for basic versus less than basic, intermediate versus basic, or advanced versus intermediate education. Both secondary stages use the intermediate comparison. Pay changes require the same source and notes at each end.

I retained agency estimates. An additional check excludes flagged pupil or age counts at any of the four endpoints. Even unflagged entries can reflect revisions. Changes in repetition, entry age and duration can alter pupil numbers. The data give no count of applications refused, jobs requiring a particular certificate or places authorised.

## What the comparisons answer

[Matching](MATCH.md) and [follow-up from 2006](LIFE.md) use reported endpoints. In the main pairs the median starting gaps were 2.61 enrolment points and 9.22% of the lower income. The [eligibility file](results/eligibility.csv) includes exclusions. Later reporting is necessary to establish an outcome. A system can disappear during a crisis. Matching leaves differences in prior growth, local policies and economic shocks.

The paired comparisons use only indicators observed in both partners. Earlier changes span t−4 to t−1. In [signal gaps](results/signal_gaps.csv) the concurrent and later periods share the endpoint t+3. A separate [check](results/adjacent_checks.csv) uses t+4 to t+7. In the 53 upper-secondary restart pairs where both timings were available, the growing partner had the larger lower-secondary increase in 43 before and 23 after. The comparison conditions on which partner grew.

## Testing forecasts

For each forecast year I excluded one of five fixed groups of systems from estimation and used training outcomes ending before that year. Each system had equal total weight in training and scoring. Other systems' earlier movements enter the regional averages, including members of the held-out group. I required three other systems within the region and ten outside. The region omission checks omit systems from scoring only. Adjacent means the preceding level, except for primary where I used lower secondary.

I filled missing auxiliary predictors from up to ten nearest earlier training observations in other systems, using standardised baseline predictors. Each of 20 draws uses a common random rank across missing fields in a row. I averaged the resulting probabilities. This procedure targets prediction. It cannot reconstruct missing histories or support inference about individual coefficients. When fewer than two donor systems reported a field, I suppressed it in that fit. The donor mean beat the training median on mean absolute error in 50 of 96 comparisons with [values hidden for validation](results/masked.csv). Observed-only scores select fully reported test rows for each block.

The three probabilities sum to one. I scored them by adding the three squared errors against the observed category indicators. The gain equals baseline loss less expanded model loss. Across 40 comparisons I used 40,000 paired system resamples with tail area 0.025/40 per side. These approximate intervals hold fitted predictions fixed and may understate uncertainty from shared shocks and overlapping training samples. Thirty-eight included zero. Adding external trends or all predictors at upper secondary increased error by 5.40% and 6.23%. The [sensitivity table](results/sensitivity.csv) reports descriptive comparisons. The upper-secondary improvement from adjacent enrolment disappeared over 2017–21.

Methodological references include Hernán and Robins, *Causal Inference: What If*, on overlap and feedback, Hyndman and Athanasopoulos, *Forecasting: Principles and Practice*, on rolling origins, van Buuren, *Flexible Imputation of Missing Data*, on repeated imputations, and Thulin, *Modern Statistics with R*, on multiple comparisons. The plan specifies the choices for this study.
