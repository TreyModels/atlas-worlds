"""Evidence-narrowed design for the full paper (Revision 2.0 draft).

Same 1,024 settings and cohort seeds as the published sweep and sweep_home.py, with:
- PRE_EFF narrowed from 0-0.15 to 0-0.1 SD (the same uniform draw rescaled, so every other input
  is unchanged); POST_EFF stays at 0-0.1 SD per episode, as in Revision 1.4. Chinese estimates are
  mostly small, null or negative. (Revision 1.2 used wider ranges, 0-0.3 and 0-0.2.)
- continuing senior-high family input and boarding as in sweep_home.py.
A paired arm sets both tutoring effects to zero (purchases unchanged) to measure tutoring's
contribution to the gap. Writes draws_calibrated.csv.
"""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import gz_v5, sweep
from sweep_home import NEW

ROOT = Path(__file__).resolve().parent
NARROW = {'PRE_EFF': 0.1, 'POST_EFF': 0.1}


def metrics(d, tag):
    loc = d['hukou']; f = sweep.floor_rates(d); joint, support = sweep.joint_ratio(d)
    return {f'{tag}_T': sweep.rates(d, d['uni'], 'tal'), f'{tag}_S': sweep.rates(d, d['uni'], 'zk'),
            f'{tag}_Sstar': joint, f'{tag}_support': support,
            f'{tag}_poor40': f['floor10_poor40'], f'{tag}_rich40': f['floor10_rich40'],
            f'{tag}_poor10': f['floor10_poor10'], f'{tag}_rich10': f['floor10_rich10'],
            f'{tag}_poor40_top5': f['floor5_poor40'], f'{tag}_rich40_top5': f['floor5_rich40'],
            f'{tag}_R2zk': float(np.corrcoef(d['logw'][loc], d['zk'][loc])[0, 1] ** 2),
            f'{tag}_R2gk': float(np.corrcoef(d['logw'][loc], d['gk'][loc])[0, 1] ** 2),
            f'{tag}_pre_share': float(d['pre'].mean()),
            f'{tag}_post_share': float((d['term'] | d['hol'])[d['acad']].mean())}


def simulate(i):
    design, cohort = np.random.SeedSequence([sweep.SEED, i]).spawn(2)
    rng = np.random.default_rng(design)
    p = {k: rng.uniform(*b) for k, b in sweep.RANGES.items()}
    p['HS_TEACH_SD'] = p['TEACH_SD']
    for k, hi in NARROW.items():                      # rescale the same draw into the narrower range
        lo0, hi0 = sweep.RANGES[k]; p[k] = (p[k] - lo0) / (hi0 - lo0) * hi
    seed = int(cohort.generate_state(1)[0])
    extra = np.random.default_rng(np.random.SeedSequence([sweep.SEED, i, 16]))
    q = {k: extra.uniform(*b) for k, b in NEW.items()}
    out = dict(draw=i, seed=seed, **p, **q)
    out.update(metrics(gz_v5.run(n=sweep.N, seed=seed, **p, **q), 'cal'))
    out.update(metrics(gz_v5.run(n=sweep.N, seed=seed, **{**p, 'PRE_EFF': 0.0, 'POST_EFF': 0.0}, **q), 'notut'))
    return out


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool, (ROOT / 'draws_calibrated.csv').open('w', newline='') as fh:
        for j, r in enumerate(pool.map(simulate, range(sweep.DRAWS), chunksize=8)):
            if j == 0:
                w = csv.DictWriter(fh, fieldnames=r); w.writeheader()
            w.writerow(r)
    print('done')
