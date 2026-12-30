"""Re-estimate cross-stage correlations on unique DHS intervals. Compare
matched full covariance and quintile-specific correlations. No lagged
response. Reuse country dates, common shocks, and first survey rates.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit,logit
# Reuse the verified data loader and exact estimator from odds_mc.py.
exec(Path('odds_mc.py').read_text().split('for pair,g in w.groupby')[0])
pair='primary-lower'
g=w[w.pair==pair]
keys=sorted(set((r.iso,yr) for r in g.itertuples() for yr in [r.year_pre,r.year_post,r.end_post]))
years=np.array([yr for iso,yr in keys])
idx=np.array([[keys.index((r.iso,yr)) for yr in [r.year_pre,r.year_post,r.end_post]] for r in g.itertuples()])
raw=np.array([[[d.loc[(iso,yr,q),[codes[level]+'_m',codes[level]+'_no']].values.astype(float) for q in range(1,6)] for level in pair.split('-')] for iso,yr in keys])
p,n=raw[...,0],raw[...,1]
target=observed[observed.pair==pair].sort_values('q').slope.values
assert np.allclose(fit(p[None],n,idx,years)[0],target)
edges=sorted(set((i,j) for a,b,c in idx for i,j in [(a,b),(b,c)]))
z=logit((p*n+.5)/(n+1))
dt=np.array([years[j]-years[i] for i,j in edges])
gain=np.array([z[j]-z[i] for i,j in edges])/dt[:,None,None]
ids,countries=pd.factorize([keys[i][0] for i,j in edges])
def corr(x):
    x=x-x.mean(axis=-3,keepdims=True)
    return (x[...,0,:]*x[...,1,:]).sum(-2)/np.sqrt((x[...,0,:]**2).sum(-2)*(x[...,1,:]**2).sum(-2))
def centered(x):return x-x.mean(-1,keepdims=True)
def table(x):
    boot=rng.integers(0,len(countries),(10000,len(countries)))
    weights=(boot[:,:,None]==ids).sum(1)
    def weighted(v):
        a,b=v[:,0],v[:,1]
        total=weights.sum(1)[:,None]
        def avg(y):return weights@y/total
        return (avg(a*b)-avg(a)*avg(b))/np.sqrt((avg(a*a)-avg(a)**2)*(avg(b*b)-avg(b)**2))
    return np.quantile(weighted(x),[.025,.975],axis=0)
rows=[]
for name,x in [('raw',gain),('centered',centered(gain))]:
    low,high=table(x)
    for q,(v,l,h) in enumerate(zip(corr(x),low,high),1):
        rows.append(dict(measure=name,quintile=q,correlation=v,lo=l,hi=h))
print(len(edges),len(countries))
print(pd.DataFrame(rows).round(3).to_string(index=False))
pd.DataFrame(rows).to_csv('stage_correlations.csv',index=False)
print('earlier only',corr(gain[[edges.index((a,b)) for a,b,c in idx]]).round(2))
print('points',corr(np.array([p[j]-p[i] for i,j in edges])/dt[:,None,None]).round(2))
# Simulate observed variation around country-interval average gains.
# Joint covariance preserves the entire within-interval 10-cell dependence.
# The paired model instead imposes only the five cross-stage correlations.
res=centered(gain)
scale=res.std(0,ddof=1)
cov=np.cov(res.reshape(len(edges),10),rowvar=False)
eig,V=np.linalg.eigh(cov)
root=V@np.diag(np.sqrt(np.maximum(eig,0)))
rho=corr(res)
rn=rng.normal(size=(B,len(edges),2,5))
output=[]
for model in ['joint','paired','raw_paired','independent']:
    if model=='joint':
        shock=(rn.reshape(B,len(edges),10)@root.T).reshape(rn.shape)
    else:
        r=corr(gain) if model=='raw_paired' else rho if model=='paired' else np.zeros(5)
        shock=rn.copy()
        shock[:,:,1]=r*rn[:,:,0]+np.sqrt(1-r*r)*rn[:,:,1]
        shock=shock*scale
    sim=np.broadcast_to(z,(B,)+z.shape).copy()
    for k,(i,j) in enumerate(edges):
        sim[:,j]=sim[:,i]+dt[k]*(gain[k].mean(-1)[:,None]+shock[:,k])
    for sample in ['latent','sampled']:
        rates=expit(sim)
        if sample=='sampled':
            # Nested counts, common sample plus any difference in base.
            size=n.astype(int)
            common=size.min(1)
            a,b=rates[:,:,0],rates[:,:,1]
            u=rng.binomial(common,a)
            v=rng.binomial(u,np.minimum(b/np.maximum(a,1e-12),1))
            v+=rng.binomial(common-u,np.maximum(b-a,0)/np.maximum(1-a,1e-12))
            rates[:,:,0]=(u+rng.binomial(size[:,0]-common,a))/size[:,0]
            rates[:,:,1]=(v+rng.binomial(size[:,1]-common,b))/size[:,1]
        else:
            # Invert half-count adjustment for the fitted latent probabilities.
            rates=np.clip((rates*(n+1)-.5)/n,0,1)
        slopes=fit(rates,n,idx,years)
        order=(np.diff(slopes,axis=1)>0).all(1)
        spread=slopes[:,4]-slopes[:,0]
        wide=spread>=target[4]-target[0]
        output.append(dict(model=model,sample=sample,draws=B,ordered=order.mean(),wide=wide.mean(),both=(order&wide).mean(),q5=(slopes[:,4]>=target[4]).mean(),mean_spread=spread.mean(),**{f'Q{i+1}':v for i,v in enumerate(slopes.mean(0))}))
f=pd.DataFrame(output)
f.to_csv('calibrated_mc.csv',index=False)
print(f.round(4).to_string(index=False))
