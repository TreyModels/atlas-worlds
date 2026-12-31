"""Run from MASSMECH. Separate changes in school exit age from shifts of an internal boundary."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
from statsmodels.stats.multitest import multipletests

out = Path(__file__).resolve().parent
index = ['code','year']
s = pd.read_csv('did-economy/structure.csv').pivot(index=index,columns='stage',values=['duration','entry'])
a = pd.read_csv('trajectories/data/panel.csv.gz').query("stage!='tertiary'").set_index(index+['stage']).sort_index()
assert a.index.is_unique
p = s.entry.copy()
p['exit'] = s.entry.upper+s.duration.upper
p['length'] = s.duration.upper
p['ok'] = (s.entry.primary+s.duration.primary==s.entry.lower)&(s.entry.lower+s.duration.lower==s.entry.upper)
p = p.reindex(a.index.droplevel('stage').unique())
def at(x,lag):
    ix = pd.MultiIndex.from_arrays([p.index.get_level_values(0),p.index.get_level_values(1)+lag])
    return x.reindex(ix).set_axis(p.index)
def constant(x,steps):
    return pd.concat([at(x,h).eq(x) for h in steps],axis=1).all(axis=1)
def good(steps):
    return pd.concat([at(p.ok,h).eq(True) for h in steps],axis=1).all(axis=1)
def change(x):
    return x-at(x,-1)
p['shift'] = change(p.length)
p['end'] = change(p.exit)
p['start'] = change(p.upper)
p['stable'] = good(range(-3,3))
p['stable'] &= constant(p.primary,range(-3,3))&constant(p.lower,range(-3,3))
for k in ['upper','exit']:
    p['stable'] &= constant(p[k],range(0,3))&at(constant(p[k],[-1,-2]),-1)
p['kind'] = np.select([p.start.eq(0)&p.end.ne(0),p.end.eq(0)&p.start.ne(0),p.end.eq(0)&p.start.eq(0)],['extension','transfer','control'],default='mixed')
p['initial_length'] = at(p.length,-1)
p['initial_exit'] = at(p.exit,-1)
p['initial_entry'] = at(p.upper,-1)
p['calendar'] = p.index.get_level_values(1)
data = {}
for k in ['roll','age','staff']:
    v = a[k].unstack('stage').reindex(p.index)
    data[k] = v.where(v>0)
    v['secondary'] = v.lower+v.upper
    v['all'] = v.secondary+v.primary
    for stage in ['lower','upper','secondary','all']:
        p[stage+'_'+k] = v[stage]
    p[k+'_share'] = 100*v.upper/v.secondary
for stage in ['lower','upper','secondary','all']:
    p[stage+'_gross'] = 100*p[stage+'_roll']/p[stage+'_age']
events = p[p['shift'].ne(0)&p['shift'].notna()].copy()
events.to_csv(out/'events.csv')
# Keep earlier and later dates identical across both levels and both outcomes.
rows = []
cases = []
for kind in ['transfer','extension']:
    for direction in ['rise','fall','signed']:
        event = p.kind.eq(kind)&p.stable
        if direction!='signed':
            event &= p['shift'].gt(0) if direction=='rise' else p['shift'].lt(0)
        ref = p.kind.eq('control')&p.stable
        for stock in ['roll','age','staff']:
            outcomes = {}
            for stage in ['upper','lower','secondary','all']:
                k = stage+'_'+stock
                outcomes[k] = 100*np.log(p[k])
                if stock=='roll':
                    outcomes[stage+'_gross'] = p[stage+'_gross']
                    outcomes[stage+'_logratio'] = 100*np.log(p[stage+'_gross'])
            outcomes[stock+'_share'] = p[stock+'_share']
            for match in ['year','matched','immediate','short']:
                cols = ['calendar'] if match!='matched' else ['calendar','initial_exit','initial_length']
                start,stop = {'immediate':(-2,1),'short':(-2,2)}.get(match,(-3,3))
                r = p[cols].copy()
                valid = pd.concat([at(p[st+'_'+stock],j).gt(0) for st in ['upper','lower'] for j in range(start,stop)],axis=1).all(axis=1)
                if stock=='roll':
                    valid &= pd.concat([at(p[st+'_age'],j).gt(0) for st in ['upper','lower'] for j in range(start,stop)],axis=1).all(axis=1)
                r['event'] = event
                r = r[valid&(event|ref)]
                r = r[r.groupby(cols).event.transform('nunique')==2]
                exposed = r[r.event]
                if exposed.empty:
                    continue
                for measure,series in outcomes.items():
                    for h in range(stop):
                        before = at(series,-1)-at(series,start)
                        after = at(series,h)-at(series,-1)
                        z = r.copy()
                        z['before'] = before
                        z['after'] = after
                        z['net'] = after-before*(h+1)/(-1-start)
                        if z[['before','after']].isna().any().any():
                            continue
                        for period in ['before','after','net']:
                            u = z[period]
                            delta = u-u.where(~r.event).groupby([r[k] for k in cols]).transform('mean')
                            delta = delta.loc[exposed.index]
                            if direction=='signed':
                                delta = delta*np.sign(p.loc[exposed.index,'shift'])
                            if h==stop-1 and period=='after' and match!='matched' and direction=='signed':
                                for ix,val in delta.items():
                                    cases.append(dict(code=ix[0],year=ix[1],kind=kind,match=match,measure=measure,delta=val))
                            d = delta.groupby(level=0).mean()
                            n = len(d)
                            if n<5:
                                continue
                            mean = d.mean()
                            se = d.std()/np.sqrt(n)
                            if not se:
                                continue
                            ci = t.ppf(.975,n-1)*se
                            rows.append(dict(kind=kind,direction=direction,match=match,measure=measure,end=h,period=period,
                                             events=len(exposed),systems=n,controls=(~r.event).sum(),estimate=mean,
                                             lo=mean-ci,hi=mean+ci,p=2*t.sf(abs(mean/se),n-1),
                                             min_omit=(d.sum()-d.max())/(n-1),max_omit=(d.sum()-d.min())/(n-1)))
results = pd.DataFrame(rows)
results['holm'] = multipletests(results.p,method='holm')[1]
results.to_csv(out/'estimates.csv',index=False)
pd.DataFrame(cases).to_csv(out/'cases.csv',index=False)
print(results.query("direction=='signed' and match=='immediate' and period=='after' and end==0")[['kind','measure','systems','estimate','lo','hi','holm']].round(2).to_string(index=False))
pause = pd.read_csv('did-dec31/pause_windows.csv').query("stage=='upper' and treated").rename(columns={'t':'year'}).set_index(index)
check = good(range(4))
fixed = constant(p.upper,range(4))&constant(p.exit,range(4))
pause['status'] = np.select([~check.reindex(pause.index).fillna(False),fixed.reindex(pause.index).fillna(False)],['missing','fixed'],default='changed')
pause['age_adjusted'] = pause.roll-pause.age
pause.to_csv(out/'pauses.csv')
print(pause.groupby('status')[['roll','age','age_adjusted','roll_grows']].agg(['size','mean']).round(2))
print(pause.query("status=='changed'")[['roll','age','age_adjusted']])
