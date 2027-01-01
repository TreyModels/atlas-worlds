"""One table across all modelling rounds. Needs each round's sweep chunks in results/ (rerun run_vN.sh to regenerate).
Weights and misfit use 1% ABC acceptance. Misfit percentile = how far the real targets sit from the nearest 1% of
simulations, as a percentile of the same distance for 300 random simulated points (1.00 = further than almost any)."""
import sys, pathlib, json, importlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
ROUNDS = [  # label, module, tag, target file, what changed
    ('v8b', 'abc_fit', 'main', 'real_targets.json', '5 rules; national case totals (cloud run)'),
    ('v9', 'abc_v9', 'v9toy', 'real_targets.json', '+ Mao rule, shielded bus, economic fundamentals, leader age'),
    ('v10', 'abc_v10', 'v10toy', 'real_targets.json', '+ detection-capacity rival'),
    ('v11', 'abc_v11', 'v11toy', 'real_targets_senior.json', 'timing measured on senior filings'),
    ('v12', 'abc_v12', 'v12toy', 'real_targets_senior.json', '+ backlog of former officials'),
    ('v13', 'abc_v13', 'v13toy', 'real_targets_senior.json', '+ trust-collapse rule, CCDI knowledge/manpower'),
]
MISMATCH = ('neigh_ratio', 'rank_gradient', 'phd_ratio')


def fit(M, df, tgt, stats, acc=.01):
    rules = df.rule.to_numpy(); Z = M.logstats(df[stats].to_numpy()); sc = np.median(np.abs(Z - np.median(Z, 0)), 0) * 1.4826
    w, idx, dist = M.abc_choice(Z, rules, M.logstats(np.array([tgt[s] for s in stats])), sc, acc)
    rng = np.random.default_rng(1); ref = []
    for i in rng.choice(len(df), 300, replace=False):
        d = np.sqrt((((Z - Z[i]) / sc) ** 2).sum(1)); d[i] = np.inf; ref.append(np.mean(np.partition(d, int(acc * len(d)))[:int(acc * len(d))]))
    return {k: round(float(v), 2) for k, v in w.items() if v > 0}, round(float((np.array(ref) < np.mean(dist[idx])).mean()), 2)


rows = []
for label, mod, tag, tfile, note in ROUNDS:
    M = importlib.import_module(mod); df, failed, d = M.load(tag)
    tgt = json.loads((H / 'results' / tfile).read_text())['targets']; S = list(M.STATS); C = [s for s in S if s not in MISMATCH]
    wa, ma = fit(M, df, tgt, S); wc, mc = fit(M, df, tgt, C)
    st = {}
    for name in ('abc_results', 'abc_results_comparable'):
        p = d / f'{name}.json'
        st[name] = round(json.loads(p.read_text())['self_test_accuracy'], 2) if p.exists() else None
    rows.append((label, note, len(df), wc, mc, st['abc_results_comparable'], wa, ma, st['abc_results']))
out = ['# Rounds at a glance (synthetic; calibration against patterns known in advance)\n',
       'Comparable = the five statistics measured the same way in real data and simulation. All = all eight.\n',
       '| Round | What changed | Sims | Comparable: ABC weights | Misfit | ABC self-test | All eight: weights | Misfit | Self-test |', '|---|---|---:|---|---:|---:|---|---:|---:|']
for r in rows:
    out.append(f'| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} | {r[7]} | {r[8]} |')
out.append('\nChance level for the self-test is 1 / number of rules (0.20 to 0.11). Weights below 0.01 omitted.')
(H / 'results' / 'ROUNDS.md').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
