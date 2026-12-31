"""Use official-age participation anywhere and gross enrolment at a level on common histories."""
from pathlib import Path
import pandas as pd
import numpy as np
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

out = Path(__file__).resolve().parent
source = pd.read_csv(out/'source.csv.gz',keep_default_na=False)
p = source.pivot(index=['code','year'],columns='item',values='value')
flag = source.pivot(index=['code','year'],columns='item',values='flag')
assert p.index.is_unique
w = pd.read_csv('did-dec31/pause_windows.csv')
s = pd.read_csv('did-economy/structure.csv').set_index(['code','year','stage'])
frames, scores = [], []
for j, stage in enumerate(['primary','lower','upper'],1):
    a = w.query('stage==@stage').set_index(['code','t']).copy()
    a['pause'] = a.treated.astype(int)
    a['calendar'] = a.index.get_level_values(1)
    a['country'] = a.index.get_level_values(0)
    def get(v,h):
        ix = pd.MultiIndex.from_arrays([a.country,a.calendar+h])
        return v.reindex(ix).set_axis(a.index)
    structure = s.xs(stage,level='stage')
    a['stable'] = pd.concat([get(structure,h).eq(get(structure,0)).all(axis=1) for h in range(-6,4)],axis=1).all(axis=1)
    keys = {'net':f'NERT.{j}.CP','age':f'SAP.{j}','outside':f'OFST.{j}.CP','roll':['20062','20064','20070'][j-1]}
    for h in [-6,-3,0,3]:
        values = get(p[list(keys.values())],h).rename(columns={v:k for k,v in keys.items()})
        for k in keys:
            a[k+str(h)] = values[k]
        a['gross'+str(h)] = 100*values.roll/values.age
        a['any'+str(h)] = values.net*values.age/100
        a['clean'+str(h)] = get(flag[list(keys.values())],h).eq('').all(axis=1)
        a['valid'+str(h)] = values.net.between(0,100)&values.age.gt(0)&values.roll.gt(0)
        a['identity'+str(h)] = (values.net+100*values.outside/values.age-100).abs().le(.01)
        for gender in ['F','M']:
            a[gender+str(h)] = get(p[f'NERT.{j}.{gender}.CP'],h)
    assert np.allclose(a.gross3-a.gross0,a.future,atol=.001)
    assert np.allclose(a.gross0-a['gross-3'],a.change,atol=.001)
    a = a.copy()
    for name,lo,hi in [('before',-6,-3),('during',-3,0),('after',0,3)]:
        def split(key):
            return a[key+str(lo)],a[key+str(hi)]
        for k in ['gross','net','F','M']:
            u,v = split(k)
            a[name+'_'+k] = v-u
        a[name+'_gap'] = a[name+'_gross']-a[name+'_net']
        x,y = split('age')
        n,m = split('net')
        g,h = split('gross')
        a[name+'_age_change'] = 100*(y/x-1)
        a[name+'_roll_change'] = (h*y-g*x)/x
        a[name+'_any_change'] = (m*y-n*x)/x
        a[name+'_balance'] = a[name+'_roll_change']-a[name+'_any_change']
        a[name+'_demographic'] = (m+n)*(y-x)/(2*x)
        a[name+'_participation'] = (m-n)*(x+y)/(2*x)
        a[name+'_out'] = a[name+'_any_change']-a[name+'_age_change']
        assert np.allclose(a[name+'_any_change'],a[name+'_demographic']+a[name+'_participation'],equal_nan=True)
        a[name+'_net_up'] = 100*(a[name+'_net']>0)
        a[name+'_any_up'] = 100*(a[name+'_any_change']>0)
        a[name+'_gross_up'] = 100*(a[name+'_gross']>0)
        a[name+'_roll_up'] = 100*(a[name+'_roll_change']>0)
        a[name+'_sex_gap'] = a[name+'_F']-a[name+'_M']
    a = a.copy()
    dates = [-6,-3,0,3]
    def valid(k,dates=dates):
        return a[[k+str(h) for h in dates]].all(axis=1)
    a['four'] = valid('valid')&a.stable
    a['main'] = a.four&valid('identity')
    a['unflagged'] = a.main&valid('clean')
    a['two'] = valid('valid',[0,3])&valid('identity',[0,3])&a.stable
    a['sex'] = a.main&a[[k+str(h) for h in dates for k in ['F','M']]].notna().all(axis=1)
    a['shrinking'] = a.main&a.after_age_change.le(0)
    a['growing'] = a.main&a.after_age_change.gt(0)
    a['low_net'] = a.main&a.net0.lt(80)
    a['high_net'] = a.main&a.net0.ge(80)
    frames.append(a.reset_index())
d = pd.concat(frames,ignore_index=True)
d.to_csv(out/'histories.csv.gz',compression={'method':'gzip','mtime':0},index=False)
print(d.groupby(['stage','pause'])[['main','four','unflagged','two','sex','shrinking','growing']].sum())
print(d[d.main & d.treated].groupby(['stage','country'])[['during_net','after_net','after_gross','after_roll_change','after_any_change','after_balance']].mean().groupby(level=0).mean())
summary, comparisons, sensitivity = [], [], []
metrics = ['gross','net','gap','age_change','roll_change','any_change','balance','demographic','participation','out','net_up','roll_up','any_up']
for stage, block in d.groupby('stage'):
    for tag in ['main','four','unflagged','two','shrinking','growing','low_net','high_net','sex']:
        data = block[block[tag]].copy()
        for pause, v in data.groupby('pause'):
            for period in (['after'] if tag=='two' else ['before','during','after']):
                fields = metrics if tag!='sex' else ['F','M','sex_gap']
                values = v[[period+'_'+k for k in fields]].groupby(v.country).mean()
                values.columns = fields
                summary.append(dict(stage=stage,sample=tag,pause=pause,period=period,systems=len(values),
                                    periods=len(v),**values.mean().to_dict()))
            if tag!='sex':
                growing = v[v.after_roll_change>0]
                sensitivity.append(dict(stage=stage,sample=tag,pause=pause,n=len(v),countries=v.country.nunique(),
                                        added_roll=len(growing),added_both=(growing.after_any_change>0).sum(),
                                        added_roll_only=(growing.after_any_change<=0).sum(),added_net=(v.after_net>0).sum(),
                                        net_up_gross_down=((v.after_net>0)&(v.after_gross<=0)).sum(),
                                        net_down_gross_up=((v.after_net<=0)&(v.after_gross>0)).sum(),
                                        net_above_1_during=(v.during_net>1).sum() if tag!='two' else np.nan))
        data = data[data.groupby('calendar').pause.transform('nunique').eq(2)].copy()
        if data.pause.sum()<8 or (1-data.pause).sum()<8:
            continue
        for adjust in ['calendar','initial']:
            if adjust=='initial' and tag=='two':
                continue
            v = data.copy()
            cov = ['pause']
            if adjust=='initial':
                cov += ['net-6','gross-6','log_income','before_gross','before_net','before_age_change']
                v = v.dropna(subset=cov)
                v = v[v.groupby('calendar').pause.transform('nunique').eq(2)].copy()
            if v.groupby('pause').country.nunique().min()<6:
                continue
            wt = 1/v.groupby(['country','pause']).pause.transform('size')
            t = wt.where(v.pause==1,0).groupby(v.calendar).transform('sum')
            c = wt.where(v.pause==0,0).groupby(v.calendar).transform('sum')
            wt = wt.where(v.pause==1,wt*t/c)
            def within(frame):
                mean = frame.mul(wt,axis=0).groupby(v.calendar).transform('sum').div(wt.groupby(v.calendar).transform('sum'),axis=0)
                return frame-mean
            fields = ['F','M','sex_gap'] if tag=='sex' else metrics
            for period in (['after'] if tag=='two' else ['before','after','difference']):
                keep = cov if period=='after' else ['pause']
                if period!='after' and adjust=='initial':
                    continue
                x = within(v[keep])
                for metric in fields:
                    y = v['after_'+metric]-v['before_'+metric] if period=='difference' else v[period+'_'+metric]
                    y = within(y.to_frame('value')).value
                    if y.std()==0:
                        continue
                    f = sm.WLS(y,x,weights=wt).fit(cov_type='cluster',cov_kwds={'groups':v.country},use_t=True)
                    lo,hi = f.conf_int().loc['pause']
                    comparisons.append(dict(stage=stage,sample=tag,model=adjust,period=period,outcome=metric,
                                            systems=v.country.nunique(),exposed=v[v.pause==1].country.nunique(),
                                            controls=v[v.pause==0].country.nunique(),n=len(v),estimate=f.params.pause,
                                            lo=lo,hi=hi,p=f.pvalues.pause))
results = pd.DataFrame(comparisons)
results['holm'] = multipletests(results.p,method='holm')[1]
results.to_csv(out/'estimates.csv',index=False)
pd.DataFrame(summary).to_csv(out/'means.csv',index=False)
pd.DataFrame(sensitivity).to_csv(out/'counts.csv',index=False)
print(results.query("stage=='upper' and sample=='main' and outcome in ['gross','net','gap','any_change','roll_change']").round(3).to_string(index=False))
