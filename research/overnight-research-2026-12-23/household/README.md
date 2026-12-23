# Household survey aggregate-only follow-up

Read `REPORT.md` and `TEST_LEDGER.md` first. All saved results in this directory are metadata, source code, or suppressed/rounded survey aggregates. The source archives remain in `~/Downloads`; no raw records, person identifiers, or restricted data extracts are written. Processing uses only the necessary fields in memory and an in-memory local process pipe to R. Do not upload restricted source archives or individual data.

To reproduce in this directory, after installing the R `survey` package to `Rlib` and ensuring Python pandas and pyreadstat are available:

```
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
/opt/homebrew/bin/Rscript survey_synthetic_check.R
python3 vn_ais_analysis.py
python3 kh_1998_analysis.py
python3 id_2007_analysis.py
python3 id_2012_analysis.py
python3 id_2017_analysis.py
/opt/homebrew/bin/Rscript combine_id_waves.R
python3 id_wave_descriptive.py
python3 cfps_2022_analysis.py
python3 cfps_intentions.py
python3 build_context.py
```

The existing local environment used R 4.6.2, survey 4.5, pandas 2.3.3 and pyreadstat 1.3.8. Actual source archives, column definitions and data permissions remain required. `id_2017` and Cambodia/CFPS design status is provisional; see ledger before use. The macro context script reads the frozen archived country-panel JSON; its file `gdppc_log.json` is in level units, as the output header states.
