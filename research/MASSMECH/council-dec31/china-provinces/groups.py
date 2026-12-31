"""Fixed provincial weights and changes by the size of the junior graduating class."""
import pandas as pd
from analysis import load, compare, path


def main():
    data = load()
    x = data.drop('总计', level=1)
    p = compare(data, 2021, 2024).drop('总计')
    step = [compare(data, y - 1, y).drop('总计') for y in [2022, 2023, 2024]]
    output = []
    for name, sample in [('all', p), ('smaller', p[p.junior_graduates_change < 0]),
                         ('larger', p[p.junior_graduates_change > 0])]:
        start = x.loc[2021].loc[sample.index]
        end = x.loc[2024].loc[sample.index]
        row = dict(group=name, provinces=len(sample))
        for col in ['junior_graduates','ordinary_entrants','vocational_entrants','total',
                    'capacity_schools','capacity_grade1_classes','first_grade']:
            row[col+'_change'] = round(sample[col+'_change'].sum())
        for col in ['ordinary_from_graduates','ordinary_from_intensity','ordinary_from_mix',
                    'first_grade_from_schools','first_grade_from_more_classes_per_school',
                    'first_grade_from_size']:
            row[col] = round(sample[col].sum())
        for col in ['ordinary_entrants_change','vocational_entrants_change','total_change',
                    'share_pp','intensity_pp','capacity_grade1_classes_change','capacity_schools_change']:
            row[col+'_positive'] = int((sample[col]>0).sum())
            row[col+'_positive_all_years'] = int(pd.concat(
                [z.loc[sample.index, col] for z in step], axis=1).gt(0).all(axis=1).sum())
        row['ordinary_up_vocational_down'] = int((sample.ordinary_entrants_change.gt(0)
                                                 & sample.vocational_entrants_change.lt(0)).sum())
        row['higher_share_lower_intensity'] = int((sample.share_pp.gt(0) & sample.intensity_pp.lt(0)).sum())
        row['fixed_mix_share_pp'] = 100 * (sample.share_pp * start.total).sum() / (100 * start.total.sum())
        row['fixed_mix_intensity_pp'] = (sample.intensity_pp * start.junior_graduates).sum() / start.junior_graduates.sum()
        row['class_size_start'] = start.ordinary_first_grade.sum() / start.capacity_grade1_classes.sum()
        row['class_size_end'] = end.ordinary_first_grade.sum() / end.capacity_grade1_classes.sum()
        for col in ['intensity','share','ordinary_ratio']:
            a, b = {'share':('ordinary_entrants','total'), 'intensity':('total','junior_graduates'),
                    'ordinary_ratio':('ordinary_entrants','junior_graduates')}[col]
            row[col+'_start_pct'] = 100 * start[a].sum()/start[b].sum()
            row[col+'_end_pct'] = 100 * end[a].sum()/end[b].sum()
        output.append(row)
    pd.DataFrame(output).round(4).to_csv(path/'groups.csv', index=False)
    print(pd.DataFrame(output).set_index('group').T.round(2).to_string())


if __name__ == '__main__':
    main()
