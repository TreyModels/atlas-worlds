# Reproduce the audit

Use an Atlas worktree with the archived source vintages. The scripts read the research tree relative to this directory. They use a disposable directory for school-data replays. They retain the original files. The historical grouping summaries read the earlier Git objects and the local aggregate imputation archive. The economic inputs include the original Maddison, Growth Lab, World Bank, ILO and European files used by the paper.

The source document for this audit is “Mass schooling - methods and evidence.docx” (SHA-256 a649055033dc777bc3f0a6465a82d5b18ad2c2a672b889acec7b24c12af83add). The original OPRI and SDG ZIP digests are 7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca and cb74bb6a8d81f4aed1a173732545954a1ddd09008dbd55a4a14a4036723b0fea.

From this directory, use Python with pandas, NumPy, SciPy and PyMuPDF, plus Rscript for the fixed-cohort models. The legacy scripts use the original Atlas aggregate caches under the home directory and the versioned country input tables. A new directory under the home directory can hold the disposable release.

```sh
raw_dir="$HOME/overnight-research-local"
audit_dir="$HOME/overnight-research-local-audit-dec26"
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 materialize.py "$raw_dir" "$audit_dir"
python3 replay.py "$audit_dir"
python3 extensions.py "$audit_dir"
python3 complete_replays.py "$audit_dir"
python3 cohort_replay.py "$audit_dir"
python3 other_families.py "$audit_dir"
python3 history.py "$raw_dir"
python3 headline.py "$audit_dir" "$raw_dir"
python3 run_mi.py "$raw_dir" "$audit_dir"
python3 intake_mi.py "$audit_dir"
python3 goals_mi.py
python3 legacy.py
python3 source_trace.py
python3 collect.py "$audit_dir"
python3 verify.py "$audit_dir"
```

On this run I used 100 draws per fitted model, five country folds for prediction checks, and separate fixed seeds for fitting and masking. The fitting scripts use double precision. The downloadable national trajectories use single precision for storage. The verifier checks their values against the source to storage precision. The chart, economic and intake models have different conditioning information. Draw 1 in different files is not a joint draw across all stages and outcomes.

For direct use without raw files, extract paired_results.zip, then open the same path in published and school_screen. Use paired_index.csv for paths, including empty outputs. In economic.csv the estimate is the partial correlation and correlation_low/high give its interval. In mi_economic.csv the r, low and high columns refer to the pooled correlation. The Holm adjustment uses the slope test. A fraction_missing_variance of 0.10 means that between-imputation uncertainty accounts for about one tenth of the total variance for the slope. In the screened copies, inherited indicator names such as CR.MOD.1 and labels such as UIS_modelled_completion identify the original slot. Their values in that copy come from the survey series CR.1. Country-size and economic covariates retain the source's original treatment. The data cannot identify what an entirely unobserved country would have reported.

The source screen discards every nonblank qualifier or magnitude flag in the two UIS national releases. A flag can indicate a revision or a definition change as well as an estimate. This is a deliberately strict sensitivity. No flag verifies every step of the compilation process. A missing school year in a cross-sectional micro study, an unknown law date and a modelled history distributed by a data provider require different evidence.
