import pandas as pd, numpy as np
from pathlib import Path
from scipy.stats import t
out=Path('.')
out.mkdir(exist_ok=True)
d=pd.read_csv('../did-economy/econ.csv.gz',low_memory=False)
d['class']=d.code.map(pd.read_csv('../did-economy/income.csv').set_index('iso_code').income_group)
stages=['primary','lower','upper']
d['school']=d[[s+'_completion' for s in stages]].mean(axis=1,skipna=False)
d['survey']=d[[s+'_survey' for s in stages]].mean(axis=1,skipna=False)
d['wage']=d.wage_emp
d['paid']=d.wage_jobs_est_per_working_age
d['admin_share']=d.public_admin_jobs_share.where(d.public_admin_jobs>0)
d['admin_rate']=d.admin_share*d.employment_rate/10
d['admin_count']=d.public_admin_jobs.where(d.public_admin_jobs>0)*1000
d['paid_count']=d.jobs*d.wage/100*1000
d['wage_log']=100*np.log(d.paid_count)
d['admin_log']=100*np.log(d.admin_count)
d['income']=d.gdp_pc/100
d['jobs_rate']=d.jobs_per_1000_working_age
d['farm_share']=d.farm_jobs_share
d['urban_share']=d.urban
d['education_rate']=d.education_jobs_share*d.employment_rate/10
d['job_log']=d.jobs_log
d['pop_log']=d.population
d['school_age']=d.upper_age
d['teachers']=d.primary_teachers+d.lower_teachers+d.upper_teachers
d['reported_paid']=d.employees_share
d['wage_gap']=d.wage-d.reported_paid
d['year0']=d.year
d=d.set_index(['code','year'])
cols=['school','primary_completion','lower_completion','upper_completion','wage','paid','admin_share','admin_rate','admin_count','paid_count','wage_log','admin_log','income','jobs_rate','farm_share','urban_share','education_rate','job_log','pop_log','fertility','tax_share','electricity','dpt','school_age','teachers','reported_paid','wage_gap','primary_gross','lower_gross','upper_gross','primary_teachers_per_child','lower_teachers_per_child','upper_teachers_per_child','primary_budget','survey']
def cohort(start,end,limit,metric='school'):
 a=d.xs(start,level='year')
 b=d.xs(end,level='year')
 z=a[cols+['class','income_base']].join(b[cols],rsuffix='_end')
 z=z[(z[metric]<limit)&z[metric+'_end'].notna()].copy()
 for k in cols:z[k+'_gain']=z[k+'_end']-z[k]
 z['rank']=z[metric+'_gain'].rank(method='first')
 z['group']=pd.qcut(z['rank'],3,labels=['slow','middle','fast'])
 z['years']=end-start
 return z
z=cohort(1998,2018,40)
z.to_csv(out/'countries.csv')
print(z.groupby('group',observed=True)[['school','school_end','wage','wage_end','paid','paid_end','admin_share','admin_share_end','admin_rate','admin_rate_end','admin_log_gain','wage_log_gain','income_base','income_gain','farm_share_gain','urban_share_gain','fertility_gain','education_rate_gain','pop_log_gain']].mean().round(2).T)
print(z.groupby('group',observed=True)[['school','wage','admin_share_gain','admin_rate_gain','paid_gain']].count())
print(z.groupby('group',observed=True).apply(lambda x:' '.join(x.index)))
print(z.sort_values('school_gain',ascending=False)[['school','school_end','paid_gain','admin_rate_gain','admin_count_gain','paid_count_gain']].head(8).round(1))

import scipy.stats as st
from scipy.stats import false_discovery_control
def fit(a,y,x,controls):
 v=a[[x,y]+controls].dropna()
 n=len(v)
 if n<max(15,len(controls)+7):return
 X=np.column_stack([np.ones(n),v[[x]+controls].values])
 if np.linalg.matrix_rank(X)<X.shape[1]:return
 I=np.linalg.pinv(X)
 b=I@v[y].values
 e=v[y].values-X@b
 h=(X*I.T).sum(axis=1)
 se=np.linalg.norm(I[1]*e/(1-h))
 df=n-X.shape[1]
 q=t.ppf(.975,df)
 return dict(n=n,estimate=b[1],lo=b[1]-q*se,hi=b[1]+q*se,p=2*t.sf(abs(b[1]/se),df))
def test(z,metric='school'):
 a=z.copy()
 a['catchup']=a[metric+'_gain']/10
 a['fast']=a.group.eq('fast').astype(float)
 a['income_gain']*=100
 a['job_growth_per_person']=a.job_log_gain-a.pop_log_gain
 a['wage_growth_per_person']=a.wage_log_gain-a.pop_log_gain
 a['admin_growth_per_person']=a.admin_log_gain-a.pop_log_gain
 a['relative_wage']=a.wage_log_gain-a.job_log_gain
 a['relative_admin']=a.admin_log_gain-a.job_log_gain
 a['africa']=d.xs(1998,level='year').region.str.contains('Africa').astype(float)
 a['initial']=a[metric]
 a['low']=a['class'].eq('Low income countries').astype(float)
 a['wage_rate_component']=(a.wage_end+a.wage)/200*a.jobs_rate_gain
 a['wage_share_component']=(a.jobs_rate_end+a.jobs_rate)/200*a.wage_gain
 for x in ['wage','paid','admin_share','admin_rate','farm_share','income','fertility','urban_share','jobs_rate','education_rate','electricity','dpt','reported_paid','wage_log','admin_log','job_log','pop_log','school_age','primary_teachers_per_child','lower_teachers_per_child','upper_teachers_per_child','tax_share','primary_budget','relative_admin','relative_wage','job_growth_per_person','wage_growth_per_person','admin_growth_per_person','wage_rate_component','wage_share_component']:
    y=x+'_gain' if x+'_gain' in a else x
    base=['initial','income']
    if x in ['wage_log','admin_log','job_log','pop_log']:base+=['pop_log']
    if x in ['wage','paid','admin_share','admin_rate','farm_share','fertility','urban_share','jobs_rate','education_rate','electricity','dpt','reported_paid']:base+=[x]
    for mode,sub,k,ctl in [('continuous',a,'catchup',base),('groups',a[a.group!='middle'],'fast',base),('region',a,'catchup',base+['africa']),('low',a[a.low==1],'catchup',base),('unadjusted',a,'catchup',[])]:
        r=fit(sub,y,k,ctl)
        if r:yield dict(outcome=x,mode=mode,**r)
tests=[]
for start,end,lim,metric in [(1998,2018,40,'school'),(1998,2018,30,'school'),(1998,2018,50,'school'),(1998,2018,40,'lower_completion'),(1998,2018,20,'upper_completion'),(1998,2018,60,'primary_completion'),(1998,2013,40,'school'),(1998,2023,40,'school'),(2000,2020,40,'school'),(2003,2018,40,'school')]:
 a=cohort(start,end,lim,metric)
 for row in test(a,metric):tests.append(dict(start=start,end=end,limit=lim,metric=metric,**row))
v=pd.DataFrame(tests)
v['holm']=np.nan
for _,g in v.groupby(['start','end','limit','metric','mode']):
 ix=g.p.sort_values().index
 v.loc[ix,'holm']=np.minimum(1,np.maximum.accumulate(v.loc[ix,'p'].values*np.arange(len(ix),0,-1)))
v.to_csv(out/'comparisons.csv',index=False)
q=v.query("start==1998 and end==2018 and limit==40 and metric=='school' and mode=='continuous'")
print(q[['outcome','n','estimate','lo','hi','holm']].round(2).to_string(index=False))
