"""Descriptive cross-products of five-year changes on common country/year support."""
import csv
from pathlib import Path
import numpy as np

out = Path(__file__).resolve().parent
archives = [np.load(out.parent / f'observed-audit/draws/CR.{stage}-chart.npz') for stage in (1, 2, 3)]
codes = sorted(set.intersection(*(set(a['codes']) for a in archives)))
series, flags = [], []
for a in archives:
    assert np.array_equal(a['years'], np.arange(1990, 2025))
    index = [list(a['codes']).index(c) for c in codes]
    series.append(a['values'][index])
    flags.append(a['reported'][index])
x = np.stack(series, axis=-1).astype(float)
reported = np.stack(flags, axis=-1)
names = ['primary', 'lower secondary', 'upper secondary']
with (out/'completion.csv').open('w') as f:
    writer = csv.writer(f, lineterminator='\n')
    writer.writerow(['sample','gap_years','earlier','later','systems','windows','mean_draw_r','draws'])
    for gap in (0, 1, 5):
        n = 25-gap
        t = np.arange(n)
        endpoints = [t, t+5, t+5+gap, t+10+gap]
        base = np.logical_and.reduce([np.isfinite(x[:,e]).all(axis=(2,3)) for e in endpoints])
        obs = np.logical_and.reduce([reported[:,e].all(axis=2) for e in endpoints])
        for sample, mask in [('imputed',base),('reported endpoints',base & obs)]:
            accum = []
            for d in range(100):
                past = (x[:,t+5,d]-x[:,t,d])[mask]
                future = (x[:,t+10+gap,d]-x[:,t+5+gap,d])[mask]
                def standard(v):
                    return (v-v.mean(0))/v.std(0)
                accum.append(standard(past).T @ standard(future) / len(past))
            for (i,j),r in np.ndenumerate(np.mean(accum,axis=0)):
                writer.writerow([sample,gap,names[i],names[j],mask.any(1).sum(),mask.sum(),r,100])
