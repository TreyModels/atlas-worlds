"""Country-year panel. Estimate the association of a prior change with a subsequent change within countries, net of common years. Overlap, common shocks, measurement and feedback limit causal interpretation."""
from pathlib import Path
import numpy as np,pandas as pd
from linearmodels.panel import PanelOLS
from statsmodels.stats.multitest import multipletests
from scipy.stats import t
import statsmodels.api as sm
import pyfixest as pf
root=Path(__file__).resolve().parent
out=root/'prediction'
out.mkdir(exist_ok=True)
src=root if (root/'econ.csv.gz').exists() else root.parent/'did-economy'
cohort=root/'divergence' if src==root else root.parent/'did-divergence'
ids=pd.read_csv(cohort/'countries.csv',dtype={'code':str}).code
d=pd.read_csv(src/'econ.csv.gz',dtype={'code':str,'year':int},low_memory=False)
assert ids.is_unique and len(ids)==56 and not d.duplicated(['code','year']).any()
d=d[d.code.isin(ids)&d.year.between(1998,2018)].set_index(['code','year']).sort_index().copy()
assert len(d)==56*21
d['paid']=d.wage_jobs_est_per_working_age
d['admin_jobs']=d.public_admin_jobs.where(d.public_admin_jobs>0)
d['admin_rate']=d.admin_jobs/d.jobs*d.employment_rate*10
d['paid_count']=100*np.log(d.jobs*d.wage_emp/100)
d['admin_count']=100*np.log(d.admin_jobs)
d['admin_share']=d.admin_jobs/d.jobs*100
d['wage_share']=d.wage_emp
stages=['primary','lower','upper']
jobs=['paid','admin_rate','electricity','paid_count','admin_count','wage_share','admin_share']
d=d[[s+'_completion' for s in stages]+jobs+['gdp_pc','population','fertility']]
assert d[[s+'_completion' for s in stages]].notna().all().all()
rows=[]
coverage=[]
def fit(z,stage,k,h,mode):
    sub=z.dropna().copy()
    sub=sub[sub.groupby(level=0).y.transform('size')>=2]
    n=sub.index.get_level_values(0).nunique()
    if n<10:return
    model=PanelOLS(sub.y,sub.drop(columns='y'),entity_effects=True,time_effects=True,drop_absorbed=True)
    res=model.fit(cov_type='clustered',cluster_entity=True,group_debias=True,auto_df=False,count_effects=False)
    b=res.params['x']
    se=res.std_errors['x']
    q=t.ppf(.975,n-1)
    if mode=='main' and h==5 and k in jobs[:3]:
        raw=sub.reset_index()
        f=pf.feols('y ~ x | code + year',data=raw,vcov={'CRV1':'code'})
        assert np.isclose(f.coef()['x'],b,atol=1e-7)
        X=pd.concat([raw[['x']],pd.get_dummies(raw.code,dtype=float),pd.get_dummies(raw.year,drop_first=True,dtype=float)],axis=1)
        assert np.isclose(sm.OLS(raw.y,X).fit().params['x'],b,atol=1e-7)
    rows.append(dict(horizon=h,stage=stage,exposure=k,mode=mode,countries=n,windows=len(sub),estimate=b,lo=b-q*se,hi=b+q*se,p=2*t.sf(abs(b/se),n-1)))
    coverage.extend(dict(horizon=h,stage=stage,exposure=k,mode=mode,code=c,year=yr) for c,yr in sub.index)
for h in [5,3]:
    g=d.groupby(level=0)
    diff=d-g.shift(h)
    future=g.shift(-h)-d
    for stage in stages:
        y=stage+'_completion'
        for k in jobs:
            unit=1 if k in ['admin_share','wage_share'] else 10
            z=pd.DataFrame(dict(y=future[y],x=diff[k]/unit))
            fit(z,stage,k,h,'main')
            fit(z.assign(prior=diff[y]),stage,k,h,'prior')
            fit(z.assign(prior=diff[y],income=diff.gdp_pc,pop=diff.population),stage,k,h,'adjusted')
            if k in jobs[:3]:
                fit(z.where(diff[jobs[:3]].notna().all(axis=1)),stage,k,h,'common')
                fit(z.assign(y=diff[y],x=future[k]/unit),stage,k,h,'reverse')
                fit(z.loc[z.index.get_level_values(1)%h==1998%h],stage,k,h,'spaced')
                fit(z.assign(y=diff[y]),stage,k,h,'same_period')
r=pd.DataFrame(rows)
r['holm']=np.nan
for key,g in r.groupby(['mode','horizon',r.exposure.isin(jobs[:3])]):
    r.loc[g.index,'holm']=multipletests(g.p,method='holm')[1]
r.to_csv(out/'estimates.csv',index=False)
pd.DataFrame(coverage).to_csv(out/'coverage.csv.gz',index=False)
print(r.query("horizon==5 and mode=='main'").round(3).to_string(index=False))
print(r.groupby(['mode','horizon']).holm.min())
