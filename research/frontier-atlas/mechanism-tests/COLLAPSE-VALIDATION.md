# Independent collapse component validation

All128 saved runs passed the checks below. The validation read the saved metadata, regional trajectories, per-polity trajectories, per-bidder transfer records and numeric endstates independently of the experiment summarizer. No simulation code or outputs were changed.

## Transfer budgets

Across12,800 five-year transitions, ordinary gross acquisition area and coordinated expected acquisition area agree to floating-point tolerance. The largest absolute discrepancy was1.0914e−11km². Every one of60,647 bidder records also preserves its conditional expected acquisition area. Grouping bidder records by transition reproduces the regional ordinary, expected and realized transfer-area totals, including transitions with no bidder records.

This establishes a **conditional expected gross acquisition budget**, measured before endogenous secession. It does not require realized coordinated transfers to equal the ordinary realization. Coordination changes correlation and variance, and changed ownership can subsequently change future budgets and secession outcomes. It does not establish equal cumulative realized conquests across treatment histories or equal net territorial gains after secession.

## Frozen-engine replay

For each of eight seeds and both initial-capacity treatments, no-coordination/no-inheritance branches match the previous no-network branches. No-coordination branches with both inheritance components enabled match the previous combined-network branches. These are32 complete500-year comparisons.

All19 shared regional columns match by exact numeric array equality at all101 observations. All four new per-polity columns match the prior per-polity ledger exactly. Every saved numeric endstate array, including ownership, population, authority, agreements and clock, also matches exactly. This is stronger than comparing endpoint medians or rounded summary tables.

## Basic integrity

Each run has101 observations spanning0–500years in five-year steps; transfer audit values are absent at the terminal observation because no next transition occurs. Endpoint ownership IDs are nonnegative and below the next-ID counter, populations are finite and nonnegative, and collection authority lies in[0,1]. Recorded largest former-footprint shares and collection ratios remain within[0,1] at every observation.

No material discrepancy was found. Machine-readable counts, compared fields and tolerances are in `COLLAPSE-VALIDATION.json`. These checks validate implementation and replay, not the historical plausibility of the coordinated-transfer rule or a regional comparison: all eight selected initial states are East Asian.
