"""Exploratory null recovery. Fixed dates, first survey, shared survey draws.
No competition. Common country-interval logit or point shifts, with optional
independent or shared quintile shocks. Compare the observed ordered slopes,
Q5-Q1 spread and Q5 slope; also count ordering anywhere across four pairs.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit,logit
import hashlib
source=Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='0743ca6887a7f4e2e70cb199b4e389e170257817bdca6635cd71c099b6e61798'
codes={'primary':'comp_prim_1524','lower':'comp_lowsec_1524','upper':'comp_upsec_2029','two':'comp_higher_2yrs_2529','four':'comp_higher_4yrs_2529'}
d=pd.read_csv(source,encoding='latin1',usecols=['survey','iso_code','year','wealth','category']+[v+s for v in codes.values() for s in ['_m','_no']],low_memory=False)
d=d.query("category=='Wealth' and survey=='DHS'").copy()
d['q']=d.wealth.str[-1].astype(int)
d=d.set_index(['iso_code','year','q'])
w=pd.read_csv('next_windows.csv').query("survey=='DHS'")
observed=pd.read_csv('odds_results.csv').query("mode=='half' and exposure=='odds' and spec=='adjusted'")
B=20000
rng=np.random.default_rng(20261230)
results=[]
def fit(p,n,idx,years):
    # p: draws x date x level x fifth
    z=logit((p*n+.5)/(n+1))
    a,b,c=idx.T
    dt1=(years[b]-years[a])[:,None]
    dt2=(years[c]-years[b])[:,None]
    first=(z[:,b]-z[:,a])/dt1[:,:,None]
    second=(z[:,c]-z[:,b])/dt2[:,:,None]
    x=first[:,:,0,:3].mean(2)-first[:,:,0,4]
    y=second[:,:,1]-first[:,:,1]
    controls=np.stack([np.ones_like(x),p[:,a,0,:3].mean(2)*10,p[:,a,0,4]*10,p[:,a,1,4]*10,np.broadcast_to(years[a]-2000,x.shape),np.broadcast_to(dt1[:,0],x.shape),np.broadcast_to(dt2[:,0],x.shape)],axis=2)
    # Residualize exposure against the same starting values and dates.
    q=np.linalg.qr(controls,mode='reduced')[0]
    residual=x-(q@(q.transpose(0,2,1)@x[:,:,None]))[:,:,0]
    return (residual[:,None,:]@y)[:,0,:]/(residual**2).sum(1)[:,None]
for pair,g in w.groupby('pair'):
    keys=sorted(set((row.iso,yr) for row in g.itertuples() for yr in [row.year_pre,row.year_post,row.end_post]))
    years=np.array([yr for iso,yr in keys])
    idx=np.array([[keys.index((row.iso,yr)) for yr in [row.year_pre,row.year_post,row.end_post]] for row in g.itertuples()])
    raw=np.array([[[d.loc[(iso,yr,q),[codes[level]+'_m',codes[level]+'_no']].values.astype(float) for q in range(1,6)] for level in pair.split('-')] for iso,yr in keys])
    p,n=raw[...,0],raw[...,1]
    target=observed[observed.pair==pair].sort_values('q').slope.values
    assert np.allclose(fit(p[None],n,idx,years)[0],target)
    edges=sorted(set((i,j) for a,b,c in idx for i,j in [(a,b),(b,c)]))
    assert len(set(j for i,j in edges))==len(edges)
    # Estimate typical dispersion around common log-odds growth independently
    # by stage; preserve the observed stage-specific mean change in each interval.
    z=logit((p*n+.5)/(n+1))
    diffs=np.array([z[j]-z[i] for i,j in edges])
    sd=np.std(diffs-diffs.mean(2,keepdims=True),axis=(0,2))
    draws=rng.normal(size=(B,len(edges),2,5))
    for mode in ['common_odds','common_points','independent','shared','shared_no_sampling']:
        sim=np.broadcast_to(p,(B,)+p.shape).copy()
        for k,(i,j) in enumerate(edges):
            if mode=='common_points':
                sim[:,j]=np.clip(sim[:,i]+(p[j]-p[i]).mean(1)[:,None],0,1)
            else:
                delta=diffs[k].mean(1)[:,None]
                if mode.startswith('shared'):
                    shock=(draws[:,k]+draws[:,k,:1])/np.sqrt(2)
                    shock[:,0]=draws[:,k,0]
                elif mode=='independent':shock=draws[:,k]
                else:shock=0
                sim[:,j]=expit(logit(sim[:,i].clip(.0001,.9999))+delta+shock*sd[:,None])
        if mode!='shared_no_sampling':
            # Approximate nested samples using common uniforms via multinomial
            # for the same-age primary/lower comparison; other ages separate.
            count=np.rint(n).astype(int)
            sampled=rng.binomial(count,sim)/count
            if pair=='primary-lower':
                # Different observed bases: pair the common part, leave surplus independent.
                common=count.min(1)
                low=sim[:,:,0]
                high=sim[:,:,1]
                u=rng.binomial(common,low)
                v=rng.binomial(u,np.minimum(high/np.maximum(low,1e-12),1))
                v+=rng.binomial(common-u,np.maximum(high-low,0)/np.maximum(1-low,1e-12))
                sampled[:,:,0]=(u+rng.binomial(count[:,0]-common,low))/count[:,0]
                sampled[:,:,1]=(v+rng.binomial(count[:,1]-common,high))/count[:,1]
            sim=sampled
        slopes=fit(sim,n,idx,years)
        order=(np.diff(slopes,axis=1)>0).all(1)
        spread=slopes[:,4]-slopes[:,0]
        wide=spread>=target[4]-target[0]
        results.append(dict(pair=pair,scenario=mode,draws=B,ordered=order.mean(),wide=wide.mean(),both=(order&wide).mean(),q5_at_least=(slopes[:,4]>=target[4]).mean(),mean_spread=spread.mean(),observed_spread=target[4]-target[0],**{f'Q{i+1}':x for i,x in enumerate(slopes.mean(0))}))
f=pd.DataFrame(results)
f.to_csv('odds_mc.csv',index=False)
print(f.round(3).to_string(index=False))
