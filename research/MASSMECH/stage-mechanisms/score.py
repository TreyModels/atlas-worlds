from design import *
from scipy.spatial import cKDTree
import sys
SEED=325928
M=20
def complete(q,core,aux,train,rng):
    # The last completion is the deterministic training-median sensitivity.
    a=q[core].values
    z=(a-a[train].mean(0))/np.maximum(a[train].std(0),1.e-10)
    z=np.clip(z,-4,4)
    codes=pd.factorize(q.code)[0]
    ids=np.arange(len(q))
    U=rng.random((len(q),M))
    V=np.empty((M+1,len(q),len(aux)))
    stats=[]
    for j,v in enumerate(aux):
        y=q[v].to_numpy(float)
        known=np.isfinite(y)
        pool=ids[known&train]
        # No outside training donor means no usable variation for the block at this origin.
        if len(np.unique(codes[pool]))<2:
            V[:,:,j]=0
            stats.append([v,int((~train).sum()),int((known&~train).sum()),0,np.nan,np.nan])
            continue
        med=np.median(y[pool])
        V[:,:,j]=np.where(known,y,med)
        need=ids[(~known)|(~train)]
        if not len(need):continue
        k=min(len(pool),10+np.bincount(codes[pool]).max())
        idx=pool[cKDTree(z[pool]).query(z[need],k=k)[1]]
        available=(codes[idx]!=codes[need,None])
        # Stable partition keeps increasing distance among donors from other systems.
        take=np.argsort(~available,axis=1,kind='stable')[:,:10]
        donors=np.take_along_axis(idx,take,axis=1)
        rank=(U[need]*np.minimum(available.sum(1),10)[:,None]).astype(int)
        selected=np.take_along_axis(donors,rank,axis=1)
        assert (codes[selected]!=codes[need,None]).all()
        values=y[selected]
        miss=~known[need]
        V[:M,need[miss],j]=values[miss].T
        seen=known[need]&~train[need]
        truth=y[need[seen]]
        stats.append([v,int((~train).sum()),len(truth),len(pool),
                  np.sum(np.abs(values[seen].mean(1)-truth)),np.sum(np.abs(med-truth))])
    return V,stats

def weights(c):
    return (1/c.groupby('code').code.transform('size')/c.code.nunique()).to_numpy()
def fit(q,core,blocks,tr,rng,binary):
    aux=list(dict.fromkeys(f for fs in blocks.values() for f in fs if f!='joint'))
    B,stats=complete(q,core,aux,tr,rng)
    y=q.actual.to_numpy()
    w=weights(q[tr])
    m=w@y[tr]
    X=np.concatenate([np.broadcast_to(q[core].values,(M+1,len(q),len(core))),B],axis=2)
    columns=core+aux
    def std(X):
        center=(w@X[:,tr,:])[:,None,:]
        v=X-center
        sd=np.sqrt(w@(v[:,tr,:]**2))
        return np.clip(v/np.where(sd[:,None,:]>1.e-8,sd[:,None,:],1),-3,3)
    X=std(X)
    # Rising complementarity when all three signals are adequate.
    joint=np.minimum(2,np.prod(np.maximum(0,X[:,:,[columns.index(k) for k in ['G','H','W']]]+.5),axis=2,keepdims=True))
    X=np.concatenate([X,std(joint)],axis=2)
    columns+=['joint']
    sets={'base':[],**blocks,'combined':aux+['joint'],'additive':['G','H','W']}
    for k in blocks:
        sets['omit_'+k]=list(dict.fromkeys(j for a,vs in blocks.items() if a!=k for j in vs))
    train=X[:,tr,:]
    A=train.transpose(0,2,1)@(train*w[None,:,None])
    b=train.transpose(0,2,1)@(w*(y[tr]-m))
    ans={'constant':np.repeat(m,(~tr).sum())}
    test=X[:,~tr,:]
    for name,features in sets.items():
        ix=np.array([columns.index(s) for s in core+features])
        gram=A[:,ix[:,None],ix[None,:]]+.10*np.eye(len(ix))[None,:,:]
        coeff=np.linalg.solve(gram,b[:,ix,None])[:,:,0]
        preds=m+np.einsum('mni,mi->mn',test[:,:,ix],coeff)
        a=preds[:M].mean(0);u=preds[-1]
        ans[name]=np.clip(a,0,1) if binary else a
        ans['median_'+name]=np.clip(u,0,1) if binary else u
    return ans,stats

def run(task,stage,x):
    g,core,blocks,h=sample(x,task,stage)
    rng=np.random.default_rng(SEED+S.index(stage)+100*['adoption','expansion','persistence','counts'].index(task))
    cases=[];quality=[];dates=[]
    for t in range(2012,int(g.year.max())+1):
        for fold in range(5):
            keep=g.fold.ne(fold)&(g.year+h<t)
            test=g.fold.eq(fold)&g.year.eq(t)
            ok=keep.sum()>=40 and g[keep].code.nunique()>=12 and test.any()
            dates.append([task,stage,t,fold,keep.sum(),g[keep].code.nunique(),test.sum(),ok])
            if not ok:continue
            q=g[keep|test].reset_index(drop=True)
            tr=q.fold.ne(fold).values
            assert not set(q.code[tr]) & set(q.code[~tr])
            assert q.year[tr].max()+h<t
            pred,qual=fit(q,core,blocks,tr,rng,task in ['adoption','persistence'])
            quality.extend([[task,stage,t,fold]+r for r in qual])
            out=q.loc[~tr,['code','year','region','fold','actor','actual','dW','W','paycut','rise']].copy()
            out['task']=task;out['stage']=stage
            out['flat']=0.
            out['trend']=q.loc[~tr,dict(expansion='dE',counts='dN',adoption='recent',persistence='rise')[task]].astype(float)
            for col,v in pred.items():out[col]=v
            cases.append(out)
    return pd.concat(cases),quality,dates
if __name__=='__main__':
    x=panel()
    for task in sys.argv[1:] or ['adoption','expansion','persistence','counts']:
        rows=[];ds=[];stats=[]
        for s in (['secondary'] if task=='adoption' else S):
            print(task,s,flush=True)
            y,a,b=run(task,s,x)
            rows.append(y);ds.extend(b);stats.extend(a)
        save(pd.concat(rows),task)
        save(pd.DataFrame(ds,columns='task stage year fold training_rows training_systems test_rows scored'.split()),task+'_calendar')
        save(pd.DataFrame(stats,columns='task stage year fold variable rows observed donors donor_total_error median_total_error'.split()),task+'_masked')
