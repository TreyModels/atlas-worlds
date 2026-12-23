"""Reanalyze saved independent histories. No new simulations or survey microdata."""
from pathlib import Path
import csv
import hashlib
import json
import math
import statistics as st

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
BASE = ROOT / 'macroregions/recurrence-experiments'


def main():
    with (BASE/'collapse/paired.csv').open() as f:
        rows = list(csv.DictReader(f))
    groups = {}
    for row in rows:
        for metric in ('delta_footprint_durable','delta_endpoint_overlap','delta_collection_ratio','delta_restricted_wait'):
            groups.setdefault((row['region'],row['comparison'],metric), []).append(
                (row['seed'],float(row[metric])))
    with (OUT/'paired-effects.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['region','comparison','metric','n_pairs','mean_difference','mcse','min','max'])
        for key, vals in sorted(groups.items()):
            if len({s for s,_ in vals}) != len(vals):
                raise ValueError('Repeated seed in paired comparison')
            v=[x for _,x in vals]
            w.writerow([*key,len(v),st.mean(v),st.stdev(v)/math.sqrt(len(v)) if len(v)>1 else '',min(v),max(v)])
    source=BASE/'collapse/paired.csv'
    (OUT/'analysis-provenance.json').write_text(json.dumps(dict(source=str(source),
        sha256=hashlib.sha256(source.read_bytes()).hexdigest(),rows=len(rows),
        interpretation='Paired simulated histories, MCSE across seeds within region and contrast. No causal inference about history.'),indent=2)+'\n')


if __name__ == '__main__':
    main()
