"""Compare subsequent expansion after rising and falling youth unemployment in the same countries."""
import numpy as np
import pandas as pd
from scipy.stats import t
from timing import adjust, fit, grps, panel, root, sample, windows

levels = {'upper': 'upper_gross', 'tertiary': 'tertiary_uis'}


def matched(level, check):
    ratio = levels[level]
    roll = level + '_logroll'
    x = windows(3, int(check == 'gap'), check == 'survey')
    x, controls = sample(x, ratio, 'youth_u')
    x = x.dropna(subset=['d_' + roll, 'f_' + roll])
    x = x[x.predictor.ne(0)].copy()
    if check == 'prior':
        x = x.dropna(subset=['p_' + roll, 'p_' + ratio])
    if check == 'spaced':
        x = x[x.year.mod(6).eq(0)]
    x['rose'] = x.predictor.gt(0)
    x = x[x.groupby('code').rose.transform('nunique').eq(2)].copy()
    start = panel.dropna(subset=['upper_completion']).sort_values('year').drop_duplicates('code')
    start = start.set_index('code')[['year', 'upper_completion']]
    x['first_year'] = x.code.map(start.year)
    x['initial'] = x.code.map(start.upper_completion)
    x.loc[x.first_year.gt(x.groupby('code').year.transform('min')-3), 'initial'] = np.nan
    x['predictor'] = x.rose.astype(float)
    x['level'] = level
    x['check'] = check
    x['future_count'] = x['f_' + roll]
    x['future_ratio'] = x['f_' + ratio]
    x['prior_count'] = x['p_' + roll]
    x['prior_ratio'] = x['p_' + ratio]
    controls += [roll + '_base']
    return x, controls


def compare(x, metric, controls, scope):
    y = 100*x['future_' + metric].gt(0).astype(float)
    paired = y.groupby([x.code, x.rose]).mean().unstack()
    diff = paired[True] - paired[False]
    k = len(diff)
    if k < 5:
        return None
    se = diff.std()/np.sqrt(k)
    radius = t.ppf(.975, k-1)*se
    out = dict(level=x.level.iat[0], check=x.check.iat[0], scope=scope, metric=metric,
               countries=k, windows=len(x), after_rise=paired[True].mean(),
               after_fall=paired[False].mean(), gap=diff.mean(), low=diff.mean()-radius,
               high=diff.mean()+radius, p=2*t.sf(abs(diff.mean()/se), k-1) if se else np.nan,
               both_majority=(paired.min(axis=1)>50).sum(),
               both_never_down=(paired.min(axis=1)==100).sum())
    if x.check.iat[0] == 'prior':
        before = (100*x['prior_' + metric].gt(0)).groupby([x.code, x.rose]).mean().unstack()
        earlier = before[True] - before[False]
        change = diff - earlier
        margin = t.ppf(.975, k-1)*change.std()/np.sqrt(k)
        out.update(earlier=earlier.mean(), change=change.mean(), change_low=change.mean()-margin,
                   change_high=change.mean()+margin)
    adjusted = fit(x.assign(response=y), controls)
    if adjusted is not None:
        out.update({key: adjusted[key] for key in ['estimate','se']})
        out.update(adj_low=adjusted['low'], adj_high=adjusted['high'], adj_p=adjusted['p'])
    return out


def main():
    rows, histories = [], []
    for level in levels:
        for check in ['main', 'prior', 'gap', 'spaced', 'survey']:
            x, controls = matched(level, check)
            histories.append(x[['code','year','income_group','level','check','first_year','initial','rose',
                                'd_youth_u','prior_count','prior_ratio','future_count','future_ratio']])
            median = x.drop_duplicates('code').initial.median()
            for scope, group in [('all',x), ('LMIC',x[x.income_group.isin(grps['LMIC'])]),
                                 ('lower_start',x[x.initial.le(median)]),
                                 ('higher_start',x[x.initial.gt(median)])]:
                for metric in ['count','ratio']:
                    result = compare(group, metric, controls, scope)
                    if result is not None:
                        result['median_start'] = median
                        rows.append(result)
    out = pd.DataFrame(rows)
    ix = out.query("scope=='all' and check=='main'").index
    out.loc[ix,'holm'] = adjust(out.loc[ix].copy()).holm
    out.loc[ix,'adj_holm'] = adjust(out.loc[ix].assign(p=out.loc[ix,'adj_p'])).holm
    out.to_csv(root/'continuation.csv',index=False,float_format='%.8g')
    pd.concat(histories).to_csv(root/'continuation_histories.csv.gz',index=False,float_format='%.8g',
                                compression={'method':'gzip','mtime':0})
    print(out.query("check=='main' or scope=='all'")[['level','metric','check','scope','countries','windows',
          'after_rise','after_fall','gap','low','high','both_majority','estimate','adj_low','adj_high',
          'earlier','change','median_start']].round(2).to_string(index=False))


if __name__ == '__main__':
    main()
