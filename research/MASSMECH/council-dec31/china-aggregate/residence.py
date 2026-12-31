"""Standardize published 2022 contract rates to all common residence mixtures."""
from pathlib import Path
import csv

root = Path(__file__).resolve().parent
source = root.parent / 'china-jobs' / 'contracts_china_2022.csv'
with source.open() as f:
    rows = list(csv.DictReader(f))
rates = {(r['residence'], r['education']):float(r['signed_contract_pct']) for r in rows}
levels = ['primary_or_less', 'junior_secondary', 'upper_secondary', 'tertiary']
out = []
for lower, higher in zip(levels, levels[1:]):
    a = [rates[k, lower] for k in ['rural', 'urban']]
    b = [rates[k, higher] for k in ['rural', 'urban']]
    rural, urban = [u - v for u, v in zip(b, a)]
    out.append(dict(transition=f'{lower}_to_{higher}', rural=rural, urban=urban,
                    equal_mix=(rural+urban)/2, minimum_any_mix=min(b)-max(a),
                    maximum_any_mix=max(b)-min(a)))
with (root / 'residence.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=list(out[0]),lineterminator='\n')
    writer.writeheader()
    for row in out:
        writer.writerow({k:round(v,3) if k!='transition' else v for k,v in row.items()})
for residence in ['rural','urban']:
    gaps = [r[residence] for r in out]
    print(residence, 'upper-secondary excess above smaller steps',
          [round(gaps[1]-gaps[i],2) for i in [0,2]])
print('Worst-case upper-secondary difference, allowing separate mixes',
      round(out[1]['minimum_any_mix'],2))
