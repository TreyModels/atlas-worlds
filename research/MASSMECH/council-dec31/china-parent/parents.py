"""For manual use by the authorized data holder. No raw records are written."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t


def read(root, year, module, fields):
    prefix = f'cfps{year}{module}'
    paths = [p for p in root.rglob('*') if p.is_file() and
             p.suffix.lower() == '.dta' and p.name.lower().startswith(prefix)]
    if len(paths) != 1:
        raise ValueError(f'Check file version for {prefix}')
    with pd.read_stata(paths[0], iterator=True, convert_categoricals=False) as reader:
        missing = set(fields) - set(reader.variable_labels())
        if missing:
            raise ValueError(f'Check {prefix} fields: {", ".join(sorted(missing))}')
        frame = reader.read(columns=fields, convert_categoricals=False)
    key = fields[0]
    frame = frame[frame[key].gt(0)].drop_duplicates()
    if frame[key].duplicated().any():
        raise ValueError(f'Conflicting keys in {prefix}')
    return frame.set_index(key)


def load(root, year):
    suffix = str(year)[-2:]
    fid = 'fid' + suffix
    weight = 'rswt_natcs' + suffix + 'n'
    proxy = ['pid', 'age', 'gender', 'psu', fid, 'urban' + suffix, 'provcd' + suffix,
             weight, 'respc1pid', 'pid_a_m', 'pid_a_f', 'wc1', 'wc3', 'ws5', 'wd2', 'wd4',
             'wd402', 'wd503r', 'wt1', 'wf501', 'wf502']
    if year == 2020:
        proxy += ['we103', 'we403', 'we404', 'we405', 'we407']
    child = read(root, year, 'childproxy', proxy)
    person = read(root, year, 'person', ['pid', 'age', 'gender', 'employ', 'jobclass',
                                         'qg5', f'cfps{year}edu', f'cfps{year}sch', 'qc1', 'qs5'])
    income = read(root, year, 'famecon', [fid, 'fincome1_per'])
    return child, person, income


def binary(x, yes, valid):
    return x.isin(yes).astype(float).where(x.isin(valid))


def prepare(tables, year):
    c, people, income = tables
    suffix = str(year)[-2:]
    a = pd.DataFrame(index=c.index)
    a['age'] = c.age
    a['sex'] = c.gender.where(c.gender.isin([0, 1]))
    a['psu'] = c.psu.where(c.psu.gt(0))
    a['province'] = c['provcd' + suffix].where(c['provcd' + suffix].gt(0))
    a['urban'] = c['urban' + suffix].where(c['urban' + suffix].isin([0, 1]))
    a['weight'] = c['rswt_natcs' + suffix + 'n']
    a['stage'] = c.wc3.where(c.wc1.eq(1) & c.wc3.isin([3, 4]))
    a['mother'] = c.pid_a_m.where(c.pid_a_m.gt(0))
    a['father'] = c.pid_a_f.where(c.pid_a_f.gt(0))
    a['respondent'] = c.respc1pid.where(c.respc1pid.gt(0))
    a['parent'] = a.respondent.where(a.respondent.eq(a.mother) | a.respondent.eq(a.father))
    a['family'] = c['fid' + suffix].where(c['fid' + suffix].gt(0))
    pc = a.family.map(income.fincome1_per).replace([-10, -9, -8, -7, -2, -1], np.nan)
    a['income'] = np.arcsinh(pc / 10000)
    a['math'] = c.wf502.where(c.wf502.between(1, 4))
    a['language'] = c.wf501.where(c.wf501.between(1, 4))
    a['goal'] = c.wd2.replace({11: 2}).where(c.wd2.isin([3, 4, 5, 6, 7, 8, 9, 11]))
    a['degree'] = binary(a.goal, [7, 8, 9], range(2, 10))
    a['tertiary'] = binary(a.goal, [6, 7, 8, 9], range(2, 10))
    for name, field in [('saving', 'wd4'), ('tutoring', 'wt1')]:
        if c[field].eq(5).any():
            raise ValueError(f'Check release-specific binary recoding of {field}')
        a[name] = binary(c[field], [1], [0, 1])
    a['saved_this_year'] = c.wd402.gt(0).astype(float).where(c.wd402.ge(0) & a.saving.eq(1))
    a['paid_tutoring'] = c.wd503r.gt(0).astype(float).where(c.wd503r.ge(0))
    if year == 2020:
        # The printed English instrument and released Chinese value labels are reversed.
        # Use the released labels. A disagree/agree discrepancy must halt interpretation.
        a['sacrifice'] = binary(c.we103, [3, 4], [1, 2, 3, 4, 5])
        ratings = c[['we403', 'we404', 'we405', 'we407']].where(
            c[['we403', 'we404', 'we405', 'we407']].apply(lambda x: x.between(0, 10)))
        a['education_vs_talent'] = ratings.we403 - ratings.we404
        a['education_vs_effort'] = ratings.we403 - ratings.we405
        a['education_vs_connections'] = ratings.we403 - ratings.we407
    for column, field in [('parent_age', 'age'), ('parent_sex', 'gender'),
                          ('education', f'cfps{year}edu'), ('job', 'jobclass'),
                          ('employed', 'employ'), ('contract', 'qg5')]:
        a[column] = a.parent.map(people[field])
    a['education'] = a.education.where(a.education.between(1, 8))
    a['parent_sex'] = a.parent_sex.where(a.parent_sex.isin([0, 1]))
    a['parent_age_group'] = (a.parent_age // 5).where(a.parent_age.between(25, 54))
    paid = a.employed.eq(1) & a.job.isin([3, 4, 5]) & a.parent_age.between(25, 54)
    if a.loc[paid, 'contract'].eq(5).any():
        raise ValueError('Check contract coding against the release labels')
    a['unsigned'] = binary(a.contract, [0], [0, 1]).where(paid)
    keep = a.age.between(10, 15) & a.stage.notna() & a.weight.gt(0) & np.isfinite(a.weight)
    return a[keep].copy()


def follow(base, other, people):
    # Endpoints use current attendance. The child may have aged out of the proxy questionnaire.
    age = people.age.combine_first(other.age)
    sex = people.gender.where(people.gender.isin([0, 1])).combine_first(other.gender)
    school = people.qc1.where(people.qc1.isin([0, 1])).combine_first(other.wc1.where(other.wc1.isin([0, 1])))
    stage = people.cfps2022sch.where(people.cfps2022sch.between(1, 8)).combine_first(
        (other.wc3 - 1).where(other.wc3.between(3, 9)))
    kind = people.qs5.where(people.qs5.between(1, 6)).combine_first(other.ws5.where(other.ws5.between(1, 6)))
    x = base[base.age.isin([14, 15]) & base.stage.eq(4)].copy()
    ok = (age.reindex(x.index) - x.age).between(1, 3) & sex.reindex(x.index).eq(x.sex)
    attending = school.reindex(x.index)
    level = stage.reindex(x.index)
    track = kind.reindex(x.index)
    observed = ok & (attending.eq(0) | (attending.eq(1) & level.notna()))
    high = attending.eq(1) & level.eq(4)
    x['observed'] = observed.astype(float)
    x['advanced'] = (attending.eq(1) & level.ge(4)).astype(float).where(observed)
    x['out'] = attending.eq(0).astype(float).where(observed)
    known_track = observed & (~high | track.isin([1, 3, 4, 5, 6]))
    x['ordinary'] = (high & track.eq(1)).astype(float).where(known_track)
    x['vocational'] = (high & track.isin([3, 4, 5, 6])).astype(float).where(known_track)
    return x


def rounded(n):
    return int(10 * round(n / 10))


def supported(x):
    return len(x) >= 30 and (x.nunique() > 2 or
                            (x.isin([0, 1]).all() and min(x.sum(), len(x) - x.sum()) >= 30))


def weighted_mean(y, w):
    return float(np.average(y, weights=w))


def contrast(data, exposure, outcome, factors, numeric=()):
    needed = list(dict.fromkeys([exposure, outcome, 'psu', 'weight', *factors, *numeric]))
    x = data[needed].dropna()
    groups = [x[x[exposure].eq(z)] for z in [0, 1]]
    if any(not supported(g[outcome]) for g in groups) or x.psu.nunique() < 20:
        return None
    w = x.weight.to_numpy(float)
    y = x[outcome].to_numpy(float)
    b = x[exposure].to_numpy(float)
    dummies = pd.get_dummies(x[list(factors)].astype(str), drop_first=True, dtype=float)
    design = np.column_stack((np.ones(len(x)), b, dummies, x[list(numeric)]))
    if len(x) <= design.shape[1]:
        return None
    weighted = design * np.sqrt(w[:, None])
    inverse = np.linalg.pinv(weighted)
    coef = inverse @ (y * np.sqrt(w))
    if not np.isclose((inverse @ weighted)[1, 1], 1):
        return None
    influence = inverse[1] * np.sqrt(w) * (y - design @ coef)
    score = pd.Series(influence).groupby(x.psu.to_numpy()).sum()
    clusters = len(score)
    rank = np.linalg.matrix_rank(weighted)
    se = np.sqrt((score @ score) * clusters / (clusters - 1) * (len(x) - 1) / (len(x) - rank))
    if not np.isfinite(se) or se <= 0:
        return None
    scale = 100 if x[outcome].isin([0, 1]).all() else 1
    critical = t.ppf(.975, clusters - 1)
    return dict(n=rounded(len(x)), psus=clusters, units='pp' if scale == 100 else 'points',
                rates=[round(scale * weighted_mean(g[outcome], g.weight), 2) for g in groups],
                adjusted=round(scale * coef[1], 2),
                interval=[round(scale * (coef[1] + v * critical * se), 2) for v in [-1, 1]],
                p=float(2 * t.sf(abs(coef[1] / se), clusters - 1)))

def paired_changes(base, end):
    x = base[base.age.between(10, 13)].join(end.add_suffix('_22'), how='left', validate='1:1')
    stable = x.parent.notna() & x.parent.eq(x.parent_22) & x.sex.eq(x.sex_22)
    x = x[stable & (x.age_22 - x.age).between(1, 3)]
    results = {}
    for name in ['degree', 'tertiary', 'saving', 'tutoring']:
        g = x.dropna(subset=[name, name + '_22', 'psu'])
        start = g[name]
        finish = g[name + '_22']
        if not supported(start) or not supported(finish) or g.psu.nunique() < 20:
            results[name] = None
            continue
        change = finish - start
        weights = g.weight
        estimate = weighted_mean(change, weights)
        scores = (weights * (change - estimate) / weights.sum()).groupby(g.psu).sum()
        k = len(scores)
        margin = t.ppf(.975, k - 1) * np.sqrt((scores @ scores) * k / (k - 1))
        results[name] = dict(n=rounded(len(g)), rates=[round(100 * weighted_mean(y, weights), 2)
                             for y in [start, finish]], change_pp=round(100 * estimate, 2),
                             interval=[round(100 * (estimate + s * margin), 2) for s in [-1, 1]])
    return results


def sibling_gap(data, outcome):
    ids = ['family', 'mother', 'father', 'parent']
    g = data.dropna(subset=ids + ['degree', outcome, 'age', 'sex', 'math', 'language', 'psu'])
    # One pair per family with both parent identifiers and the same responding parent.
    same = g.groupby(ids)
    sample = g[same.degree.transform('size').eq(2) & same.degree.transform('nunique').eq(2)]
    sample = sample[sample.groupby('family').degree.transform('size').eq(2)]
    if len(sample) < 120:
        return None
    a = sample[sample.degree.eq(1)].set_index('family')
    b = sample[sample.degree.eq(0)].set_index('family')
    if not supported(a[outcome]) or not supported(b[outcome]):
        return None
    gap = a[outcome] - b[outcome]
    z = pd.DataFrame({'age':a.age - b.age, 'sex':a.sex - b.sex,
                      'math':a.math - b.math, 'language':a.language - b.language})
    X = np.column_stack([np.ones(len(z)), z])
    if np.linalg.matrix_rank(X) < X.shape[1] or a.psu.nunique() < 20:
        return None
    pinv = np.linalg.pinv(X)
    coef = pinv @ gap.to_numpy()
    scores = pd.Series(pinv[0] * (gap.to_numpy() - X @ coef), index=a.index).groupby(a.psu).sum()
    k = len(scores)
    se = np.sqrt((scores @ scores) * k / (k-1) * (len(z)-1) / (len(z)-X.shape[1]))
    margin = t.ppf(.975, k-1) * se
    return dict(pairs=rounded(len(gap)), raw_pp=round(100 * gap.mean(), 2),
                adjusted_pp=round(100 * coef[0], 2),
                interval=[round(100 * (coef[0] + v * margin), 2) for v in [-1, 1]])


def report(tables):
    children = {y: prepare(tables[y], y) for y in [2020, 2022]}
    results = {'primary': {}, 'exploratory': {}, 'siblings': {}}
    core = ['age', 'stage', 'sex', 'urban', 'province', 'parent_age_group', 'parent_sex', 'education']
    performance = ['math', 'language']
    for year, a in children.items():
        valid = a.degree.notna() & a.saving.notna()
        if valid.sum() >= 100:
            linked = a.parent.notna()
            results['exploratory'][f'{year}_proxy_coverage'] = {
                'proxy_children':rounded(len(a)), 'goal_and_saving':rounded(valid.sum()),
                'responding_parent':rounded((linked & valid).sum()),
                'contract_in_scope':rounded((linked & valid & a.unsigned.notna()).sum())}
        linked = a[a.parent.notna()]
        for exposure, outcome in [('unsigned', 'degree'), ('unsigned', 'saving'),
                                  ('degree', 'saving'), ('degree', 'tutoring')]:
            key = f'{year}_{exposure}_to_{outcome}'
            results['primary'][key] = contrast(linked, exposure, outcome, core + performance, ['income'])
            same = linked.dropna(subset=core + performance + ['income'])
            if exposure == 'degree':
                results['exploratory'][key + '_all_proxy_respondents'] = contrast(
                    a, exposure, outcome, ['age', 'stage', 'sex', 'urban', 'province'] + performance, ['income'])
            results['exploratory'][key + '_before_income_and_marks'] = contrast(same, exposure, outcome, core)
        for outcome in ['saving', 'tutoring']:
            results['siblings'][f'{year}_{outcome}'] = sibling_gap(linked, outcome)
        for outcome in ['tertiary', 'tutoring']:
            results['exploratory'][f'{year}_unsigned_to_{outcome}'] = contrast(
                linked, 'unsigned', outcome, core + performance, ['income'])
        for outcome in ['paid_tutoring', 'saved_this_year']:
            results['exploratory'][f'{year}_degree_to_{outcome}'] = contrast(
                linked, 'degree', outcome, core + performance, ['income'])
        for name, school in [('junior_or_less', [1, 2, 3]), ('upper_or_more', [4, 5, 6, 7, 8])]:
            group = linked[linked.education.isin(school)]
            results['exploratory'][f'{year}_{name}_unsigned_to_degree'] = contrast(
                group, 'unsigned', 'degree', core + performance, ['income'])
        if year == 2020:
            for outcome in ['sacrifice', 'education_vs_talent', 'education_vs_effort', 'education_vs_connections']:
                results['exploratory'][f'{year}_unsigned_to_{outcome}'] = contrast(
                    linked, 'unsigned', outcome, core + performance, ['income'])
    x = follow(children[2020], tables[2022][0], tables[2022][1])
    for exposure in ['degree', 'saving']:
        for outcome in ['observed', 'advanced', 'out', 'ordinary', 'vocational']:
            key = f'2020_{exposure}_to_2022_{outcome}'
            target = 'primary' if outcome in ['advanced', 'ordinary'] else 'exploratory'
            results[target][key] = contrast(x, exposure, outcome, core + performance, ['income'])
        # Worst-case missing outcomes, including unobserved children, for the unadjusted gap.
        g = x.dropna(subset=[exposure])
        if all(supported(group.advanced.dropna()) for _, group in g.groupby(exposure)) and g[exposure].nunique() == 2:
            limits = []
            for v in [0, 1]:
                group = g[g[exposure].eq(v)]
                limits.append([weighted_mean(group.advanced.fillna(fill), group.weight) for fill in [0, 1]])
            results['exploratory'][exposure + '_unadjusted_attrition_bounds_pp'] = [
                round(100 * (limits[1][0] - limits[0][1]), 2), round(100 * (limits[1][1] - limits[0][0]), 2)]
    results['same_parent_same_child'] = paired_changes(children[2020], children[2022])
    for row in results['exploratory'].values():
        if isinstance(row, dict) and 'p' in row:
            row['p'] = round(row['p'], 6)
    family = results['primary']
    pvalues = sorted((v['p'], k) for k, v in family.items() if v is not None)
    upper = 0
    for i, (p, name) in enumerate(pvalues):
        upper = min(1., max(upper, (len(family) - i) * p))
        family[name]['holm'] = round(upper, 6)
        family[name]['p'] = round(p, 6)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--owner-run', action='store_true', required=True)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit('Choose a new output file.')
    try:
        results = report({year: load(args.data, year) for year in [2020, 2022]})
        with args.output.open('x') as f:
            json.dump(results, f, indent=2, allow_nan=False)
    except Exception as e:
        raise SystemExit('Review the file versions and labels. Error type: ' + type(e).__name__) from None


if __name__ == '__main__':
    main()
