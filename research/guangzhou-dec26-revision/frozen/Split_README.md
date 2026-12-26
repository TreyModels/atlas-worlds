# Guangzhou family-background sensitivity analysis

Reproduction from the guangzhou-final directory on Linux with Python, NumPy and pandas

    OPENBLAS_NUM_THREADS=1 python splits.py
    python summarize_split.py

The bundled upstream modules come from TreyModels/atlas-of-education, tag guangzhou-wp-2026-12-04, research directory. reference.csv selects the first 16 columns of final_arms.csv. The two scripts above are new. The published manuscripts and tagged baseline are unchanged.

## Design

The unit of comparison is the draw ID. Each of the 342 retained settings contributes its original pair of coefficients and seven replacements A through G at two externally imposed boarding probabilities. The original boarding probability is 0.846, based on public bed capacity. The alternative 0.73 is a scenario near the midpoint of the proposed occupancy range. The assignment stream is unchanged. The realised fraction varies by draw. Each cohort contains 40,000 pupils. The 5,472 runs share random numbers within draw. No new empirical observations enter.

A through G set TAL_WEALTH to 0, .05, .10, .15, .20, .25, .30 and HOME to .30 minus that value. This fixes the direct coefficient on local log wealth in starting ability plus early home input. The residual loading changes with rho. Wealth for starting ability excludes the non-local shift. Tutoring returns depend on starting rank. Home inputs and ability persist differently, and the model ties continuing help to HOME. These are model-consistent interventions rather than an exact relabelling. The original pair varies by draw and generally sums to a different value.

The script checks the original 84.6% arm against the archived S, Sstar, T, poor40, rich40, R2zk, pre_share, post_share, recipient mean and regression coefficient to 1e-11. Each arm applies the original screens. Rechecking a selected set cannot recover draws excluded by the original calibration.

## Files

splits.csv has one row per draw, specification and boarding probability. gap = 100 times the rich minus poor placement probability among local pupils in the full cohort's current top tenth of modelled ability. The upper and lower 40% refer to local household wealth. fixed holds the original draw's top tenth membership constant. everyone removes the ability restriction. decile uses wealth tenths and the current top ability tenth. overlap compares the current and original top tenths cohort-wide. rich and poor rates are fractions. T uses the top fifth of starting ability standardised across ten bands, S uses the corresponding zhongkao bands, and Sstar adjusts for both scores and ability. beta and shortfall match technical section F9c. Shares and R2zk are fractions.

summary.csv contains medians apart from counts. all uses all original draws. screened retains each row passing the four screens and local ceiling. common uses the intersection across A–G and both boarding rates, then shows the original comparator on these same IDs. The original 73% comparator is not a condition of membership. neg counts nonpositive adjusted estimates and below counts estimates below the recipient mean. wealth_pass and post_pass count age-15 and senior tutoring passes separately. G_minus_A.csv compares endpoints within each draw. Quantiles describe the distribution across assumptions. No Shapley values were recomputed.

Interpretation requires care. A fixed baseline group follows the same synthetic pupils even when their assigned ability changes. It is a tracking diagnostic, not another measure of equality conditional on current ability. Comparing median gaps separately differs from the median of paired changes.
