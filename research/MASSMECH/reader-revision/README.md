# Massification and Its Mechanisms

**What started mass schooling, what sustained it, and what followed?** Trey Menefee. Global comparative working paper, December 2026. Version tag: `massmech-reader-revision-2026-12-27`.

[Read the paper (PDF)](Massification%20and%20Its%20Mechanisms.pdf) · [Editable paper (Word)](Massification%20and%20Its%20Mechanisms.docx) · [Results, scripts and source index](RESULTS.md)

The index maps the figures, tables and empirical sections to country-level files, model code and computed results. For quick comparison with the paper, it also includes [the printed numerical passages](reported-passages.csv) and [the printed table cells](reported-tables.csv). Those two extracts transcribe the manuscript. The linked calculation outputs provide the independent numerical record. The original [28-lead audit](../empirical-tests/audit-28.md) and [project-wide index](../../mass-schooling/README.md) cover the larger search, including inconclusive results.

## Results of the reader-requested checks

- **Fees.** Removing Cameroon, Zambia, Rwanda and Burundi from the comparison group raises the six-year average difference from 25.26 to 26.62 percentage points using the last pre-reform year. Holding eligible treated countries and donors fixed within each event year changes the result to 22.89, 20.90 and 16.96 points relative to one, three and five years before reform. This is a relative change in gross enrolment. The individual uncertainty intervals and all alternative comparisons are in [fee-estimates.csv](fee-estimates.csv).
- **Primary intake.** On 879 identical windows in 90 systems, the original and rolls-excluded intake models give 1.27% and 1.22% with a full year between the two periods. On all-reported endpoints, 540 windows in 72 systems remain and the estimate is 0.06% (95% interval −1.65 to +1.81). [Results for both directions](intake-estimates.csv) and [country-years and imputation flags](intake-windows.csv.gz).
- **Historical timing.** In the full 1820–2010 search, 67 of 69 systems with three dateable growth spells show primary before secondary before tertiary. Starting the search in 1950 leaves one ordered sequence among eight eligible systems. Source restrictions condition on the originally detected events. Requiring at least one named observation at each stage leaves 35 of 35 ordered. Requiring named sources at all four dates at all three stages leaves one of one. [Records for all systems and both calendars](historical-starts.csv).

## Repeat the calculations

Check out this tagged repository version. The following commands start at the repository root. Use a Python 3.10 virtual environment and an empty output directory. Python dependency versions used for this release are in [requirements.txt](requirements.txt). LibreOffice is required only for PDF export.

```sh
release=research/MASSMECH/reader-revision
python3 -m pip install -r "$release/requirements.txt"
python3 "$release/reproduce.py" . /tmp/massmech-reproduction --pdf
```

The driver reads the archived inputs in this checkout, regenerates the new fee, intake and historical sensitivity results, redraws Figures 3 and 5, and builds the revised manuscript from the [preceding Word version](../global-drafts/Massification%20and%20Its%20Mechanisms%20-%20revised.docx). It compares the nine regenerated result files numerically and checks the manuscript text and every table cell. Different fonts or LibreOffice versions can change pagination. Check archived release files with `shasum -a 256 -c SHA256SUMS` from this folder. [Protocol](protocol.md) records design choices before calculation.

For the historical source audit, [history.py](history.py) can also regenerate the archived female source labels from the authors’ [published source chart](https://barrolee.github.io/BarroLeeDataSet/LeeLee/LeeLee_enroll_source.pdf) using `--source-chart PATH`. The chart used had SHA-256 `2f9b3656abbee855a0f4a731a863f4b87dd2f48e0fb9a2a2bdf9df34ae51c648`. The four fee input tables are copies of the archived WDI series, region classification, reform dates and original curve from commit `fb8b67e7`. The primary analysis uses the archived UIS panel, both intake models’ draws and the original estimation and pooling scripts.

## Scope of replication

The new checks run from the committed inputs without contacting a statistical agency. Earlier analyses in the results index have their own input manifests and reproduction instructions. Some upstream downloads are held by the original providers. The scripts, recorded versions or checksums, and saved results identify what this release used. The 95,712,009 historical fits are documented in the two original ledgers and the corrected grouping analysis. The release driver does not repeat that historical search. Results taken from published lotteries, school-opening studies and administrative reports are identified by author or source in the paper. Their original microdata and estimation code remain with those studies.
