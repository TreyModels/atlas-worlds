"""ABC on the v8b sweep: which settings reproduce the observed patterns, which rule fits, and can ABC tell?

  python3 -I abc_fit.py --tag main --accept 0.01
Steps
  1. Sensitivity: partial rank correlation (PRCC) of every parameter with every statistic, per rule.
     Flags inert parameters (|PRCC| < 0.1 on every statistic).
  2. ABC self-test: pseudo-observed data drawn from the sweep itself (held out); ABC model choice on the
     rest; confusion matrix. If ABC cannot recover the generating rule, its verdict on real data is reported
     as uninformative.
  3. Real targets (results/real_targets.json): accepted draws per rule (= posterior rule weight under equal
     prior draws), accepted parameter ranges per rule, and posterior-predictive statistics.
Distance: Euclidean on log statistics (all are positive ratios/levels), scaled by the pooled MAD.
SYNTHETIC simulations; the real targets were known while building, so this is calibration, not a test.
"""
import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
from model_v13 import STATS, RULES_B

HERE = Path(__file__).resolve().parent


def load(tag):
    d = HERE / 'results' / f'sweep_{tag}'
    kw = dict(keep_default_na=False, na_values=['', 'nan', 'NaN'])
    parts = [pd.read_csv(f, **kw) for f in sorted(d.glob('chunk_*.csv'))]
    if (d / 'all_runs.csv.gz').exists():          # consolidated sweep; chunk rows for a rule replace its rows here
        base = pd.read_csv(d / 'all_runs.csv.gz', **kw)
        if parts:
            base = base[~base.rule.isin(pd.concat(parts).rule.unique())]
        parts = [base] + parts
    df = pd.concat(parts, ignore_index=True)
    df['ok'] = df.ok.astype(str).eq('True')
    fails = int((~df.ok).sum())
    df = df[df.ok].copy()
    for s in STATS:
        df[s] = pd.to_numeric(df[s], errors='coerce')
    df = df.replace([np.inf, -np.inf], np.nan).dropna(subset=list(STATS))
    return df, fails, d


def logstats(X):
    return np.log(np.clip(X, 1e-3, None))


def prcc(df, params, stats):
    """Partial rank correlation via residuals of rank-regressions."""
    R = df[params + stats].rank().to_numpy(); P = R[:, :len(params)]; S = R[:, len(params):]
    out = {}
    for j, p in enumerate(params):
        others = np.column_stack([np.ones(len(R)), np.delete(P, j, axis=1)])
        rx = P[:, j] - others @ np.linalg.lstsq(others, P[:, j], rcond=None)[0]
        row = {}
        for k, s in enumerate(stats):
            ry = S[:, k] - others @ np.linalg.lstsq(others, S[:, k], rcond=None)[0]
            row[s] = float(np.corrcoef(rx, ry)[0, 1])
        out[p] = row
    return pd.DataFrame(out).T


def abc_choice(Z, rules, z_obs, scale, accept):
    d = np.sqrt((((Z - z_obs) / scale) ** 2).sum(1))
    k = max(1, int(round(accept * len(d))))
    idx = np.argpartition(d, k - 1)[:k]
    w = pd.Series(rules[idx]).value_counts(normalize=True).reindex(RULES_B, fill_value=0.)
    return w, idx, d


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--tag', default='main'); ap.add_argument('--accept', type=float, default=0.01)
    ap.add_argument('--pseudo', type=int, default=200)
    ap.add_argument('--drop', default='', help='comma list of statistics to leave out'); a = ap.parse_args()
    global STATS
    STATS = tuple(x for x in STATS if x not in a.drop.split(','))
    df, fails, d = load(a.tag)
    Z = logstats(df[list(STATS)].to_numpy()); rules = df.rule.to_numpy()
    scale = np.median(np.abs(Z - np.median(Z, 0)), 0) * 1.4826; scale[scale == 0] = 1
    report = [f'# v8b ABC report (sweep `{a.tag}`, synthetic)\n', f'Valid simulations: {len(df)}; failed: {fails}. '
              f'Acceptance rate {a.accept:.3f}. Statistics: {", ".join(STATS)}.\n']
    # 1. sensitivity
    report.append('## 1. Sensitivity (PRCC); inert = |PRCC| < 0.1 on every statistic\n')
    sens = {}
    for r in RULES_B:
        g = df[df.rule == r]; params = [c for c in g.columns if c.startswith('p_')]
        if len(g) < 50: continue
        # parameters this rule never uses are all-NaN here; exclude them (they cannot be inert-tested)
        unused = [p for p in params if g[p].isna().all()]; params = [p for p in params if p not in unused]
        t = prcc(g, params, list(STATS)); sens[r] = t
        if unused: report.append(f'Not used by rule {r} (all NaN, excluded from PRCC): {", ".join(u[2:] for u in unused)}\n')
        inert = [p[2:] for p in t.index if (t.loc[p].abs() < .1).all()]
        report.append(f'### {r}\n```\n{t.round(2).to_string()}\n```\nInert: {", ".join(inert) or "none"}\n')
    # 2. self-test
    rng = np.random.default_rng(7); conf = pd.DataFrame(0, index=list(RULES_B), columns=list(RULES_B))
    picks = rng.choice(len(df), size=min(a.pseudo, len(df)), replace=False)
    for i in picks:
        mask = np.ones(len(df), bool); mask[i] = False
        mask &= ~((df.rule.to_numpy() == rules[i]) & (df.draw.to_numpy() == df.draw.iloc[i]))   # drop sibling seeds
        w, _, _ = abc_choice(Z[mask], rules[mask], Z[i], scale, a.accept)
        conf.loc[rules[i], w.idxmax()] += 1
    acc = np.trace(conf.to_numpy()) / conf.to_numpy().sum()
    report.append(f'## 2. ABC self-test (pseudo-observed data from the sweep)\n\nRows = true rule, columns = ABC choice.\n```\n{conf.to_string()}\n```\nAccuracy {acc:.2f}\n')
    # 3. real targets
    tpath = HERE / 'results' / 'real_targets_senior.json'
    res = dict(tag=a.tag, n_valid=len(df), failed=fails, accept=a.accept, self_test_accuracy=acc, self_test=conf.to_dict())
    if tpath.exists():
        tgt = json.loads(tpath.read_text())['targets']
        z_obs = logstats(np.array([tgt[s] for s in STATS]))
        w, idx, dist = abc_choice(Z, rules, z_obs, scale, a.accept)
        acc_df = df.iloc[idx]
        report.append(f'## 3. Real targets (calibration, all known in advance)\n\nTargets: {json.dumps({k: round(v, 3) for k, v in tgt.items()})}\n\n'
                      f'Posterior rule weights (equal prior draws):\n```\n{w.round(3).to_string()}\n```\n')
        if acc < 0.6:
            report.append('**ABC self-test accuracy is below 0.6: these weights are not informative.**\n')
        pp = acc_df.groupby('rule')[list(STATS) + ['top_prevalence', 'political_share']].median().round(3)
        report.append(f'Posterior-predictive medians (accepted draws):\n```\n{pp.to_string()}\n```\n')
        ranges = {}
        for r in acc_df.rule.unique():
            g = acc_df[acc_df.rule == r]; params = [c for c in g.columns if c.startswith('p_')]
            q = g[params].quantile([.1, .5, .9]).T.round(3); q.index = [p[2:] for p in q.index]; ranges[r] = q.to_dict()
            report.append(f'### Accepted settings: {r} (n={len(g)})\n```\n{q.to_string()}\n```\n')
        res.update(targets=tgt, rule_weights=w.to_dict(), accepted_ranges=ranges, posterior_predictive=pp.to_dict())
    else:
        report.append('## 3. Real targets\n\nresults/real_targets.json missing; run real_targets.py.\n')
    suf = '_comparable' if a.drop else ''
    (d / f'ABC_REPORT{suf}.md').write_text('\n'.join(report)); (d / f'abc_results{suf}.json').write_text(json.dumps(res, indent=1, default=float))
    for r, t in sens.items(): t.to_csv(d / f'prcc_{r}.csv')
    print('\n'.join(report))


if __name__ == '__main__':
    main()
