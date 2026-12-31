"""A smaller network with dropout and country-level validation."""
from model import *
def smaller(x,y,valid,seed=2026):
    rng=np.random.default_rng(seed)
    q=20
    w=rng.normal(0,np.sqrt(1/x.shape[1]),(x.shape[1],q))
    b=np.zeros(q)
    f=rng.normal(0,.035,(q,y.shape[1]))
    c=np.zeros(y.shape[1])
    params=[w,b,f,c]
    moments=[np.zeros_like(z) for z in params]
    squares=[np.zeros_like(z) for z in params]
    mask=np.isfinite(y)
    weights=np.sqrt(len(x)/np.maximum(mask.sum(axis=0),1))
    values=np.nan_to_num(y)
    step=0
    best=np.inf
    count=0
    xv,yv=valid
    for epoch in range(50):
        for ids in np.array_split(rng.permutation(len(x)),max(1,len(x)//256)):
            step+=1
            a=x[ids]*(rng.random((len(ids),x.shape[1]))>.18)/.82
            k=np.tanh(a@w+b)
            drop=(rng.random(k.shape)>.3)/.7
            hidden=k*drop
            pred=hidden@f+c
            error=np.clip(pred-values[ids],-1,1)*mask[ids]*weights/len(ids)
            grad=(error@f.T)*drop*(1-k**2)
            grads=[a.T@grad+.015*w,grad.sum(axis=0),hidden.T@error+.015*f,error.sum(axis=0)]
            for i,(param,g) in enumerate(zip(params,grads)):
                moments[i]=.9*moments[i]+.1*g
                squares[i]=.999*squares[i]+.001*g*g
                param-=.0009*(moments[i]/(1-.9**step))/(np.sqrt(squares[i]/(1-.999**step))+1e-8)
        z=np.tanh(xv@w+b)@f+c
        score=np.nanmean(np.nanmean(np.abs(z-yv),axis=0))
        if score<best-.0001:
            best=score
            saved=[v.copy() for v in params]
            retained=epoch+1
            count=0
        else:count+=1
        if count>=6:break
    return saved, retained
def predict(x,w):
    return np.tanh(x@w[0]+w[1])@w[2]+w[3]
def main(h):
    p,features,y,past=prepare(h)
    ids=np.array(sorted(p.code.unique()))
    folds={country:i%5 for i,country in enumerate(np.random.default_rng(2026).permutation(ids))}
    f=p.code.map(folds)
    pred=pd.read_csv(root/f'predictions_{h}.csv.gz')
    indexed=pred.set_index(['split','code','year','outcome'])
    network=[]
    summary=[]
    for split,k in [('country',i) for i in range(5)]+[('time',0),('final',0)]:
        if split=='country':
            test=f.eq(k)
            outer=~test&y.notna().any(axis=1)
        elif split=='time':
            test=p.year.ge(2017)&p.year.le(2024-h)
            outer=p.year.le(2016-h)&y.notna().any(axis=1)
        else:
            outer=y.notna().any(axis=1)
            test=p.year.eq(2024)
        # Inner validation countries never enter the training batches.
        val=outer&f.eq((k+1)%5)
        train=outer&~val
        x,info=standardize(features,train)
        labels=y.to_numpy(float)
        keep=np.isfinite(labels[outer]).sum(axis=0)>=40
        names=np.array(targets)[keep]
        j=labels[:,keep]
        mean=np.nanmean(j[train],axis=0)
        sd=np.nanstd(j[train],axis=0)
        sd=np.where(sd>1e-6,sd,1)
        norm=np.clip((j-mean)/sd,-5,5)
        w,epochs=smaller(x[train],norm[train],(x[val],norm[val]),81+k)
        print(split,k,epochs,flush=True)
        summary.append(dict(split=split,fold=k,epochs=epochs,rows=int(train.sum()),features=x.shape[1],
                            countries=p.loc[train,'code'].nunique(),validation=p.loc[val,'code'].nunique()))
        if split=='final':
            np.savez_compressed(root/f'compact_{h}.npz',**info,targets=names,loc=mean,scale=sd,
                                    **{f'w{i}':v for i,v in enumerate(w)})
            continue
        values=predict(x[test],w)*sd+mean
        z=pd.DataFrame(values,columns=names,index=pd.MultiIndex.from_frame(p.loc[test,['code','year']]))
        s=z.stack().rename('compact').reset_index().rename(columns={'level_2':'outcome'})
        s['split']=split
        network.append(s.set_index(['split','code','year','outcome']))
    results=indexed.join(pd.concat(network))
    assert not results.compact.isna().any()
    scores=evaluate(results.reset_index().rename(columns={'network':'initial','compact':'network'}))
    scores.to_csv(root/f'compact_scores_{h}.csv',index=False,float_format='%.8g')
    pd.DataFrame(summary).to_csv(root/f'training_{h}.csv',index=False)
    results.reset_index().to_csv(root/f'predictions_{h}.csv.gz',index=False,float_format='%.8g',compression={'method':'gzip','mtime':0})
    for split,x in scores.query("scope=='all'").groupby('split'):
        print(split,len(x),x[['vs_flat','vs_ridge','vs_drift']].lt(0).sum().to_dict())
if __name__=='__main__':main(int(sys.argv[1]))
