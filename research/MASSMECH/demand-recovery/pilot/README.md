# What started the expansion and what kept it going?

In 64 simulated histories of upper secondary schooling, families first wanted more schooling and the state subsequently paid to expand provision. An observer who could see changes in enrolment, the private share of the rolls, public expenditure, relative pay and income got both parts of that history right 33 times. When the state moved first and households sustained the expansion, the observer got both parts right 39 times out of 64.

Each of these histories covers 187 systems. One explanation applies across the entire group in each period. The observer had seven alternatives, including firms wanting better trained workers, firms raising the qualifications needed for a job, regional imitation, common economic development and a process in which the three actors reinforced one another. The observer knew when the second period began.

## How often could the observer tell?

Each row gives the percentage of 3,136 previously unseen histories classified correctly at one level. The experiment uses the years when each indicator could be compared in the international data. Only the income changes, regions and patterns of availability come from actual systems. All the schooling, spending and relative pay changes are simulations.

| Level | Initial impetus | Later impetus | Both right | Both right when processes overlap |
|---|---:|---:|---:|---:|
| Primary | 73.8% | 74.2% | 55.3% | 6.4% |
| Upper secondary | 77.6% | 80.5% | 63.3% | 7.1% |
| Tertiary | 76.6% | 82.5% | 63.6% | 6.5% |
| Guessing with equal chances | 14.3% | 14.3% | 2.0% | 2.0% |

With enrolment alone the observer got both parts right about 12–13% of the time. Having all five series every year raised that figure to 75–84% when the processes were distinct. The model gives the observer clues, including an assumed link between demand for productive workers and relative earnings. The comparison across levels also reflects differences in how much room systems had to grow.

In the last column all seven processes operate together. Each history retains a quarter of its distinctive impulse and takes the other three quarters from the same mixture. The observer still applies the rule learned from separate interventions. Having all five series every year now gives 6.4–6.8% correct on both decisions. A rule that works with distinct interventions transfers poorly to these mixtures. This test leaves open what could be learned by training directly on mixtures.

Consider the 448 upper secondary histories where a change in job eligibility started the expansion, before mixing the processes. The observer recognised 265. In another 102 the observer attributed the expansion to families, and in 62 to employers seeking more productive workers. A family can want the extra year of schooling because the employer has changed the minimum qualification. Enrolment by itself tells us little about who moved first.

The [advance plan](PROTOCOL.md) required at least 70% correct in each period and 50% for every explanation at each level, including the harder test. All six distinct cases with historical gaps met that rule. All six mixed cases missed it. Monte Carlo standard errors for the two columns reporting both decisions were 0.82–0.85 and 0.42–0.44 percentage points respectively. Those errors describe the simulation runs. The exercise gives no grounds for assigning motives to actual countries or dating their first expansion.

## Read or reproduce

[Methods and source notes](METHODS.md) explain the textbook consultations, equations, measurement gaps and assumptions. The original and blended tests have stress values 0 and 1. In the tables, historical means synthetic outcomes with the gaps in published series. Accuracy is a fraction. The two periods are 1999–2011 and 2012–24. The test worlds are paired across methods and levels.

* [Performance](performance.csv), [confusions](confusion.csv), [recall and precision](class_rates.csv), [ordered pairs](ordered_pairs.csv), [paired differences](differences.csv) and [decision rule](thresholds.csv).
* [Counterfactual check](interventions.csv) gives the difference in mean simulated enrolment in 2011 or 2024 when the corresponding intervention is removed. Each effect is the original minus the removal, in percentage points. All seven routes increased enrolment on average at each level and date.
* [Coverage](coverage.csv) and [counts by correlation](feature_counts.csv) describe the fixed design. The files predictions.csv.gz and effects.csv.gz permit independent arithmetic checks. The signed family minus state score is an optional diagnostic saved alongside the seven-way prediction.

Run in a copy of this folder. The first three commands verify the saved results and inputs. The fourth regenerates the pilot offline in about 35 seconds on the original machine with one thread. The fifth rechecks the regenerated tables.

```sh
shasum -a 256 -c MANIFEST.sha256
python3 -B audit.py --verify
python3 -B checks.py
python3 -B pilot.py
python3 -B audit.py --verify
```

The recorded environment used Python 3.10.2, NumPy 1.24.3 and pandas 2.3.3. The included design.csv suffices for replay. To reconstruct it separately, run `python3 -B extract.py /path/to/research/MASSMECH` on the archived source revision and check `shasum -a 256 -c CODE.sha256`. Protocol and code hashes record the local freezes before simulation. The independent arithmetic checks in checks.py were added after scoring.
