#!/usr/bin/env python3
"""CFPS aggregate export for Guangzhou v1.4 (13 Dec 2026). AGGREGATES ONLY.

Rule (Trey, 13 Dec 2026): an agent may run this on Trey's Mac and read its output. The script never prints or writes an
individual row. Every statistic is a weighted mean, ratio, probit difference, R2 or correlation over cells of >= 30
respondents; counts are rounded to 10; a statistic whose smallest contributing group has < 30 respondents is suppressed.
Errors print only the exception type and line number.

What it adds to cfps_calibration.py (requested by Astra's review of PLAN_v14 r2, sections 2-4):
  - design-based uncertainty: a Rao-Wu rescaling bootstrap over PSUs within sampling subpopulations (2020, 2022;
    2016 has no PSU in the files, so households are resampled). Income quantiles are recomputed inside every replicate.
    For each block: estimate, SE, and the replicate covariance matrix of the block's statistics.
  - tutoring (ages 12-15): academic take-up by income quartile and 40/20/40 groups; ratio Q4/Q1; gap; probit gap.
  - rank: weighted category frequencies (codes 1-5 and 6 = school does not publish) for class rank (kr425) and grade
    rank (kr426), and academic take-up by category, in the joint sample (answered both items); the marginal rate there;
    the same within income halves.
  - track at 16-17 and 16-18: academic share past junior high, top-40 vs bottom-40, probit gap, also within urban
    residence and within non-agricultural hukou.
  - senior-high tutoring (ordinary senior high, 16-18): term-time academic, any class.
  - tests: income gap and R2 per wave; correlations between test pairs (reliability proxies).
  - Yang (2026) population: ages 12-18, household income > 0, attended any class OR spent > 0 on tutoring in the past
    12 months (child-level item); also the family-level education/training spending item (fp510), which may include
    school fees.

Usage: python3 cfps_export_v14.py --data ~/Downloads/CFPS --out cfps_export_v14.json [--B 400]
"""
import argparse
import importlib.util
import json
import os
import traceback

import numpy as np
import pandas as pd
from statistics import NormalDist

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    'cc', os.path.join(HERE, 'cfps_calibration.py'))
cc = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(cc)

MIN_N = cc.MIN_N
rn, r3 = cc.rn, cc.r3
PHI_INV = NormalDist().inv_cdf


def r4(x):
    return None if x is None or not np.isfinite(x) else round(float(x), 4)


# ---------------- extra columns (not kept by cc.build) ----------------
def extras(data, year):
    """pid-level design and extra items: psu, subpopulation, grade rank, tutoring spend."""
    P = {p: cc.find(data, year, p) for p in ('person', 'proxy')}
    want = {'person': {'pid', 'psu', 'subpopulation', 'kr426', 'pd503r'},
            'proxy': {'pid', 'psu', 'subpopulation', 'kr426', 'wd503r', 'pd503r'}}
    out = None
    for part in ('proxy', 'person'):                   # proxy first, as in cc.spec for tutoring
        df = cc.read(P[part], want[part]).dropna(subset=['pid']).drop_duplicates('pid').set_index('pid')
        if 'wd503r' in df:
            df['spend'] = df['wd503r']
        elif 'pd503r' in df:
            df['spend'] = df['pd503r']
        keep = [c for c in ('psu', 'subpopulation', 'kr426', 'spend') if c in df]
        df = df[keep]
        out = df if out is None else out.combine_first(df)
    raw = None
    for part, code in (('proxy', 1.0), ('person', 2.0)):
        with pd.read_stata(P[part], iterator=True) as r:
            cols = list(r.variable_labels().keys())
        sv = 'wd503r' if 'wd503r' in cols else ('pd503r' if 'pd503r' in cols else None)
        if sv is None:
            continue
        df = pd.read_stata(P[part], columns=['pid', sv], convert_categoricals=False).apply(pd.to_numeric, errors='coerce')
        df = df.dropna(subset=['pid']).drop_duplicates('pid').set_index('pid').rename(columns={sv: 'spend_raw'})
        df['spend_src'] = np.where(df['spend_raw'].notna(), code, np.nan)
        raw = df if raw is None else raw.combine_first(df)
    if raw is not None:
        out = out.combine_first(raw[['spend_raw', 'spend_src']]) if out is not None else raw
    yy = str(year)[2:]
    fe = cc.read(cc.find(data, year, 'famecon'), {f'fid{yy}', 'fp510'}).dropna(subset=[f'fid{yy}'])
    out.attrs['fp510'] = fe.drop_duplicates(f'fid{yy}').set_index(f'fid{yy}')['fp510'] if 'fp510' in fe else None
    return out


# ---------------- replicate weights ----------------
def replicate_factors(clusters, strata, B, seed):
    """Rao-Wu rescaling bootstrap: n_h - 1 PSUs drawn with replacement in each stratum. Returns (n_rows x B) factors."""
    rng = np.random.default_rng(seed)
    cl = pd.Series(clusters).astype(str).to_numpy()
    st = pd.Series(strata).fillna(-1).astype(str).to_numpy()
    F = np.ones((cl.size, B))
    for h in np.unique(st):
        rows = np.flatnonzero(st == h)
        u, inv = np.unique(cl[rows], return_inverse=True)
        nh = u.size
        if nh < 2:
            continue
        draws = rng.integers(0, nh, size=(B, nh - 1))
        cnt = np.zeros((B, nh))
        for b in range(B):
            cnt[b] = np.bincount(draws[b], minlength=nh)
        fac = (nh / (nh - 1.0)) * cnt                    # B x nh
        F[rows] = fac[:, inv].T
    return F


# ---------------- statistics on (n x K) weight matrices ----------------
def wq_cols(x, W, q):
    """Weighted quantile of x for every weight column of W."""
    o = np.argsort(x, kind='mergesort')
    xs, Ws = x[o], W[o]
    cw = np.cumsum(Ws, axis=0) / Ws.sum(axis=0)
    idx = (cw >= q).argmax(axis=0)
    return xs[idx]


def wm(y, W, m):
    """Weighted mean of y over mask m, per weight column; NaN if no weight."""
    yy = np.where(m, y, 0.0)
    ww = W * (m & np.isfinite(y))[:, None]
    s = ww.sum(axis=0)
    with np.errstate(invalid='ignore', divide='ignore'):
        return (ww * np.nan_to_num(yy)[:, None]).sum(axis=0) / s


def probit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.vectorize(PHI_INV)(p)


class Block:
    """Collects statistics (one value per weight column: column 0 = full sample, 1.. = replicates) plus raw n."""

    def __init__(self):
        self.v, self.n = {}, {}

    def add(self, name, vals, n):
        self.v[name] = np.asarray(vals, float)
        self.n[name] = int(n)

    def out(self):
        res, names = {}, []
        for k, a in self.v.items():
            if self.n[k] < MIN_N:
                res[k] = {'n_min_for_disclosure': rn(self.n[k]), 'est': None, 'se': None, 'suppressed': 'n < 30'}
                continue
            reps = a[1:][np.isfinite(a[1:])]
            res[k] = {'n_min_for_disclosure': rn(self.n[k]), 'est': r4(a[0]),
                      'se': r4(np.std(reps, ddof=1)) if reps.size > 10 else None}
            if np.isfinite(a[0]) and reps.size > 10:
                names.append(k)
        cov = None
        if len(names) > 1:
            R = np.vstack([self.v[k][1:] for k in names]).T
            R = R[np.isfinite(R).all(axis=1)]
            if R.shape[0] > 10:
                C = np.cov(R, rowvar=False)
                cov = {'names': names, 'replicates_used': int(R.shape[0]),
                       'matrix': [[None if not np.isfinite(c) else float(f'{c:.10g}') for c in row]
                                  for row in np.atleast_2d(C)]}
        return {'stats': res, 'cov': cov}


def income_groups(linc, W, base):
    """Per-column income groups (quantiles recomputed in every replicate) among base rows with income."""
    m = base & np.isfinite(linc)
    x = linc[m]
    Wm = W[m]
    qs = {q: wq_cols(x, Wm, q) for q in (.25, .4, .5, .6, .75)}
    L = linc[:, None]
    with np.errstate(invalid='ignore'):
        G = {'q1': L <= qs[.25], 'q2': (L > qs[.25]) & (L <= qs[.5]), 'q3': (L > qs[.5]) & (L < qs[.75]),
             'q4': L >= qs[.75], 'bottom40': L <= qs[.4], 'mid20': (L > qs[.4]) & (L < qs[.6]),
             'top40': L >= qs[.6], 'below_median': L <= qs[.5], 'above_median': L > qs[.5]}
    return {k: g & m[:, None] for k, g in G.items()}


def wm_g(y, W, base, g):
    """Weighted mean of y within base & group g (g is n x K, one column per weight column)."""
    ok = (base & np.isfinite(y))[:, None] & g
    ww = W * ok
    s = ww.sum(axis=0)
    with np.errstate(invalid='ignore', divide='ignore'):
        return (ww * np.nan_to_num(y)[:, None]).sum(axis=0) / s


def n_g(y, base, g0):
    return int(((base & np.isfinite(y)) & g0).sum())


def rate_block(y, W, base, G, probit_gap=False):
    B_ = Block()
    ok = base & np.isfinite(y)
    B_.add('mean', wm(y, W, base), ok.sum())
    vals = {}
    for k in ('q1', 'q2', 'q3', 'q4', 'bottom40', 'mid20', 'top40'):
        vals[k] = wm_g(y, W, base, G[k])
        B_.add(k, vals[k], n_g(y, base, G[k][:, 0]))
    nmin = min(B_.n[k] for k in ('q1', 'q4', 'bottom40', 'mid20', 'top40'))
    with np.errstate(invalid='ignore', divide='ignore'):
        B_.add('ratio_q4_q1', vals['q4'] / vals['q1'], min(B_.n['q1'], B_.n['q4']))
    B_.add('gap40', vals['top40'] - vals['bottom40'], nmin)
    if probit_gap:
        B_.add('probit_gap40', probit(vals['top40']) - probit(vals['bottom40']), nmin)
    o = B_.out()
    o['counts'] = {'n_total': rn(B_.n['mean']), **{f'n_{k}': rn(B_.n[k]) for k in ('bottom40', 'mid20', 'top40', 'q1', 'q4')}}
    return o


def r2_cols(y, x, W, base):
    m = base & np.isfinite(y) & np.isfinite(x)
    yy, xx, ww = y[m], x[m], W[m]
    s = ww.sum(axis=0)
    mx, my = (ww * xx[:, None]).sum(0) / s, (ww * yy[:, None]).sum(0) / s
    dx, dy = xx[:, None] - mx, yy[:, None] - my
    c = (ww * dx * dy).sum(0) / s
    vx, vy = (ww * dx * dx).sum(0) / s, (ww * dy * dy).sum(0) / s
    return c * c / (vx * vy), c / np.sqrt(vx * vy), int(m.sum())


# ---------------- per-geography blocks ----------------
def blocks(D, W, year):
    R = {}
    age = D['age'].to_numpy(float)
    linc = D['linc'].to_numpy(float)
    a = (age >= 12) & (age <= 15)
    Ga = income_groups(linc, W, a)

    # T: tutoring 12-15
    T = {}
    for y in ('acad', 'any', 'tut1', 'tut2', 'tut8', 'nonacad_only'):
        if y in D and D[y].notna().any():
            T[y] = rate_block(D[y].to_numpy(float), W, a, Ga)
    R['T_tutoring_12_15'] = T

    # Rank: joint sample (academic answered AND rank answered with codes 1-6)
    acad = D['acad'].to_numpy(float)
    Rk = {}
    for rname, col in (('class_rank_kr425', 'rank'), ('grade_rank_kr426', 'kr426')):
        if col not in D:
            continue
        code = D[col].to_numpy(float)
        joint = a & np.isfinite(acad) & np.isin(code, [1, 2, 3, 4, 5, 6])
        joint15 = joint & (code <= 5)
        blk = Block()
        blk.add('n_tutoring_answered_12_15', np.full(W.shape[1], np.nan), (a & np.isfinite(acad)).sum())
        blk.add('share_answered_rank_1_6_among_tutoring_answered',
                wm(np.isin(code, [1, 2, 3, 4, 5, 6]).astype(float), W, a & np.isfinite(acad)),
                (a & np.isfinite(acad)).sum())
        for c in range(1, 7):
            blk.add(f'share_code{c}', wm((code == c).astype(float), W, joint), min(joint.sum(), (joint & (code == c)).sum()))
        for c in range(1, 6):
            blk.add(f'acad_code{c}', wm(acad, W, joint & (code == c)), (joint & (code == c)).sum())
        grp = {'top_1_2': np.isin(code, [1, 2]), 'mid_3_4': np.isin(code, [3, 4]), 'bottom_5': code == 5}
        v = {}
        for g, mk in grp.items():
            v[g] = wm(acad, W, joint15 & mk)
            blk.add(f'acad_{g}', v[g], (joint15 & mk).sum())
        blk.add('acad_marginal_joint_1_5', wm(acad, W, joint15), joint15.sum())
        blk.add('acad_marginal_all_answered', wm(acad, W, a & np.isfinite(acad)), (a & np.isfinite(acad)).sum())
        with np.errstate(invalid='ignore', divide='ignore'):
            blk.add('ratio_top_bottom', v['top_1_2'] / v['bottom_5'],
                    min(blk.n['acad_top_1_2'], blk.n['acad_bottom_5']))
        six = a & np.isfinite(acad) & (code == 6)
        if six.sum() >= 5 * MIN_N:
            R[f'R_{rname}_code6_no_published_rank_12_15'] = rate_block(acad, W, six, income_groups(linc, W, six))
        Gj = income_groups(linc, W, joint15)
        for h in ('below_median', 'above_median'):
            for g, mk in grp.items():
                blk.add(f'{h}_acad_{g}', wm_g(acad, W, joint15 & mk, Gj[h]), n_g(acad, joint15 & mk, Gj[h][:, 0]))
        R[f'R_{rname}_12_15'] = blk.out()

    # Tests 12-15: income gap, R2, pair correlations (reliability proxies)
    S = {}
    tests = [c for c in ('iwr_z', 'dwr_z', 'ns_w_z', 'wordtest22_z', 'mathtest22_z') if c in D]
    for c in tests:
        y = D[c].to_numpy(float)
        out = rate_block(y, W, a, Ga)
        r2v, _, n = r2_cols(y, linc, W, a)
        b2 = Block(); b2.add('r2_on_log_income', r2v, n)
        out['r2'] = b2.out()['stats']['r2_on_log_income']
        S[c] = out
    pairs = [('iwr_z', 'dwr_z'), ('iwr_z', 'ns_w_z'), ('dwr_z', 'ns_w_z'), ('wordtest22_z', 'mathtest22_z')]
    pc = Block()
    for p, q in pairs:
        if p in D and q in D:
            _, r, n = r2_cols(D[p].to_numpy(float), D[q].to_numpy(float), W, a)
            pc.add(f'corr_{p}_{q}', r, n)
    if pc.v:
        S['pair_correlations'] = pc.out()['stats']
    R['S_tests_12_15'] = S

    # Track 16-17, 16-18
    if 'k_acad_past_junior' in D:
        kap = D['k_acad_past_junior'].to_numpy(float)
        urb = D['urban'].to_numpy(float) == 1
        nonagri = D['hk_agri'].to_numpy(float) == 0 if 'hk_agri' in D else np.zeros(len(D), bool)
        for lab, lo, hi in (('16_17', 16, 17), ('16_18', 16, 18)):
            k = (age >= lo) & (age <= hi)
            for sub, msk in (('all', k), ('urban', k & urb), ('nonagri_hukou', k & nonagri)):
                if msk.sum() < 5 * MIN_N:
                    continue
                Gk = income_groups(linc, W, msk)
                R[f'K_track_{lab}_{sub}'] = rate_block(kap, W, msk, Gk, probit_gap=True)
        o = (age >= 16) & (age <= 18) & (D['k_ordinary_hs'].to_numpy(float) == 1)
        if o.sum() >= 5 * MIN_N:
            Go = income_groups(linc, W, o)
            R['T16_ordinary_hs_16_18'] = {y: rate_block(D[y].to_numpy(float), W, o, Go) for y in ('acad', 'tut2', 'any')}

    # Spending-item routing: class participation (any) x spend status, before cleaning
    if 'spend_raw' in D:
        y_age0 = (age >= 12) & (age <= 18) & np.isfinite(linc)
        anyc0 = D['any'].to_numpy(float)
        sr = D['spend_raw'].to_numpy(float)
        status = {'positive': sr > 0, 'zero': sr == 0, 'structural_skip_79_or_-8': np.isin(sr, [79, -8]),
                  'other_missing': ~((sr > 0) | (sr == 0) | np.isin(sr, [79, -8]))}
        cls = {'class_yes': anyc0 == 1, 'class_no': anyc0 == 0, 'class_missing': ~np.isfinite(anyc0)}
        XT = {}
        for cn, cm in cls.items():
            row = {}
            base = y_age0 & cm
            for sn, sm in status.items():
                cnt = int((base & sm).sum())
                row[sn] = {'n': rn(cnt), 'weighted_share_of_row': (r4(float(W[base & sm, 0].sum() / W[base, 0].sum()))
                                                                   if cnt >= MIN_N and base.sum() >= MIN_N else None)}
            # complementary suppression: the suppressed cells together must hold >= 30 respondents
            small = [k for k in status if row[k]['weighted_share_of_row'] is None]
            while small and sum(int((base & status[k]).sum()) for k in small) < MIN_N and len(small) < len(status):
                nxt = min((k for k in status if k not in small), key=lambda k: (base & status[k]).sum())
                row[nxt]['weighted_share_of_row'] = None
                row[nxt]['suppressed'] = 'complementary'
                small.append(nxt)
            XT[cn] = row
        neg = {}
        for c in sorted(set(np.unique(sr[y_age0 & np.isfinite(sr) & (sr < 0)]).tolist()) | ({79.0} & set(sr[y_age0].tolist()))):
            neg[str(int(c))] = rn(int((y_age0 & (sr == c)).sum()))
        src = D['spend_src'].to_numpy(float)
        R['Y_spend_item_routing_12_18'] = {
            'crosstab_class_by_spend': XT, 'raw_negative_or_skip_codes_counts': neg,
            'spend_answered_by': {'proxy': rn(int((y_age0 & (src == 1)).sum())), 'self': rn(int((y_age0 & (src == 2)).sum()))}}

    # Yang (2026) population: ages 12-18, income > 0, any class OR spend > 0
    if 'spend' in D:
        y_age = (age >= 12) & (age <= 18) & np.isfinite(linc)
        anyc = D['any'].to_numpy(float)
        sp = D['spend'].to_numpy(float)
        yang = np.where((anyc == 1) | (sp > 0), 1.0, np.where(np.isfinite(anyc) | np.isfinite(sp), 0.0, np.nan))
        Gy = income_groups(linc, W, y_age)
        R['Y_yang_population_12_18'] = {'class_or_spend': rate_block(yang, W, y_age, Gy),
                                        'class_only': rate_block(anyc, W, y_age, Gy),
                                        **({'class_or_family_edu_training_spend_positive': rate_block(
                                            np.where((anyc == 1) | (D['fam_edu_spend'].to_numpy(float) > 0), 1.0,
                                                     np.where(np.isfinite(anyc) | np.isfinite(D['fam_edu_spend'].to_numpy(float)), 0.0, np.nan)),
                                            W, y_age, Gy)} if 'fam_edu_spend' in D else {}),
                                        'spend_positive': rate_block(np.where(np.isfinite(sp), (sp > 0).astype(float), np.nan),
                                                                     W, y_age, Gy)}
    return R


def run_year(data, year, B, seed):
    D, diag = cc.build(data, year)
    if D is None:
        return diag
    X = extras(data, year)
    for c in X.columns:
        D[c] = X[c].reindex(D.index)
    if X.attrs.get('fp510') is not None:
        D['fam_edu_spend'] = D['fid'].map(X.attrs['fp510'])
    if 'kr426' in D:
        D['kr426'] = D['kr426'].where(D['kr426'].between(1, 6))
    D['rank'] = D['rank'].where(D['rank'].between(1, 6))
    if 'psu' in D and D['psu'].notna().mean() > 0.95:
        clusters, strata, design = D['psu'].fillna(-1), D['subpopulation'], 'PSU within subpopulation (Rao-Wu)'
    else:
        clusters, strata, design = D['fid'].fillna(-1), pd.Series(0, index=D.index), 'household (no PSU in files)'
    w = D['w'].to_numpy(float)
    F = replicate_factors(clusters.to_numpy(), strata.to_numpy(), B, seed)
    W = np.column_stack([w, w[:, None] * F])
    geo = {'national': np.ones(len(D), bool),
           'national_urban': D['urban'].to_numpy(float) == 1,
           'guangdong': D['prov'].to_numpy(float) == 44}
    out = {'design': design, 'replicates': B}
    for g, m in geo.items():
        Dg = D[m]
        out[g] = blocks(Dg, W[m], year)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--out', default='cfps_export_v14.json')
    ap.add_argument('--B', type=int, default=400)
    a = ap.parse_args()
    res = {'script': 'cfps_export_v14.py (2026-12-13, rev 2 after Astra review 2), aggregates only; est/se/cov from replicate weights; '
                     'n_min_for_disclosure = smallest contributing group; counts = group sizes; covariance to 10 significant digits',
           'notes': ['kr425/kr426 codes: 1 top 10%, 2 11-25%, 3 26-50%, 4 51-75%, 5 bottom 24%, 6 school does not '
                     'publish ranks (value labels)',
                     'reference period of the tutoring items is not in the variable labels; check the questionnaire',
                     'income = household net income per person; quantiles recomputed within every replicate',
                     'probit_gap40 = PhiInv(top40) - PhiInv(bottom40)']}
    for year in (2016, 2020, 2022):
        try:
            res[year] = run_year(a.data, year, a.B, seed=year)
            print(f'{year}: ok')
        except Exception as e:
            tb = traceback.extract_tb(e.__traceback__)[-1]
            res[year] = {'error': f'{type(e).__name__} at line {tb.lineno}'}
            print(f'{year}: ERROR {type(e).__name__} at line {tb.lineno}')
    with open(a.out, 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=1, ensure_ascii=False, default=str)
    print('wrote', os.path.abspath(a.out))


if __name__ == '__main__':
    main()
