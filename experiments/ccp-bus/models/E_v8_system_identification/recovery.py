"""Synthetic mechanism recovery: generate data under each true rule, fit every rival, record the winner.

This measures what the design CAN distinguish, under its own assumptions. It is not evidence about China.

  python3 -I recovery.py --reps 30 --n 1200 --workers 8
"""
import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))

import os
for v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[v] = '1'
import argparse, hashlib, json, time, platform
from pathlib import Path
from dataclasses import replace, asdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
from model import Params, simulate, RULES
from tests import panel_from_records, add_features, who_test, when_test, aggregate_observables, WHO_MODELS, WHEN_MODELS

HERE = Path(__file__).resolve().parent
TRAIN_END = 2022
TEST_YEARS = list(range(2023, 2027))

# Prior ranges for rule-specific and shared nuisance parameters (uniform). Wide on purpose.
PRIORS = {
    'shared': dict(c0=(-1.0, -0.2), alpha=(0.5, 1.5), kappa=(0.1, 0.5), obs_tie=(0.3, 0.9), obs_faction_err=(0.05, 0.3),
                   obs_deliv_noise=(0.02, 0.1), h_target=(0.02, 0.05), core_recruit=(0.3, 0.6)),
    'null': dict(a_c=(0.5, 1.5)),
    'bus': dict(a_c=(0.5, 1.5), tol=(0.0, 0.4), a_d=(2.0, 6.0), a_pf=(0.3, 1.5), a_prot=(0.3, 1.2)),
    'paranoid': dict(g_trend=(0.03, 0.12), s_succ=(0.2, 1.0), a_rank=(0.3, 1.5), a_sig=(0.5, 1.5), a_c_weak=(0.0, 0.4)),
    'stalin': dict(a_f=(1.0, 3.0), a_core=(0.5, 2.0), a_n=(0.2, 1.0), f_min=(0.1, 0.4), k_cons=(1.0, 3.0)),
}


OVERRIDE = {}


def draw(rule, rep, n, override=None):
    rng = np.random.default_rng([20261208, RULES.index(rule), rep])
    kw = {k: float(rng.uniform(*r)) for k, r in {**PRIORS['shared'], **PRIORS[rule]}.items()}
    kw.update(override or {})
    return Params(rule=rule, n=n, **kw)


def one(job):
    rule, rep, n, override = job
    p = draw(rule, rep, n, override); seed = 10_000 * (RULES.index(rule) + 1) + rep
    t0 = time.time()
    recs, aggs = simulate(p, seed)
    df = add_features(panel_from_records(recs))
    who = who_test(df, TRAIN_END, TEST_YEARS)
    agg = aggregate_observables(aggs, recs)
    when = when_test(agg, TRAIN_END, TEST_YEARS)
    who_bits = {m: who[m]['bits'] for m in WHO_MODELS}
    when_bits = {m: when[m]['bits_vs_flat'] for m in WHEN_MODELS if m != 'flat'}
    # Decision rule: a richer model is called only if it beats the rank+timing model (tor) by > 1.96 paired SE
    # per event; otherwise the call is 'tor' (Torigian: nothing beyond rank and timing is predictable).
    def paired(a, b):
        d = who[a]['per_event'] - who[b]['per_event']
        return float(d.mean()), (float(d.std(ddof=1) / np.sqrt(len(d))) if len(d) > 1 else np.inf)
    beats = {m: paired(m, 'tor') for m in ('null', 'bus', 'stalin')}
    sig = [m for m, (mu, se) in beats.items() if mu > 1.96 * se]
    call = max(sig, key=lambda m: who_bits[m]) if sig else 'tor'
    order = sorted(WHO_MODELS, key=lambda m: -who_bits[m])
    mu, se = paired(order[0], order[1])
    return dict(true=rule, rep=rep, n=n, seed=seed, params=asdict(p), seconds=round(time.time() - t0, 2),
                test_events=int(df[df.year.isin(TEST_YEARS)].event.sum()),
                who_winner=call, who_best_raw=order[0], who_margin=mu, who_margin_se=se,
                when_winner=max(when_bits, key=when_bits.get),
                **{f'who_{m}': who_bits[m] for m in WHO_MODELS}, **{f'auc_{m}': who[m]['auc'] for m in WHO_MODELS + ('full',)},
                **{f'when_{m}': when_bits[m] for m in when_bits})


def confusion(df, col, models):
    t = pd.crosstab(df['true'], df[col]).reindex(index=list(RULES), columns=list(models), fill_value=0)
    return t


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--reps', type=int, default=30); ap.add_argument('--n', type=int, default=1200)
    ap.add_argument('--workers', type=int, default=8); ap.add_argument('--tag', default=None)
    ap.add_argument('--override', default='{}', help='JSON dict of Params overrides, e.g. {"obs_deliv_noise": 0.3}'); a = ap.parse_args()
    override = json.loads(a.override)
    tag = a.tag or f'n{a.n}_r{a.reps}'
    out = HERE / 'results' / f'recovery_{tag}'; out.mkdir(parents=True, exist_ok=True)
    src = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(HERE.glob('*.py'))}
    jobs = [(r, i, a.n, override) for r in RULES for i in range(a.reps)]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        rows = list(ex.map(one, jobs))
    df = pd.DataFrame([{k: v for k, v in r.items() if k != 'params'} for r in rows])
    df.to_csv(out / 'runs.csv', index=False)
    (out / 'params.json').write_text(json.dumps([dict(true=r['true'], rep=r['rep'], seed=r['seed'], params=r['params']) for r in rows], indent=1))
    # map 'tor' winner to 'paranoid' for the confusion table
    lab = {'tor': 'paranoid', 'null': 'null', 'bus': 'bus', 'stalin': 'stalin'}
    df['who_call'] = df.who_winner.map(lab); df['when_call'] = df.when_winner.map(lab)
    cw = confusion(df, 'who_call', RULES); cn = confusion(df, 'when_call', RULES)
    manifest = dict(tag=tag, reps=a.reps, n=a.n, override=override, train_end=TRAIN_END, test_years=TEST_YEARS, priors=PRIORS, source_sha256=src,
                    seconds=round(time.time() - t0, 1), python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
                    label='SYNTHETIC recovery experiment; no real officials or outcomes')
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=1))
    summ = df.groupby('true')[[c for c in df.columns if c.startswith(('who_', 'auc_', 'when_')) and df[c].dtype.kind == 'f']].mean().round(3)
    txt = (f'# Recovery {tag} (synthetic)\n\nTrain 2013-{TRAIN_END}, test {TEST_YEARS[0]}-{TEST_YEARS[-1]}. '
           f'Mean test events per run: {df.test_events.mean():.0f}. Runtime {manifest["seconds"]} s.\n\n'
           f'## WHO test: rows = true rule, columns = winning model\n\n```\n{cw.to_string()}\n```\n\n'
           f'Accuracy {np.trace(cw.to_numpy()) / cw.to_numpy().sum():.2f}\n\n'
           f'## WHEN test\n\n```\n{cn.to_string()}\n```\n\nAccuracy {np.trace(cn.to_numpy()) / cn.to_numpy().sum():.2f}\n\n'
           f'## Mean scores by true rule\n\n```\n{summ.T.to_string()}\n```\n')
    (out / 'SUMMARY.md').write_text(txt); print(txt)


if __name__ == '__main__':
    main()
