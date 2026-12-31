"""China MoE provincial tables. All counts are headcounts, not linked records."""
from pathlib import Path
import pandas as pd
import numpy as np

path = Path(__file__).resolve().parent


def load():
    frames = []
    for name in ('moe.csv', 'moe_extra.csv'):
        d = pd.read_csv(path / name)
        assert d.groupby(['year', 'stage']).size().eq(32).all()
        key = ['year', 'stage']
        first = d[d.province.eq('总计')].set_index(key).select_dtypes('number')
        sums = d[d.province.ne('总计')].groupby(key).sum(numeric_only=True)
        assert (first.sort_index().fillna(0) == sums).all().all()
        for stage, data in d.groupby('stage'):
            frames.append(data.set_index(['year','province']).drop(
                columns=['stage', 'source']).dropna(axis=1, how='all').add_prefix(stage+'_'))
    x = pd.concat(frames, axis=1).sort_index()
    assert not x.isna().any().any()
    assert x.ordinary_roll.eq(x.ordinary_first_grade + x.ordinary_second_grade + x.ordinary_third_grade).all()
    x['total'] = x.ordinary_entrants + x.vocational_entrants
    x['intensity'] = x.total / x.junior_graduates
    x['share'] = x.ordinary_entrants / x.total
    x['ordinary_ratio'] = x.ordinary_entrants / x.junior_graduates
    x['class_size'] = x.ordinary_first_grade / x.capacity_grade1_classes
    x['classes_per_school'] = x.capacity_grade1_classes / x.capacity_schools
    x['female_share'] = x.ordinary_female_roll / x.ordinary_roll
    return x


def split(a, b):
    # Average the two possible orderings to split a product without an interaction residual.
    return a[0].add(a[1]).mul(b[1] - b[0]) / 2, b[0].add(b[1]).mul(a[1] - a[0]) / 2


def compare(x, start, end):
    a, b = x.loc[start], x.loc[end]
    out = pd.DataFrame(index=a.index)
    for name in ['junior_graduates','ordinary_entrants','vocational_entrants','total',
                 'ordinary_roll','capacity_schools','capacity_grade1_classes']:
        out[name+'_change'] = b[name] - a[name]
    for name in ['intensity','share','ordinary_ratio','female_share']:
        out[name+'_pp'] = (b[name] - a[name]) * 100
    out['class_size_change'] = b.class_size - a.class_size
    out['ordinary_from_mix'], other = split((a.total,b.total),(a.share,b.share))
    out['ordinary_from_intensity'], out['ordinary_from_graduates'] = split(
        (a.junior_graduates,b.junior_graduates),(a.intensity,b.intensity))
    out['ordinary_from_graduates'] *= (a.share+b.share)/2
    out['ordinary_from_intensity'] *= (a.share+b.share)/2
    assert np.allclose(out.ordinary_from_graduates + out.ordinary_from_intensity, other)
    out['first_grade_from_size'], classes = split(
        (a.capacity_grade1_classes,b.capacity_grade1_classes),(a.class_size,b.class_size))
    out['first_grade_from_more_classes_per_school'], out['first_grade_from_schools'] = split(
        (a.capacity_schools,b.capacity_schools),(a.classes_per_school,b.classes_per_school))
    for field in ['first_grade_from_schools','first_grade_from_more_classes_per_school']:
        out[field] *= (a.class_size + b.class_size) / 2
    assert np.allclose(out.first_grade_from_schools + out.first_grade_from_more_classes_per_school, classes)
    assert np.allclose(out.first_grade_from_size + classes, b.ordinary_first_grade - a.ordinary_first_grade)
    out['first_grade_change'] = b.ordinary_first_grade - a.ordinary_first_grade
    out['ordinary_at_fixed_rate'] = a.ordinary_ratio * b.junior_graduates
    out['ordinary_excess'] = b.ordinary_entrants - out.ordinary_at_fixed_rate
    out['start_share_pct'] = 100*a.share
    out['end_share_pct'] = 100*b.share
    out['start_intensity_pct'] = 100*a.intensity
    out['end_intensity_pct'] = 100*b.intensity
    return out


def main():
    x = load()
    x.round(6).to_csv(path / 'panel.csv')
    out = compare(x, 2021, 2024)
    out.round(4).to_csv(path / 'changes.csv')
    p = out.drop('总计')
    print('Positive changes:', (p > 0).sum().to_dict())
    print('National:',out.loc['总计'].round(2).to_dict())
    print('Local components:',p.sum().round(2).to_dict())
    print('Both more ordinary and fewer vocational', (p.ordinary_entrants_change.gt(0) & p.vocational_entrants_change.lt(0)).sum())
    print('Both higher share and lower intensity', (p.share_pp.gt(0) & p.intensity_pp.lt(0)).sum())
    print('Flat or falling junior graduates')
    print(p.loc[p.junior_graduates_change.le(0),['junior_graduates_change','ordinary_entrants_change','vocational_entrants_change','share_pp','intensity_pp']].round(1))
    print('Start/end ratio percent above 100:',p[['start_intensity_pct','end_intensity_pct']].gt(100).sum())
    print('Changes by year')
    for y in range(2022,2025):
        d=compare(x,y-1,y).drop('总计')
        print(y,(d[['share_pp','intensity_pp','ordinary_entrants_change','vocational_entrants_change','capacity_grade1_classes_change']]>0).sum().to_dict())


if __name__ == '__main__':
    main()
