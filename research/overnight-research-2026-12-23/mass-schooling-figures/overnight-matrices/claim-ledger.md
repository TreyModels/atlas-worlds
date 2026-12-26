# Manuscript claim audit in progress

| Manuscript comparison | Evidence and status |
|---|---|
| Figure 2 and Table A2, sequence across school levels | Historical thresholds measure order. The new completion diagnostic uses different data and measures continuation. Across the same 291 windows in 42 systems, no direction among primary, lower secondary and upper secondary completion cleared even an unadjusted 5% test. For primary first, one additional percentage point gained over five years predicted 0.24 points more lower-secondary progress after a one-year gap (95% interval −0.31 to +0.78). Reverse estimate 0.032 (−0.017 to +0.080). Neither comparison estimates a causal effect or directly tests the difference between slopes. |
| Table 1, primary intake and later secondary enrolment | Separate claim about pupil flows. See direction-111. The completion diagnostic cannot settle it. |
| Figure 5 and Table A3, economic consequences | Existing 16-test audit in observed-audit and textbook_macro_family.csv. Joint missing economic and schooling data remain to be assessed. |
| Figure 6 and Table A4, spending and growth | Matched-budget composition and pre-period growth require review against the archived pair diagnostics. |
| Table 2, household, employer and state signals | Pending claim-by-claim comparison of proxies, coverage and reverse timing. |

The completion diagnostic fits country and start-year effects to changes on reported endpoints only. Country-clustered CR1 intervals use a t reference with 41 degrees of freedom. Removing singleton groups reduces 301 windows in 47 countries to 291 in 42. Holm adjustment covers the six named directions within this diagnostic only. The windows overlap. Shared shocks across countries and differences in survey precision remain sources of uncertainty. Run observed_direction.py with NumPy, pandas and Rscript. The imputed pooled correlation and the adjusted observed coefficient differ in scale, sample and model.

## Figure 6 and Table A4 follow-up

The total-budget comparison reproduces the published median growth difference of +0.41 percentage points per year. Comparing each pair with itself, its later growth difference was typically 1.41 points above its pre-divergence value but 0.47 points below its value during the spending divergence. Only 3 of 11 differences widened further. After excluding pairs involving Ukraine, Lebanon or Iran, 2 of 8 widened further. This timing allows growth to have financed spending, a shared cause, or an early spending effect. The matches cannot distinguish them. Comparing median within-pair changes avoids assuming that the same pair supplies each period’s median.

For tertiary budgets, just 1 of 12 differences widened after divergence. Different countries enter the stage-specific samples. Repeated countries, post-hoc selection and small samples limit inference. These are descriptive changes, with no random assignment or independent-pair significance claim. The reverse causal question needs variation selected on growth rather than spending. No new values were missing in these matched records. Run budget_timing.py to reproduce the pair-level evidence and all omission results.
