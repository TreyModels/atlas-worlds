# Recurrence experiments · 22 December 2026

This continuation leaves the c12e41e checkpoint unchanged. I will first check what the saved histories support, then change initialization, and only then impose comparable collapses and vary what survives them. The experiments concern this model's behavior. They do not estimate historical probabilities of reunification.

## 1. Measurement, declared before computation

Use both saved economic-control and local-autonomy histories, all 24 seeds in each region. Cross entry areas of 0.5, 1 and 2 million km² with minimum high spells of 0, 10, 25 and 50 years and exit areas of 100% and 80% of entry. A qualifying spell requires observed area at or above entry at every five-year observation from onset through confirmation. Once confirmed, a region remains consolidated until area falls strictly below exit. A return needs another qualifying high spell. The zero-duration, equal-entry-and-exit case must reproduce the published counts.

Date events at confirmation; retain onset dates separately. Report formation, eligible losses, observed returns, unreturned intervals, exposure and administrative censoring. Fixed-horizon return fractions at 100, 250 and 500 years include only losses with that much possible follow-up, whether or not a return occurred earlier. Also report descriptive Kaplan–Meier estimates; repeated losses within a run are dependent and receive no independent-event significance test. The regional ledger cannot establish successor identity or territorial overlap: polity observations are every 25 years and cell snapshots were not retained.

## 2. Initialization uncertainty, declared before simulation

Use fresh dynamic seeds 101–108; keep 109 onward unused for later confirmation. Run the unchanged local-autonomy rules for 2,000 years with three map realizations (501–503) for each alternative. Compare with the original-map control on the same dynamic seeds. These are exploratory sensitivity tests, not fitted ancient maps.

* Fill originally unassigned inhabited cells with connected synthetic governments at target domain areas of 20,000 and 60,000 km². Preserve identified governments. Targets describe the partition's typical scale, not a hard bound on every polity.
* Hide spatial patches of 25% or 50% of originally assigned land, selected without reference to simulation results. Hidden cells become unassigned under the existing rule. Record actual area and population coverage; matching removed shares of known land does not equalize the regions' original coverage.
* Replace initial political assignments with synthetic connected governments at both target scales over all land. Shared target sizes standardize approximate fragmentation; different coastlines and components prevent exact matching of state-size distributions. This isolates geography conditional on those synthetic starts, not geography in general.

Keep population, farming, graph, political rules and dynamic draw schedule fixed. Record changed initial coverage, realized government sizes, endpoints, formation and recurrence with the stage-one definitions. Compare alternatives with their own seed-matched controls; map realizations are uncertainty dimensions, not additional independent historical observations. Do not infer historical government boundaries from generated patches.

## 3. Controlled collapse, declared before branching

On the original-map local-autonomy runs with fresh seeds 101–108, save the first same-polity million-km² state sustained for 50 years, if it occurs by elapsed year 1,500. Continue each saved configuration for 500 years from the same clock, with shared future cell draws. Keep failed qualification visible. This is a selected sample of naturally formed states; it is not a matched cross-region sample.

Compare an undisturbed continuation with four-way territorial fragmentation. Use two rounds of area-weighted spatial bisection along the principal axis to divide the focal state's domain into four approximately balanced parts; retain the original ID for the largest part and assign three successor IDs. Disconnected holdings can share an ID, as in the original model. This implementation replaces the preliminary spatial-centers description before any branch results are computed. Record realized split shares, location, initial fiscal capacity and every outcome. A split may leave a successor above the absolute threshold, so report both million-km² consolidation and durable control by the same polity of 80% of the former state's in-window footprint. No map-size claim substitutes for overlap. Distinguish the original ID, immediate successors and other governments. The 500-year follow-up is equal for every selected configuration.

## 4. Institutional inheritance, declared before branching

Cross the same fragmentation with local collection authority retained versus reset to 0.25 and a shared administrative network absent versus retained. The network is a new, explicitly hypothetical rule: on the frozen former-state domain footprint, authority recovers with a 20-year rather than 40-year time constant while an immediate successor rules the cell, and transfers between immediate successors retain local authority. It represents shared records and procedures, not a separately modeled transport graph. The network adds no land, conquest bonus, revenue rate or imposed historical outcome. It can strengthen independent successors as well as a reunifier. A reset arm still has the ordinary 40-year recovery, so 'lost' means a disruption to capacity, not permanent erasure.

Include undisturbed continuation and fragmentation with unchanged authority/no network as controls. Measure 50-year sustained reconsolidation, former-footprint overlap, collection on the footprint, successor identity, largest-fragment share and unreturned follow-up. Compare branches within a saved state. Additional branches do not increase the number of independently generated states. If too few European states qualify, report that limit rather than alter the selection rule after observing it.

## Validation and scope

Before interpreting new simulations, replay existing local-autonomy trajectories exactly, check mass and ownership invariants, and test the measurement state machine on artificial histories with known events. Check that saved-state continuation reproduces uninterrupted execution. Save small numeric snapshots and per-branch ledgers; do not overwrite published files. Any reduced design, corrected definition or implementation change will be recorded before its results are interpreted.
