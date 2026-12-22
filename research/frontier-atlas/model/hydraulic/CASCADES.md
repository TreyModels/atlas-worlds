# Cascades of consolidation

Run from the project root using `hydraulic/requirements.txt`:

```sh
python hydraulic/cascade_experiment.py --region europe
python hydraulic/cascade_experiment.py --region china
python hydraulic/cascade_summary.py
```

The North-pressure study runs 48 draws for each factor combination and geography, for 2,000 synthetic years. Each run starts with two or seven states over the same 12 districts described in [POLITIES.md](POLITIES.md). Both geographies use identical mechanism rules and paired climate, pandemic, and political random streams. Each start and geography reuses the same partition across all arms. The maps are geographic proxies, not historical starting jurisdictions. Exposure to the northern side of each study window is a controlled geographic proxy rather than a reconstruction of invasions.

## How a cascade can happen

- A fiscal capacity stock, representing an abstract mix of administration and standing force, decays and has a maintenance cost. Both arms can invest income collected from their established districts. With reinvestment enabled, rulers can also invest taxes actually collected from later acquisitions. Both arms can spend new tax receipts on general obligations. No particular ruler has a preset advantage.
- Floods reduce current production. Pandemic episodes are aggregate labor losses with gradual recovery and no transmission model. Political challenge takes place after output, fiscal receipts and current resources have been calculated. Relative capacity, local fiscal stress and local output loss affect the probability of a challenge and of its success. The natural-shock control removes distinct flood and pandemic episodes but preserves ordinary harvest variation and every random draw. A depressed-output defeat may therefore appear in a control run.
- Balancing coalitions supply limited abstract defensive capacity to neighbors of the strongest state when at least two such rivals exist, subject to a shared political draw. This tests a coalition constraint; it does not reproduce the earlier bilateral aid model.
- A challenge can transfer an individual district. When relative weakness, fiscal strain and loss of a center align, an abstract collapse draw can transfer the entire remaining state at once. This is a probabilistic rule, not a predetermined territorial-size threshold. A final one-district loss also counts as an absorption. Disconnected remnants become local successor states. Fiscal strain, lost output and weak administration also make independent breakaways possible. All resulting sovereign units are checked for connectedness.
- The new ruler starts with low collection authority and must integrate the districts gradually. The polity keeps running after an absorption or breakaway. The first time a unified polity appears, it faces a scripted succession test 12 years later. If the first unified polity is still intact, the test reduces accumulated capacity and authority and increases fiscal strain. A polity that breaks up before the test counts as failing the durability criterion. Runs without enough follow-up are excluded from the 40-year durability count.

## Outcomes

**Rapid consolidation** means the first unification includes at least two district gains and at least one whole-state absorption in the preceding 25 years. The narrower **Qin-like** marker requires a start with at least three states, at least 50 years before first unification, and at least three absorptions in the final 25 years. This is a model criterion, not a fitted chronology. Follow-on gains count additional successful territorial gains in the 25 years after the first. The conditional paired contrast includes only seeds with follow-up in both arms. A whole-state absorption metric includes both sudden collapse and absorption of the last remaining district. Durability requires uninterrupted unity from the imposed succession onward for 40 years.

All runs use prospective definitions and are scenario results, without historical calibration. The parameterization retains simplified geography, single-year political resolution, and abstract resource constraints. Political effects are conditional on the collapse and financing rules.

In `cascade-results/`, regional summaries give endpoint and event counts. `paired-contrasts.csv` changes one lever at a time holding seed, geography, initialization, and the other two levers fixed. `consolidation.png` plots mean state counts across the run. The regional event tables record the political sequence for seed 7; the endpoint tables cover every seed.

A focused companion run separates the natural hazards for the seven-state starts with reinvestment and coalitions enabled:

```sh
python hydraulic/cascade_hazards.py
```

It writes `cascade-results/individual-hazards.csv` for flood-only and pandemic-only variants. The same seeds in the main endpoint files provide both-shocks and neither-shock comparisons. Ordinary harvest variation is present in all four.
