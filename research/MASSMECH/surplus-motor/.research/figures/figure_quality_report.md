# Figure quality report

All eight charts were checked in a 158 mm working-paper text block. The paired charts on page 12 use 94% of that width. The intended venue is open.

DATA_STATUS: PROVIDED

STYLE_STATUS: UNVERIFIED

REPRODUCIBILITY_STATUS: CODED

EXPORT_STATUS: NEEDS_JOURNAL_CHECK

INTEGRITY_STATUS: PASS_WITH_WARNINGS

| Gate | Result | Notes |
|---|---|---|
| Inputs and plotted claims | PASS | Paths, file hashes, chart labels and limitations are recorded in the manifest and figure plan. |
| Comparisons | PASS | Figure 3a uses pointwise intervals. Figure 3b adjusts over 16 estimates. Figure 5 distinguishes the original and matched samples. |
| Layout | PASS | Reviewed the rendered manuscript and vector files. The minimum placed chart type is 7.0 pt. The median column in Figure 2 clears the outlying point. |
| Accessibility | PASS_WITH_WARNINGS | Different markers, dash patterns, text and positions distinguish the series. Descriptions accompany the SVGs and are provided as JSON. The manuscript has bookmarks, but is not a tagged PDF. |
| Export | PASS | Eight vector PDFs and eight SVGs with editable labels. Rebuild instructions are in README.md. |
| Interpretation | PASS_WITH_WARNINGS | The forecast horizons were studied after the original comparison. The manuscript reports the common-sample uncertainty. |

## Before journal submission

Check the selected journal’s minimum type size and requested formats at its own column width. The paper uses a single wide text block. Reducing a chart to a narrow column would also reduce its labels.

## December 29
Figure 7 uses two distinct shapes, values and colors. Vector PDF and SVG, direct numerical labels, percentage axis 0–100. Caption specifies the null rule and maximum Monte Carlo SE. The source is checks/chart.py. The first eight exhibits retain their prior source and QA records.

Figure 6b adds all 16 estimates as ticks with their means and observed range. The range is across comparisons, not an uncertainty interval. Figure 7 shows pooled conditional detection rates including opposite directions. PDF, SVG and PNG rendered from the archived CSVs.

Figures 2, 4 and 5 revised. Median diamonds have white edges, the 95% reference is dashed and the fee panels share one vertical scale. Verified full interval range from −7.24 to +47.52 points fits inside −12 to +52. Figure 6a and Figure 6b are paired.
