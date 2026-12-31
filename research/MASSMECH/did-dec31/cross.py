from did import *
from scipy.stats import binomtest
a=s.set_index(['code','year','stage']).sort_index()
w=a.unstack('stage')
p=x.set_index(['code','year'])
out=[]
for left,right in [('upper','primary'),('lower','primary'),('upper','lower'),('tertiary','upper')]:
    z=pd.DataFrame(index=w.index)
    z['region']=w.region[left]
    z['log_income']=w.log_income[left].groupby('code').shift(1)
    for y in ['enrolment','log_roll','log_rate','log_age','log_staff','log_density','modelled','aligned']:
        h=w[y][left]-w[y][right]
        z['baseline']=h.groupby('code').shift(1)
        z['before']=z.baseline-h.groupby('code').shift(4)
        z['after']=h.groupby('code').shift(-2)-z.baseline
        for variant in ['main','constant','clean']:
            g=z.copy()
            if variant!='main':
                ok=w.underlying[left]&w.underlying[right]
                if variant=='clean':
                    ok&=w.clean[left].eq(1)&w.clean[right].eq(1)
                    ok=ok.groupby('code').transform(lambda a:a.rolling(7).sum().shift(-2).eq(7))
                g=g[ok]
            g=g.join(p,how='inner').reset_index().rename(columns={'year':'t'})
            for name in ['any_comp','any_free','joint']:
                q=g[(g.policy=='stable')|({'any_comp':g.COMP_delta>0,'any_free':g.FREE_delta>0,'joint':g.policy=='joint'}[name])].copy()
                q['treated']=q.policy!='stable'
                run(q,name,left+'_'+right,y,variant,variants=('calendar','matched') if variant=='main' else ('calendar',))
# Split schools by contemporaneous employment access; match exactly on country, years and ILO source.
lab=R/'progression-dec30/labour'
for filename in ['floor_labour_windows','occupation_windows','status_windows']:
    d=pd.read_csv(lab/(filename+'.csv'))
    d=d[d.horizon==3].copy()
    if filename=='floor_labour_windows':
        d=d[(d.exposure=='spread')&d.metric.isin(['paid','emp','real','expected'])]
    elif filename=='occupation_windows':
        d=d[d.metric.isin(['L34','L1','L34_pop'])]
    else:
        d=d[d.age=='Y25-54'].copy()
        d['metric']=d.type
        d['dy']=d.incidence1-d.incidence0
        d['y0']=d.incidence0
    for (level,metric),g in d.groupby(['level','metric']):
        g=g[['iso','year','source','dx','dy','y0']].copy()
        g=g.merge(g.assign(year=g.year+3),on=['iso','source','year'],suffixes=('','_pre'))
        g=g.merge(g[['iso','year','source','dy']].assign(year=lambda q:q.year-3),on=['iso','source','year'],suffixes=('','_post'))
        g=g.merge(s[s.stage=='primary'][['code','year','region','log_income']],left_on=['iso','year'],right_on=['code','year'])
        g=g.rename(columns={'year':'t','dy_pre':'before','dy_post':'after','y0':'baseline'})
        g['treated']=g.dx>0
        run(g,'attainment_spread',str(level),metric,'separate_3yr',variants=('calendar',))
# Unequal stage exposure by actual age of the old compulsory boundary.
for stage in ['primary','lower','upper']:
    d=s[s.stage==stage].sort_values(['code','year'])
    for y in ['enrolment','log_roll','log_rate','log_age','modelled','aligned','teacher_density']:
        z=window(d,y)
        z['start']=d.groupby('code').grade_start.shift(1)
        z['end']=d.groupby('code').grade_end.shift(1)
        z=z.merge(x,left_on=['code','t'],right_on=['code','year'])
        for name in ['any_comp','any_free']:
            field='COMP' if name=='any_comp' else 'FREE'
            q=z[(z[field+'_old']>=z.start)&(z[field+'_old']<z.end)&((z.policy=='stable')|(z[field+'_delta']>0))].copy()
            q['treated']=q.policy!='stable'
            run(q,name,stage,y,'at_boundary',variants=('calendar',))
# Consumption contraction on the existing 848 paired histories.
g=pd.read_csv(R/'council-dec30/consumption/results/descriptive_rows.csv')
g=g[(g['sample']=='own')&g.stage.isin(['lower','upper'])]
for level,z in g.groupby('stage'):
    z=z.merge(s[s.stage==level][['code','year','region','log_income']],on=['code','year'])
    z['treated']=z.contraction
    z=z.rename(columns={'year':'t'})
    for outcome in ['roll','age','staff']:
        z['baseline']=100*np.log(z[outcome+'_0'])
        z['before']=z[outcome]
        z['after']=z['next_'+outcome]
        run(z,'consumption_fall',level,outcome,'adjacent',variants=('calendar','matched'))
f=pd.DataFrame(results)
for _,g in f.groupby(['study','detail','variant']):
    p=g.effect_p.dropna().sort_values()
    f.loc[p.index,'holm']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
f.to_csv('cross.csv',index=False)
pd.concat(pairs).to_csv('cross_pairs.csv.gz',index=False,compression='gzip')
print(len(f))
