"""Hypothesis tests on observable data only (synthetic now; the same code reads real person-year data later).

Two tests, both fitted on training years and scored on later, held-out years:

WHO falls (allocation within a year). Discrete-time logistic hazard with year fixed effects in training;
held-out years are scored with the within-year conditional likelihood, so the unknown number of purges
in a test year cancels. Each hypothesis has its own feature set:
    tor     rank + succession x top rank          (Torigian: little beyond rank and timing is predictable)
    null    tor + sector + last year's sector opportunity
    bus     tor + delivery gap + delivery gap x opportunity + patron fell + protected + rent drop from peak
    stalin  tor + rival faction x consolidation remaining + leader faction + fallen colleagues
    full    union (diagnostic only)

WHEN (aggregate timing). Binomial model of the yearly investigation rate with the shared campaign ramp
as an offset:
    tor     trend + succession
    null    mean sector opportunity
    bus     observed failure share (t-1) + land drop from peak
    stalin  observed rival share among incumbents (consolidation remaining)
    flat    constant

No latent column (prefixed '_') is ever read here.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from model import ramp, succession, CAMPAIGN_START

WHO_MODELS = ('tor', 'null', 'bus', 'stalin')
WHEN_MODELS = ('flat', 'tor', 'null', 'bus', 'stalin')


def panel_from_records(recs) -> pd.DataFrame:
    rows = []
    for rc in recs:
        d = {k: v for k, v in rc.items() if not k.startswith('_') and k != 'year'}
        df = pd.DataFrame(d); df['year'] = rc['year']; rows.append(df)
    return pd.concat(rows, ignore_index=True)


def add_features(df: pd.DataFrame, cons_ref: float | None = None) -> pd.DataFrame:
    df = df.copy()
    df['top'] = (df['rank'] == 0).astype(float)
    df['senior'] = (df['rank'] == 1).astype(float)
    df['succ_top'] = df['year'].map(succession) * df['top']
    for s in range(4):
        df[f'sec{s}'] = (df['sector'] == s).astype(float)
    df['log_rent'] = np.log(df['rent_prev'])
    df['gap'] = np.maximum(0, 0.55 - df['deliv_obs_prev'])
    df['gap_x_rent'] = df['gap'] * df['log_rent']
    df['fail'] = (df['gap'] > 0).astype(float)
    df['patron_fell'] = df['patron_fell_obs'].astype(float)
    df['protected'] = df['protected_obs'].astype(float)
    df['rent_drop'] = df['rent_peak_drop'].clip(lower=0)
    df['rival'] = df['fac_obs'].between(1, 4).astype(float)
    df['core'] = (df['fac_obs'] == 0).astype(float)
    # consolidation remaining: observed rival share among incumbents at t-1 relative to 2012
    share = df.groupby('year')['rival'].mean()
    ref = cons_ref if cons_ref is not None else share.get(CAMPAIGN_START - 1, share.iloc[0])
    cons = (share.shift(1) / ref).fillna(1.0)
    df['cons'] = df['year'].map(cons)
    df['rival_x_cons'] = df['rival'] * df['cons']
    df['fallen_coorg'] = np.log1p(df['n_fallen_coorg'])
    return df


BASE = ['top', 'senior', 'succ_top']
FEATURES = {
    'tor': BASE,
    'null': BASE + ['sec0', 'sec1', 'sec2'],
    # rent_drop and gap x rent removed after recovery v1: they extrapolate far outside the training range
    # once land collapses (2023-26) and made the bus model overconfident. Rent enters via 'when'.
    'bus': BASE + ['gap', 'fail', 'patron_fell', 'protected'],
    'stalin': BASE + ['rival_x_cons', 'rival', 'core', 'fallen_coorg'],
}
FEATURES['full'] = list(dict.fromkeys(sum(FEATURES.values(), [])))


def fit_logit(X, y, l2=1.0, penalize=None, iters=100):
    """Ridge logistic regression by Newton-Raphson. penalize: bool mask of penalised columns."""
    n, k = X.shape; b = np.zeros(k)
    pen = np.full(k, l2) if penalize is None else l2 * penalize.astype(float) + 1e-6
    for _ in range(iters):
        eta = X @ b; p = 1 / (1 + np.exp(-np.clip(eta, -30, 30)))
        W = p * (1 - p)
        H = X.T @ (W[:, None] * X) + np.diag(pen)
        g = X.T @ (y - p) - pen * b
        step = np.linalg.solve(H, g); b += step
        if np.max(np.abs(step)) < 1e-8:
            break
    return b


def who_test(df, train_end, test_years, models=WHO_MODELS + ('full',), l2=1.0):
    """Returns per-model held-out score: mean bits per event gained over a uniform within-year guess,
    with a per-event vector for paired comparisons, plus within-year AUC."""
    tr = df[(df.year >= CAMPAIGN_START) & (df.year <= train_end)]
    te = df[df.year.isin(test_years)]
    years = sorted(tr.year.unique())
    out = {}
    for m in models:
        cols = FEATURES[m]
        mu = tr[cols].mean(); sd = tr[cols].std().replace(0, 1)
        Xf = ((tr[cols] - mu) / sd).to_numpy()
        FE = (tr.year.to_numpy()[:, None] == np.array(years)[None, :]).astype(float)
        X = np.hstack([FE, Xf])
        b = fit_logit(X, tr.event.to_numpy().astype(float), l2=l2,
                      penalize=np.r_[np.zeros(len(years)), np.ones(len(cols))])
        beta = b[len(years):]
        per_event = []; aucs = []
        for y, g in te.groupby('year'):
            eta = ((g[cols] - mu) / sd).to_numpy() @ beta
            ev = g.event.to_numpy().astype(bool)
            if ev.sum() == 0:
                continue
            lse = np.log(np.exp(eta - eta.max()).sum()) + eta.max()
            # Breslow-type conditional log-likelihood per event, relative to uniform, in bits
            per_event += list((eta[ev] - lse + np.log(len(eta))) / np.log(2))
            aucs.append(auc(eta, ev))
        out[m] = dict(bits=float(np.mean(per_event)) if per_event else np.nan, per_event=np.array(per_event),
                      auc=float(np.nanmean(aucs)) if aucs else np.nan, beta=dict(zip(cols, beta.round(3))))
    return out


def auc(score, label):
    pos = score[label]; neg = score[~label]
    if len(pos) == 0 or len(neg) == 0:
        return np.nan
    r = pd.Series(np.r_[pos, neg]).rank().to_numpy()
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def when_features(agg: pd.DataFrame) -> pd.DataFrame:
    a = agg.copy()
    a['trend'] = a.year - CAMPAIGN_START
    a['succ'] = a.year.map(succession)
    a['offset'] = np.log(np.maximum(a.year.map(ramp), 1e-3))
    return a


WHEN_COLS = {'flat': [], 'tor': ['trend', 'succ'], 'null': ['opp_mean'], 'bus': ['fail_obs', 'land_drop'],
             'stalin': ['cons_obs']}


def fit_binom_offset(X, k, n, off, iters=200, l2=1e-3):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-np.clip(X @ b + off, -30, 30)))
        W = n * p * (1 - p)
        H = X.T @ (W[:, None] * X) + l2 * np.eye(len(b)); g = X.T @ (k - n * p) - l2 * b
        step = np.linalg.solve(H, g); b += step
        if np.max(np.abs(step)) < 1e-9:
            break
    return b


def when_test(agg, train_end, test_years, models=WHEN_MODELS):
    """Held-out binomial log-likelihood per event (bits) relative to the flat model."""
    a = when_features(agg)
    tr = a[(a.year >= CAMPAIGN_START) & (a.year <= train_end)]; te = a[a.year.isin(test_years)]
    res = {}
    for m in models:
        cols = WHEN_COLS[m]
        mu = tr[cols].mean() if cols else None; sd = tr[cols].std().replace(0, 1) if cols else None
        def X(d):
            Z = ((d[cols] - mu) / sd).to_numpy() if cols else np.zeros((len(d), 0))
            return np.hstack([np.ones((len(d), 1)), Z])
        b = fit_binom_offset(X(tr), tr.events.to_numpy(float), tr.at_risk.to_numpy(float), tr.offset.to_numpy())
        p = 1 / (1 + np.exp(-(X(te) @ b + te.offset.to_numpy())))
        k = te.events.to_numpy(float); n = te.at_risk.to_numpy(float)
        ll = k * np.log(p) + (n - k) * np.log1p(-p)
        res[m] = dict(ll=float(ll.sum()), pred=(n * p).round(1).tolist())
    flat = res['flat']['ll']; ev = max(1, te.events.sum())
    for m in res:
        res[m]['bits_vs_flat'] = (res[m]['ll'] - flat) / ev / np.log(2)
    return res


def aggregate_observables(agg_list, recs) -> pd.DataFrame:
    """Yearly observable series derived from public information only."""
    a = pd.DataFrame(agg_list)
    from model import rent_index, LAND
    opp = []; land_drop = []
    for rc in recs:
        y = rc['year']; opp.append(float(np.mean(rent_index(y - 1)[rc['sector']])))
        peak = max(LAND[t] for t in range(2008, max(y, 2009)))
        land_drop.append((peak - LAND[max(y - 1, 2008)]) / peak)
    a['opp_mean'] = opp; a['land_drop'] = land_drop
    a['fail_obs'] = a['fail_share_obs']
    ref = a.loc[a.year == CAMPAIGN_START - 1, 'rival_share_obs']
    ref = float(ref.iloc[0]) if len(ref) else float(a.rival_share_obs.iloc[0])
    a['cons_obs'] = (a.rival_share_obs.shift(1) / ref).fillna(1.0)
    return a
