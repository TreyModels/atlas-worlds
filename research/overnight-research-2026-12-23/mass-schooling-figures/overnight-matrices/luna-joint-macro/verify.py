"""Independently reconstruct the reported adjacent schooling-first slope for each pair."""
import numpy as np
import pandas as pd
from pathlib import Path
here=Path(__file__).resolve().parent
results=pd.read_csv(here/'results.csv')
for r in results.query("sample=='reported' and direction=='school_first' and gap==0").itertuples():
    d=np.load(here/f'{r.stage}-{r.economic}/joint_paths.npz')
    value=d['values'][:,:,:,0].astype(float);obs=d['reported']
    c,k=np.where(np.logical_and.reduce([obs[:,a:a+15].all(2) for a in (5,10,20)]))
    k+=5
    v=value[c,k];w=value[c,k+5];h=value[c,k+15]
    f=pd.DataFrame(dict(c=c,k=k,x=w[:,0]-v[:,0],y=h[:,1]-w[:,1],s0=v[:,0],e0=v[:,1],prior=w[:,1]-v[:,1]))
    while True:
        f0=f[(f.groupby('c').k.transform('size')>1)&(f.groupby('k').c.transform('size')>1)]
        if len(f0)==len(f):break
        f=f0
    assert len(f)==r.windows and f.c.nunique()==r.systems
    X=np.column_stack([f[['x','s0','e0','prior']],pd.get_dummies(f[['c','k']].astype(str),dtype=float)])
    assert abs(np.linalg.lstsq(X,f.y,rcond=None)[0][0]-r.slope)<1e-5
assert results.p.notna().all() and results.with_economic_imputation.eq(0).all()
