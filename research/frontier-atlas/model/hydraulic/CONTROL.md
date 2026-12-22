# Hard borders and overlapping control

Run with the dependencies in `hydraulic/requirements.txt`.

```sh
python hydraulic/control_experiment.py --draws 64 --years 2000
python hydraulic/control_summary.py
```

The model starts with two connected rival states in each region, on the same 12-district China and Europe geographies as [POLITIES.md](POLITIES.md). The starting partitions do not change across arms within the same region and seed. Regional data, shock draws and the accounting rules are the same in each arm. Floods, harvest shocks, mortality pulses and recovery are adapted from [CRISES.md](CRISES.md); they are stationary, synthetic inputs rather than fitted historical events. Northern and dispersed pressure profiles have the same total before local authority, size and fiscal stress adjust costs.

## Comparison

- **Hard instant:** A district has one sovereign claimant that can collect its full modeled tax potential. A new ruler gets this collection authority in the first fiscal year after accession. This makes the older hard-border assumption explicit.
- **Hard gradual:** Exclusive political control, but collection authority begins at 21% after accession and gradually changes. The residual remains local. This control distinguishes the effect of administrative lag from overlapping claims.
- **Overlapping:** The same gradual direct collection. A still-sovereign predecessor may receive an indirect share after losing nominal control, decaying with time and growing control by its successor. Alternatively, a fiscally stronger adjacent polity can receive limited tribute from a weakly administered district. This rival or predecessor share is bounded by the portion that the district does not already pay directly. The remaining tax potential stays local. This simplified version tracks at most one extra court alongside the nominal sovereign. It does not resolve competing local elites or multiple ranked overlords.

Tax potential is current agricultural output times the district fiscal-capacity rate. A collection share therefore describes the part of the current potential remitted, even if output itself is depressed. A hard-border government gets the same tax-potential ceiling as a gradual or overlapping government. Each yearly allocation explicitly checks that direct receipts, indirect receipts and the local share sum to that ceiling. Before political transfers, taxes pay spending and affect the sovereign's reserve and credit position. Persistent fiscal strain and poor reach slow collection; a district keeps its fiscal-capacity stock when it changes hands.

Control may be lost through a district becoming independent or moving to a neighboring polity. Only a terminal district in its current sovereign's geographic tree can change hands, and an accession must adjoin the recipient. One event per draw-year is selected from feasible stochastic opportunities. Solvent rivals can gain territory through exposure and fiscal asymmetry; weaker control increases modeled external pressure and raises the risk of breakaways. Alliances have repeated costs and potential aid but can lapse under a matched realignment draw. A nominal sovereign count continues to be available in all arms even when the fiscal footprint differs substantially.

## Accession ledger

Every district transfer to an existing polity is an accession. A breakaway creates a new polity and is not included as a conquest in the ledger. Fiscal receipts use the first full year after accession. The ledger includes amounts and shares at years 1, 5, 10, 20 and 50 if the ruler still controlled the district at the start of that fiscal year. It also records any indirect share the claimant had earned just before accession. Integration requires **at least 60% of the district's current tax potential remitted directly for five consecutive years**. The first year of confirmation is recorded. Reversal means a later change in nominal control before the end of a window. A transfer at the end of year 50 can still generate that year's tax but is classified as reversed by year 50. Gross tax excludes administrative costs; the run separately incorporates these in treasury balances.

Only accessions with a full 50-year observation window enter the fixed-horizon comparison. Some integrate and later reverse, so report those cases separately. Accessions can take place in different years or in different districts across the arms despite shared seeds; the conditional accession results describe endogenous event cohorts, not a paired estimate holding the accession event itself fixed. Run-level quantities can be paired by seed. This comparison tests the consequences of alternative accounting and transition assumptions on physical geography, not historical frequencies of conquest in Europe or China.

- `control-results/accession-outcomes.png` shows the four mutually exclusive 50-year outcomes.
- `control-results/tax-reach.png` shows the balance between claims and the strongest treasury's realized receipts.
- `control-results/accessions.csv` contains the timing, gross tax, collection share, and reversal records.
- `control-results/summary.csv`, `endpoints.csv`, and `checkpoints.csv` report regional aggregates and paired run-level outcomes.
