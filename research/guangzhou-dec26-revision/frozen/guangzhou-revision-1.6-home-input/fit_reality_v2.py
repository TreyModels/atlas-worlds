"""Fit to observed targets by rejection (approximate Bayesian computation), second design.

Extends fit_reality.py (same published 32-input ranges, HOL_SHARE widened to 0.05-0.6, HOME_HS 0-1,
BOARD_HOME 0-0.5, same three acceptance targets) with three model extensions in gz_v5.py:
  NH_TALENT=False       starting ability no longer falls with non-local families' lower wealth
  HOME_FADE_RATIO ~ U(0,1), DECAY_HOME = DECAY * HOME_FADE_RATIO: the home advantage fades no faster
                        than the junior-teacher and pre-gate-tutoring parts of the head start
  TUT_TAL_SLOPE ~ U(0,1): tutoring helps abler pupils more (mult 1 + slope*(2*talent rank - 1))
Draws 20,480 settings (SEED 1122026). Each setting runs three arms on the same cohort seed:
  fit    the setting as drawn
  same   DECAY_HOME = DECAY (the old single-decay assumption), everything else identical
  notut  PRE_EFF = POST_EFF = 0 (purchases unchanged), everything else as drawn
Acceptance is judged on the fit arm only:
  pre-gate tutoring share of cohort 15-30%   (post-2021: Liu et al. 2024 Guangzhou 19.75%; CIEFR 2025 20.1%)
  post-gate share of academic pupils 20-40%  (Wei 2024 first-tier senior high 39.6%, pre-policy, as ceiling)
  wealth share of zhongkao variance 8-17%    (PISA 2018 B-S-J-Z: ESCS explains 12.6% of reading variance)
Writes draws_fit2.csv.
"""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import gz_v5, sweep
from sweep_home import NEW
from sweep_calibrated import metrics

ROOT = Path(__file__).resolve().parent
SEED, DRAWS = 1122026, 20480
RANGES = {**sweep.RANGES, 'HOL_SHARE': [0.05, 0.6]}
NEW2 = {'HOME_FADE_RATIO': (0.0, 1.0), 'TUT_TAL_SLOPE': (0.0, 1.0)}
TARGETS = {'pre_share': (0.15, 0.30), 'post_share': (0.20, 0.40), 'R2zk': (0.08, 0.17)}


def setting(i):
    """Draw setting i: model inputs, cohort seed, and the kwargs shared by all arms."""
    design, cohort = np.random.SeedSequence([SEED, i]).spawn(2)
    rng = np.random.default_rng(design)
    p = {k: rng.uniform(*b) for k, b in RANGES.items()}
    p['HS_TEACH_SD'] = p['TEACH_SD']
    q = {k: rng.uniform(*b) for k, b in NEW.items()}
    r = {k: rng.uniform(*b) for k, b in NEW2.items()}
    seed = int(cohort.generate_state(1)[0])
    kw = {**p, **q, 'TUT_TAL_SLOPE': r['TUT_TAL_SLOPE'], 'NH_TALENT': False,
          'DECAY_HOME': p['DECAY'] * r['HOME_FADE_RATIO']}
    return p, q, r, seed, kw


def simulate(i):
    p, q, r, seed, kw = setting(i)
    out = dict(draw=i, seed=seed, **p, **q, **r, DECAY_HOME=kw['DECAY_HOME'])
    out.update(metrics(gz_v5.run(n=sweep.N, seed=seed, **kw), 'fit'))
    out.update(metrics(gz_v5.run(n=sweep.N, seed=seed, **{**kw, 'DECAY_HOME': p['DECAY']}), 'same'))
    out.update(metrics(gz_v5.run(n=sweep.N, seed=seed, **{**kw, 'PRE_EFF': 0.0, 'POST_EFF': 0.0}), 'notut'))
    out['accepted'] = int(all(lo <= out['fit_' + k] <= hi for k, (lo, hi) in TARGETS.items()))
    return out


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool, (ROOT / 'draws_fit2.csv').open('w', newline='') as fh:
        for j, r in enumerate(pool.map(simulate, range(DRAWS), chunksize=16)):
            if j == 0:
                w = csv.DictWriter(fh, fieldnames=r); w.writeheader()
            w.writerow(r)
    print('done')
