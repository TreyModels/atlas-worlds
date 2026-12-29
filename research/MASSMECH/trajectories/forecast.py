"""Sealed rolling-country forecasts. One CPU thread per process."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
from common import *
import sys,time
from scipy.spatial import cKDTree
from scipy.optimize import minimize
from scipy.special import softmax
M=20
MODELS=['base']+list(blocks)+['all']
def impute(a,y,known_country,n,rng):
    # Inputs are train followed by test. Draw among 10 closest other-system training observations.
    r=rng.random((len(a),M))
    u=np.empty((M+1,len(a),y.shape[1]))
    checks=[]
    for j in range(y.shape[1]):
        t=y[:,j];known=np.isfinite(t)
        donors=np.flatnonzero(known[:n])
        if len(np.unique(known_country[donors]))<2:
            u[:,:,j]=0
            checks.append((features[j],0,known[n:].sum(),0,0,0))
            continue
        med=np.median(t[donors]);u[:,:,j]=np.where(known,t,med)
        targets=np.flatnonzero((~known)|(np.arange(len(a))>=n))
        k=min(len(donors),10+np.bincount(known_country[donors]).max())
        hits=donors[cKDTree(a[donors]).query(a[targets],k=k)[1]]
        ok=known_country[hits]!=known_country[targets,None]
        avail=np.minimum(ok.sum(axis=1),10)
        assert min(avail)>0
        close=np.take_along_axis(hits,np.argsort(~ok,axis=1,kind='stable')[:,:10],axis=1)
        picked=np.take_along_axis(close,(r[targets]*avail[:,None]).astype(int),axis=1)
        assert np.all(known_country[picked]!=known_country[targets,None]) and picked.max()<n
        vals=t[picked]
        m=~known[targets]
        u[:M,targets[m],j]=vals[m].T
        measured=known[targets]&(targets>=n)
        truth=t[targets[measured]]
        checks.append((features[j],len(donors),known[n:].sum(),len(truth),np.abs(vals[measured].mean(1)-truth).sum(),np.abs(truth-med).sum()))
    return u,checks

def optimise(x,n,t,w):
    # Jointly optimise a sum of separable, ridge-regularised multinomial likelihoods.
    m,N,k=x.shape
    a=x[:,:n,:]
    # precondition with upper bound on class covariance, 1/2
    penalty=.03
    gram=(a.transpose(0,2,1)*w)@a*.5+np.diag([0]+[penalty]*(k-1))[None]
    inv=np.linalg.inv(np.linalg.cholesky(gram)).transpose(0,2,1).copy()
    y=t*w[:,None]
    def objective(v):
        b=inv@v.reshape(m,k,3)
        logits=a@b
        p=np.exp(logits)
        denom=p.sum(2)
        value=(np.log(denom)*w).sum()-(logits*y).sum()+.5*penalty*np.square(b[:,1:]).sum()
        grad=a.transpose(0,2,1)@((p/denom[:,:,None]-t)*w[:,None])
        grad[:,1:]+=penalty*b[:,1:]
        return value,(inv.transpose(0,2,1)@grad).ravel()
    sol=minimize(objective,np.zeros(m*k*3),jac=True,method='L-BFGS-B',
                 options={'maxiter':100,'gtol':1e-6,'ftol':1e-12})
    if not sol.success or np.abs(sol.jac).max()>4e-5:raise ValueError((sol.message,np.abs(sol.jac).max()))
    b=inv@sol.x.reshape(m,k,3)
    return softmax(x[:,n:,:]@b,axis=2),np.abs(sol.jac).max()
def fit(train,test,rng):
    assert set(train.code).isdisjoint(test.code)
    assert train.year.max()+3<test.year.min()
    q=pd.concat([train,test],ignore_index=True)
    n=len(train);codes=pd.factorize(q.code)[0]
    a=np.column_stack([q.log_income,q.ratio,q.ratio**2,q.previous,q.prior=='down',q.prior=='up',q.year]).astype(float)
    w=1/np.bincount(codes[:n])[codes[:n]]
    w=w/w.sum()
    def scale(z):
        mu=(z[:,:n].transpose(0,2,1)@w)[:,None,:]
        v=z-mu;sd=np.sqrt((v[:,:n]**2).transpose(0,2,1)@w)[:,None,:]
        return np.clip(v/np.where(sd>1.e-9,sd,1),-3,3)
    a=scale(a[None])[0]
    true=np.stack([train.outcome.eq(c).values for c in CATS],axis=1).astype(float)
    aux=q[['p_'+f for f in features]].to_numpy(float)
    u,checks=impute(a,aux,codes,n,rng)
    u=scale(u)
    Q=np.column_stack([np.ones(len(a)),a])
    p0=w@true
    hist={c:(w[train.prior.eq(c)]@true[train.prior.eq(c)])/w[train.prior.eq(c)].sum() if train.prior.eq(c).any() else p0 for c in CATS}
    res={'constant':np.tile(p0,(len(test),1)),'history':np.stack([hist[c] for c in test.prior])}
    norms=[]
    for name in MODELS:
        keys=blocks.get(name,features if name=='all' else [])
        ids=[features.index(f) for f in keys]
        if not ids: x=Q[None]
        else:x=np.concatenate((np.broadcast_to(Q,(M+1,*Q.shape)),u[:,:,ids]),axis=2)
        pred,g=optimise(x,n,true,w);norms.append(g)
        res[name]=pred[:M].mean(0)
        if ids:res['median_'+name]=pred[-1]
    return res,checks,max(norms)
def run(kind):
    start=time.time()
    q=windows(kind)
    allrows=[];cal=[];masks=[]
    for s in ST:
        z=q[q.stage.eq(s)]
        rng=np.random.default_rng(771992+ST.index(s))
        for year in range(2012,2022):
            for fold in range(5):
                tr=z[(z.fold!=fold)&(z.year+3<year)]
                te=z[(z.fold==fold)&(z.year==year)]
                ok=len(tr)>=40 and tr.code.nunique()>=12 and tr.outcome.nunique()==3 and len(te)>0
                if ok:
                    scores,checks,g=fit(tr,te,rng)
                    data=te[['code','stage','region','fold','year','prior','outcome','ratio','income','change','unflagged']].copy()
                    d={name+'_'+c:p[:,j] for name,p in scores.items() for j,c in enumerate(CATS)}
                    for name,cols in list(blocks.items())+[('all',features)]:
                        d['measured_'+name]=te[['p_'+f for f in cols]].notna().all(axis=1).values
                    allrows.append(pd.concat([data,pd.DataFrame(d,index=data.index)],axis=1))
                    masks.extend([(s,year,fold,len(te))+v for v in checks])
                cal.append([s,year,fold,len(tr),tr.code.nunique(),len(te),ok,g if ok else np.nan])
            if year in [2012,2016,2021]:print(kind,s,year,round(time.time()-start,1),flush=True)
        if 'quick' in sys.argv:return
    write(pd.concat(allrows),'forecasts_'+kind)
    write(pd.DataFrame(cal,columns='stage year fold train_rows train_systems test_rows scored max_gradient'.split()),'calendar_'+kind)
    if kind=='main':
        write(pd.DataFrame(masks,columns='stage year fold tests variable donors reported assessed drawn_error median_error'.split()),'donor_checks')
if __name__=='__main__':
    for kind in sys.argv[1:] or ['main','narrow','wide','adjoining']:
        if kind!='quick':run(kind)
