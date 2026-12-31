"""Owner-run CFPS 2020→2022 junior-secondary progression. Do not run on restricted inputs as an agent.

Only a JSON aggregate file is written. See README.md for the documented fields.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

MIN_CELL = 30
TUTOR_ITEMS = (1, 2, 3, 8)
PARTS = {
    2020: ('person', 'childproxy', 'famconf', 'famecon'),
    2022: ('person', 'childproxy'),
}


def columns(year: int, part: str) -> list[str]:
    if part == 'famconf':
        return ['pid', 'fid20']
    if part == 'famecon':
        return ['fid20', 'fincome1', 'familysize20']
    proxy = part == 'childproxy'
    fields = ['pid', 'age', 'gender', f'cfps{year}sch',
              'wc1' if proxy else 'qc1', 'ws5' if proxy else 'qs5']
    if year == 2020:
        fields += ['rswt_natcs20n', 'urban20', 'psu', 'subpopulation', 'kr425']
        fields += [f'{"wt" if proxy else "pt"}{i}' for i in TUTOR_ITEMS]
    return fields


def file_for(root: Path, year: int, part: str) -> Path:
    prefix = f'cfps{year}{part}'
    matches = [p for p in root.rglob('*') if p.is_file() and
               p.suffix.lower() == '.dta' and p.name.lower().startswith(prefix)]
    if len(matches) != 1:
        raise ValueError(f'Expected one {prefix} Stata file. Use a folder with one release per wave.')
    return matches[0]


def load(root: Path) -> dict:
    tables = {}
    for year, parts in PARTS.items():
        for part in parts:
            path = file_for(root, year, part)
            requested = columns(year, part)
            with pd.read_stata(path, iterator=True, convert_categoricals=False) as reader:
                names = set(reader.variable_labels())
            selected = [c for c in requested if c in names]
            key = 'fid20' if part == 'famecon' else 'pid'
            if key not in selected:
                raise ValueError(f'Missing {key} in {year} {part}.')
            tables[year, part] = pd.read_stata(path, columns=selected, convert_categoricals=False)
    return tables


def indexed(table: pd.DataFrame, key: str, fields: list[str]) -> pd.DataFrame:
    a = table.reindex(columns=fields).apply(pd.to_numeric, errors='coerce')
    a = a[a[key].gt(0)].drop_duplicates()
    if a[key].duplicated().any():
        raise ValueError(f'Conflicting records for {key}. Check the file release.')
    return a.set_index(key)


def wave(tables: dict, year: int) -> pd.DataFrame:
    p = indexed(tables[year, 'person'], 'pid', columns(year, 'person'))
    c = indexed(tables[year, 'childproxy'], 'pid', columns(year, 'childproxy'))
    index = p.index.union(c.index)
    result = pd.DataFrame(index=index)

    def choose(primary: str, proxy: str, valid, prefer_proxy=False) -> pd.Series:
        left = p[primary].where(valid(p[primary])).reindex(index)
        right = c[proxy].where(valid(c[proxy])).reindex(index)
        return right.where(right.notna(), left) if prefer_proxy else left.where(left.notna(), right)

    result['age'] = choose('age', 'age', lambda s: s.between(0, 100))
    result['sex'] = choose('gender', 'gender', lambda s: s.isin([0, 1]))
    result['stage'] = choose(f'cfps{year}sch', f'cfps{year}sch', lambda s: s.between(1, 8))
    result['attending'] = choose('qc1', 'wc1', lambda s: s.isin([0, 1]))
    result['track'] = choose('qs5', 'ws5', lambda s: s.between(1, 6))
    if year == 2020:
        for name, source, valid in [
            ('weight', 'rswt_natcs20n', lambda s: s.gt(0)),
            ('urban', 'urban20', lambda s: s.isin([0, 1])),
            ('rank', 'kr425', lambda s: s.between(1, 5)),
            ('psu', 'psu', lambda s: s.gt(0)),
            ('stratum', 'subpopulation', lambda s: s.ge(0)),
        ]:
            result[name] = choose(source, source, valid)
        tutor = pd.DataFrame({k: choose(f'pt{k}', f'wt{k}', lambda s: s.isin([0, 1]), True)
                              for k in TUTOR_ITEMS})
        academic = tutor[[2, 3, 8]]
        positive = academic.eq(1).any(axis=1)
        negative = tutor[1].eq(0) | academic.eq(0).all(axis=1)
        result['academic_tutoring'] = np.select([positive, negative], [1., 0.], default=np.nan)
        result['any_tutoring'] = np.select([positive | tutor[1].eq(1), tutor[1].eq(0)],
                                           [1., 0.], default=np.nan)
        result['baseline_rank'] = result['rank'].le(2).where(result['rank'].notna())
        fc = indexed(tables[2020, 'famconf'], 'pid', columns(2020, 'famconf'))
        econ = indexed(tables[2020, 'famecon'], 'fid20', columns(2020, 'famecon'))
        result['family'] = fc.fid20.where(fc.fid20.gt(0)).reindex(index)
        income = econ.fincome1.where(~econ.fincome1.isin([-10, -9, -8, -7, -2, -1]))
        size = econ.familysize20.where(econ.familysize20.gt(0))
        result['income_pc'] = result.family.map(income / size)
        result['family_size'] = result.family.map(size)
    return result


def classify(tables: dict) -> pd.DataFrame:
    base = wave(tables, 2020)
    end = wave(tables, 2022)
    keep = base.age.isin([13, 14, 15]) & base.attending.eq(1) & base.stage.eq(3)
    x = base[keep].join(end.add_suffix('_22'), how='left', validate='1:1')
    x['linked'] = x.index.isin(end.index)
    x['age_consistent'] = (x.age_22 - x.age).between(1, 3)
    x['sex_consistent'] = x.sex_22.eq(x.sex) | x.sex_22.isna() | x.sex.isna()
    x['valid_pair'] = x.linked & x.age_consistent & x.sex_consistent
    attending = x.attending_22.eq(1)
    hs = attending & x.stage_22.eq(4)
    x['destination'] = np.select([
        ~x.linked,
        ~x.valid_pair,
        x.attending_22.eq(0),
        attending & x.stage_22.between(1, 3),
        hs & x.track_22.eq(1),
        hs & x.track_22.isin([3, 4, 5, 6]),
        hs,
        attending & x.stage_22.between(5, 8),
    ], ['unlinked', 'inconsistent', 'not_attending', 'junior_or_earlier',
        'ordinary_high', 'vocational_high', 'other_high', 'college_or_higher'], default='unknown')
    x['observed'] = ~x.destination.isin(['unlinked', 'inconsistent', 'unknown'])
    x['advanced'] = x.destination.isin(['ordinary_high', 'vocational_high', 'other_high',
                                        'college_or_higher']).where(x.observed)
    x['ordinary'] = x.destination.eq('ordinary_high').where(
        x.observed & x.destination.ne('other_high'))
    x['vocational'] = x.destination.eq('vocational_high').where(
        x.observed & x.destination.ne('other_high'))
    x['still_junior'] = x.destination.eq('junior_or_earlier').where(x.observed)
    x['out'] = x.destination.eq('not_attending').where(x.observed)
    x['in_school'] = x.attending_22.eq(1).where(x.valid_pair & x.attending_22.notna())
    x['older'] = x.age.ge(14)
    x['higher_income'] = np.nan
    income = x.income_pc.notna() & x.weight.gt(0)
    if income.any():
        y = x[income].sort_values('income_pc')
        threshold = y.loc[y.weight.cumsum().ge(y.weight.sum() / 2), 'income_pc'].iloc[0]
        x.loc[income, 'higher_income'] = x.loc[income, 'income_pc'].gt(threshold).astype(float)
    return x


def rounded_n(n: int) -> int:
    return int(round(n / 10) * 10)


def safe_binary(y: pd.Series) -> bool:
    valid = y.dropna().astype(int)
    return len(valid) >= 2 * MIN_CELL and min(valid.sum(), len(valid) - valid.sum()) >= MIN_CELL


def weighted(y: pd.Series, w: pd.Series) -> float:
    return float(np.average(y.astype(float), weights=w))


def estimate(x: pd.DataFrame, key: str) -> dict | None:
    g = x[x[key].notna() & x.weight.gt(0)]
    if not safe_binary(g[key]):
        return None
    return {'n_rounded': rounded_n(len(g)), 'rate': round(weighted(g[key], g.weight), 3)}


def split(g: pd.DataFrame, variable: str, key: str) -> dict | None:
    x = g[g[variable].notna() & g.weight.gt(0)]
    by = [x[x[variable].eq(group)] for group in [0, 1]]
    if any(len(z) < MIN_CELL for z in by):
        return None
    estimates = [estimate(z, key) for z in by]
    if any(v is None for v in estimates):
        return None
    return {'zero': estimates[0], 'one': estimates[1]}


def age_standardized(g: pd.DataFrame, exposure: str, outcome: str) -> dict | None:
    # Compare children at the same baseline age, using a common age distribution.
    x = g[g[exposure].notna() & g[outcome].notna() & g.weight.gt(0)]
    if x.empty or not safe_binary(x[exposure]):
        return None
    ages = x.groupby('age').weight.sum().reindex([13, 14, 15])
    if ages.isna().any():
        return None
    w = ages / ages.sum()
    rates = {}
    for group in [0, 1]:
        z = x[x[exposure].eq(group)]
        if not safe_binary(z[outcome]) or z.groupby('age').size().reindex(w.index, fill_value=0).min() < MIN_CELL:
            return None
        p = [weighted(z.loc[z.age.eq(age), outcome], z.loc[z.age.eq(age), 'weight']) for age in w.index]
        rates[group] = float(np.dot(w, p))
    return {'gap_pp': round(100 * (rates[1] - rates[0]), 1),
            'n_rounded': rounded_n(len(x))}


def make_report(tables: dict) -> dict:
    x = classify(tables)
    if len(x) < MIN_CELL:
        return {'status': 'insufficient support'}
    g = x[x.weight.gt(0)]
    if len(g) < MIN_CELL:
        return {'status': 'insufficient support'}
    outcomes = ['linked', 'observed', 'in_school', 'advanced', 'ordinary',
                'vocational', 'still_junior', 'out']
    groups = ['older', 'sex', 'urban', 'higher_income', 'academic_tutoring',
              'any_tutoring', 'baseline_rank']
    first = {k: estimate(g, k) for k in outcomes}
    rows = {v: {k: split(g, v, k) for k in outcomes} for v in groups}
    baseline = {v: estimate(g, v) for v in groups}
    # Avoid disclosure through subtraction of a published total and a small missing category.
    for field in groups + outcomes:
        missing = g[field].isna().sum()
        if 0 < missing < MIN_CELL:
            if field in first:
                first[field] = None
            if field in baseline:
                baseline[field] = None
            for group in groups:
                if group == field:
                    rows[group] = {k: None for k in outcomes}
                if field in rows[group]:
                    rows[group][field] = None
    # Keep classification counts private. Rare track categories should not be
    # recoverable by subtracting published shares from their parent category.
    if any(0 < g.destination.eq(k).sum() < MIN_CELL for k in ['college_or_higher', 'other_high']):
        first['ordinary'] = first['vocational'] = None
    for group in groups:
        for k in ['college_or_higher', 'other_high']:
            cells = g[g[group].notna()].groupby(group).destination.apply(lambda y: y.eq(k).sum())
            if any(0 < count < MIN_CELL for count in cells):
                rows[group]['ordinary'] = rows[group]['vocational'] = None
    # When mutually exclusive status categories are sparse, do not report the full breakdown.
    categories = ['ordinary', 'vocational', 'still_junior', 'out']
    if not all(first[v] is not None for v in categories):
        for v in categories:
            first[v] = None
    for group in groups:
        if not all(rows[group][v] is not None for v in categories):
            for v in categories:
                rows[group][v] = None
    standardized = {v: {k: age_standardized(g, v, k) if rows[v][k] is not None else None
                        for k in ['advanced', 'observed', 'in_school']}
                    for v in ['higher_income', 'academic_tutoring', 'any_tutoring', 'urban', 'sex', 'baseline_rank']}
    return {'status': 'aggregate only', 'baseline_n_rounded': rounded_n(len(g)),
            'baseline': baseline, 'outcomes': first, 'contrasts': rows, 'age_standardized': standardized,
            'weight': '2020 individual cross-sectional, positive values only',
            'unit': '2020 ages 13–15 in junior secondary, followed to 2022'}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True, help='Owner-controlled folder containing the six files')
    parser.add_argument('--output', type=Path, required=True, help='New aggregate JSON file')
    parser.add_argument('--owner-run', action='store_true', required=True,
                        help='Confirm the licence holder is running locally')
    args = parser.parse_args()
    if args.output.suffix.lower() != '.json' or args.output.exists():
        parser.error('Choose a new JSON output path.')
    try:
        result = make_report(load(args.data))
        text = json.dumps(result, indent=2, allow_nan=False)
        with args.output.open('x', encoding='utf-8') as f:
            f.write(text + '\n')
    except Exception as exc:
        print('Run stopped. Error type:', type(exc).__name__, file=sys.stderr)
        return 1
    print('Saved aggregate report.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
