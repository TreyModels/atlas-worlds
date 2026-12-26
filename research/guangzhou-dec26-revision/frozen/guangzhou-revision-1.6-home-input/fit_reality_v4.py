"""Revision 2.3: fit_reality_v3.py rerun with three model fixes and two new swept inputs.

Same SEED 1122026, same 20,480 settings and cohort seeds, same v2 ranges, TUT_STD=True, NH_TALENT=False, HOME_FADE_RATIO,
TUT_TAL_SLOPE, same three acceptance targets on the fit arm. Differences from v3 (every other input of a draw is identical):
  BOARD_LINK=True   post-gate term tutoring demand follows each pupil's boarder flag (x1 boarders, x3 day pupils), the same flag
                    that scales continuing home input, instead of the global BOARD switch
  ROUTE_STD=True    ART_BONUS and HK_BONUS are in gaokao-SD units (multiplied by sd_gk0)
  GROW ~ U(0.25, 0.75), DYN_COMP ~ U(0, 1)   drawn from a separate RNG stream, SeedSequence([SEED, i, 23])
Arms per setting (same cohort seed): fit, same (DECAY_HOME = DECAY), notut (PRE_EFF = POST_EFF = 0). Writes draws_fit4.csv.
"""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import gz_v5, sweep
from sweep_calibrated import metrics
from fit_reality_v2 import setting as setting2, SEED, DRAWS, RANGES, NEW2, TARGETS

ROOT = Path(__file__).resolve().parent
NEW4 = {'GROW': (0.25, 0.75), 'DYN_COMP': (0.0, 1.0)}
FIX4 = dict(TUT_STD=True, BOARD_LINK=True, ROUTE_STD=True)


def setting(i):
    """v2 draw of setting i plus the v4 inputs; returns p, q, r, s (new inputs), seed, kw (all arms)."""
    p, q, r, seed, kw = setting2(i)
    rng = np.random.default_rng(np.random.SeedSequence([SEED, i, 23]))
    s = {k: rng.uniform(*b) for k, b in NEW4.items()}
    return p, q, r, s, seed, {**kw, **FIX4, **s}


def simulate(i):
    p, q, r, s, seed, kw = setting(i)
    out = dict(draw=i, seed=seed, **p, **q, **r, **s, DECAY_HOME=kw['DECAY_HOME'])
    d = gz_v5.run(n=sweep.N, seed=seed, **kw)
    out.update(metrics(d, 'fit')); out['sd_zk0'] = d['sd_zk0']; out['sd_gk0'] = d['sd_gk0']
    out.update(metrics(gz_v5.run(n=sweep.N, seed=seed, **{**kw, 'DECAY_HOME': p['DECAY']}), 'same'))
    out.update(metrics(gz_v5.run(n=sweep.N, seed=seed, **{**kw, 'PRE_EFF': 0.0, 'POST_EFF': 0.0}), 'notut'))
    out['accepted'] = int(all(lo <= out['fit_' + k] <= hi for k, (lo, hi) in TARGETS.items()))
    return out


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool, (ROOT / 'draws_fit4.csv').open('w', newline='') as fh:
        for j, r in enumerate(pool.map(simulate, range(DRAWS), chunksize=16)):
            if j == 0:
                w = csv.DictWriter(fh, fieldnames=r); w.writeheader()
            w.writerow(r)
    print('done')
