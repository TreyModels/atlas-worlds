"""Country sufficient statistics for wild sign replays. Run from this directory."""
import numpy as np
import pandas as pd
from scipy.stats import t
from pathlib import Path
import sys
C=217
R=10000
rng=np.random.default_rng(291231)
W=rng.choice([-1.,1.],(C,R))
d=pd.read_csv('data/panel.csv')
ix=d.country.to_numpy()
N=np.bincount(ix,minlength=C)
scenarios=['zero','2pct','5pct','10pct','delayed','regional','income']
def center(x):
    return x-(np.bincount(ix,x,minlength=C)/np.maximum(1,N))[ix]
year=center(d.year.to_numpy(float))
den=np.bincount(ix,year**2,minlength=C)
def project(x,tr=False):
    v=center(x)
    if tr:v-=year*(np.bincount(ix,year*v,minlength=C)/np.maximum(1,den))[ix]
    return v
dec=pd.get_dummies(d.year//10,dtype=float).values
X=np.column_stack([d.x,d.inc,d.urban,dec])
Z=np.column_stack([center(z) for z in X.T])
Y=center(d.y.values)
beta=np.linalg.lstsq(Z,Y,rcond=None)[0]
eps=Y-Z@beta
nuis=Z[:,1:]@beta[1:]
lag=d.lag-d.groupby('country').lag.transform('mean')
reg=d.region.map({'Asia':1,'Africa':-1}).fillna(0).values
inc=d.groupby('country').inc.mean()
low=np.where(inc.loc[ix].values<inc.median(),1,-1)
v=Z[:,0]
k=np.log(1.10)/10
sigs=np.column_stack([0*v,v*np.log(1.02)/10,v*np.log(1.05)/10,v*k,
                      lag.fillna(0).values*k,reg*v*k,low*v*k])
crit=t.ppf(.975,np.maximum(1,np.arange(C+1)-1))
def setup(tr=False,transport=False,oracle=None):
    x=X[:,:3] if transport else X
    if oracle is not None:x=np.column_stack([sigs[:,oracle]/k,x])
    x=np.column_stack([project(z,tr) for z in x.T])
    scale=np.maximum(np.linalg.norm(x,axis=0),1e-10)
    x=x/scale
    # B columns: observed, nuisance, innovations, then the seven injections
    b=np.column_stack([project(z,tr) for z in np.column_stack([Y,nuis,eps,sigs]).T])
    a=np.zeros((C,x.shape[1],x.shape[1]))
    h=np.zeros((C,x.shape[1],b.shape[1]))
    for c in np.where(N>0)[0]:
        f=x[ix==c]
        a[c]=f.T@f
        h[c]=f.T@b[ix==c]
    return a,h,scale[0],tr,transport
def fit(info,ids,raw=False):
    A,H,scale,tr,trans=info
    ids=ids[N[ids]>=(4 if tr else 1)]
    g=len(ids)
    n=N[ids].sum()
    if n<(60 if trans else 150) or g<(8 if trans else 10):return None
    a=A[ids]; h=H[ids]
    vals,u=np.linalg.eigh(a.sum(0))
    keep=vals>vals[-1]*1e-12
    inv=(u[:,keep]/vals[keep])@u[:,keep].T
    df=n-g*(1+int(tr))-keep.sum()
    if df<=0 or inv[0,0]<=0:return None
    adj=1 if trans else np.sqrt(g/(g-1)*(n-1)/df)
    # influence scores per country for the observed panel and each signal
    B=inv@h.sum(0)
    w=inv[0]
    ha=(w@a)
    sh=w@h-ha@B
    b=B[0,0]
    se=adj*np.linalg.norm(sh[:,0])
    if raw:return b/scale,se/scale
    # noise and nuisance, shared across all scenarios
    ww=W[ids]
    noise=inv@(h[:,:,2].T@ww)
    score=(w@h[:,:,2].T)[:,None]*ww-ha@noise+sh[:,1,None]
    s=sh[:,3:]
    bsim=noise[0,None,:]+B[0,1]+B[0,3:,None]
    var=(score*score).sum(0)[None,:]+2*s.T@score+(s*s).sum(0)[:,None]
    tsim=bsim/(adj*np.sqrt(np.maximum(var,1e-30)))
    cutoff=1.96 if trans else crit[g]
    return np.r_[b/se,tsim.ravel()]/cutoff
