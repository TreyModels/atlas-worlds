# Massification and Its Mechanisms — review revision

The [paper (PDF)](../global-drafts/Massification%20and%20Its%20Mechanisms%20-%20revised.pdf) and [editable manuscript](../global-drafts/Massification%20and%20Its%20Mechanisms%20-%20revised.docx) use the preceding manuscript at f92adec6. New computations are retrospective. They use records already available to the study.

| Change | What the revision reports |
|---|---|
| 1. Opening argument | Historical order, incremental predictive value and household decisions are distinct empirical questions. Corrected the income-tercile comparison from the original group means. |
| 2. Historical timing | [Every pair of dates](ordered-starts.csv), including the two reversals and two ties. Pairwise ordered starts occur in 95/97 and 75/77 systems. |
| 3. Forecast | The appendix gives predictors, folds, training cutoff, fixed penalty, scored windows, absolute baseline error and paired intervals. [Rules and all country losses](../empirical-tests/mechanism-rule.md). |
| 4. Cross-level figure | [All six estimates](figure3-estimates.csv) use age controls, 879 identical windows and 90 systems. The text explains how a later baseline includes pupils who have already transferred. |
| 5. Macro figure and Table A3 | [Baseline estimates](figure6-estimates.csv) in both orders for all sixteen pairs. Figure 6 plots both single-date specifications. Table A3 retains the full model and adjusted probabilities. |
| 6. Actor decisions | A comparison table connects families, employers and the state to decisions that are actually observed. Hiring requirements and the twenty-year fiscal return remain open. |
| 7. Coverage and selection | Table 2 distinguishes the 29 European household accounts from the employer and fiscal samples. Nine of ten source-bounded funding cases were in Latin America and the Caribbean. |
| 8. Missing data and labour | The appendix distinguishes the historical reconstruction, intake, joint school/population imputation, ILO bridges and ECI calendars. It reports the composition of all 66 original hits and both extended-year survivors. |
| 9. Fertility | Source cohorts, regression controls, uncertainty and the link to younger residents are explicit. The individual intergenerational mechanism remains unobserved. |
| 10. Denominators and rules | Defined the 35 joint schooling/fertility histories, the 160-system bounded-entry test and its twelve register checks. |
| 11. Sources and numerical checks | Identified the Philippines manuscript, Botswana and Namibia sources, income, attainment and productivity data. [Fee weights](fee-country-means.csv) give 25.48 points under equal-country weighting. [Threshold sensitivity](threshold-jumps.csv) reports each crossing and abrupt-fall flag. The 20- and 55-case worldwide means-of-controls medians round to the same value. |
| 12. Prose and figures | Rewrote the abstract, opening, actor discussion and conclusion. Removed repeated paragraph-end maxims. Introduced the 29 shrinking youth populations, the 17 country pairs, the dates of both fertility searches, and the two example school systems before reporting what happened to them. Named the predictor and outcome when reversing the productivity test and identified the countries removed from the budget comparison. Figure 1 adds regional interquartile ranges and Figure 2 separates the median from individual observations. |

## Reproduction

Use Python with pandas, NumPy, matplotlib and python-docx. Run the following commands from the repository root. The fee calculation reads the group-by-event estimates at commit fb8b67e7. Lee and Lee's original Stata file for the threshold check is available from their [data page](https://barrolee.github.io/BarroLeeDataSet/LongTermData.html). The script verifies its SHA-256 hash and reproduces the original matches before applying the new sensitivity rule. A large decline is a screening flag, not a diagnosis of a source break.

```sh
revision=research/MASSMECH/review-revision
papers=research/MASSMECH/global-drafts
python3 "$revision/analysis.py" .
python3 "$revision/threshold_sensitivity.py" . /path/to/LeeLee_v1.dta
python3 "$revision/manuscript.py" "$papers/Massification and Its Mechanisms - final.docx" "$papers/Massification and Its Mechanisms - revised.docx"
soffice --headless --convert-to pdf --outdir "$papers" "$papers/Massification and Its Mechanisms - revised.docx"
```

[Archived ILO diagnosis](../ilo-matrix/observed-hits/README.md) · [Admissions check](../../overnight-research-2026-12-23/mass-schooling-figures/entry-validation/README.md) · [Original 16-test family](../../overnight-research-2026-12-23/mass-schooling-figures/textbook_macro_family.csv)
