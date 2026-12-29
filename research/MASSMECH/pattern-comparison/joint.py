"""Supplement after recovery. Reuse the frozen shocks, predictions and tolerances."""
from compare import *

def noise(b,rng,n):
    shape=n,len(b['codes'])
    return (rng.choice([-1.,1.],size=shape)@b['err'].T+
            rng.normal(0,.25,shape)@b['codescale'].T)

def threshold(pair,rng,n):
    top=np.maximum.reduce([np.max(np.abs(noise(b,rng,n))/limit(b,.25),axis=1) for b in pair])
    return top

def pattern_pair(synthetic):
    a,f,q,_=compile_data(synthetic)
    return [moments(a,f,q,part) for part in (True,False)]

def fit(m,v,ys,yt,t,c):
    keep=cdist(ys/limit(m,.25),(t@m['x'].T)/limit(m,.25),'chebyshev')<=c
    held=cdist(yt/limit(v,.25),(t@v['x'].T)/limit(v,.25),'chebyshev')<=c
    n=keep.sum(1)
    avg=(keep.astype(float)@t)/np.maximum(1,n[:,None])
    ok=(n>0)&(np.abs(avg@v['x'].T-yt)<=c*limit(v,.25)).all(1)
    return ok,(keep&held).any(1)

def recovery_joint():
    pair=pattern_pair(True)
    rows=[];out=[]
    top=threshold(pair,np.random.default_rng(362921),20000)
    c=np.quantile(top,.95)
    control=threshold(pair,np.random.default_rng(362922),20000)
    for scale in [1.,c]:
        r=(control<=scale).mean()
        rows.append(dict(multiplier=scale,draws=len(top),patterns=len(pair[0]['y']),
                    validation_rate=r,mcse=np.sqrt(r*(1-r)/len(top))))
    save(pd.DataFrame(rows),'noise')
    print(rows,flush=True)
    rng=np.random.default_rng(362923)
    n=500
    for cond in ['quiet','weak','strong','common']:
        lo,hi=(.04,.20) if cond=='weak' else (.32,.60)
        draws=rng.uniform(lo,hi,(n,len(K)))
        disturbances=[np.zeros((n,len(b['y']))) if cond=='quiet' else
                      noise(b,rng,n)+(.32*b['shared'] if cond=='common' else 0) for b in pair]
        for truth in MAIN:
            strengths=draws*np.isin(K,MODELS[truth])[None,:]
            responses=[strengths@b['x'].T+d for b,d in zip(pair,disturbances)]
            tests=[fit(*pair,*responses,THETA[name],c) for name in MAIN]
            for rule,set_ in zip(['centroid','same_draw'],zip(*tests)):
                ok=np.stack(set_,axis=1); count=ok.sum(1)
                for i,name in enumerate(MAIN):
                    selected=int((ok[:,i]&(count==1)).sum())
                    p=selected/n
                    out.append(dict(rule=rule,condition=cond,truth=truth,model=name,n=n,
                              eligible=ok[:,i].sum(),alone=selected,rate=p,mcse=np.sqrt(p*(1-p)/n),
                              none=(count==0).sum(),multiple=(count>1).sum()))
    table=pd.DataFrame(out)
    save(table,'joint_recovery')
    print(table.query("truth=='motor' and model=='motor'").to_string(index=False))

def historical_joint():
    c=pd.read_csv(R/'noise.csv').multiplier.iloc[1]
    m,v=pattern_pair(False)
    rows=[]
    for k in MAIN:
        t=THETA[k]
        train=(np.abs(t@m['x'].T-m['y'])<=c*limit(m,.25)).all(1)
        test=(np.abs(t@v['x'].T-v['y'])<=c*limit(v,.25)).all(1)
        center=t[train].mean(0) if train.any() else np.full(len(K),np.nan)
        fits=np.abs(v['x']@center-v['y'])<=c*limit(v,.25)
        rows.append(dict(model=k,patterns=len(fits),multiplier=c,train=train.sum(),same_draw=(test&train).sum(),
                         centroid_hits=fits.sum() if train.any() else None,centroid_pass=fits.all()))
    save(pd.DataFrame(rows),'joint_scores')
    print(pd.DataFrame(rows).to_string(index=False))
if __name__=='__main__':
    if sys.argv[1]=='recover':recovery_joint()
    elif sys.argv[1]=='evaluate':historical_joint()
    else:raise ValueError()
