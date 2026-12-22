# Two-state alliance and fiscal-learning experiment

Run `python hydraulic/alliance_experiment.py --draws 384 --years 2000` from the project root using the dependencies in `hydraulic/requirements.txt`. This browser-free experiment reuses the European and Chinese HydroBASINS catchments, climate and terrain proxies, and the 12-district geographic partitions described in [POLITIES.md](POLITIES.md).

Both regions start with two connected, approximately population-balanced polities. For each shared seed and geography one partition is used across all mechanism arms and both frontier pressure profiles. The same 384 parameter sets, harvest sequences, external pressure multipliers, and rivalry shocks are reused for both regions. Each profile distributes the same pressure budget across catchments before state size and exposure affect its cost. North concentration and four-direction dispersion are experimental scenarios. Neither is a reconstruction of actual historical pressure.

## Four paired arms

All arms pay administrative, external-pressure and interstate rivalry costs. All begin with fiscal capacity 0.10, have identical rules for accumulating reserves, and can borrow at the sampled interest rate up to the same function of their initial tax base.

1. **Rivalry:** Fiscal capacity remains at its starting value and there is no alliance option.
2. **Tilly:** Rivalry and a geographic market-access proxy raise the target level of fiscal capacity. Capacity moves gradually toward that target, with a transitional training cost. This arm has no alliance option.
3. **Alliance:** Each state can enter or renew a pact if its own fiscal cost falls. The treaty reduces existing external-pressure costs by a sampled fraction and interstate rivalry expenses by 60%. Both states pay a treaty administration cost; an existing pact is cheaper to renew. It does not change political borders, pool debts, or permit transfers between treasuries. Learning is off.
4. **Tilly + alliance:** Both mechanisms operate. The pact reduces the fiscal-learning stimulus to 55% of its unallied value. Even with that reduction, a pact can improve survival by cutting current spending.

Each state's reserve and debt balance evolves individually. A state fails after three consecutive years in which its outlays would exceed revenue, reserves and available credit. An unmet fiscal obligation is recorded by this strike counter; debt itself is capped at the credit line. We stop tracking the survival of the original pair after the first failure. The failure is a modeled loss of fiscal viability, not a reconstruction of conquest or a simulated merger. Surviving pairs are censored at year 2,000; the median first-failure year in the summary applies only to runs that fail. Territory stays fixed while the original states survive.

Timing, geography, and productivity are stylized. The model supplies neither actual historic state borders nor dated changes in technology, administrative capacity, or war. Treaty savings and rivalry-induced learning are assumptions. A run tests when their benefits outweigh the costs under separate fiscal constraints. Parameter draws are a scenario ensemble rather than estimated historical probabilities.

## Reading the paired output

- `results` for this experiment live in `alliance-results/`.
- `paired-effects.csv` identifies saves and losses: a save means that flipping one mechanism preserves the original pair through the end of the run when it failed under the matched control. Pressure bands are below 0.10, 0.10–0.16, and at least 0.16 in total modeled pressure before geographic and polity modifiers. Each pressure profile uses the same draws in each band.
- `saved-pairs.csv` lists the individual counterfactual failures for each save.
- `summary.csv` and `checkpoints.csv` give survival counts. `endpoints.csv` records seed-level outcomes and parameters. `two-state-survival.png` plots each survival curve.
- The modeled agreements are renewed annually. High persistence is partly a consequence of the assumed repeated cost savings and lower renewal cost; no political commitment shock breaks a fiscally advantageous treaty.
