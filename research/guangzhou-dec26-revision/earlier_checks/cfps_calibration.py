#!/usr/bin/env python3
"""CFPS calibration aggregates for the Guangzhou model (13 Dec 2026). AGGREGATES ONLY.

Rule (Trey, 13 Dec 2026): an agent may run this on Trey's Mac and read its output. The script never prints or writes an
individual row. Output: weighted rates and means (3 decimals) with standard errors, counts rounded to 10, cells under 30
suppressed, plus complementary suppression (Guangdong vs Guangdong urban; whole cell vs its top-40 and bottom-40 income
groups). Errors print only the exception type and line number.

Measures (per wave 2016 / 2020 / 2022; per national, guangdong, guangdong_urban):
  T  tutoring by type, ages 12-15 (parent proxy first): any class (wt1), ACADEMIC (school-subject wt2, competition wt3,
     private home tutor wt8), arts wt4, mind development wt5, parent-child wt6, other wt7, non-academic only;
     each with the top-40 vs bottom-40 income gap and the top/bottom quartile ratio; weekly academic hours of takers.
  T16 tutoring among 16-18 year olds in an ordinary (academic) senior high.
  S  tests and grades at 12-15 by income: word/maths tests (2022), word recall and number series (2016/2020), class rank
     (self-report), parent-rated maths/Chinese grade. Gap in SD (z within single-year age, national), R2 on log income.
  C  catch-up: academic tutoring by class rank and by parent-rated maths grade, overall and within income halves.
  K  track at 16-18 (2020/2022): ordinary senior high, vocational (secondary/vocational/technical), not in school;
     by income.
  B  boarding: ordinary senior high pupils 16-18 and junior-high-age pupils 12-15 in school, by income.
  U  ages 19-22: stage (cfps20xxsch) at or above junior college / bachelor, by income.
  H  hukou, ages 12-15: agricultural share; hukou province differs from current province.
Income = household net income per person (fincome1, 2016 fincome2, / family size); groups are weighted 40th/60th
percentiles and quartiles within each cell among children of that age band with income > 0.

Usage: python3 cfps_calibration.py --data ~/Downloads/CFPS --out cfps_calibration.json
"""
import argparse
import glob
import json
import os
import traceback

import numpy as np
import pandas as pd

MIN_N = 30
NEG = [-10, -9, -8, -7, -2, -1]


def rn(n):
    n = int(n)
    return '<30' if n < MIN_N else int(round(n / 10.0) * 10)


def r3(x):
    return None if x is None or not np.isfinite(x) else round(float(x), 3)


def wq(x, w, q):
    o = np.argsort(x, kind='mergesort')
    cw = np.cumsum(w[o]) / w.sum()
    return float(x[o][cw >= q][0])


def wmean(y, w):
    """Weighted mean and linearised SE; None below MIN_N."""
    y = np.asarray(y, float); w = np.asarray(w, float)
    m = np.isfinite(y) & np.isfinite(w) & (w > 0)
    y, w = y[m], w[m]
    if y.size < MIN_N:
        return None, None, int(y.size)
    p = float(np.sum(w * y) / np.sum(w))
    se = float(np.sqrt(np.sum(w ** 2 * (y - p) ** 2)) / np.sum(w))
    return p, se, int(y.size)


# ---------------- loading ----------------
def find(data, year, part):
    pre = {2016: {'person': 'ecfps2016adult', 'proxy': 'ecfps2016child', 'famecon': 'ecfps2016famecon',
                  'famconf': 'ecfps2016famconf'}}.get(year, {}).get(part)
    pre = pre or f'cfps{year}' + {'person': 'person', 'proxy': 'childproxy', 'famecon': 'famecon', 'famconf': 'famconf'}[part]
    hits = [f for f in glob.glob(os.path.join(os.path.expanduser(data), '**', '*.dta'), recursive=True)
            if os.path.basename(f).lower().startswith(pre)]
    return sorted(hits)[-1] if hits else None


def read(path, want):
    with pd.read_stata(path, iterator=True) as r:
        cols = list(r.variable_labels().keys())
    use = [c for c in cols if c in set(want)]
    df = pd.read_stata(path, columns=use, convert_categoricals=False).apply(pd.to_numeric, errors='coerce')
    for c in df.columns:
        if c not in ('pid', 'fid', 'fid16', 'fid20', 'fid22'):
            df[c] = df[c].where(~df[c].isin(NEG))
    return df


def spec(year):
    yy = str(year)[2:]
    n = '' if year == 2016 else 'n'
    S = {'age': [('person', 'age'), ('proxy', 'age')] if year != 2016 else [('person', 'cfps_age'), ('proxy', 'cfps_age'),
                                                                              ('person', 'age'), ('proxy', 'age')],
         'w': [('person', f'rswt_natcs{yy}{n}'), ('proxy', f'rswt_natcs{yy}{n}')],
         'prov': [('person', f'provcd{yy}'), ('proxy', f'provcd{yy}')],
         'urban': [('person', f'urban{yy}'), ('proxy', f'urban{yy}')],
         'stage': [('person', f'cfps{year}sch'), ('proxy', f'cfps{year}sch')],
         'rank': [('person', 'kr425'), ('proxy', 'kr425')],
         'pg_math': [('proxy', 'wf502')], 'pg_chn': [('proxy', 'wf501')]}
    tp = 'pt' if year == 2016 else 'wt'
    for k in range(1, 9):                       # tutoring: parent proxy first, then self-report
        S[f'tut{k}'] = [('proxy', f'{tp}{k}'), ('person', f'pt{k}')]
        S[f'hrs{k}'] = [('proxy', f'{tp}{k}01'), ('person', f'pt{k}01')]
    if year == 2016:
        S['board'] = [('proxy', 'ps1001_b_1'), ('proxy', 'ps1001_b_2'), ('person', 'ps1001')]
        S['insch'] = [('person', 'pc1'), ('proxy', 'pc1_b_1'), ('proxy', 'pc1_b_2')]
        S.update({t: [('person', t), ('proxy', t)] for t in ('iwr', 'dwr', 'ns_w')})
    else:
        S['board'] = [('person', 'qs1001'), ('proxy', 'ws1001')]
        S['insch'] = [('person', 'qc1'), ('proxy', 'wc1')]
        S['hstype'] = [('person', 'qs5'), ('proxy', 'ws5')]
        S['hk_type'] = [('person', 'qa301'), ('proxy', 'wa301')]
        S['hk_prov'] = [('person', 'qa302a_code'), ('proxy', 'wa302a_code')]
        tests = ('iwr', 'dwr', 'ns_w') if year == 2020 else ('wordtest22', 'mathtest22')
        S.update({t: [('person', t)] for t in tests})
    return S


TESTS = ('iwr', 'dwr', 'ns_w', 'wordtest22', 'mathtest22')


def build(data, year):
    yy = str(year)[2:]
    P = {p: find(data, year, p) for p in ('person', 'proxy', 'famecon', 'famconf')}
    if not all(P.values()):
        return None, {'error': 'files missing', 'files': {k: (os.path.basename(v) if v else None) for k, v in P.items()}}
    S = spec(year)
    raw = {}
    for part in ('person', 'proxy'):
        want = {'pid'} | {v for lst in S.values() for (p, v) in lst if p == part}
        raw[part] = read(P[part], want).dropna(subset=['pid']).drop_duplicates('pid').set_index('pid')
    pids = raw['person'].index.union(raw['proxy'].index)
    D = pd.DataFrame(index=pids)
    found = {}
    for k, lst in S.items():
        col = pd.Series(np.nan, index=pids)
        src = []
        for part, v in lst:
            if v in raw[part].columns:
                col = col.combine_first(raw[part][v].reindex(pids)); src.append(f'{part}:{v}')
        D[k] = col
        found[k] = src
    fidk = f'fid{yy}'
    fc = read(P['famconf'], {'pid', fidk}).dropna().drop_duplicates('pid').set_index('pid')[fidk]
    inc_name = 'fincome2' if year == 2016 else 'fincome1'
    fe = read(P['famecon'], {fidk, inc_name, f'familysize{yy}'}).dropna(subset=[fidk]).drop_duplicates(fidk).set_index(fidk)
    D['fid'] = fc.reindex(D.index)
    inc = fe[inc_name] / fe[f'familysize{yy}'].where(fe[f'familysize{yy}'] > 0)
    D['inc_pc'] = D['fid'].map(inc)
    D['linc'] = np.log(D['inc_pc'].where(D['inc_pc'] > 0))
    for k in [c for c in D.columns if c.startswith('tut') or c in ('board', 'insch')]:
        D[k] = D[k].where(D[k].isin([0, 1]))              # 79 = not applicable -> missing
    t = D[[f'tut{k}' for k in range(1, 9)]]
    acad_any = (t[['tut2', 'tut3', 'tut8']] == 1).any(axis=1)
    acad_ans = t[['tut2', 'tut3', 'tut8']].notna().any(axis=1)
    D['acad'] = np.where(acad_any, 1.0, np.where((D['tut1'] == 0) | acad_ans, 0.0, np.nan))
    non_any = (t[['tut4', 'tut5', 'tut6']] == 1).any(axis=1)
    D['nonacad_only'] = np.where(D['acad'].isna(), np.nan, (non_any & (D['acad'] == 0)).astype(float))
    D['any'] = np.where((D['tut1'] == 1) | (D['acad'] == 1) | non_any, 1.0, np.where(D['tut1'] == 0, 0.0, np.nan))
    D['acad_hrs'] = D[['hrs2', 'hrs3']].where(D[['hrs2', 'hrs3']] >= 0).sum(axis=1, min_count=1).where(D['acad'] == 1)
    diag = {'sources': found,
            'n_rows_age_12_15': rn(D['age'].between(12, 15).sum()),
            'share_12_15_with_weight': r3(float((D.loc[D['age'].between(12, 15), 'w'] > 0).mean())),
            'share_12_15_with_income': r3(float(D.loc[D['age'].between(12, 15), 'linc'].notna().mean())),
            'skip_logic_12_15': {f'tut{k}_answered_when_tut1_is_0': rn(((D['tut1'] == 0) & D[f'tut{k}'].notna() &
                                                                         D['age'].between(12, 15)).sum())
                                 for k in range(2, 9)},
            'skip_logic_12_15_tut8_yes_when_tut1_is_0': rn(((D['tut1'] == 0) & (D['tut8'] == 1) &
                                                            D['age'].between(12, 15)).sum())}
    # z-scores of tests within single-year age (national, weighted)
    for c in TESTS:
        if c in D:
            z = pd.Series(np.nan, index=D.index)
            for a, g in D[D[c].notna() & (D['w'] > 0)].groupby('age'):
                if len(g) >= MIN_N:
                    m, _, _ = wmean(g[c], g['w']); sd = np.sqrt(wmean((g[c] - m) ** 2, g['w'])[0])
                    z[g.index] = (g[c] - m) / sd if sd > 0 else np.nan
            D[c + '_z'] = z
    rk = D['rank'].where(D['rank'].between(1, 5))
    D['rank_top25'] = np.where(rk.isna(), np.nan, rk.isin([1, 2]).astype(float))
    D['rank_grp'] = rk.map({1: 'top25', 2: 'top25', 3: 'mid', 4: 'mid', 5: 'bottom24'})
    pg = D['pg_math'].where(D['pg_math'].between(1, 4))
    D['pg_math_good'] = np.where(pg.isna(), np.nan, pg.isin([1, 2]).astype(float))
    D['pg_math_grp'] = pg.map({1: 'excellent_good', 2: 'excellent_good', 3: 'average', 4: 'poor'})
    if 'hstype' in D:
        hs = D['hstype']
        insc = D['insch'] == 1
        st = D['stage']
        D['k_ordinary_hs'] = np.where(D['insch'].isna() & hs.isna(), np.nan, (insc & (hs == 1)).astype(float))
        D['k_vocational'] = np.where(D['insch'].isna() & hs.isna(), np.nan, (insc & hs.isin([3, 4, 5, 6])).astype(float))
        D['k_not_in_school'] = np.where(D['insch'].isna(), np.nan, (D['insch'] == 0).astype(float))
        D['k_still_junior_or_below'] = np.where(D['insch'].isna(), np.nan, (insc & st.between(1, 3)).astype(float))
        D['k_college_already'] = np.where(D['insch'].isna(), np.nan, (insc & (st >= 5)).astype(float))
        past = ~((D['insch'] == 1) & st.between(1, 3)) & D['insch'].notna()      # left junior high (in school beyond it, or out)
        D['k_acad_past_junior'] = np.where(past, (insc & ((hs == 1) | (st >= 5))).astype(float), np.nan)
        D['hk_agri'] = np.where(D['hk_type'].isin([1, 3, 7]), (D['hk_type'] == 1).astype(float), np.nan)
        D['hk_other_prov'] = np.where(D['hk_prov'].notna() & D['prov'].notna() & (D['hk_prov'] > 0),
                                      (D['hk_prov'] != D['prov']).astype(float), np.nan)
    st = D['stage'].where(D['stage'].between(1, 8))
    D['u_college_plus'] = np.where(st.isna(), np.nan, (st >= 5).astype(float))
    D['u_bachelor_plus'] = np.where(st.isna(), np.nan, (st >= 6).astype(float))
    D = D[D['w'] > 0]
    return D, diag


# ---------------- statistics ----------------
def groups(s):
    """Income groups within a cell (weighted, among rows with income)."""
    m = s['linc'].notna()
    x, w = s.loc[m, 'linc'].to_numpy(), s.loc[m, 'w'].to_numpy()
    if x.size < 5 * MIN_N:
        return None
    q = {p: wq(x, w, p) for p in (.25, .4, .5, .6, .75)}
    L = s['linc']
    return {'bottom40': L <= q[.4], 'top40': L >= q[.6], 'mid20': (L > q[.4]) & (L < q[.6]),
            'q1': L <= q[.25], 'q4': L >= q[.75], 'below_median': L <= q[.5], 'above_median': L > q[.5]}


def rate(s, y, G):
    """Overall rate plus income-group rates, gap top40-bottom40 (with SE) and q4/q1 ratio."""
    p, se, n = wmean(s[y], s['w'])
    out = {'_n': n, 'n': rn(n), 'mean': r3(p), 'se': r3(se)}
    if G is None:
        return out
    R = {}
    for g in ('bottom40', 'top40', 'mid20', 'q1', 'q4'):
        ss = s[G[g]]
        R[g] = wmean(ss[y], ss['w'])
    for g in ('bottom40', 'top40', 'q1', 'q4'):
        out[g] = r3(R[g][0])
    if 0 < R['mid20'][2] < MIN_N:                     # middle group too small: drop the income split, keep the level
        for g in ('bottom40', 'top40', 'q1', 'q4'):
            out[g] = None
        out['suppressed'] = 'income split dropped: middle income group < 30'
        return out
    if R['top40'][0] is not None and R['bottom40'][0] is not None:
        out['gap40'] = r3(R['top40'][0] - R['bottom40'][0])
        out['gap40_se'] = r3(np.hypot(R['top40'][1], R['bottom40'][1]))
    if R['q4'][0] is not None and R['q1'][0] not in (None, 0):
        out['ratio_q4_q1'] = r3(R['q4'][0] / R['q1'][0])
    return out


def r2(s, y):
    d = s[[y, 'linc', 'w']].dropna()
    if len(d) < MIN_N:
        return None
    w = d['w'] / d['w'].sum()
    mx, my = (w * d['linc']).sum(), (w * d[y]).sum()
    c = (w * (d['linc'] - mx) * (d[y] - my)).sum()
    vx, vy = (w * (d['linc'] - mx) ** 2).sum(), (w * (d[y] - my) ** 2).sum()
    return r3(c * c / (vx * vy)) if vx > 0 and vy > 0 else None


def by(s, y, grp_col, G=None):
    """Rate of y by category of grp_col, optionally within income halves."""
    out = {}
    for lev in sorted(s[grp_col].dropna().unique()):
        ss = s[s[grp_col] == lev]
        p, se, n = wmean(ss[y], ss['w'])
        out[str(lev)] = {'n': rn(n), 'mean': r3(p), 'se': r3(se)}
        if G is not None:
            for h in ('below_median', 'above_median'):
                sh = ss[G[h].reindex(ss.index, fill_value=False)]
                p2, se2, n2 = wmean(sh[y], sh['w'])
                out[str(lev)][h] = {'n': rn(n2), 'mean': r3(p2), 'se': r3(se2)}
    return out


def cell(D, year):
    R = {}
    a = D[D['age'].between(12, 15)]
    G = groups(a)
    R['T_tutoring_12_15'] = {y: rate(a, y, G) for y in
                             ('any', 'tut1', 'acad', 'tut2', 'tut3', 'tut8', 'tut4', 'tut5', 'tut6', 'tut7', 'nonacad_only')
                             if a[y].notna().any()}
    h = a['acad_hrs'].dropna()
    R['T_tutoring_12_15']['acad_weekly_hours_takers_median'] = (
        round(wq(h.to_numpy(), a.loc[h.index, 'w'].to_numpy(), .5), 1) if len(h) >= MIN_N else None)
    S = {}
    for y in ('rank_top25', 'pg_math_good') + tuple(c + '_z' for c in TESTS):
        if y in a and a[y].notna().any():
            S[y] = rate(a, y, G)
            S[y]['r2_on_log_income'] = r2(a, y)
    R['S_scores_12_15'] = S
    R['C_catchup_12_15'] = {'acad_by_class_rank': by(a, 'acad', 'rank_grp', G),
                            'acad_by_parent_math_grade': by(a, 'acad', 'pg_math_grp', G)}
    if 'hk_agri' in a:
        R['H_hukou_12_15'] = {y: rate(a, y, G) for y in ('hk_agri', 'hk_other_prov')}
    b = D[D['age'].between(12, 15) & (D['insch'] == 1)]
    R['B_boarding_12_15_in_school'] = rate(b, 'board', groups(b))
    if 'k_ordinary_hs' in D:
        for lab, lo, hi in (('16_17', 16, 17), ('16_18', 16, 18)):
            k = D[D['age'].between(lo, hi)]
            Gk = groups(k)
            R[f'K_track_{lab}'] = {y: rate(k, y, Gk) for y in ('k_acad_past_junior', 'k_ordinary_hs', 'k_vocational', 'k_not_in_school',
                                                                'k_still_junior_or_below', 'k_college_already')}
        o = D[D['age'].between(16, 18) & (D['k_ordinary_hs'] == 1)]
        Go = groups(o)
        R['T16_tutoring_ordinary_hs_16_18'] = {y: rate(o, y, Go) for y in ('any', 'acad', 'tut2', 'tut8')}
        R['B_boarding_ordinary_hs_16_18'] = rate(o, 'board', Go)
    u = D[D['age'].between(19, 22)]
    Gu = groups(u)
    R['U_19_22'] = {y: rate(u, y, Gu) for y in ('u_college_plus', 'u_bachelor_plus')}
    return R


def strip_and_suppress(res):
    """Complementary suppression Guangdong vs Guangdong urban on every leaf with '_n'; then drop '_n'."""
    def walk(g, u):
        if isinstance(g, dict) and '_n' in g:
            nu = u.get('_n', 0) if isinstance(u, dict) else 0
            if 0 < g['_n'] - nu < MIN_N:
                for k in list(g):
                    if k not in ('_n', 'n'):
                        g[k] = None
                g['suppressed'] = 'complement of urban split < 30'
            return
        if isinstance(g, dict):
            for k in g:
                walk(g[k], u.get(k, {}) if isinstance(u, dict) else {})
    walk(res.get('guangdong', {}), res.get('guangdong_urban', {}))

    def drop(x):
        if isinstance(x, dict):
            x.pop('_n', None)
            for v in x.values():
                drop(v)
    drop(res)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--out', default='cfps_calibration.json')
    a = ap.parse_args()
    res = {'script': 'cfps_calibration.py (2026-12-13), aggregates only'}
    for year in (2016, 2020, 2022):
        try:
            D, diag = build(a.data, year)
            if D is None:
                res[year] = diag; continue
            geo = {'national': D, 'guangdong': D[D['prov'] == 44],
                   'guangdong_urban': D[(D['prov'] == 44) & (D['urban'] == 1)]}
            out = {g: cell(d, year) for g, d in geo.items()}
            res[year] = {'diagnostics': diag, **strip_and_suppress(out)}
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
