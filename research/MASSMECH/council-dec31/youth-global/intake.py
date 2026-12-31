"""Account for student numbers after youth unemployment changes."""
import pandas as pd
import numpy as np
from scipy.stats import t
from continuation import matched, levels
from timing import adjust, grps, root, fit


def windows(level, source, shift):
    x, controls = matched(level, 'main')
    rates = pd.read_csv(root.parent/'completion'/'uis.csv')
    stage = {'upper': 'lower', 'tertiary': 'upper'}[level]
    rates = rates[rates.stage.eq(stage)].set_index(['code','year'])[source]
    for offset in [0, 3]:
        ix = pd.MultiIndex.from_arrays([x.code, x.year + offset + shift])
        x['completion' + str(offset)] = rates.reindex(ix).to_numpy()
    x = x[x.completion0.gt(0) & x.completion3.gt(0)].copy()
    x = x[x.groupby('code').rose.transform('nunique').eq(2)].copy()
    x['age'] = x['f_' + level + '_age_log']/3
    x['completion'] = 100*np.log(x.completion3/x.completion0)/3
    x['roll'] = x.future_count/3
    x['other'] = x['roll']-x['age']-x.completion
    x['pipeline'] = x['age'] + x.completion
    x['up'] = 100*x['roll'].gt(0)
    x['predicted'] = 100*x.pipeline.gt(0)
    x['enough'] = 100*(x.pipeline.ge(x['roll']) & x['roll'].gt(0))
    x['shift'] = shift
    x['source_rate'] = source
    return x, controls + ['completion0']


def stats(d, scope, controls):
    d = d[d.groupby('code').rose.transform('nunique').eq(2)].copy()
    if d.code.nunique()<5: return None
    cols = ['roll','age','completion','pipeline','other','up','predicted','enough']
    wide = d.groupby(['code','rose'])[cols].mean().unstack()
    a = wide.xs(True,level='rose',axis=1)
    b = wide.xs(False,level='rose',axis=1)
    out = dict(level=d.level.iat[0],source=d.source_rate.iat[0],shift=d['shift'].iat[0],
               scope=scope,countries=len(wide),windows=len(d))
    for label,frame in [('rose',a),('fell',b),('diff',a-b)]:
        out.update({label+'_'+k:v for k,v in frame.mean().items()})
    diff = a.other-b.other
    se = diff.std()/np.sqrt(len(wide))
    radius = t.ppf(.975,len(wide)-1)*se
    out.update(low=diff.mean()-radius, high=diff.mean()+radius, p=2*t.sf(abs(diff.mean()/se),len(wide)-1))
    adj = fit(d.assign(response=d.other),controls)
    if adj:
        out.update(adj=adj['estimate'], adj_low=adj['low'], adj_high=adj['high'], adj_p=adj['p'])
    return out


def main():
    rows, records = [], []
    for level in levels:
        for source,shift in [('modelled',4),('modelled',0),('reported',4),('reported',0)]:
            x,controls = windows(level,source,shift)
            records.append(x[['code','year','level','income_group','rose','shift','source_rate','completion0',
                              'completion3','roll','age','completion','pipeline','other']])
            for scope,group in [('all',x),('LMIC',x[x.income_group.isin(grps['LMIC'])]),
                                ('shrinking',x[x.age.lt(0)]),
                                ('shrinking_LMIC',x[x.age.lt(0)&x.income_group.isin(grps['LMIC'])])]:
                result = stats(group,scope,controls)
                if result: rows.append(result)
    results = pd.DataFrame(rows)
    ix = results.query("scope=='all' and source=='modelled' and shift==4").index
    results.loc[ix,'holm'] = adjust(results.loc[ix].copy()).holm
    results.loc[ix,'adj_holm'] = adjust(results.loc[ix].assign(p=results.loc[ix,'adj_p'])).holm
    results.to_csv(root/'intake.csv',index=False,float_format='%.8g')
    pd.concat(records).to_csv(root/'intake_windows.csv.gz',index=False,float_format='%.8g',
                              compression={'method':'gzip','mtime':0})
    print(results.query("shift==4 or scope=='all'")[['level','source','shift','scope','countries','windows',
          'rose_roll','rose_age','rose_completion','rose_other','fell_roll','fell_age','fell_completion','fell_other',
          'diff_other','low','high','adj','adj_low','adj_high']].round(2).to_string(index=False))


if __name__ == '__main__':
    main()
