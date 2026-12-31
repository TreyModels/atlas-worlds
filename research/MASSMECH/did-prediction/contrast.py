from pathlib import Path
import numpy as np,pandas as pd
import statsmodels.api as sm
from scipy.stats import t
root=Path(__file__).resolve().parent
src=root if (root/'econ.csv.gz').exists() else root.parent/'did-economy'
cohort=root/'divergence' if src==root else root.parent/'did-divergence'
ids=pd.read_csv(cohort/'countries.csv',dtype={'code':str}).code
d=pd.read_csv(src/'econ.csv.gz',dtype={'code':str,'year':int},low_memory=False)
assert not d.duplicated(['code','year']).any()
d=d[d.code.isin(ids)&d.year.between(1998,2018)].set_index(['code','year']).sort_index()
d['school']=d[['primary_completion','lower_completion','upper_completion']].mean(axis=1)
d['paid']=d.wage_jobs_est_per_working_age
d['admin_rate']=d.public_admin_jobs.where(d.public_admin_jobs>0)/d.jobs*d.employment_rate*10
d=d[['school','electricity','paid','admin_rate','gdp_pc']]
g=d.groupby(level=0)
rows=[]
for k in ['electricity','paid','admin_rate']:
 for timing in ['prior','same']:
    z=pd.DataFrame({'x':(d[k]-g[k].shift(5))/10,'y':g.school.shift(-5)-d.school if timing=='prior' else d.school-g.school.shift(5)}).dropna()
    z=z[z.groupby(level=0).x.transform('size')>=2].reset_index()
    z['between']=z.groupby('code').x.transform('mean')
    z['within']=z.x-z.between
    X=pd.concat([z[['within','between']],pd.get_dummies(z.year,dtype=float)],axis=1)
    fit=sm.OLS(z.y,X).fit(cov_type='cluster',cov_kwds={'groups':z.code},use_t=True)
    for term in ['within','between']:
        lo,hi=fit.conf_int().loc[term]
        rows.append(dict(exposure=k,timing=timing,term=term,n=z.code.nunique(),windows=len(z),estimate=fit.params[term],lo=lo,hi=hi))
out=pd.DataFrame(rows)
out.to_csv(root/'prediction'/'contrast.csv',index=False)
print(out.round(3).to_string(index=False))
