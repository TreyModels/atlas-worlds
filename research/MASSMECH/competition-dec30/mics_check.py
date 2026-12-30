"""Independent MICS check. Preserve the DHS date and size rules.
For countries with two surveys, validate same-interval correlations only.
"""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.special import logit
from scipy.stats import t
import hashlib
src=Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
codes=['comp_prim_1524','comp_lowsec_1524']
d=pd.read_csv(src,encoding='latin1',usecols=['survey','iso_code','year','wealth','category']+[c+s for c in codes for s in ['_m','_no']],low_memory=False)
d=d.query("category=='Wealth' and survey=='MICS'").copy()
d['q']=d.wealth.str[-1].astype(int)
d=d.drop_duplicates(['iso_code','year','q'],keep=False)
trained=set(pd.read_csv('next_windows.csv').query("survey=='DHS' and pair=='primary-lower'").iso)
rows=[]
coverage=[]
for iso,g in d.groupby('iso_code'):
    dates=[]
    for year,z in g.groupby('year'):
        z=z.set_index('q').reindex(range(1,6))
        p=z[[c+'_m' for c in codes]].values.T
        n=z[[c+'_no' for c in codes]].values.T
        if not np.isfinite(p).all() or not np.all(n>=50):continue
        dates.append((year,logit((p*n+.5)/(n+1)),p))
    coverage.append(dict(iso=iso,dates=' '.join(str(int(v[0])) for v in dates),n=len(dates),independent=iso not in trained))
    for (a,x,p),(b,y,q) in zip(dates,dates[1:]):
        rows.append(dict(iso=iso,first=a,last=b,independent=iso not in trained,**{f'{stage}{j+1}':v for stage,vals in zip(['P','L'],(y-x)/(b-a)) for j,v in enumerate(vals)},**{f'{stage}{j+1}':v for stage,vals in zip(['Pstart','Lstart','Pend','Lend'],np.concatenate([p,q])*100) for j,v in enumerate(vals)}))
pd.DataFrame(coverage).to_csv('mics_coverage.csv',index=False)
r=pd.DataFrame(rows)
r.to_csv('mics_intervals.csv',index=False)
s=r[r.independent]
print('Independent',s.iso.nunique(),len(s),s.iso.unique())
for iso,g in r.groupby('iso'):
    if len(g)<2:continue
    a,b=g.iloc[:2].to_dict('records')
    print(iso, 'catch',np.mean([a[f'P{i}'] for i in range(1,4)])-a['P5'],'accel',np.round([b[f'L{i}']-a[f'L{i}'] for i in range(1,6)],3))
    print(g[['first','last','Pstart1','Pstart5','Pend1','Pend5','Lstart1','Lstart5','Lend1','Lend5']].to_string(index=False))
x=s[[f'{c}{i}' for c in 'PL' for i in range(1,6)]].values.reshape(-1,2,5)
def corr(x):
    x=x-x.mean(axis=-3,keepdims=True)
    return (x[...,0,:]*x[...,1,:]).sum(-2)/np.sqrt((x[...,0,:]**2).sum(-2)*(x[...,1,:]**2).sum(-2))
rng=np.random.default_rng(20261230)
ids,cs=pd.factorize(s.iso)
draw=rng.integers(0,len(cs),(20000,len(cs)))
weights=(draw[:,:,None]==ids).sum(1)
def weighted(v):
    a,b=v[:,0],v[:,1]
    total=weights.sum(1)[:,None]
    def avg(y):return weights@y/total
    return (avg(a*b)-avg(a)*avg(b))/np.sqrt((avg(a*a)-avg(a)**2)*(avg(b*b)-avg(b)**2))
out=[]
for label,v in [('raw',x),('centered',x-x.mean(-1,keepdims=True))]:
    lo,hi=np.quantile(weighted(v),[.025,.975],axis=0)
    for j,(rho,l,h) in enumerate(zip(corr(v),lo,hi),1):out.append(dict(measure=label,q=j,rho=rho,lo=l,hi=h))
print(pd.DataFrame(out).round(3).to_string(index=False))
pd.DataFrame(out).to_csv('mics_correlations.csv',index=False)
