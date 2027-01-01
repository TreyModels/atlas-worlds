"""Merge a sweep's chunk_*.csv files into one results/sweep_<tag>/all_runs.csv.gz (smaller repository).
  python3 -I consolidate_sweep.py main v13toy
abc_*.py load all_runs.csv.gz and any chunk files; chunk rows for a rule replace that rule's rows in all_runs."""
import sys, pathlib
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
for tag in sys.argv[1:]:
    d = H / 'results' / f'sweep_{tag}'; files = sorted(d.glob('chunk_*.csv'))
    df = pd.concat([pd.read_csv(f, keep_default_na=False, na_values=['', 'nan', 'NaN']) for f in files], ignore_index=True)
    df.to_csv(d / 'all_runs.csv.gz', index=False)
    for f in files:
        f.unlink()
    print(tag, len(df), 'rows from', len(files), 'chunks')
