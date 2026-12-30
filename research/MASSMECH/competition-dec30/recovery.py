"""Exploratory design recovery, conditional on observed DHS windows.
Wild country blocks preserve correlated shocks across quintiles and dates.
Normalize leverage-adjusted residuals using HC2. Inject effects on the
annual gain scale, or on log odds of completion with a 50% reference.
"""
import numpy as np
import pandas as pd
from scipy.stats import t
from scipy.special import logit, expit
rng=np.random.default_rng(20261230)
B=10000
w=pd.read_csv('next_windows.csv').query("survey=='DHS'")
q=pd.read_csv('quintile_windows.csv')
patterns={'null':[0]*5,'rich':[0,0,0,0,1],'middle':[0,1,1,0,0],'broad':[1]*5}
out=[]
for pair,g in w.groupby('pair'):
    keys=['iso','year_pre','year_post','end_post']
    y=g[keys].merge(q[q.pair==pair].pivot(index=keys,columns='group',values='accel').reset_index(),on=keys)[['Q1','Q2','Q3','Q4','Q5']].values
    X=np.column_stack([np.ones(len(g)),g[['catch_low_pre','bottom_low_pre','own_low_pre','own_high_pre','year_pre','duration_low_pre','duration_low_post']]])
    n,k=X.shape
    inv=np.linalg.pinv(X)
    fit=X@inv@y
    resid=(y-fit)/np.sqrt(1-np.diag(X@inv))[:,None]
    base=fit-X[:,1,None]*(inv@y)[1]
    ids,countries=pd.factorize(g.iso)
    m=len(countries)
    group=np.eye(m)[ids]
    signs=rng.choice([-1,1],size=(B,m))[:,ids]
    noise=signs[:,:,None]*resid
    dt=g.duration_low_post.values[:,None]
    start=g[keys].merge(q[q.pair==pair].pivot(index=keys,columns='group',values='own').reset_index(),on=keys)[['Q1','Q2','Q3','Q4','Q5']].values*10
    prior=y-g[keys].merge(q[q.pair==pair].pivot(index=keys,columns='group',values='gain').reset_index(),on=keys)[['Q1','Q2','Q3','Q4','Q5']].values
    baseline=np.clip((start+dt*(base+noise-prior))/100,.0001,.9999)
    for design in ['linear','bounded']:
        for label,pattern in patterns.items():
            for strength in ([0] if label=='null' else [.5,1]):
                shift=X[:,1,None]*np.array(pattern)*strength
                if design=='linear':
                    sim=base+noise+shift
                else:
                    final=expit(logit(baseline)+.04*dt*shift)
                    sim=(100*final-start)/dt+prior
                # Q5, mean of Q2 and Q3, and their paired contrast.
                middle=sim[:,:,1:3].mean(axis=2)
                obs=np.stack([sim[:,:,4],middle,sim[:,:,4]-middle],axis=2)
                beta=inv@obs
                residual=obs-X@beta
                scores=(group.T*inv[1])@residual
                se=np.sqrt((scores**2).sum(axis=1)*m/(m-1)*(n-1)/(n-k))
                stat=beta[:,1,:]/se
                critical=t.ppf(.975,m-1)
                rich=stat[:,0]>critical
                mid=stat[:,1]>critical
                contrast=stat[:,2]
                separate=(rich & (contrast>critical)) if label=='rich' else (mid & (contrast< -critical))
                out.append(dict(pair=pair,design=design,pattern=label,effect=strength,rich=rich.mean(),middle=mid.mean(),either=(rich|mid).mean(),distinguish=separate.mean(),contrast_any=(abs(contrast)>critical).mean(),rich_slope=beta[:,1,0].mean(),mid_slope=beta[:,1,1].mean()))
f=pd.DataFrame(out)
f.to_csv('recovery.csv',index=False)
print(f.query("pattern!='broad' and (effect!=.5 or pair=='lower-upper')").round(3).to_string(index=False))
