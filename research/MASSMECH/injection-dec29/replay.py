"""Country sufficient statistics for wild sign replays. Run from this directory."""
import numpy as np
import pandas as pd
from scipy.stats import t
from pathlib import Path
import sys
m=np.load('groups.npz')
M=m['masks']
C=M.shape[2]
R=200
rng=np.random.default_rng(291229)
W=rng.choice([-1.,1.],(C,R))
d=pd.read_csv('panel.csv')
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
def emit(rows,label,scenario,metric,values):
    rows.append(dict(model=label,scenario=scenario,metric=metric,mean=values.mean(),mcse=values.std(ddof=1)/np.sqrt(R),draws=R))
def transport():
    info=setup(transport=True)
    counts=np.zeros((2,len(scenarios),R),int)
    valid=0
    for r in range(13800):
        p=np.random.default_rng(90210+r).permutation(C)
        for ids in np.array_split(p,6):
            z=fit(info,ids)
            if z is None:continue
            z=z[1:].reshape(-1,R)
            counts[0]+=z>1
            counts[1]+=z< -1
            valid+=1
    rows=[]
    for j,s in enumerate(scenarios):
        for a,metric in enumerate(['positive','negative']):
            emit(rows,'six_groups',s,metric,counts[a,j]/valid)
    pd.DataFrame(rows).assign(valid_groups=valid).to_csv('transport.csv',index=False)
def grouping():
    info=[setup(),setup(True)]
    allids=np.arange(C)
    pooled=np.array([fit(x,allids) for x in info])
    rows=[]
    for j,s in enumerate(scenarios):
        for it,label in enumerate(['pooled','pooled_trend']):
            z=pooled[it,1:].reshape(-1,R)[j]
            for metric,vv in [('positive',z>1),('either',abs(z)>1)]:
                emit(rows,label,s,metric,vv)
        if j>=4:
            z=fit(setup(oracle=j),allids)[1:].reshape(-1,R)[j]
            emit(rows,'known_exposure',s,'positive',z>1)
    pd.DataFrame(rows).to_csv('pooled.csv',index=False)
    f=m['family'];starts=np.cumsum(np.r_[0,m['counts'][:-1]])
    fam=np.array([f==v for v in np.unique(f)])
    scores=[]
    for r,mask in enumerate(M):
        cells=np.full((3,len(mask),pooled.shape[1]),np.nan)
        for j,row in enumerate(mask):
            ids=np.flatnonzero(row)
            for i in range(2):
                z=fit(info[i],ids)
                if z is not None:cells[i,j]=z*np.sign(pooled[i])>1
        cells[2]=cells[0]*cells[1]
        with np.errstate(invalid='ignore'):
            a=np.add.reduceat(np.nan_to_num(cells),starts,axis=1)/np.add.reduceat(np.isfinite(cells).astype(float),starts,axis=1)
            scores.append(np.nanmean(np.stack([np.nanmean(a[:,v],1) for v in fam]),0))
        if r%50==0:print(r,flush=True)
    scores=np.array(scores)
    np.savez_compressed('scores.npz',scores=scores,pooled=pooled)
    summarize(scores)
def summarize(scores):
    ar=pd.read_csv('archive.csv')
    rows=[];checks=[]
    for i,label in enumerate(['country','trend','same_group']):
        sub=ar[ar.trend==(i%2)]
        link=(sub.x=='sec')&(sub.y=='gdppc_log')
        field='both_emp_p_up' if i==2 else 'emp_p_up'
        other=sub.loc[~link,field].values
        p=(1+(scores[1:,i]>=scores[0,i]).sum(0))/401
        pv=np.column_stack([p,np.broadcast_to(other,(len(p),271))])
        order=np.sort(pv,axis=1)
        thr=np.max(np.where(order<=.05*np.arange(1,273)/272,order,0),axis=1)
        obs=sub[link].iloc[0]
        baseline=obs['both_real' if i==2 else 'real_share']
        checks.append(dict(screen=label,observed_share=scores[0,i,0],archive_share=baseline,observed_p=p[0],archive_p=obs[field]))
        for metric,vv in [('real_share',scores[0,i]),('random_share',scores[1:,i].mean(0)),('nominal',p<=.05),('BH',p<=thr)]:
            for s,v in zip(scenarios,vv[1:].reshape(-1,R)):emit(rows,label,s,metric,v)
    print(checks)
    pd.DataFrame(checks).to_csv('validation.csv',index=False)
    pd.DataFrame(rows).to_csv('grouping.csv',index=False)
if __name__=='__main__':
    if sys.argv[1]=='transport':transport()
    elif sys.argv[1]=='group':grouping()
    else:summarize(np.load('scores.npz')['scores'])
