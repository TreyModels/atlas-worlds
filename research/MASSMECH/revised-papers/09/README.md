# Forecasting Secondary Enrolment

MASSMECH working paper 09. The paper reports the three-year joint country and time holdout. The inputs are the January 1 refit panel from the MASSMECH results archive (refit/panel.csv.gz, SHA256 254eac83d1fd38c55ed45a52d270c2532b25f83e42a812f384d12419e4b02f77) and the November UIS OPRI archive (SHA256 eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac). See the longitudinal ledger and council-dec31/long-history/school.py for provenance. Run from this directory with Python 3.10, NumPy, pandas, SciPy and Matplotlib.

    python3 forecast.py /path/to/refit/panel.csv.gz
    python3 grades.py /path/to/refit/panel.csv.gz /path/to/opri-tail
    python3 score.py
    MPLBACKEND=Agg python3 figures.py
    tectonic main.tex

The prediction file retains all dates. The score file records country-weighted means, paired differences, unadjusted 95% intervals and Holm probabilities for each sample. The separate lower-secondary grade check uses grade-cases.csv. The model and regular modules come from the January refit. The direct grade test requires the raw UIS archive. No training data are included.
