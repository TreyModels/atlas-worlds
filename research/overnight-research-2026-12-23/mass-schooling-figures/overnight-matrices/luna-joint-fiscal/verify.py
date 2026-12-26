"""Check all source anchors, bounded gaps, support symmetry, pooling outputs and an observed coefficient."""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent
a=np.load(root/'joint_paths.npz');v=a['values'];obs=a['reported'];years=a['years']
original=np.load(root.parents[1]/'observed-audit/draws/CR.3-chart.npz')
with ZipFile(Path.home()/'overnight-research-local/global-goals-dec26/GC.TAX.TOTL.GD.ZS.zip') as z:
    taxes=pd.read_csv(z.open(next(n for n in z.namelist() if n.startswith('API_'))),skiprows=4).set_index('Country Code')
for i,c in enumerate(a['codes']):
    oi=list(original['codes']).index(c)
    obs_s=original['reported'][oi]
    assert np.array_equal(obs[i,:,0],obs_s)
    assert np.allclose(v[i,obs_s,0,:],original['values'][oi,obs_s,0,None])
    tax=taxes.loc[c,years.astype(str)].to_numpy(float)
    ok=np.isfinite(tax)&(tax>=0)&(tax<=100)
    assert np.array_equal(ok,obs[i,:,1])
    assert np.allclose(v[i,ok,1,:],tax[ok,None])
    for j in (0,1):
        valid=obs[i,:,j].copy()
        ids=np.flatnonzero(valid)
        for l,r in zip(ids[:-1],ids[1:]):
            if r-l<=10:valid[l:r+1]=True
        assert np.all(np.isfinite(v[i,:,j,:])==valid[:,None])
d=pd.read_csv(root/'results.csv')
assert len(d)==40
for _,g in d.groupby(['sample','gap','school_delta','tax_delta']):
    assert len(g)==2 and g.windows.nunique()==1 and g.systems.nunique()==1
# Independent dummy-variable OLS for the reported adjacent case.
records=[]
for i,c in enumerate(a['codes']):
    for k in range(5,20):
        if obs[i,[k,k+5,k+15]].all():
            s,t=v[i,[k,k+5,k+15],:,0].astype(float).T
            records.append(dict(c=c,k=k,x=s[1]-s[0],y=t[2]-t[1],s0=s[0],t0=t[0],tprior=t[1]-t[0]))
r=pd.DataFrame(records)
while True:
    clean=r[(r.groupby('c').k.transform('size')>1)&(r.groupby('k').c.transform('size')>1)]
    if len(clean)==len(r):break
    r=clean
X=np.column_stack([r[['x','s0','t0','tprior']],pd.get_dummies(r[['c','k']].astype(str),dtype=float)])
beta=np.linalg.lstsq(X,r.y,rcond=None)[0][0]
base=d.query("sample=='reported' and gap==0 and direction=='school_first'").iloc[0]
assert abs(beta-base.slope)<1e-6 and base.windows==len(r) and base.systems==r.c.nunique()
