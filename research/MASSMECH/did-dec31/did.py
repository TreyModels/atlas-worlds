import numpy as np,pandas as pd
from pathlib import Path
from scipy.stats import t
import itertools
R=Path.home()/'code/atlas-wt-massmech-dec30/research/MASSMECH'
s=pd.read_csv('school.csv',low_memory=False)
x=pd.read_csv('policy.csv')
c=pd.read_csv('completion.csv')
s=s.merge(c,on=['code','year','stage'],how='left')
s['aligned']=s.groupby(['code','stage']).modelled.shift(-4)
s['rate_gap']=s.enrolment-s[s.stage=='lower'].set_index(['code','year']).enrolment.reindex(pd.MultiIndex.from_frame(s[['code','year']])).to_numpy()
s['roll_gap']=s.log_roll-s[s.stage=='lower'].set_index(['code','year']).log_roll.reindex(pd.MultiIndex.from_frame(s[['code','year']])).to_numpy()
s['density_gap']=s.log_density-s[s.stage=='lower'].set_index(['code','year']).log_density.reindex(pd.MultiIndex.from_frame(s[['code','year']])).to_numpy()
s['clean_gap']=s.clean.eq(1)&s[s.stage=='lower'].set_index(['code','year']).clean.reindex(pd.MultiIndex.from_frame(s[['code','year']])).to_numpy().astype(bool)
s['school_share']=s.log_roll-s.log_population
s['income_growth']=s.log_income
s['year']=s.year.astype(int)
s['primary_entry']=s[s.stage=='primary'].set_index(['code','year']).entry.reindex(pd.MultiIndex.from_frame(s[['code','year']])).to_numpy()
s['grade_start']=s.entry-s.primary_entry
s['grade_end']=s.grade_start+s.years
s['underlying']=s['constant'].eq(True)
s['flat']=s.groupby(['code','stage']).enrolment.diff(3).abs()<=3
s['change']=s.groupby(['code','stage']).enrolment.diff(3)
s['staff_valid']=~s.staff_bad
s['t']=s.year
results=[]
pairs=[]
coverage=[]
def contrast(g,study,stage,outcome,detail,variant,pre=3,post=3):
    g=g.dropna(subset=['baseline','before','after','log_income']).copy()
    g=g[np.isfinite(g[['baseline','before','after','log_income']]).all(axis=1)]
    treated=g[g.treated]
    controls=g[~g.treated]
    if len(treated)==0 or len(controls)==0:return
    eligible=controls.groupby('t').size()
    m=[]
    for a in treated.itertuples():
        pool=controls[controls.t==a.t].copy()
        if variant=='region':pool=pool[pool.region==a.region]
        if variant=='matched':
            pool=pool[(pool.log_income-a.log_income).abs()<=100]
            if len(pool):
                scale=max(g.baseline.std(),.001)
                pool['distance']=((pool.baseline-a.baseline)/scale)**2+((pool.log_income-a.log_income)/100)**2
                pool=pool.sort_values(['distance','code']).head(3)
        if pool.empty:continue
        for b in pool.itertuples():
            m.append([a.code,b.code,a.t,1/len(pool),a.after-b.after,a.before-b.before,a.baseline-b.baseline,a.log_income-b.log_income,a.after,b.after,a.before,b.before])
    if not m:return
    d=pd.DataFrame(m,columns=['case','control','year','weight','effect','placebo','initial_gap','income_gap','treated_change','control_change','treated_pre','control_pre'])
    d['weight']/=d.groupby('case').weight.transform('sum')
    d['weight']/=d.case.nunique()
    d['adjusted']=d.effect-d.placebo*post/pre
    d['study']=study
    d['stage']=stage
    d['outcome']=outcome
    d['detail']=detail
    d['variant']=variant
    if variant=='calendar':
        keys=['study','stage','outcome','detail','variant','case','year']
        by_case=d.assign(weighted=d.weight*d.effect,placebo_w=d.weight*d.placebo)
        pairs.append(by_case.groupby(keys,as_index=False)[['weight','weighted','placebo_w']].sum())
    n=d.case.nunique()
    a=d[['case','year']].drop_duplicates().shape[0]
    m=d.control.nunique()
    countries=sorted(set(d.case)|set(d.control))
    k=len(countries)
    row=dict(study=study,stage=stage,outcome=outcome,detail=detail,variant=variant,treated=n,events=a,controls=m,available=treated.code.nunique(),initial_gap=np.dot(d.weight,d.initial_gap),income_gap=np.dot(d.weight,d.income_gap))
    for label in ['effect','placebo','adjusted','treated_change','control_change']:
        value=np.dot(d.weight,d[label])
        row[label]=value
        if label not in ['effect','adjusted','placebo']:continue
        # Cluster by country on both sides, allowing repeated use across years.
        scores=d.weight*(d[label]-value)
        u=scores.groupby(d.case).sum().add(scores.groupby(d.control).sum(),fill_value=0)
        se=np.sqrt(np.square(u).sum()*k/(k-1))
        half=t.ppf(.975,n-1)*se if n>=8 and m>=8 else np.nan
        row[label+'_lo']=value-half
        row[label+'_hi']=value+half
        row[label+'_p']=2*t.sf(abs(value/se),n-1) if n>=8 and m>=8 and se>0 else np.nan
    # Rebuild each comparison after dropping each country, including used controls.
    if variant=='calendar' and n>=3:
        leave=[]
        for j in countries:
            z=d[(d.case!=j)&(d.control!=j)]
            if z.empty:continue
            w=z.weight/z.groupby(['case','year']).weight.transform('sum')
            w=w/w.groupby(z.case).transform('sum')
            leave.append(np.average(z.effect,weights=w))
        row['loo_min']=min(leave)
        row['loo_max']=max(leave)
    results.append(row)
def window(d,outcome,pre=3,post=3):
    y=d.groupby('code')[outcome]
    z=d[['code','t','region','log_income']].copy()
    z['baseline']=y.shift(1)
    z['before']=z.baseline-y.shift(1+pre)
    z['after']=y.shift(-post+1)-z.baseline
    z['log_income']=d.groupby('code').log_income.shift(1)
    return z
def run(g,study,stage,outcome,detail,pre=3,post=3,variants=('calendar','matched','region')):
    for v in variants:contrast(g,study,stage,outcome,detail,v,pre,post)
def policy():
    for stage,d in s.groupby('stage'):
        d=d.sort_values(['code','year']).copy()
        outcomes=['enrolment','log_roll','log_age','log_rate','log_staff','log_density','log_pupil_teacher','teacher_density','private_share','modelled','aligned','reported']
        if stage=='upper':outcomes+=['rate_gap','roll_gap','density_gap']
        if stage=='tertiary':outcomes=outcomes[:9]
        for outcome in outcomes:
            for detail,post in [('main',3),('short',2),('unflagged',3)]:
                z=window(d,outcome,post=post)
                if detail=='unflagged':
                    ok=d.clean.eq(1)&d.underlying
                    if 'staff' in outcome or 'density' in outcome or 'teacher' in outcome:ok&=d.staff_valid
                    if 'gap' in outcome:ok&=d.clean_gap
                    ok=ok.groupby(d.code).transform(lambda a:a.rolling(7).sum().shift(-2).eq(7))
                    z=z[ok]
                g=z.merge(x,left_on=['code','t'],right_on=['code','year'])
                for group in ['comp_only','free_only','joint','any_comp','any_free']:
                    target={'any_comp':['comp_only','joint'],'any_free':['free_only','joint']}.get(group,[group])
                    a=g[g.policy.isin(target+['stable'])].copy()
                    a['treated']=a.policy!='stable'
                    run(a,group,stage,outcome,detail,post=post,variants=('calendar','matched','region') if detail=='main' else ('calendar',))
def finish():
    f=pd.DataFrame(results)
    for _,g in f.groupby(['study','detail','variant']):
        p=g.effect_p.dropna().sort_values()
        f.loc[p.index,'holm']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
    f.to_csv('estimates.csv',index=False)
    pd.concat(pairs).to_csv('comparisons.csv.gz',index=False,compression='gzip')
    print(f.shape)
if __name__=='__main__':
    policy()
    finish()
