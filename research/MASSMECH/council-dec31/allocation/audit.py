"""Influence, classification checks, and comparison of the same workers across groups."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.special import expit,logit
from scipy.stats import rankdata,t
from itertools import combinations
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

out=Path(__file__).resolve().parent
d=pd.read_csv(out/'histories.csv.gz')
p=pd.read_csv('progression-dec30/labour/age_panel.csv').query("age=='YGE15'").set_index(['iso','source','year'])
p=p.sort_index()
shares=p[['pop_'+str(k) for k in range(9)]+['pop_X']].div(p.pop_TOTAL,axis=0)*100
annual=shares.groupby(level=[0,1]).diff().abs().max(axis=1)
annual=annual.where(p.reset_index().groupby(['iso','source']).year.diff().eq(1).to_numpy())
models,omissions,summary=[],[],[]
def add_checks(a,h):
    a=a.copy()
    z=pd.MultiIndex.from_frame(a[['iso','source','year']])
    def at(x,k):
        ix=pd.MultiIndex.from_arrays([a.iso,a.source,a.year+k])
        return x.reindex(ix).to_numpy()
    a['swing']=np.nanmax(np.abs(at(shares,0)-at(shares,h)),axis=1)
    years=np.column_stack([at(annual,k) for k in range(1,h+1)])
    a['step']=pd.DataFrame(years).max(axis=1).to_numpy()
    a['complete']=np.isfinite(years).all(axis=1)
    a['priority']=a.dx.abs().le(10)&a['swing'].le(10)
    a['endpoints']=a['priority']&a['step'].le(5)
    a['adjacent']=a['endpoints']&a.complete
    a['ratio']=100*(logit(a.H0_e/a.E0_e)-logit(a.H0/a.E0)-logit(a.H1_e/a.E1_e)+logit(a.H1/a.E1))
    pair=(a.H0_e+a.H1_e)/(a.E0_e+a.E1_e)
    start0=logit(a.H0/a.E0)
    start1=logit(a.H1/a.E1)
    lo=np.full(len(a),-50.)
    hi=-lo
    for _ in range(55):
        c=(lo+hi)/2
        pred=expit(start0+c)
        later=(pred*a.E0_e+expit(start1+c)*a.E1_e)/(a.E0_e+a.E1_e)
        lo=np.where(later<pair,c,lo)
        hi=np.where(later<pair,hi,c)
    assert np.allclose(later,pair)
    a['pair_residual']=100*(a.H0_e/a.E0_e-pred)
    a['prior_mix']=a.E1/(a.E0+a.E1)
    a['next_mix']=a.E1_e/(a.E0_e+a.E1_e)
    a['pair_share']=100*(a.next_mix-a.prior_mix)
    a['age_up']=a.prime_spread_e-a.prime_spread
    return a
def fit(x,metric,version='standard',omit=None):
    a=x.dropna(subset=['dx','initial','spread',metric]).copy()
    if omit:
        a=a[~a.iso.isin(omit)]
    if len(a)<8 or a.iso.nunique()<5:
        return
    y=a[metric].to_numpy()
    g=a.dx.to_numpy()/10
    if version=='rank':
        y=rankdata(y)/len(y)
        g=rankdata(g)/len(g)
    v=np.column_stack([np.ones(len(a)),g,a.year-2010,a.spread,a.initial])
    if np.linalg.matrix_rank(v)<5:
        return
    w=1/a.groupby('iso').iso.transform('size').to_numpy()
    if version=='huber':
        for _ in range(12):
            fit=sm.WLS(y,v,weights=w).fit()
            eps=fit.resid
            scale=max(1.4826*np.median(abs(eps-np.median(eps))),.01)
            w=(1/a.groupby('iso').iso.transform('size').to_numpy())*np.minimum(1,1.5*scale/np.maximum(abs(eps),.001))
    f=sm.WLS(y,v,weights=w).fit(cov_type='cluster',cov_kwds={'groups':a.iso},use_t=True)
    low,high=f.conf_int()[1]
    return dict(n=len(a),countries=a.iso.nunique(),estimate=f.params[1],lo=low,hi=high,p=f.pvalues[1])
pairs=[]
for h in [3,5]:
    a=d.query("type=='EMP_TEMP' and split=='pair' and level==2 and horizon==@h")
    a=add_checks(a,h)
    pairs.append(a)
    a[['iso','source','year','dx','swing','step','complete','priority','endpoints','adjacent','actual','fixed','residual','pair_residual','ratio']].to_csv(out/f'audit-{h}.csv',index=False)
    for label,z in [('all',a),('stable',a[a.priority]),('annual',a[a.endpoints]),('complete',a[a.adjacent]),
                    ('without_TON',a[a.iso!='TON']),('without_MUS',a[a.iso!='MUS']),('without_extremes',a[~a.iso.isin(['TON','PHL','MUS'])])]:
        for metric in ['actual','mix','slots','fixed','residual','pair_residual','ratio','headcount','risk_population']:
            for version in ['standard','rank','huber']:
                r=fit(z,metric,version)
                if r:
                    models.append(dict(horizon=h,group=label,metric=metric,version=version,**r))
    for omitted in [1,2]:
        for excluded in combinations(sorted(a.iso.unique()),omitted):
            for metric in ['actual','fixed','residual','pair_residual']:
                r=fit(a,metric,omit=excluded)
                if r:
                    omissions.append(dict(horizon=h,metric=metric,removed='/'.join(excluded),**r))
    for year in [0,1]:
        g=a if year==0 else a[a.dx>0]
        b=g.groupby('iso').mean(numeric_only=True)
        summary.append(dict(horizon=h,positive=year,systems=len(b),n=len(g),mean_actual=b.actual.mean(),
                            mean_predicted=b.fixed.mean(),mean_residual=b.residual.mean(),fall=(g.actual<0).sum(),
                            fall_and_lower_count=((g.actual<0)&(g.headcount<0)).sum(),fall_and_more_jobs=((g.actual<0)&(g.all_jobs>0)).sum(),
                            fall_and_residual=((g.actual<0)&(g.residual<0)).sum(),fall_and_relative=((g.actual<0)&(g.ratio<0)).sum()))
results=pd.DataFrame(models)
results['holm']=multipletests(results.p,method='holm')[1]
results.to_csv(out/'audit-results.csv',index=False)
pd.DataFrame(omissions).to_csv(out/'deletions.csv',index=False)
pd.DataFrame(summary).to_csv(out/'summary.csv',index=False)
print(results.query("metric=='residual' and version=='standard'").round(3).to_string(index=False))
print(pd.DataFrame(summary).round(2).to_string(index=False))
