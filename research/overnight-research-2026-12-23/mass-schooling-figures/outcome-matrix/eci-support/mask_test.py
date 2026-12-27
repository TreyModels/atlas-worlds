"""Transfer 24 low-income observation calendars to the 24 original systems."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
here=Path(__file__).resolve().parent
audit=here.parents[1]/'observed-audit'
sys.path.insert(0,str(audit))
from impute import observations,posterior,draw_paths,YEARS
rng=np.random.default_rng(271828)
a=np.load(audit/'draws/CR.3-eci_sitc.npz')
observed=pd.DataFrame(np.where(a['reported'],a['values'][:,:,0],np.nan),index=a['codes'],columns=YEARS)
raw=Path.home()/'massification_package/massification-2026-11-20/09_relations/raw/eci_growth_proj_rankings.csv'
e=pd.read_csv(raw).query('in_rankings==True').pivot(index='country_iso3_code',columns='year',values='eci_sitc')
v=e.reindex(index=observed.index,columns=YEARS).to_numpy()
e.attrs.update(mean=np.nanmean(v),sd=np.nanstd(v))
w=pd.read_csv(here/'windows.csv')
orig=w[w.membership=='reported']
ids=sorted(orig.code.unique())
donors=sorted(w[(w.membership=='additional system')&(w.income=='L')].code.unique())
assert len(ids)==len(donors)==24
# All target countries excluded from population parameter fitting.
fit=posterior(observations(observed.drop(index=ids),e))
truth=observed.loc[ids].to_numpy()
econ=e.reindex(index=ids,columns=YEARS).to_numpy()
ii=np.array([ids.index(c) for c in orig.code]);tt=orig.start.to_numpy()-1990
def correlate(sel,paths):
    i,t=ii[sel],tt[sel]
    D=pd.get_dummies(pd.DataFrame({'system':i,'start':t}).astype(str),dtype=float).to_numpy()
    u,s,_=np.linalg.svd(D,full_matrices=False);q=u[:,s>1e-8]
    result=[]
    for j,k in [(15,0),(0,15)]:
        y=paths[i,t+j+5]-paths[i,t+j];x=econ[i,t+k+5]-econ[i,t+k]
        x=x-q@(q.T@x);y-=q@(q.T@y)
        result.append(np.tanh(np.arctanh((x@y)/(np.linalg.norm(x)*np.linalg.norm(y,axis=0))).mean()))
    return result
rows=[]
for rep in range(200):
    mask=observed.loc[rng.permutation(donors)].notna().to_numpy() & np.isfinite(truth)
    data=observations(pd.DataFrame(np.where(mask,truth,np.nan),index=ids,columns=YEARS),e)
    simulated=draw_paths(fit,data,rng)
    paths=np.full((24,len(YEARS),100),np.nan)
    for i,c in enumerate(ids):
        if c not in simulated:continue
        ix=np.flatnonzero(mask[i])
        for l,r in zip(ix,ix[1:]):
            if r-l<=10:paths[i,l:r+1]=simulated[c][:,l:r+1].T
    sel=np.logical_and.reduce([np.isfinite(paths[ii,tt+k,0]) for k in (0,5,15,20)])
    while sel.any():
        keep=sel & (np.bincount(ii[sel],minlength=24)[ii]>=2) & (np.bincount(tt[sel],minlength=len(YEARS))[tt]>=2)
        if np.array_equal(sel,keep):break
        sel=keep
    G=len(np.unique(ii[sel]));n=int(sel.sum())
    row=dict(rep=rep,systems=G,windows=n)
    if G>=10 and n>G+len(np.unique(tt[sel]))+2:
        real=correlate(sel,truth[:,:,None]);recon=correlate(sel,paths)
        for j,direction in enumerate(['eci_first','school_first']):
            row['truth_'+direction]=real[j];row['mi_'+direction]=recon[j]
            row['bias_'+direction]=recon[j]-real[j]
    rows.append(row)
pd.DataFrame(rows).to_csv(here/'mask_results.csv',index=False)
