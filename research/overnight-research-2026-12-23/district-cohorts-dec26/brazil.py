"""Rebuild municipal school-density regressions and compare first openings."""
import argparse
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.stats import t

OUT = Path(__file__).resolve().parent
MUNI = 'codmunic6'
FISCAL = ['GDP', 'totalspending', 'welfare', 'education', 'health', 'transport', 'housing']


def load_panel(raw):
    with ZipFile(raw/'brazil.zip') as z:
        path = next(n for n in z.namelist() if n.endswith('koppensteiner_matheson_data.dta'))
        with z.open(path) as f:
            d = pd.read_stata(f, convert_categoricals=False)
    d = d.sort_values([MUNI, 'ano']).reset_index(drop=True)
    g = d.groupby(MUNI)
    assert not d.duplicated([MUNI, 'ano']).any() and g.ano.diff().dropna().eq(1).all()
    for age in [15, 16, 17, 18, 19]:
        d[f'b{age}'] = g[f'allbirth_{age}'].shift(19-age).astype(float)
    d['births'] = 100 * d[[f'b{i}' for i in range(15, 20)]].sum(axis=1, min_count=5)/d.fem_19
    d['schools'] = 100. * d.active/d.fem_19
    d['entry'] = 100. * d.enrolmentyr1/d.fem_19
    d['grade8'] = 100. * d.enrollment8/(d.male_14 + d.fem_14)
    d['ratio'] = d.male_19/d.fem_19
    d['school_age15'] = g.schools.shift(4)
    d['prior8_birth'] = g.grade8.shift(5)
    d['prior8_entry'] = g.grade8.shift(1)
    for field in FISCAL:
        d['gl'+field] = d['gl'+field].fillna(0)
    flags = ['mis_'+f for f in FISCAL[1:]]
    d['missing_spending'] = d[flags].fillna(0).eq(1).any(axis=1)
    d['bolsapr'] = (d.bolsamount/d.bolsarecipients.replace(0, np.nan)).fillna(0).where(d.bolsamount.notna())
    d['state_year'] = d.groupby(['statenum', 'ano']).ngroup()
    return d.replace([np.inf, -np.inf], np.nan)


def residualize(array, groups):
    a = array.copy()
    for _ in range(100):
        previous = a.copy()
        for ids in groups:
            sums = np.zeros((ids.max()+1, a.shape[1]))
            np.add.at(sums, ids, a)
            a -= (sums/np.bincount(ids)[:, None])[ids]
        if np.max(np.abs(a-previous)) < 1e-8:
            return a
    raise RuntimeError('Fixed effects did not converge')


def density(d):
    results = []
    for outcome, exposure, prior in [('births', 'school_age15', 'prior8_birth'),
                                     ('entry', 'schools', 'prior8_entry')]:
        for adjusted in (False, True):
            xnames = [exposure, prior, 'rooms_pre', 'ratio']
            if adjusted:
                xnames += ['l'+f for f in FISCAL] + ['gl'+f for f in FISCAL]
                xnames += ['lbolsamount', 'bolsapr', 'missing_spending']
            else:
                xnames += ['ano']
            s = d.loc[d.ano.between(2001, 2009), [MUNI, 'state_year', outcome, *xnames]].dropna()
            ids = pd.factorize(s[MUNI])[0]
            groups = [ids]
            if adjusted:
                groups.append(pd.factorize(s.state_year)[0])
            a = residualize(s[[outcome, *xnames]].to_numpy(float), groups)
            y, x = a[:, 0], a[:, 1:]
            b = np.linalg.lstsq(x, y, rcond=None)[0]
            score = np.zeros((ids.max()+1, x.shape[1]))
            np.add.at(score, ids, x * (y-x@b)[:, None])
            n, g = len(s), len(score)
            # With municipality-clustered inference the nested municipality effects
            # do not count twice. State-year adds within-state time contrasts.
            k = np.linalg.matrix_rank(x) + 1
            if adjusted:
                k += s.state_year.nunique() - d.statenum.nunique()
            bread = np.linalg.pinv(x.T @ x)
            se = np.sqrt((bread @ (score.T @ score) @ bread)[0, 0]*g/(g-1)*(n-1)/(n-k))
            ci = t.ppf(.975, g-1)*se
            results.append(dict(outcome=outcome, fiscal_state_year=adjusted, rows=n, municipalities=g,
                                estimate=b[0], se=se, low=b[0]-ci, high=b[0]+ci))
    pd.DataFrame(results).to_csv(OUT/'brazil_density.csv', index=False, float_format='%.5f')


def match_with_caliper(d, factor, birth_tolerance=None):
    # Compare places without schools up to the year before the first observed opening.
    # Cohorts reach 19 the year before opening or four years after. The two
    # five-year outcome windows do not overlap. Data start in 1996.
    panel = {int(y): f.set_index(MUNI) for y, f in d.groupby('ano')}
    pairs = []
    opportunities = []
    for year in range(2001, 2006):
        hist = pd.concat([panel[y].active for y in range(1996, year)], axis=1)
        future = pd.concat([panel[y].active for y in range(year, year+5)], axis=1)
        initial = hist.eq(0).all(axis=1)
        treated = initial & future.gt(0).all(axis=1)
        untreated = initial & future.eq(0).all(axis=1)
        baseline, end, start = panel[year-1], panel[year+4], panel[year]
        covs = baseline[['statenum', 'enrollment8', 'fem_14']].copy()
        covs['prior_birth_rate'] = baseline.births
        covs['end_birth_rate'] = end.births
        covs['birth_change'] = end.births - baseline.births
        covs['entry_change'] = start.enrolmentyr1 - baseline.enrolmentyr1
        covs = covs.dropna().query('enrollment8 > 0 and fem_14 > 0')
        candidates = []
        treated_ids = covs.index.intersection(treated[treated].index)
        control_ids = covs.index.intersection(untreated[untreated].index)
        for i in treated_ids:
            a = covs.loc[i]
            c = covs.loc[control_ids].query('statenum == @a.statenum')
            if birth_tolerance is not None:
                c = c.loc[c.prior_birth_rate.sub(a.prior_birth_rate).abs().le(birth_tolerance)]
            dist = np.abs(np.log(c[['enrollment8', 'fem_14']].astype(float) /
                                 a[['enrollment8', 'fem_14']].astype(float)))
            for j, score in dist.loc[dist.max(axis=1) <= np.log(factor)].sum(axis=1).items():
                candidates.append((score, i, j))
        used = set()
        for _, i, j in sorted(candidates):
            if i in used or j in used:
                continue
            used.update([i, j])
            a, c = covs.loc[i], covs.loc[j]
            pairs.append(dict(year=year, state=a.statenum, treated=i, control=j,
                              grade8_t=a.enrollment8, grade8_c=c.enrollment8,
                              entry_diff=a.entry_change-c.entry_change,
                              birth_diff=a.birth_change-c.birth_change,
                              before_birth_t=a.prior_birth_rate, before_birth_c=c.prior_birth_rate,
                              after_birth_t=a.end_birth_rate, after_birth_c=c.end_birth_rate))
        opportunities.append(dict(max_ratio=factor, max_baseline_birth_gap=birth_tolerance, year=year, eligible_openers=len(treated_ids),
                                  eligible_controls=len(control_ids), pairs=len(used)//2))
    paired = pd.DataFrame(pairs)
    # With very few states, show how the point estimate moves when each
    # contributing state is omitted. These ranges are not confidence intervals.
    cols = ['grade8_t', 'grade8_c', 'entry_diff', 'birth_diff',
            'before_birth_t', 'before_birth_c', 'after_birth_t', 'after_birth_c']
    states = paired.state.unique()
    jack = pd.DataFrame([paired.loc[paired.state.ne(st), cols].mean() for st in states])
    summary = pd.DataFrame(dict(max_ratio=factor, max_baseline_birth_gap=birth_tolerance, measure=cols, mean=paired[cols].mean().values,
                                omit_state_min=jack.min().values, omit_state_max=jack.max().values,
                                pairs=len(paired), states=len(states), distinct_controls=paired.control.nunique()))
    return pd.DataFrame(opportunities), summary


def matched_openings(d):
    runs = [match_with_caliper(d, factor) for factor in (1.15, 1.25, 1.50)]
    runs.extend(match_with_caliper(d, 1.25, gap) for gap in (5, 10))
    pd.concat([r[0] for r in runs]).to_csv(OUT/'brazil_opening_support.csv', index=False)
    pd.concat([r[1] for r in runs]).to_csv(OUT/'brazil_matched.csv', index=False, float_format='%.4f')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('raw', type=Path)
    data = load_panel(parser.parse_args().raw)
    density(data)
    matched_openings(data)
