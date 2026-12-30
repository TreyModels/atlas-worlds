"""Fixed employer rules, changing composition. Simulate counterfactual
selection among old-level holders, conditional on observed shares. Randomize
selection parameters by country; integrate the four outcome types exactly.
"""
import numpy as np
import pandas as pd
from scipy.special import expit
from local_fit import p,fit
from pathlib import Path
rng=np.random.default_rng(20261230)
B=3000
a=pd.read_csv('age_windows.csv')
panel=pd.read_csv('age_panel.csv')
keys=['iso','source','year','age']
out=[]
for age in ['YGE15','Y25-54']:
 for k in [1,2,3]:
    g=a.query("age==@age and level==@k and metric=='paid'").copy()
    g=g.merge(panel[keys+['known',f'emprate{k}']],on=keys)
    g=g.merge(panel[keys+['known']].assign(year=lambda d:d.year-3),on=keys,suffixes=('','_e'))
    g=g.merge(p[['iso','source','year',f'real_{k}']],on=keys[:3],how='left')
    g=g.merge(p[['iso','source','year',f'real_{k}']].assign(year=lambda d:d.year-3),on=keys[:3],how='left',suffixes=('','_end'))
    g=g[(g[f'emprate{k}']>=g.y0-.05)&g[f'emprate{k}'].between(0,100)&(g.y0>0)].copy()
    g=g[(g.dx.abs()<=10)&(g.iso!='GEO')].copy()
    g['old']=g.pop0/g.known
    g['old_end']=g.pop1/g.known_e
    g['shrink']=np.maximum(0,1-g.old_end/g.old)
    g['replacement']=np.maximum(0,g.dx/100/g.old)
    ids,cs=pd.factorize(g.iso)
    paid=g.y0.values/100
    anyjob=g[f'emprate{k}'].values/100
    shares=np.stack([1-anyjob,np.maximum(anyjob-paid,0),paid/2,paid/2],axis=1)
    shares/=shares.sum(1,keepdims=True)
    # Conditional earnings distribution: two equally sized employee types,
    # with fixed wages 0.5 and 1.5 times the baseline mean.
    def slope_weights(y0,mask):
        x=g[mask]
        X=np.column_stack([np.ones(len(x)),x.dx/10,x.year-2010,x.x0,y0[mask]])
        w=1/x.groupby('iso').iso.transform('size').values
        inv=np.linalg.pinv(X*np.sqrt(w[:,None]))*np.sqrt(w)
        return inv[1]
    met={'paid':g.y0.values,'emp':anyjob*100,'real':g[f'real_{k}'].values*100,'expected':100*(g[f'real_{k}'].values+np.log(paid))}
    masks={m:np.isfinite(v) for m,v in met.items()}
    for m in ['real','expected']:masks[m]&=g[f'real_{k}_end'].notna().values
    weights={m:slope_weights(v,masks[m]) for m,v in met.items()}
    # Ratios describe the odds of continuing for people with different
    # counterfactual outcomes at the old level, not the effect of schooling.
    for flow in ['shrink','replacement']:
        exit_rate=g[flow].clip(0,.95).values
        for strength in ['moderate','strong']:
            if strength=='random':logor=np.zeros((B,len(cs)))
            else:
                limits={'moderate':(1.25,2),'strong':(2,4),'reverse':(.5,.8)}[strength]
                logor=rng.uniform(*np.log(limits),size=(B,len(cs)))
            # Other workers have an intermediate selection score. Paid
            # employees with higher potential wages are more likely to continue.
            r=logor[:,ids]
            scores=r[:,:,None]*np.array([0,.5,.75,1.25])
            # Solve for the intercept that matches the observed mass moving.
            low=np.full(r.shape,-40.)
            high=np.full(r.shape,40.)
            for _ in range(21):
                mid=(low+high)/2
                removed=(expit(mid[:,:,None]+scores)*shares).sum(-1)
                low=np.where(removed<exit_rate,mid,low)
                high=np.where(removed<exit_rate,high,mid)
            stay=shares*(1-expit(((low+high)/2)[:,:,None]+scores))
            stay/=stay.sum(-1,keepdims=True)
            new_paid=stay[:,:,2:].sum(-1)
            new_emp=1-stay[:,:,0]
            new_value=stay[:,:,2]*.5+stay[:,:,3]*1.5
            dy={'paid':100*(new_paid-paid),'emp':100*(new_emp-anyjob),'real':100*np.log(new_value/new_paid),'expected':100*np.log(new_value/paid)}
            for m,delta in dy.items():
                b=delta[:,masks[m]]@weights[m]/10
                y0=met[m]
                if m=='paid':actual=g.y1.values-y0
                elif m=='real':actual=g[f'real_{k}_end'].values*100-y0
                elif m=='expected':actual=100*(g[f'real_{k}_end'].values+np.log(g.y1.values/100))-y0
                else:
                    # Same dates, same matched sample for any employment.
                    end=panel[keys+[f'emprate{k}']].assign(year=lambda z:z.year-3)
                    actual=g[keys].merge(end,on=keys,how='left')[f'emprate{k}'].values-y0
                ok=masks[m]&np.isfinite(actual)
                if not np.all(ok==masks[m]):
                    b=delta[:,ok]@slope_weights(y0,ok)/10
                observed=actual[ok]@slope_weights(y0,ok)/10
                out.append(dict(age=age,level=k,flow=flow,selection=strength,metric=m,n=ok.sum(),countries=g.loc[ok,'iso'].nunique(),observed=observed,mean=b.mean(),p05=np.quantile(b,.05),p95=np.quantile(b,.95),frequency=(b<=observed).mean(),median_exit=np.median(exit_rate),positive_exit=(exit_rate>0).mean()))
            print(age,k,flow,strength,flush=True)
            pd.DataFrame(out).to_csv('selection_sensitivity.csv',index=False)
