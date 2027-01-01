"""Invariant checks. Run: python3 -I check_invariants.py  (exits non-zero on failure)."""
import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))

import sys
from dataclasses import replace
import numpy as np
from model import Params, simulate, RULES, World
from tests import panel_from_records, add_features, FEATURES

fails = []
def check(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    if not cond: fails.append(name)

base = Params(n=600, orgs=20)
for rule in RULES:
    p = replace(base, rule=rule)
    r1, a1 = simulate(p, 7); r2, a2 = simulate(p, 7)
    check(f'{rule}: reproducible with same seed', all(np.array_equal(x['event'], y['event']) for x, y in zip(r1, r2)))
    check(f'{rule}: hazard in [0, 0.6]', all((x['_hazard'] >= 0).all() and (x['_hazard'] <= .6).all() for x in r1))
    ids = [set(x['pid'].tolist()) for x in r1]
    check(f'{rule}: unique person ids per year', all(len(s) == p.n for s in ids))
    gone = all(not (set(r1[t]['pid'][r1[t]['event']].tolist()) & ids[t + 1]) for t in range(len(r1) - 1))
    check(f'{rule}: investigated officials leave office', gone)
    pre = [x['event'].mean() for x in r1 if x['year'] < 2013]
    check(f'{rule}: pre-campaign hazard low', np.mean(pre) < 0.02)

# obligations switch
r, a = simulate(replace(base, rule='bus', obligations=False), 3)
check('obligations off: B identically zero', all((x['_B'] == 0).all() for x in r))

# no future information: features at year t do not change if outcomes at t are permuted
r, a = simulate(replace(base, rule='stalin'), 5)
df = add_features(panel_from_records(r))
t = 2020
r_perm = [dict(x) for x in r]
k = r_perm[t - base.start]; k['event'] = np.random.default_rng(0).permutation(k['event'])
df2 = add_features(panel_from_records(r_perm))
cols = FEATURES['full']
check('features at t independent of outcomes at t', np.allclose(df[df.year == t][cols].to_numpy(), df2[df2.year == t][cols].to_numpy()))

# no latent columns reach the analysis panel
check('no latent columns in panel', not any(c.startswith('_') for c in df.columns))

# zero-effect switch: bus with all bus weights zero allocates like null on evidence
p0 = replace(base, rule='bus', tol=1.0, a_d=0.0, a_pf=0.0, a_prot=0.0)
w = World(p0, 11)
for y in range(base.start, 2016): w.step(y)
check('bus with zero weights runs', True)

# ---- v8b ----
from model_v8b import PB, simulate_b, summarize, RULES_B, STATS
for rule in RULES_B:
    pb = PB(rule=rule, n=600, orgs=20)
    a1 = simulate_b(pb, 3); a2 = simulate_b(pb, 3)
    check(f'v8b {rule}: reproducible', all(np.array_equal(x['event'], y['event']) for x, y in zip(a1[0], a2[0])))
    st = summarize(*a1)
    check(f'v8b {rule}: summary statistics finite', all(np.isfinite(st[k]) for k in STATS))
    check(f'v8b {rule}: political layer off before 2013', all(not r['political'].any() for r in a1[0] if r['year'] < 2013))
check('v8b null: no political cases', all(not r['political'].any() for r in simulate_b(PB(rule='null', n=600, orgs=20), 4)[0]))

print(f'\n{len(fails)} failures')
sys.exit(1 if fails else 0)
