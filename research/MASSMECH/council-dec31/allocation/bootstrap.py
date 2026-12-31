"""Test the stability of the occupational association on shared histories."""
import numpy as np
import pandas as pd
from pathlib import Path

out=Path(__file__).resolve().parent
v=pd.read_csv(out/'histories.csv.gz').query("level==2 and split=='pair'")
ix=['iso','source','year']
rng=np.random.default_rng(717180)
draws=20000
rows,shared=[],[]
def resample(a,params,only):
    fields=['actual','fixed','residual','ratio','pair_residual']
    n=a.iso.nunique()
    if n<5:
        return
    if only:
        cols=['actual','fixed','residual']
    else:
        cols=fields
    x=np.column_stack([np.ones(len(a)),a.dx/10,a.year-2010,a.spread,a.initial])
    y=a[cols].to_numpy()
    # All country copies carry equal weight throughout the bootstrap.
    g=a.groupby('iso').indices
    xx=np.array([x[idx].T@x[idx]/len(idx) for idx in g.values()])
    xy=np.array([x[idx].T@y[idx]/len(idx) for idx in g.values()])
    draw=rng.multinomial(n,np.ones(n)/n,size=draws)
    a1=(draw@xx.reshape(n,-1)).reshape(draws,5,5)
    b1=(draw@xy.reshape(n,-1)).reshape(draws,5,-1)
    good=np.linalg.cond(a1)<1e11
    coef=np.linalg.solve(a1[good],b1[good])[:,1,:]
    actual=np.linalg.solve(xx.sum(axis=0),xy.sum(axis=0))[1]
    for j,k in enumerate(cols):
        l,h=np.quantile(coef[:,j],[.025,.975])
        rows.append(dict(**params,measure=k,systems=n,windows=len(a),draws=int(good.sum()),estimate=actual[j],
                         lo=l,hi=h,positive=(coef[:,j]>0).mean(),median=np.median(coef[:,j])))
for h in [3,5]:
    a=v.query("horizon==@h and type=='EMP_TEMP'").merge(pd.read_csv(out/f'audit-{h}.csv')[ix+['priority','endpoints','adjacent','ratio','pair_residual']],on=ix,validate='1:1')
    b=v.query("horizon==@h and type!='EMP_TEMP'")
    shared_ix=b.groupby(ix).type.nunique().eq(3)
    shared_ix=shared_ix[shared_ix].index
    common=a.set_index(ix).index.isin(shared_ix)
    for label,q in [('all',a),('stable',a[a.priority]),('step',a[a.endpoints]),('complete',a[a.adjacent]),('common',a[common])]:
        resample(q,dict(type='all',horizon=h,sample=label),False)
    for name,z in b.groupby('type'):
        y=z[z.set_index(ix).index.isin(shared_ix)].copy()
        resample(y,dict(type=name,horizon=h,sample='common'),True)
        shared.append(y)
    common_ages=a[a.prime_ok&a.prime_ok_e].copy()
    common_ages['lower_change']=common_ages.L34_lo_e-common_ages.L34_hi
    common_ages['upper_change']=common_ages.L34_hi_e-common_ages.L34_lo
    fields=['iso','year','source','lower_change','upper_change','actual','dx','prime_spread','prime_spread_e']
    common_ages[fields].to_csv(out/f'prime-{h}.csv',index=False)
    print(h,'prime support',len(common_ages),'intervals entirely negative',sum(common_ages.upper_change<0))
results=pd.DataFrame(rows)
results.to_csv(out/'bootstrap.csv',index=False)
print(results.query("type=='all' and measure in ['residual','pair_residual']").round(3).to_string(index=False))
s=pd.concat(shared)
a=v.query("type=='EMP_TEMP'").set_index(ix+['horizon']).sort_index()
for indicator in ['H0','H1','E0','E1','H','E','H0_e','E0_e','H1_e','E1_e','H_e','E_e']:
    x=s.pivot(index=ix+['horizon'],columns='type',values=indicator)
    assert np.allclose(x.formal+x.EMP_NIFL,a.loc[x.index,indicator])
print('Aligned formal and informal cells sum to the total.')
