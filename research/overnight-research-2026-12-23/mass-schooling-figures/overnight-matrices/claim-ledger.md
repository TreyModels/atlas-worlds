# Manuscript claim audit in progress

| Manuscript comparison | Evidence and status |
|---|---|
| Figure 2 and Table A2, sequence across school levels | Historical thresholds measure order. The new completion diagnostic uses different data and measures continuation. Across the same 291 windows in 42 systems, no direction among primary, lower secondary and upper secondary completion cleared even an unadjusted 5% test. For primary first, one additional percentage point gained over five years predicted 0.24 points more lower-secondary progress after a one-year gap (95% interval −0.31 to +0.78). Reverse estimate 0.032 (−0.017 to +0.080). Neither comparison estimates a causal effect or directly tests the difference between slopes. |
| Table 1, primary intake and later secondary enrolment | Separate claim about pupil flows. See direction-111. The completion diagnostic cannot settle it. |
| Figure 5 and Table A3, economic consequences | Existing 16-test audit in observed-audit and textbook_macro_family.csv. Joint missing economic and schooling data remain to be assessed. |
| Figure 6 and Table A4, spending and growth | Matched-budget composition and pre-period growth require review against the archived pair diagnostics. |
| Table 2, household, employer and state signals | Pending claim-by-claim comparison of proxies, coverage and reverse timing. |

The completion diagnostic fits country and start-year effects to changes on reported endpoints only. Country-clustered CR1 intervals use a t reference with 41 degrees of freedom. Removing singleton groups reduces 301 windows in 47 countries to 291 in 42. Holm adjustment covers the six named directions within this diagnostic only. The windows overlap. Shared shocks across countries and differences in survey precision remain sources of uncertainty. Run observed_direction.py with NumPy, pandas and Rscript. The imputed pooled correlation and the adjusted observed coefficient differ in scale, sample and model.
