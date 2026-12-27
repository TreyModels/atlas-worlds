"""Reproduce the 15-year matrix and change one sample restriction at a time."""
from pathlib import Path
import json
import sys
import subprocess
import numpy as np
import pandas as pd

here=Path(__file__).resolve().parent
a=np.load(here.parents[1]/'observed-audit/draws/CR.3-eci_sitc.npz')
years=a['years']
codes=a['codes']
school=a['values']
reported=a['reported']
bounded=reported.copy()
for mask in bounded:
    ix=np.flatnonzero(mask)
    for left,right in zip(ix,ix[1:]):
        if right-left<=10:mask[left:right+1]=True
source=Path.home()/'massification_package/massification-2026-11-20/09_relations/raw/eci_growth_proj_rankings.csv'
eci=pd.read_csv(source).query('in_rankings==True').pivot(index='country_iso3_code',columns='year',values='eci_sitc').reindex(index=codes,columns=years).to_numpy()
start=np.arange(len(years)-20)
def prune(mask):
    while True:
        keep=mask & (mask.sum(0)>=2) & (mask.sum(1)>=2)[:,None]
        if np.array_equal(mask,keep):return keep
        mask=keep
def eligible(valid):
    return prune(np.logical_and.reduce([(valid & np.isfinite(eci))[:,start+k] for k in (0,5,15,20)]))
old=eligible(reported)
allwin=eligible(bounded)
core=old.any(1)
base=prune(allwin & core[:,None])
added=allwin.any(1) & ~core
regions={r['id']:r['region']['value'] for r in json.load(open(sys.argv[1]))[1]}
book=pd.read_excel(sys.argv[2],sheet_name='Country Analytical History',header=None)
fy={str(v):j for j,v in enumerate(book.iloc[4])}
inc=book.iloc[6:].set_index(0)
ledger=[]
for i,t in zip(*np.where(allwin)):
    first=int(years[np.flatnonzero(allwin[i])[0]])
    group=inc.at[codes[i],fy[f'FY{first%100:02d}']] if codes[i] in inc.index else None
    ledger.append(dict(code=codes[i],start=years[t],end=years[t]+20,region=regions.get(codes[i],'Unclassified'),income=group if group in ('L','LM','UM','H') else 'Unclassified',membership='reported' if old[i,t] else 'new window in original system' if core[i] else 'additional system'))
ledger=pd.DataFrame(ledger)
ledger.to_csv(here/'windows.csv',index=False)
rows=[]
def fit(mask,label,mode='imputed'):
    i,t=np.where(prune(mask));n=len(i);countries,group=np.unique(i,return_inverse=True);G=len(countries)
    D=pd.get_dummies(pd.DataFrame({'c':i,'t':t}).astype(str),dtype=float).to_numpy()
    u,s,_=np.linalg.svd(D,full_matrices=False);Q=u[:,s>1e-8]
    for forward in (True,False):
        j,k=(15,0) if forward else (0,15)
        x=eci[i,t+k+5]-eci[i,t+k]
        y=school[i,t+j+5]-school[i,t+j]
        if mode=='reported':y=y[:,:1]
        x=x[:,None]-Q@(Q.T@x[:,None]);y-=Q@(Q.T@y)
        x/=np.linalg.norm(x);y/=np.linalg.norm(y,axis=0)
        r=(x*y).sum(0);z=np.arctanh(r)
        scores=np.add.reduceat((x*y-r*(x*x+y*y)/2)/(1-r*r),np.flatnonzero(np.r_[True,np.diff(group)!=0]),axis=0)
        U=(scores**2).sum(0).mean()*G/(G-1)*(n-1)/(n-Q.shape[1]-1)
        m=len(r);B=z.var(ddof=1)*(1+1/m) if m>1 else 0
        var=U+B;f=B/var
        df=G-1 if m==1 else 1/(f*f/(m-1)+1/((G-1)*G/(G+2)*(1-f)))
        rows.append(dict(sample=label,method=mode,early='ECI' if forward else 'completion',systems=G,windows=n,r=np.tanh(z.mean()),z=z.mean(),se=np.sqrt(var),df=df))
fit(old,'exact 24','reported')
fit(old,'exact 24')
fit(base,'24 all eligible years')
fit(old | (allwin & added[:,None]),'original windows plus 41 systems')
fit(allwin,'full 65')
fit(allwin & added[:,None],'41 additional only')
for field in ('region','income'):
    assignment=ledger.drop_duplicates('code').set_index('code')[field]
    for group in sorted(set(assignment[codes[added]])):
        subset=np.isin(codes,assignment[assignment==group].index) & added
        fit(base | (allwin & subset[:,None]),f'add {field}: {group}')
        fit(allwin & ~subset[:,None],f'omit added {field}: {group}')
out=here/'estimates.csv'
pd.DataFrame(rows).to_csv(out,index=False)
subprocess.run(['Rscript','-e','p<-commandArgs(TRUE)[1];d<-read.csv(p);d$lo<-tanh(d$z-qt(.975,d$df)*d$se);d$hi<-tanh(d$z+qt(.975,d$df)*d$se);write.csv(d,p,row.names=FALSE)',out],check=True)
ref=pd.read_csv(here.parent/'eci_only.csv').query('gap==10')
res=pd.DataFrame(rows)
for mode,sample in [('reported','exact 24'),('imputed','full 65')]:
    for early,key in [('ECI','eci_sitc'),('completion','CR.3')]:
        target=ref[(ref['sample']==mode)&(ref.early==key)&(ref.late.isin(['CR.3','eci_sitc']))].iloc[0]
        test=res.query('sample==@sample and method==@mode and early==@early').iloc[0]
        assert np.allclose(test[['systems','windows','r','se']].astype(float),target[['systems','windows','r','se']].astype(float))
