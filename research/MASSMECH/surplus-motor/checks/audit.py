"""Additional paired Monte Carlo checks. Run in checks/."""
import replay as r
import numpy as np
import pandas as pd
from scipy.stats import binomtest
out=[]
def record(test,scenario,metric,x):
    v=x.astype(float)
    a=v.mean()
    se=v.std(ddof=1)/np.sqrt(len(v))
    if x.dtype==bool:
        lo,hi=binomtest(int(v.sum()),len(v)).proportion_ci()
    else:lo,hi=a-1.96*se,a+1.96*se
    out.append([test,scenario,metric,len(v),a,se,lo,hi])
def run(label):
    ids=np.arange(r.C)
    fits=np.stack([r.fit(r.setup(t),ids)[1:].reshape(-1,r.R) for t in (False,True)])
    for j,s in enumerate(r.scenarios):
        f=fits[:,j]
        hits=abs(f)>1 if j==0 or j>=5 else f>1
        for name,v in zip(['base','trend'],hits):record(label,s,name,v)
        record(label,s,'base-trend',hits[0].astype(float)-hits[1])
        if j>=4:
            z=r.fit(r.setup(oracle=j),ids)[1:].reshape(-1,r.R)[j]
            record(label,s,'matched',z>1)
    return fits
first=run('original')
assert np.allclose((first[0,1:]>1).mean(1),[.515,1,1,.95,0,0])
r.R=10000
r.W=np.random.default_rng(291231).choice([-1.,1.],(r.C,r.R))
more=run('additional')
np.savez_compressed('paired-check.npz',first=first,more=more)
a=np.load('macro_draws.npz')
p=a['p']
for j,k in enumerate(a['targets']):
    def reject(v):
        o=v.argsort(0)
        return np.take_along_axis(np.logical_and.accumulate(np.take_along_axis(v,o,0)<=.05/np.arange(16,0,-1)[:,None],0),o.argsort(0),0)
    if j==0:
        record('A3',str(k),'any',reject(p[:,0]).any(0))
        continue
    individual=(p[:,j]<.05)&(a['z'][:,j]>0)
    h=[]
    for i in range(16):
        v=p[:,0].copy()
        v[i]=p[i,j]
        h.append(reject(v)[i] & (a['z'][i,j]>0))
    for key,v in [('individual',individual),('single',np.array(h)),('change',individual.astype(float)-h)]:
        record('A3',str(k),key,v.mean(0))
df=pd.DataFrame(out,columns=['run','scenario','metric','panels','mean','mcse','lo','hi'])
df.to_csv('paired.csv',index=False)
print(df.query('run=="additional" or (run=="A3" and scenario=="0.1")').round(4).to_string(index=False))
