"""Preserve the original change estimator and compare the observed and predicted shifts."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
out=Path(__file__).resolve().parent
d=pd.read_csv(out/'histories.csv.gz')
r=pd.read_csv('progression-dec30/labour/occupation_results.csv')
samples=[]
estimates=[]
dec=[]
cols=['actual','mix','slots','fixed','residual','difference','headcount','risk_population']
def fit(x,k,y,mode):
    z=x[['iso','year','spread','initial',k,y]].dropna()
    n=len(z)
    m=z.iso.nunique()
    a=np.column_stack([np.ones(n),z[k]/10,z.year-2010,z.spread,z.initial])
    if m<5 or n<=5 or np.linalg.matrix_rank(a)<5:
        return
    weights=1/z.groupby('iso').iso.transform('size').to_numpy()
    inv=np.linalg.pinv(a*np.sqrt(weights[:,None]))*np.sqrt(weights)
    beta=inv@z[y].to_numpy()
    errors=z[y].to_numpy()-a@beta
    score=pd.Series(inv[1]*errors).groupby(z.iso.to_numpy()).sum()
    se=np.sqrt((score**2).sum()*m/(m-1)*(n-1)/(n-5))
    if se==0:
        return
    half=t.ppf(.975,m-1)*se
    estimates.append(dict(**mode,n=n,countries=m,predictor=k,outcome=y,estimate=beta[1],
                          lo=beta[1]-half,hi=beta[1]+half,p=2*t.sf(abs(beta[1]/se),m-1)))
def subset(x):
    yield 'all',x
    yield 'first',x.sort_values('year').drop_duplicates('iso')
    yield 'rising',x[x.dx>0]
    yield 'strict',x[x.strict]
    yield 'stable',x[x.dx.abs().le(10)]
    yield 'no_pandemic',x[(x.year+x.horizon<2020)|(x.year>2021)]
    yield 'rise_slots',x[x.high_jobs>0]
    yield 'more_jobs',x[x.all_jobs>0]
    yield 'smaller_old',x[x.employment<0]
    yield 'both',x[(x.employment<0)&(x.all_jobs>0)]
    yield 'same_pop',x[x.pop_change.abs().le(10)]
for key,g in d.groupby(['level','type','split','horizon']):
    level,kind,split,horizon=key
    for label,x in subset(g):
        if x.empty:
            continue
        mode=dict(level=level,type=kind,split=split,horizon=horizon,sample=label)
        v=x.groupby('iso')[['dx','share','employment','all_jobs','high_jobs']+cols].mean()
        samples.append(dict(**mode,n=len(x),countries=len(v),**v.mean().to_dict(),
                            loss=int((x.actual<0).sum()),loss_and_count=int(((x.actual<0)&(x.headcount<0)).sum()),
                            loss_and_jobs=int(((x.actual<0)&(x.all_jobs>0)).sum()),
                            loss_and_pred=int(((x.actual<0)&(x.fixed<0)).sum()),
                            loss_and_residual=int(((x.actual<0)&(x.residual<0)).sum())))
        for predictor in ['dx','share']:
            for outcome in cols:
                fit(x,predictor,outcome,mode)
        if kind=='EMP_TEMP' and split=='pair' and label=='all':
            for code in v.index:
                item=v.drop(index=code).mean()
                dec.append(dict(**mode,omit=code,**item.to_dict()))
results=pd.DataFrame(estimates)
results['holm']=multipletests(results.p,method='holm')[1]
results.to_csv(out/'estimates.csv',index=False)
pd.DataFrame(samples).to_csv(out/'means.csv',index=False)
pd.DataFrame(dec).to_csv(out/'omissions.csv',index=False)
a=results.query("type=='EMP_TEMP' and sample=='all' and split=='pair' and predictor=='dx'")
for row in results.query("type=='EMP_TEMP' and sample=='all' and split=='rest' and predictor=='dx' and outcome=='actual'").itertuples():
    initial=r.query("level==@row.level and horizon==@row.horizon and sample=='all' and metric=='L34'").iloc[0]
    assert abs(row.estimate-initial.slope)<1e-8 and initial.n==row.n
print(a.query("level==2")[['level','horizon','outcome','n','countries','estimate','lo','hi']].round(2).to_string(index=False))
print('Holm',len(results),sum(results.holm<.05))
