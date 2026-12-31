from did import *
from scipy.stats import t
from pathlib import Path
rows=[]
for stage,d in s.groupby('stage'):
    d=d.sort_values(['code','year']).copy()
    y=d.groupby('code')
    prior=y.enrolment.shift(3)-y.enrolment.shift(6)
    interval=d.enrolment-y.enrolment.shift(3)
    future=y.enrolment.shift(-3)-d.enrolment
    eligible=(prior>3)&(interval>=-3)&(d.year<=2019)&future.notna()
    if stage!='tertiary':
        for v in ['entry','years']:
            eligible&=y[v].transform(lambda a:a.rolling(10).std().shift(-3).eq(0))
    z=d[['code','year','region','log_income']].copy()
    z['log_income']=y.log_income.shift(3)
    z['baseline']=y.enrolment.shift(3)
    z['before']=prior
    z['change']=interval
    z['treated']=interval<=3
    z['future']=future
    z['restart']=100*(future>3)
    z['clean']=y.clean.transform(lambda a:a.rolling(10).sum().shift(-3).eq(10))
    z['staff_clean']=y.staff_valid.transform(lambda a:a.rolling(10).sum().shift(-3).eq(10))
    for field in ['roll','age','staff']:
        v=y['log_'+field].shift(-3)-d['log_'+field]
        z[field]=v
        z[field+'_grows']=100*(v>0)
        z.loc[v.isna(),field+'_grows']=np.nan
    z['both']=100*((z.roll>0)&(z.staff>0))
    z.loc[z.staff.isna()|z.roll.isna(),'both']=np.nan
    z['both2']=100*((z.roll>=100*np.log(1.02))&(z.staff>=100*np.log(1.02)))
    z.loc[z.staff.isna()|z.roll.isna(),'both2']=np.nan
    z=z[eligible].rename(columns={'year':'t'})
    z['stage']=stage
    rows.append(z)
    for mode in ['all','same_records','clean','disjoint','matched']:
        g=z.copy()
        if mode in ['same_records','clean']:g=g[g.staff.notna()]
        if mode=='clean':g=g[g.clean&g.staff_clean]
        if mode=='disjoint':
            chosen=[]
            for code,c in g.groupby('code'):
                last=-100
                for i,r in c.iterrows():
                    if r.t-last>=9:
                        chosen.append(i)
                        last=r.t
            g=g.loc[chosen]
        for outcome in ['roll_grows','staff_grows','both','both2','restart','age_grows','roll','age','staff']:
            a=g.copy()
            a['after']=a[outcome]
            run(a,'pause_after_rise',stage,outcome,mode,variants=('matched',) if mode=='matched' else ('calendar',))
f=pd.DataFrame(results)
f.to_csv('pauses.csv',index=False)
pd.concat(rows).to_csv('pause_windows.csv',index=False)
print(f.query("stage=='upper' and outcome in ['roll_grows','both','both2','restart','staff_grows']")[['detail','outcome','treated','controls','treated_change','control_change','effect','effect_lo','effect_hi']].round(2).to_string(index=False))
