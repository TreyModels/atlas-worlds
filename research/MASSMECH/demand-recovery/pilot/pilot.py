"""Single-threaded, offline MASSMECH recovery pilot. See PROTOCOL.md and METHODS.md."""
import os
for v in ('OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS',
          'NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[v]='1'
from pathlib import Path
import hashlib, sys, json
import numpy as np
import pandas as pd

HOME=Path(__file__).resolve().parent
LABEL=np.array(['family','state','employer','credential','diffusion','development','motor'])
BOUNDS={'primary':(.62,.98),'secondary':(.25,.78),'tertiary':(.06,.42)}
PERIOD=['initial','later']
ROOT=20261229
B,N,T=49,187,26
PAIRS=np.stack(np.unravel_index(np.arange(B),(7,7)),axis=1)
NT,NE=24,64
FIELDS='EPGWY'
OPTIONS=['enrolment','historical','complete']

def check(path):
    for line in (HOME/path).read_text().splitlines():
        digest,name=line.split('  ')
        if hashlib.sha256((HOME/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('checksum mismatch on '+name)

def load_design():
    frame=pd.read_csv(HOME/'design.csv')
    assert len(frame)==T*N and frame.year.tolist()==list(np.repeat(np.arange(1999,2025),N))
    codes=frame.code.to_numpy().reshape(T,N)
    assert (codes==codes[0]).all() and len(set(codes[0]))==N
    ri,regions=pd.factorize(frame.region[:N],sort=True)
    region=np.eye(len(regions))[ri]
    assert (region.sum(0)>1).all()
    y=frame.dlog_ppp_pc.to_numpy().reshape(T,N)
    mask={}
    for stage in BOUNDS:
        a=[frame[stage+'_'+v].to_numpy().reshape(T,N) for v in FIELDS[:-1]]
        mask[stage]=np.stack(a+[np.ones_like(y)])
    return ri,region,y,mask

def shocks(split,batch,r):
    # The 49 rows are independent worlds. Every branch indexes the same draws.
    rg=np.random.Generator(np.random.PCG64(np.random.SeedSequence([ROOT,split,batch])))
    u=rg.random
    return dict(start=u((B,N)),gap=rg.uniform(-.04,.04,(B,N)),priv=rg.uniform(.08,.45,(B,N)),
                onset=rg.integers(0,4,(B,N)),ronset=rg.integers(0,4,(B,r)),strength=rg.uniform(.7,1.3,(B,1)),
                quality=rg.uniform(.7,1.3,(B,1)),response=rg.uniform(.7,1.3,(B,1)),
                local=rg.standard_normal((T,4,B,N)),common=rg.standard_normal((T,B,r)),
                pulse=rg.uniform(.25,1.75,(T,B,N)),regional=rg.uniform(.25,1.75,(T,B,r)),
                error=rg.standard_normal((T+1,4,B,N)),other=rg.standard_normal((T,2,B,N)))

def histories(stage,u,ri,region,y,blend=0.,off=-1):
    """Return only annual changes in observed proxies, plus a separate enrolment audit."""
    lo,hi=BOUNDS[stage]
    e0=e=lo+(hi-lo)*u['start']
    demand=e0+np.maximum(0.,u['gap'])
    seats=e0+np.maximum(0.,-u['gap'])
    private=u['priv']
    stock0=stock=.80*e0
    h=s=f=q=delta=np.zeros_like(e)
    ydriver=np.clip((y-.02)/.04,-2.5,2.5)
    rsize=region.sum(0)[ri]
    out=np.empty((B,5,T,N)) if off<0 else None
    endpoints=[]
    for t in range(13 if off==0 else T):
        phase=int(t>=13)
        # Weight is a one-hot intervention or its convex combination with a uniform mix.
        weights=(1-blend)*np.eye(7)[PAIRS[:,phase]]+blend/7
        if phase==off:
            weights*=0
        a,b,c,d,i,v,m=weights.T[:,:,None]
        active=(t>=u['onset'])&(t<u['onset']+4) if not phase else 1.
        regional_start=u['ronset'][:,ri]
        ractive=(t>=regional_start)&(t<regional_start+4) if not phase else 1.
        impulse=u['strength']*active*u['pulse'][t]
        peer=((delta@region)[:,ri]-delta)/(rsize-1)
        diffuse=i*u['strength']*ractive*u['regional'][t][:,ri]*(1+.40*np.tanh(peer/.012))
        bundle=v*impulse*(1+.35*ydriver[t])
        joint=m*impulse
        common=.16*ydriver[t]+.18*u['common'][t][:,ri]
        zh,zs,zf,zq=u['local'][t]
        shortage=np.tanh((demand-seats)/.05)
        qualified=np.tanh((stock-stock0)/.09)
        # Firms seek productivity (f) and/or tighten screening (q).
        f1=.40*f+.50*zf+common+c*impulse+(bundle+joint)/3
        q1=.50*q+.42*zq+.22*qualified+d*impulse*(.60+stock)+.50*joint*qualified
        # Public commitment responds to earlier demand and increasingly so in the feedback arm.
        s1=(.38*s+.48*zs+common+.32*shortage+b*impulse+.65*diffuse
            +(bundle+joint)/3+.46*joint*shortage)
        # Household net payoff includes skills, relative rank, eligibility and lower costs.
        h1=(.40*h+.48*zh+common+u['response']*(.40*f-.10*qualified+.42*q+.21*s)
            +a*impulse+.35*diffuse+(bundle+joint)/3)
        # Funded places open with a lag. Private adjustments can relieve shortages.
        demand=np.clip(demand+.024*(.10+h1)*np.sqrt(np.maximum(.03,1-demand)),.015,.999)
        seats=np.clip(seats+.024*(.10+s+.20*shortage)*np.sqrt(np.maximum(.03,1-seats)),.015,.999)
        e1=np.minimum(demand,seats)
        # A reduced-form stock adjustment, not a reconstruction of graduating cohorts.
        stock_change=.10*(.80*e-stock)
        stock=stock+stock_change
        delta=e1-e
        if off<0:
            change,other_spending=u['other'][t]
            p1=np.clip(private+.007*(h1-.60*s)+.012*change,.015,.97)
            # Budgets have unrelated expenses. Transfers need not increase total rolls.
            # Pay is the log earnings ratio, sensitive to productivity and workforce mix.
            premium_change=.050*(f1-f)-.10*stock_change
            err_e,err_p,err_g,err_w=(u['error'][t+1]-u['error'][t])*u['quality']
            out[:,0,t]=delta+.007*err_e
            out[:,1,t]=p1-private+.006*err_p
            out[:,2,t]=.018+.052*s1+.012*ydriver[t]+.042*other_spending+.025*err_g
            out[:,3,t]=premium_change+.043*err_w
            out[:,4,t]=y[t]
            private=p1
        h,s,f,q,e=h1,s1,f1,q1,e1
        if t in (12,25):
            endpoints.append(e.mean(1))
    return out,np.stack(endpoints,axis=1)

def corr(x,y,m,n):
    # x and y contain only observed annual changes. m and n mark usable dates for each.
    # Matrix products accumulate sufficient statistics on the shared support of each pair.
    count=m@n.T
    assert count.min()>2
    mx=x@n.T/count
    my=(y@m.T).swapaxes(-1,-2)/count
    vx=(x*x)@n.T/count-mx*mx
    vy=((y*y)@m.T).swapaxes(-1,-2)/count-my*my
    assert min(vx.min(),vy.min())>0
    return (x@y.swapaxes(-1,-2)/count-mx*my)/np.sqrt(vx*vy),count

def features(observable,mask,ri,region):
    # The classifier never receives masks, country identities, inputs to decisions or levels.
    x=observable*mask
    b=x.shape[0]
    def flatten(a):
        return a.reshape(*a.shape[:-2],-1)
    c,n=corr(flatten(x),flatten(x),flatten(mask),flatten(mask))
    l,nl=corr(flatten(x[:,:,:-1]),flatten(x[:,:,1:]),flatten(mask[:,:-1]),flatten(mask[:,1:]))
    # For each earlier year take mean change among regional peers observed at BOTH endpoints.
    z=x[:,0,:-1]
    r=mask[0,:-1]
    peer_n=(r@region)[:,ri]-r
    good=(peer_n>0)&(mask[0,1:]>0)
    peer=((z@region)[:,:,ri]-z)[:,good]/peer_n[good]
    focal=x[:,0,1:][:,good]
    def centre(a):
        a=a-a.mean(1,keepdims=True)
        return a/np.sqrt((a*a).sum(1,keepdims=True))
    peer_r=(centre(peer)*centre(focal)).sum(1)
    idx=np.triu_indices(5,1)
    # Income's own lag is constant over worlds. Retain it for audit, filter constants at fit.
    values=np.column_stack([l[:,0,0],peer_r,c[:,idx[0],idx[1]],l.reshape(b,-1)[:,1:]])
    names=['E_lag_E','peerE_lag_E']+[FIELDS[j]+'_'+FIELDS[k] for j,k in zip(*idx)]
    names.extend(FIELDS[j]+'_lag_'+FIELDS[k] for j,k in zip(*np.unravel_index(range(1,25),(5,5))))
    counts=np.r_[nl[0,0],good.sum(),n[idx],nl.ravel()[1:]].astype(int)
    assert values.shape==(b,36) and np.isfinite(values).all() and np.abs(values).max()<=1+1e-10
    return values,dict(zip(names,counts))

def score(train,labels,test):
    """20% shrinkage LDA. No access to test labels or metadata."""
    means=train.mean(0)
    sd=train.std(0,ddof=1)
    keep=sd>1e-10
    assert keep.sum()==(2 if train.shape[1]==2 else 35)
    def std(x):
        return (x[:,keep]-means[keep])/sd[keep]
    x=std(train)
    mu=np.stack([x[labels==j].mean(0) for j in range(7)])
    resid=x-mu[labels]
    pooled=resid.T@resid/(len(x)-7)
    w=np.linalg.solve(.8*pooled+.2*np.eye(len(pooled)),mu.T)
    return std(test)@w-.5*(mu*w.T).sum(1)

def run():
    check('PROTOCOL.sha256')
    check('CODE.sha256')
    ri,region,y,mask=load_design()
    features_by_id={}
    shifts=[]
    counts=[]
    worst=0.
    for split,batches in enumerate((NT,NE)):
        for batch in range(batches):
            u=shocks(split,batch,region.shape[1])
            for stage in BOUNDS:
                for stress in range(split+1):
                    raw,ends=histories(stage,u,ri,region,y,blend=.75*stress)
                    if split and not stress:
                        for phase in range(2):
                            _,control=histories(stage,u,ri,region,y,off=phase)
                            effect=100*(ends[:,phase]-control[:,phase])
                            if phase==1:
                                np.testing.assert_array_equal(ends[:,0],control[:,0])
                            shifts.append(pd.DataFrame(dict(stage=stage,period=PERIOD[phase],
                                world=batch*B+np.arange(B),effect_pp=effect)))
                    for phase in range(2):
                        dates=slice(phase*13,phase*13+13)
                        for choice in ('historical','complete'):
                            source=raw[:,:,dates,:]
                            obs=mask[stage][:,dates,:]
                            if choice=='complete':
                                obs=np.ones_like(obs)
                            value,nn=features(source,obs,ri,region)
                            key=(split,stress,stage,phase,choice)
                            features_by_id.setdefault(key,[]).append(value)
                            if batch==0 and split==0:
                                counts.append(dict(stage=stage,period=PERIOD[phase],method=choice,**nn))
                                rescaled=source[:2]*np.array([100,9,.2,21,.7])[None,:,None,None]+.02
                                v2,_=features(rescaled,obs,ri,region)
                                worst=max(worst,float(np.max(np.abs(v2-value[:2]))))
            if batch%8==7:
                print(('train','test')[split],batch+1,'of',batches,flush=True)
    assert worst<1e-9
    def data(split,stress,stage,phase,method):
        key=(split,stress,stage,phase,'historical' if method=='enrolment' else method)
        xx=np.concatenate(features_by_id[key])
        return xx[:,:2] if method=='enrolment' else xx
    truth=np.tile(PAIRS,(NE,1))
    y_train=np.tile(PAIRS,(NT,1))
    perm_rng=np.random.Generator(np.random.PCG64(np.random.SeedSequence([ROOT,2,0])))
    shuffled=truth[perm_rng.permutation(B*NE)]
    frames=[]
    for stage in BOUNDS:
        for method in OPTIONS:
            for phase in range(2):
                train=data(0,0,stage,phase,method)
                for stress in range(2):
                    test=data(1,stress,stage,phase,method)
                    dist=score(train,y_train[:,phase],test)
                    frames.append(pd.DataFrame(dict(world=np.arange(B*NE),stage=stage,
                        method=method,stress=stress,period=PERIOD[phase],
                        true=LABEL[truth[:,phase]],shuffled=LABEL[shuffled[:,phase]],
                        predicted=LABEL[dist.argmax(1)],family_minus_state=dist[:,0]-dist[:,1])))
    zipopts={'method':'gzip','mtime':0}
    pd.concat(frames).to_csv(HOME/'predictions.csv.gz',index=False,float_format='%.12g',compression=zipopts)
    pd.concat(shifts).to_csv(HOME/'effects.csv.gz',index=False,float_format='%.12g',compression=zipopts)
    pd.DataFrame(counts).to_csv(HOME/'feature_counts.csv',index=False)
    (HOME/'run.json').write_text(json.dumps(dict(python=sys.version.split()[0],numpy=np.__version__,
       pandas=pd.__version__,seed=ROOT,systems=N,train=NT*B,test=NE*B,failed=0,excluded=0,
       max_affine_feature_error=worst),indent=2)+'\n')
    import audit
    audit.run()
if __name__=='__main__':
    run()
