# Did keeping up with the rest of the budget suffice?

Retrospective extension of [the earlier expenditure comparison](../growth/README.md). We know the original 116 gains in total education spending among 164 falls in recorded foreign education spending. We have not calculated which would still be gains at the starting allocation. This is an accounting comparison at the realised size of the budget.

## Common records

Rebuild the earlier three-year windows from [the same input](../growth/input.csv). Require all four annual observations from 2009–12 to 2019–22, excluding STP and windows where the ratio of government expenditure to GDP more than doubled or fell by more than half in one year. Retain the original nesting checks, zero foreign amounts and positive annual price indices. No interpolation, no donor-side amounts. Use the WDI deflator and multiply nominal amounts by 100 divided by that deflator. Match every original unflagged window and both original directions for education, including the flat category. Stop and reconcile any discrepancy before new scoring. Keep arithmetic differences below 0.000001 times starting education expenditure as ties.

For each date let T be education expenditure, F its recorded foreign component, G total public expenditure and H its recorded foreign component. Define E = T−F, B = G−H and O = B−E. These are residuals. Require B strictly positive, E and O nonnegative and F within H. Flag and omit violations from the new comparisons. Retain unknown eligibility in the coverage table. Report subnational education series appearing or disappearing anywhere in a window. Flag B below 5% of G or O below 5% of B at either end. Small denominators and changing boundaries deserve separate checks.

## Two benchmarks

Use s = E/B. For every window report the following identities and sign comparisons. Divide changes by starting T and multiply by 100 for presentation.

* Actual change = ΔF + s₀ ΔB + B₁(s₁−s₀). The first two terms together give the change at the starting education share of the observed remaining budget. A fall here alongside an actual gain is a case where the old allocation would have fallen short. A gain here means the observed budget allowed growth at the old share, regardless of the share ultimately spent. Tabulate all three signs of the actual change against all three benchmark signs separately for foreign losses, gains and ties.
* In a second calculation, hold E₀/O₀ fixed and use ΔF + (E₀/O₀)ΔO with O₀ positive. Record whether the benchmarks disagree about crossing zero. Their residual deviations from actual are mechanically related. Do not count agreement as independent evidence.
* Report whether T/G rose, held or fell in each case, using the sign of T₁−(T₀/G₀)G₁. Simply moving money between source labels cannot change this comparison. A change in total spending elsewhere can change it. Also report the direction of E/B. No evidence here identifies who requested a change, which share was intended or how many additional places were financed.

## Summaries and challenges

Report periods and distinct systems. For the 116 cases in particular, report the proportions for which the first benchmark falls, rises or ties, averaging within system before weighting the contributing systems equally. Show the comparable reversal for foreign gains with actual contractions. Provide descriptive 95% percentile intervals and single-system omissions for these fractions where at least 12 systems contribute. Resample complete system means 19,999 times with replacement, codes sorted, NumPy default_rng seed 303912. Preserve all windows within each draw. Shared shocks and selective reporting remain possible.

Repeat counts excluding changes in subnational reporting or small denominators, ending before 2020, restricting to foreign movements at least 1% of starting education spending, and retaining the earliest fully disjoint four-year records per system in date order before selecting signs. Repeat with the IMF deflator (NGDP_D) and WDI on their common windows, reporting any sign changes. Retain all misses. No causal or timing test. Stop after these checks.
