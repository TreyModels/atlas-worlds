"""Run from this directory with NumPy and the two bundled model inputs."""
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import gz_v5

ROOT = Path(__file__).resolve().parent
RANGES = json.loads((ROOT / 'ranges.json').read_text())
N, DRAWS, SEED = 40000, 1024, 27112026
# Yuan per pupil, cumulative junior 1–3 / senior 1–2 spending assumptions.
PRE_COST = 15000 * 3       # annual pre-gate tutoring cost × three junior years
TERM_COST = 17540 * 2      # annual term-time tutoring cost × two senior years
HOLIDAY_COST = 10000 * 2   # annual holiday tutoring cost × two senior years
FULL_TIME_YEARS = 2


def rates(data, outcome, variable):
    wealth, local = data['logw'], data['hukou']
    low, high = np.quantile(wealth[local], [.4, .6])
    x = data[variable]
    top = x >= np.quantile(x, .8)
    bins = np.searchsorted(np.quantile(x[top], np.arange(1, 10) / 10), x)
    def rate(group):
        return np.mean([outcome[top & local & group & (bins == i)].mean() for i in range(10)])
    return rate(wealth >= high) / rate(wealth <= low)


def joint_ratio(d):
    w, z, t = d['logw'], d['zk'], d['tal']
    low, high = np.quantile(w[d['hukou']], [.4, .6])
    top = z >= np.quantile(z, .8)
    def partition(x):
        return np.searchsorted(np.quantile(x[top], [.2, .4, .6, .8]), x)
    cell = 5 * partition(z) + partition(t)
    def counts(g):
        mask = top & d['hukou'] & g
        return (np.bincount(cell[mask], minlength=25),
                np.bincount(cell[mask & d['uni']], minlength=25))
    nr, ar = counts(w >= high)
    np_, ap = counts(w <= low)
    keep = (nr >= 5) & (np_ >= 5)
    weights = (nr + np_)[keep]
    ratio = np.sum(weights * ar[keep] / nr[keep]) / np.sum(weights * ap[keep] / np_[keep])
    return ratio, weights.sum() / (nr + np_).sum()


ABILITY_TOPS = (5, 10, 20)   # cohort-wide top x% of latent ability


def floor_rates(d, outcome=None):
    """Absolute P(elite place) for high-ability local pupils, by local wealth group."""
    outcome = d['uni'] if outcome is None else outcome
    wealth, local, tal = d['logw'], d['hukou'], d['tal']
    q10, q40, q60, q90 = np.quantile(wealth[local], [.1, .4, .6, .9])
    groups = dict(poor40=wealth <= q40, rich40=wealth >= q60,
                  poor10=wealth <= q10, rich10=wealth >= q90)
    result = {}
    for top in ABILITY_TOPS:
        able = local & (tal >= np.quantile(tal, 1 - top / 100))
        for name, group in groups.items():
            result[f'floor{top}_{name}'] = float(outcome[able & group].mean())
    return result


def nonhukou_paths(d):
    """Where non-hukou pupils end up, and the local/non-hukou admission ratio at equal ability."""
    nh = ~d['hukou']
    voc = nh & ~d['acad'] & ~d['exitp']
    shares = {name: float(mask[nh].mean()) for name, mask in
              (('nh_public', d['public']), ('nh_private', d['private']),
               ('nh_exit', d['exitp']), ('nh_vocational', voc))}
    assert abs(sum(shares.values()) - 1) < 1e-12
    tal = d['tal']; top = tal >= np.quantile(tal, .8)
    bins = np.searchsorted(np.quantile(tal[top], np.arange(1, 10) / 10), tal)
    def rate(group):
        return np.mean([d['uni'][top & d['acad'] & group & (bins == i)].mean() for i in range(10)])
    shares['hukou_gap'] = float(rate(d['hukou']) / rate(nh))
    return shares


def hk_displacement(d):
    """Places that change hands when only the joint-exam bonus is removed from the ranking."""
    score = np.where(d['acad'], d['gk_eff'] - d['p']['HK_BONUS'] * d['hkr'], -np.inf)
    without = score >= np.sort(score)[::-1][int(.10 * len(score)) - 1]
    return int((without & ~d['uni']).sum())


def spend(d):
    return (PRE_COST * d['pre'] + TERM_COST * d['term'] + HOLIDAY_COST * d['hol']
            + FULL_TIME_YEARS * d['p']['FT_COST'] * d['ft']).mean()


def simulate(i):
    design, cohort = np.random.SeedSequence([SEED, i]).spawn(2)
    rng = np.random.default_rng(design)
    p = {key: rng.uniform(*bounds) for key, bounds in RANGES.items()}
    p['HS_TEACH_SD'] = p['TEACH_SD']
    seed = int(cohort.generate_state(1)[0])
    d = gz_v5.run(n=N, seed=seed, **p)
    before = gz_v5.run(n=N, seed=seed, **{**p, 'BAN_RED': 0, 'REBAND': False})
    noban = gz_v5.run(n=N, seed=seed, **{**p, 'BAN_RED': 0})
    assert not np.any(d['art'] & d['hkr'])
    cutoff = np.sort(d['gk'][d['acad']])[-(N // 10)]
    ordinary = d['acad'] & (d['gk'] >= cutoff)
    gain = d['uni'] & ~ordinary
    loss = ordinary & ~d['uni']
    assert d['uni'].sum() == ordinary.sum() == N // 10
    assert gain.sum() == loss.sum() and not np.any(gain & ~(d['art'] | d['hkr']))
    sizes = np.bincount(d['hs'][d['acad']])
    target = np.where(sizes, np.maximum(1, np.rint(d['p']['TOP_BAND'] * sizes)), 0)
    for key in ('band1', 'band2'):
        assert np.array_equal(np.bincount(d['hs'][d[key]], minlength=len(sizes)), target)
    joint, support = joint_ratio(d)
    return dict(Sstar=joint, support=support, spend_change=spend(d)-spend(before), draw=i, seed=seed, T=rates(d, d['uni'], 'tal'), S=rates(d, d['uni'], 'zk'),
                T_before=rates(before, before['uni'], 'tal'), T_noban=rates(noban, noban['uni'], 'tal'), displaced=int(loss.sum()),
                displaced_hk=hk_displacement(d), academic_share=float(d['acad'].mean()),
                **floor_rates(d), **nonhukou_paths(d), **p)


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool, (ROOT / 'draws.csv').open('w', newline='') as out:
        for i, result in enumerate(pool.map(simulate, range(DRAWS), chunksize=4)):
            if i == 0:
                writer = csv.DictWriter(out, fieldnames=result)
                writer.writeheader()
            writer.writerow(result)
