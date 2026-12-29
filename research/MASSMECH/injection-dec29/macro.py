"""Wild sign panels for Table A3. Country-specific innovations are paired across outcomes."""
import numpy as np
import pandas as pd
from scipy.stats import t
R=2000
a=pd.read_csv('../diagnostics-dec29/windows.csv.gz').query("key!='pipeline'")
ref=pd.read_csv('../diagnostics-dec29/precision.csv').set_index('series')
codes=sorted(a.code.unique())
W=pd.DataFrame(np.random.default_rng(291229).choice([-1.,1.],(len(codes),R)),index=codes)
levels=[0,.05,.10,.20,.30]
def sim(d,name):
    d=d[d.groupby('code').code.transform('size')>=2].sort_values('code')
    g=d.code.nunique()
    n=len(d)
    X=np.column_stack([d.s1-d.s0,d.s0,d.e0,d.e1-d.e0,np.ones(n),pd.get_dummies(d[['code','year']].astype(str),drop_first=True,dtype=float)])
    y=(d.e2-d.e1).values
    P=np.linalg.pinv(X)
    b=P@y
    assert abs(b[0]-ref.loc[name+'_se','slope'])<1e-7
    u=y-X@b
    r=np.sqrt(ref.loc[name+'_se','xx'])
    assert abs(r*np.linalg.norm(P[0])-1)<1e-6
    factors=np.array(levels)/np.sqrt(1-np.array(levels)**2)*np.linalg.norm(u)/r
    scale=np.sqrt(g/(g-1)*(n-1)/(n-np.linalg.matrix_rank(X)))
    starts=np.flatnonzero(~d.code.duplicated())
    signs=W.loc[d.code.unique()].values
    # FWL: fitted nuisance lies inside the design. Treat the school signal as a slope shift.
    coef=np.add.reduceat(P*u,starts,axis=1)@signs
    score=np.add.reduceat(P[0]*u,starts)[:,None]*signs-np.add.reduceat(P[0,:,None]*X,starts,axis=0)@coef
    se=scale*np.linalg.norm(score,axis=0)
    # Check first draw against direct OLS.
    e=u*W.loc[d.code,0].values
    assert np.allclose(coef[:,0],P@e)
    assert np.allclose(se[0],scale*np.linalg.norm(np.add.reduceat(P[0]*(e-X@(P@e)),starts)))
    z=(coef[0]+factors[:,None])/se
    return z,2*t.sf(abs(z),g-1),factors
def holm(p):
    order=np.argsort(p,axis=0)
    ok=np.take_along_axis(p,order,axis=0)<=.05/np.arange(len(p),0,-1)[:,None]
    return np.take_along_axis(np.logical_and.accumulate(ok,axis=0),order.argsort(axis=0),axis=0)
names=[];out=[]
for key,d in a.groupby('key'):
    names.append(key);out.append(sim(d,key))
z,p,factors=[np.stack(x) for x in zip(*out)]
res=[]
for k,target in enumerate(levels):
    joint=holm(p[:,k])
    for i,name in enumerate(names):
        single=p[:,0].copy()
        single[i]=p[i,k]
        for method,passed in [('individual',p[i,k]<.05),('Holm_all',joint[i]),('Holm_one',holm(single)[i])]:
            success=passed if k==0 else passed&(z[i,k]>0)
            res.append(dict(series=name,target=target,slope=factors[i,k],method=method,count=success.sum(),
                            fraction=success.mean(),mcse=success.std(ddof=1)/np.sqrt(R)))
pd.DataFrame(res).to_csv('macro.csv',index=False)
np.savez_compressed('macro_draws.npz',z=z,p=p,series=names,targets=levels)
print('null family rate',holm(p[:,0]).any(0).mean())
print(pd.DataFrame(res).groupby(['target','method']).fraction.agg(['mean','min','max']))
