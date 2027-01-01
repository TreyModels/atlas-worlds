"""Prior-predictive Monte Carlo sweep for v8b (Latin hypercube per rule). Resumable: finished chunks are kept.

  python3 -I sweep.py --draws 2000 --seeds 2 --workers 6 --tag main
Output: results/sweep_<tag>/chunk_*.csv  (one row per draw x seed: rule, params, summary stats)
"""
import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
import os
for v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[v] = '1'
import argparse, hashlib, json, time, platform
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pandas as pd
from model_v13 import PB, simulate_b, summarize, RULES_B

HERE = Path(__file__).resolve().parent

SHARED = dict(h_former=(0.1, 1.5), lookback=(5.0, 20.0), c0=(-1.8, -0.6), alpha=(0.5, 1.5), g_rank=(0.5, 3.0), kappa=(0.1, 0.5), h_routine=(0.008, 0.025),
              pol_rate=(0.004, 0.025), core_recruit=(0.3, 0.6), obs_deliv_noise=(0.02, 0.1))
RULE_PRIORS = {
    'null': {},
    'bus_threat': dict(a_succ=(0.5, 4.0), succ_mix=(0.0, 1.0), s_succ=(0.0, 1.2), a_clq=(0.0, 4.0), w_size=(0.0, 1.0),
                       w_cohesion=(0.0, 1.0), w_resource=(0.0, 1.0), takedown=(0.0, 0.8), w_deliv=(0.0, 1.0),
                       talk_feedback=(0.0, 0.6)),
    'bus_shield': dict(a_succ=(0.5, 4.0), succ_mix=(0.0, 1.0), s_succ=(0.0, 1.2), a_clq=(0.0, 4.0), w_size=(0.0, 1.0),
                       w_cohesion=(0.0, 1.0), w_resource=(0.0, 1.0), takedown=(0.0, 0.8), w_deliv=(0.0, 1.0),
                       talk_feedback=(0.0, 0.6), b_f=(0.0, 3.0), b_age=(0.0, 2.0), a_shield=(0.0, 3.0)),
    'mao': dict(b_f=(0.0, 3.0), b_age=(0.0, 2.0), s_succ=(0.0, 1.2), a_crit=(0.3, 2.5), a_heir=(0.2, 3.0),
                a_shield=(0.0, 3.0), succ_mix=(0.0, 1.0)),
    'capacity': dict(b_nsc=(0.0, 0.8), b_data=(0.0, 1.5), b_reg=(0.0, 1.0), b_senior=(0.0, 1.0)),
    'bus_trust': dict(know=(0.05, 0.9), k_max=(0.01, 0.06), k_surge=(0.0, 2.0), prior_div=(0.01, 0.06), div_share=(0.1, 0.35),
                      lr=(0.05, 0.8), astound=(1.0, 3.0), q_reveal=(0.02, 0.8), a_fail=(1.0, 5.0), a_chain=(0.0, 2.0),
                      a_gen=(0.0, 2.0), a_shield=(0.0, 3.0), a_succ=(0.0, 3.0)),
    'bus_delivery': dict(a_c=(0.5, 1.5), tol=(0.0, 0.4), a_d=(2.0, 6.0), a_pf=(0.3, 1.5)),
    'paranoid': dict(g_trend=(0.03, 0.12), s_succ=(0.2, 1.2), a_rank=(0.3, 1.5), a_sig=(0.5, 1.5), a_c_weak=(0.0, 0.4)),
    'stalin': dict(a_f=(1.0, 3.0), a_core=(0.5, 2.0), a_n=(0.2, 1.0), f_min=(0.1, 0.4), k_cons=(1.0, 3.0)),
}


def lhs(rule, draws):
    pri = {**SHARED, **RULE_PRIORS[rule]}
    rng = np.random.default_rng([20261208, RULES_B.index(rule)])
    cols = {k: lo + (hi - lo) * (rng.permutation(draws) + rng.random(draws)) / draws for k, (lo, hi) in pri.items()}
    return [{k: float(v[i]) for k, v in cols.items()} for i in range(draws)]


def run_chunk(job):
    rule, idx, thetas, seeds, n, path = job
    rows = []
    for i, th in zip(idx, thetas):
        for s in seeds:
            try:
                recs, aggs = simulate_b(PB(rule=rule, n=n, **th), seed=1_000_000 * (RULES_B.index(rule) + 1) + 1000 * i + s)
                st = summarize(recs, aggs); ok = True
            except Exception as e:     # record failures; never drop silently
                st = {'error': repr(e)[:200]}; ok = False
            rows.append(dict(rule=rule, draw=i, seed=s, ok=ok, **{f'p_{k}': v for k, v in th.items()}, **st))
    pd.DataFrame(rows).to_csv(path, index=False)
    return path, len(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--draws', type=int, default=2000); ap.add_argument('--seeds', type=int, default=2)
    ap.add_argument('--n', type=int, default=1500); ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--chunk', type=int, default=25); ap.add_argument('--tag', default='main')
    ap.add_argument('--rules', default=','.join(RULES_B)); a = ap.parse_args()
    out = HERE / 'results' / f'sweep_{a.tag}'; out.mkdir(parents=True, exist_ok=True)
    src = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(HERE.glob('*.py')) if f.name in ('model.py', 'model_v13.py', 'sweep_v13.py')}
    man = dict(draws=a.draws, seeds=a.seeds, n=a.n, rules=a.rules.split(','), shared=SHARED, rule_priors=RULE_PRIORS,
               source_sha256=src, python=platform.python_version(), numpy=np.__version__, label='SYNTHETIC prior-predictive sweep')
    mpath = out / 'manifest.json'
    if mpath.exists():
        old = json.loads(mpath.read_text())
        if old['source_sha256'] != src or old['draws'] != a.draws or old['seeds'] != a.seeds:
            raise SystemExit('Code or design changed since this sweep started; use a new --tag')
    else:
        mpath.write_text(json.dumps(man, indent=1))
    jobs = []
    for rule in a.rules.split(','):
        th = lhs(rule, a.draws)
        for c0 in range(0, a.draws, a.chunk):
            path = out / f'chunk_{rule}_{c0:05d}.csv'
            if not path.exists():
                idx = list(range(c0, min(a.draws, c0 + a.chunk)))
                jobs.append((rule, idx, [th[i] for i in idx], list(range(a.seeds)), a.n, path))
    print(f'{len(jobs)} chunks to run ({sum(len(j[1]) for j in jobs) * a.seeds} simulations)', flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(run_chunk, j) for j in jobs]
        for k, f in enumerate(as_completed(futs), 1):
            f.result()
            if k % 10 == 0 or k == len(futs):
                el = time.time() - t0
                print(f'{k}/{len(futs)} chunks, {el / 60:.1f} min, ETA {el / k * (len(futs) - k) / 60:.1f} min', flush=True)
    print('sweep done', flush=True)


if __name__ == '__main__':
    main()
