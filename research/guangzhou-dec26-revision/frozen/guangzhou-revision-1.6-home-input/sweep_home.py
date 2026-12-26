"""Revision 1.6 sweep: the published 32 inputs plus continuing home input in senior high.

Each draw reuses the published Revision 1.4 parameter values and cohort seed, then
draws HOME_HS and BOARD_HOME from a separate stream. Run with NumPy:
    python sweep_home.py
"""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import gz_v5
import sweep

ROOT = Path(__file__).resolve().parent
NEW = {'HOME_HS': (0.0, 1.0), 'BOARD_HOME': (0.0, 0.5)}


def simulate(i):
    design, cohort = np.random.SeedSequence([sweep.SEED, i]).spawn(2)
    rng = np.random.default_rng(design)
    p = {k: rng.uniform(*b) for k, b in sweep.RANGES.items()}
    p['HS_TEACH_SD'] = p['TEACH_SD']
    seed = int(cohort.generate_state(1)[0])
    extra = np.random.default_rng(np.random.SeedSequence([sweep.SEED, i, 16]))
    q = {k: extra.uniform(*b) for k, b in NEW.items()}
    out = dict(draw=i, seed=seed, **p, **q)
    for tag, kw in (('pub', dict(HOME_HS=0.0)), ('new', q)):
        d = gz_v5.run(n=sweep.N, seed=seed, **p, **kw)
        loc = d['hukou']
        f = sweep.floor_rates(d)
        joint, support = sweep.joint_ratio(d)
        out.update({f'{tag}_T': sweep.rates(d, d['uni'], 'tal'),
                    f'{tag}_S': sweep.rates(d, d['uni'], 'zk'),
                    f'{tag}_Sstar': joint, f'{tag}_support': support,
                    f'{tag}_poor40': f['floor10_poor40'], f'{tag}_rich40': f['floor10_rich40'],
                    f'{tag}_poor10': f['floor10_poor10'], f'{tag}_rich10': f['floor10_rich10'],
                    f'{tag}_R2zk': float(np.corrcoef(d['logw'][loc], d['zk'][loc])[0, 1] ** 2),
                    f'{tag}_R2gk': float(np.corrcoef(d['logw'][loc], d['gk'][loc])[0, 1] ** 2)})
    return out


if __name__ == '__main__':
    pub = {int(r['draw']): r for r in csv.DictReader((ROOT / 'draws_published_1.4.csv').open())}
    with ProcessPoolExecutor(4) as pool, (ROOT / 'draws_home.csv').open('w', newline='') as fh:
        for j, r in enumerate(pool.map(simulate, range(sweep.DRAWS), chunksize=8)):
            for a, b in (('pub_T', 'T'), ('pub_S', 'S'), ('pub_Sstar', 'Sstar'), ('pub_poor40', 'floor10_poor40')):
                assert abs(r[a] - float(pub[r['draw']][b])) < 1e-9, (r['draw'], a)
            if j == 0:
                w = csv.DictWriter(fh, fieldnames=r); w.writeheader()
            w.writerow(r)
    print('done; Revision 1.4 arm reproduced exactly for all draws')
