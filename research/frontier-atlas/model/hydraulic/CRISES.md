# Political turnover under recurrent crises

Run from the project root with the dependencies in `hydraulic/requirements.txt`.

```sh
python hydraulic/crisis_experiment.py --draws 96 --years 2000
```

Europe and the China study window reuse the catchment data and twelve connected geographic districts described in [POLITIES.md](POLITIES.md). Each draw starts with two rivals with roughly balanced population. Each region reuses its exact initial partition across all controls. Regions, profiles, and controls share parameter draws and common random numbers. Both the northern and dispersed pressure profiles hold their total external-pressure load constant before fiscal and territorial modifiers. The model steps through 2,000 stationary synthetic years.

## Random processes

- **Harvests and floods.** District-specific annual harvest multipliers run from 0.78 to 1.20. Flood shocks have a common component within the dominant basin of each modeled district. Exposure rises with a drainage-area proxy based on HydroBASINS. A flood reduces current output; the event probabilities and losses are constructed assumptions without a historically estimated return period.
- **Pandemics.** Pan-regional labor-loss episodes recur at randomized intervals 45–140 years apart after the first onset between years 26 and 85. An episode lasts two to five years and applies a sampled annual labor loss in the range 2.5%–7.5%, with a modest market-access modifier. The labor stock recovers gradually. These are generic aggregate demographic shocks. No pathogen or transmission process is modeled.
- **Breakaways.** Unmet fiscal obligations above the modeled credit limit accumulate a strain stock that decays during better years. Breakaways are stochastic draws whose hazard increases above a strain threshold. Current flood loss and the pandemic-related labor gap amplify the hazard. The control switches off breakaways but leaves politically negotiated cession active.

## Political process

- Each government collects from its own districts and keeps its own reserve and debt balance. A state needs more than one connected district for an individual district to break away. Only terminal districts in the polity's geographic tree can leave individually, preserving connectivity.
- A border can change when a financially strained state cedes a terminal district to a neighboring solvent polity outside its current pact, or when that district becomes independent. Ceding the last district ends a polity. The run continues after a polity exits, which allows later reconsolidation and fragmentation. These are stylized transitions, not a reconstruction of strategic conquest or revolutionary organization.
- The recipient inherits the district's fiscal-capacity stock. Its collections from that district initially fall and recover gradually. The model moves a limited share of positive balances with the district but leaves its share of outstanding liabilities behind, except that an extinct polity exits the simulation.
- Adjacent governments may make mutually preferred agreements. They split modeled fiscal savings after treaty costs, renew at a discount and can provide bounded aid to a partner near its credit limit. They retain their own districts and treasuries. A government has at most one partner in a given year.
- Fiscal capacity responds to inter-polity rivalry and local market access, and accumulates or decays gradually. Rivalry incentives are lower under an active pact. In the no-learning control the stock stays at its baseline.

The full arm is compared with removal of floods, pandemics, breakaways, fiscal learning, alliances, and both natural hazards together. Mutual-pact bargaining is implemented. Subordinate allies, tribute, weak-state political succession, and asset handovers richer than the district capacity and balance rules are outside this iteration. The policies and shocks are stylized. Results are scenario counts, without historical calibration or validation.

## Outputs

- `crisis-results/turnover.png` shows the number of polities over time.
- `crisis-results/summary.csv` reports mean events and terminal outcomes in each arm.
- `crisis-results/paired-effects.csv` reports full minus control within the same draw.
- `crisis-results/endpoints.csv` gives outcomes per seed. `example-events.csv` is emitted if the representative full-arm seed has transfers or breakaways.

## Stress diagnostics

`python hydraulic/crisis_stress.py` repeats the same 96 draws under northern pressure. Without alliances it separately removes floods, pandemics, and both. A second comparison increases frontier pressure by 50% with alliance rules in place, then removes natural hazards or breakaways. This pressure increase is a sensitivity scenario rather than an estimate of stronger historical threats. Outputs are in `crisis-stress-results/`.
