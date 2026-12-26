"""Frozen F14 local cohorts; change only wealth ranking, never admission."""
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[1] / 'frozen/guangzhou-final'
sys.path.insert(0, str(ROOT))
from final_common import main_setting, gz_v5, N_PUPILS

with (ROOT / 'reference.csv').open() as source:
    REF = [int(row['draw']) for row in csv.DictReader(source)]

def probit_gap(a, b):
    inverse_normal = NormalDist().inv_cdf
    def clip(value):
        return min(max(value, 1e-6), 1 - 1e-6)
    return inverse_normal(clip(a)) - inverse_normal(clip(b))

RHO = [1., .95, .9, .8, .7, .6, .5, .4, .35, .3, .28, .25, .2, .1, 0.]
REPS = 12

def task(i):
    seed, kw = main_setting(i)
    d = gz_v5.run(n=N_PUPILS, seed=seed, **kw)
    local = d['hukou']
    w, y = d['logw'][local], d['acad'][local]
    z = (w - w.mean()) / w.std()
    def gap(x):
        lo, hi = np.quantile(x, [.4,.6])
        return probit_gap(y[x >= hi].mean(), y[x <= lo].mean())
    base = gap(z)
    rng = np.random.default_rng(np.random.SeedSequence([20261221, i]))
    results = {r: [] for r in RHO}
    for _ in range(REPS):
        e = rng.normal(size=len(z))
        for r in RHO:
            results[r].append(gap(r*z + np.sqrt(1-r*r)*e))
    return [{'draw': i, 'rho': r, 'noise_sd_over_wealth_sd': np.sqrt(1-r*r)/r if r else 'inf',
             'base_gap': base, 'gap': np.mean(g), 'mc_sd': np.std(g, ddof=1)} for r,g in results.items()]

if __name__ == '__main__':
    out = Path(__file__).with_name('noise_sweep.csv')
    with ProcessPoolExecutor(max_workers=6) as pool, out.open('w',newline='') as f:
        writer = None
        for count, rows in enumerate(pool.map(task, sorted(REF)),1):
            if writer is None:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]));writer.writeheader()
            writer.writerows(rows)
            if count % 20 == 0:
                print(count,flush=True);f.flush()
