# In Search of the Surplus Motor

Trey Menefee · Comparative education working paper · December 2026

[Read the paper](main.pdf) · [Edit the LaTeX source](main.tex) · [Results and sources for the earlier analyses](https://github.com/TreyModels/atlas-worlds/blob/massmech-reader-revision-2026-12-27/research/MASSMECH/reader-revision/RESULTS.md)

[Editable PDF and SVG charts](figures/) · [Text descriptions](figures/alt-text.json) · [Source manifest](.research/figures/source_data_manifest.json) · [Figure plan](.research/figures/figure_plan.md) · [Print checks](.research/figures/figure_quality_report.md)

## Typeset the paper

The ten vector PDFs in [figures](figures/) are ready to use. Open main.tex with XeLaTeX in Overleaf or run the command below from this folder. The full references, equations, twelve tables and captions are in main.tex. The manuscript uses TeX Gyre Pagella and Heros. Tectonic 0.17.0 was used for the release. Its initial build needs access to the TeX package server.

    tectonic main.tex

## Rebuild the charts and forecast results

The standalone download includes an inputs/ directory containing the ten archived files in [inputs.txt](inputs.txt). From a checkout of the tagged Atlas repository, use the repository root instead of inputs in both Python commands. Python 3.10, NumPy 1.24.3, pandas 2.3.3 and Matplotlib 3.10.9 produced these outputs. The PDF can be compiled without Python.

    python3 timing/check.py inputs
    python3 figures.py inputs
    (cd checks && python3 audit.py && python3 chart.py)
    tectonic main.tex

The scripts regenerate the numerical exhibits. Narrative and typeset table values are edited in main.tex. The prior tagged index documents the underlying studies, original provider files, model code and the exploration ledgers. Its manuscript extracts describe the preceding Word edition. Its code does not include the additional forecast horizons. The preceding edition is tagged massmech-latex-2026-12-27. This edition uses branch research/massmech-diagnostics-dec29.

## Evidence by exhibit

| Exhibit | Reproduction source |
|---|---|
| Figure 1 | Regional medians and quartiles of historical_cells.csv |
| Figure 2 | Matched crossing records in threshold_cases.csv |
| Figure 3a | Both temporal directions and imputation models in [intake-estimates.csv](https://github.com/TreyModels/atlas-worlds/blob/massmech-reader-revision-2026-12-27/research/MASSMECH/reader-revision/intake-estimates.csv) |
| Figure 3b | [Timing protocol](timing/protocol.md), [code](timing/check.py), [all forecast errors](timing/origin-losses.csv), [estimates](timing/scores.csv), [paired comparisons](timing/horizon-contrasts.csv) |
| Figure 4 | Matched 160-system completion panel, with a step at each observed threshold |
| Figure 5 | Original reform-year curve and [baseline comparisons](https://github.com/TreyModels/atlas-worlds/blob/massmech-reader-revision-2026-12-27/research/MASSMECH/reader-revision/fee-estimates.csv) |
| Figure 6a | [All timing estimates](https://github.com/TreyModels/atlas-worlds/blob/massmech-reader-revision-2026-12-27/research/MASSMECH/review-revision/figure6-estimates.csv) |
| Figure 6b | [16-model simulation](checks/macro.csv), [paired precision](checks/paired.csv) and [chart](checks/chart.py) |
| Figure 7 | [Paired draws and Monte Carlo precision](checks/paired.csv), [calculation](checks/audit.py), [chart](checks/chart.py) |
| Figure A1 | Eleven total-spending comparisons from spending-growth-dec26/pairs.csv |
| Tables 1–2, A1–A8 | [Analysis and source index](https://github.com/TreyModels/atlas-worlds/blob/massmech-reader-revision-2026-12-27/research/MASSMECH/reader-revision/RESULTS.md) |
| Table A9 | [Fiscal estimates](fiscal/results.csv), [analysis](fiscal/test.py), [cross-check](fiscal/verify.py) |
| Table 3 | Synthesis of the household, employer and public funding evidence in the text |
| Earlier charts | [Matplotlib source](figures.py) and [data paths](inputs.txt) |

## Forecast interpretation

The original comparison uses roll growth from one to six years ahead. The additional horizons were chosen in response to a reader’s question after seeing the original results. The review was retrospective. Each reported endpoint comes from a later release of the series. Present-day revisions may have been unavailable at the historical forecast date.

In the full sample of 116 systems, adding growth in final-grade primary intake reduced next-year mean squared error by 10.8%. In the 80 systems with shared forecast dates the reduction was 7.7%, and its adjusted interval included zero. The direct contrast of one-year versus original forecasts on the shared dates also included zero after adjustment. For the six-year forecast that includes the first year, the increase in error on the same records was 1.8%, against 6.2% for the original forecast. This difference of −4.39 percentage points had a simultaneous interval of −8.79 to −0.84. Neither six-year endpoint comparison improved on its own benchmark on average.

In scores.csv the sign is the percentage change in mean squared error relative to the benchmark. Negative entries favour adding the other level. The low and high columns give pointwise 95% country-bootstrap limits. The family columns use Bonferroni limits over 16 comparisons, or six for horizon-contrasts.csv. In origin-losses.csv the base and added columns are squared losses. The two forecast columns and target are log changes. The script checks the original losses against the archived file in both directions. All models predict aggregate counts. The individual pupils who moved between levels cannot be identified from these data.


## December 29 update

[Methods audit](checks/METHODS.md). The new chapter uses the [frozen replay and follow-up](https://github.com/TreyModels/atlas-worlds/tree/eecdfe97/research/MASSMECH/injection-dec29) and [prior diagnostics](https://github.com/TreyModels/atlas-worlds/tree/833a1d32/research/MASSMECH/diagnostics-dec29). The checks directory contains the replay module and inputs needed by audit.py. For other replay modes, run the full linked projects. The PDF compiles with the vector files supplied. The chart inputs do not include every raw provider archive.

## Fiscal extension

Run the following with the supplied annual panel and the packages in the diagnostic environment (Python 3.10, NumPy, pandas and SciPy).

    cd fiscal
    python3 test.py
    python3 verify.py

The protocol precedes the exploratory extension. Results use one log point of spending as the unit. Multiply the slope and limits by ten for Table A9. A through value of zero uses all available observations at that horizon. Otherwise each sample requires every fifth year through the indicated endpoint. The first check compares the six original common-window estimates with reference.csv. The second uses explicit calendar merges, QR and country score covariance to reproduce 34 estimates and interval widths. Neither gives independent historical confirmation.

Optional prepare.py recreates annual.csv.gz from the original archive using H for the overnight research directory and the local WDI tax ZIP. Inputs are the UIS expenditure series divided by WDI population, PPP GDP per person, and GC.TAX.TOTL.GD.ZS. The panel retains original missing years. A horizon starts at the end of a five-year change in spending across education levels. No graduate, taxpayer or dedicated reinvestment can be traced individually.
