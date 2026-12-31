from support import read
import numpy as np
import pandas as pd
from scipy import stats

surveys={y:read(y) for y in [14,17]}
weight=[f'SPFWT{i}' for i in range(46)]
def subset(frame,prime=True):
    selection=frame.D_Q04.eq(1) & frame.D_Q12A.gt(1) & frame.D_Q12B.isin([1,2,3])
    if prime:selection&=frame.AGEG10LFSEXT.between(2,4)
    t=frame.loc[selection].copy()
    t['lower']=t.D_Q12B.eq(2)
    t['higher']=t.D_Q12B.eq(3)
    t['own_below']=(t.B_Q01A<t.D_Q12A).where(t.B_Q01A.between(1,14))
    t['no_training']=t.F_Q07B.eq(2).where(t.F_Q07B.isin([1,2]))
    t['joint']=(t.lower&t.own_below.eq(True)).where(t.own_below.notna())
    t['triple']=(t.joint.eq(True)&t.no_training.eq(True)).where(t.joint.notna()&t.no_training.notna())
    t['needs_training']=t.F_Q07B.eq(1).where(t.F_Q07B.isin([1,2]))
    return t

def mean(t,k):
    g=t.loc[t[k].notna()]
    w=g[weight].to_numpy()
    return 100*(g[k].to_numpy(float)@w)/w.sum(axis=0)

def var(v):
    return np.square(v[1:]-v[0]).sum()

def estimates(y1,y2,sample,item,first,second):
    a=y1[0]
    b=y2[0]
    delta=b-a
    se=np.sqrt(var(y1)+var(y2))
    return dict(sample=sample,item=item,n14=first,n17=second,rate14=a,se14=np.sqrt(var(y1)),rate17=b,se17=np.sqrt(var(y2)),
                difference=delta,se=se,low=delta-1.96*se,high=delta+1.96*se,p=2*stats.norm.sf(abs(delta/se)))

results=[]
for label in ['prime','employees','below','ba_required','hs_required']:
    g={y:subset(s,prime=label!='employees') for y,s in surveys.items()}
    if label=='below':g={y:v.loc[v.own_below.eq(True)] for y,v in g.items()}
    if label=='ba_required':g={y:v.loc[v.D_Q12A.ge(12)] for y,v in g.items()}
    if label=='hs_required':g={y:v.loc[v.D_Q12A.eq(7)] for y,v in g.items()}
    keys=['lower','higher','own_below','joint','no_training','triple'] if label!='below' else ['lower','needs_training','triple']
    for k in keys:
        results.append(estimates(mean(g[14],k),mean(g[17],k),label,k,g[14][k].count(),g[17][k].count()))

coverage=[]
for field in ['ISCO2C','ISCO1C','AGEG10LFSEXT']:
    g={y:subset(s) for y,s in surveys.items()}
    if field.startswith('ISCO'):g={y:v.loc[v[field].between(1,96)] for y,v in g.items()}
    supported=[]
    pool=set(g[14][field])&set(g[17][field])
    for c in sorted(pool):
        t=[g[y].loc[g[y][field].eq(c)] for y in [14,17]]
        valid=min(map(len,t))>=10 and all(v[weight].sum(axis=0).min()>0 for v in t)
        coverage.append(dict(field=field,cell=c,n14=len(t[0]),n17=len(t[1]),support=valid,
                             weight14=t[0].SPFWT0.sum(),weight17=t[1].SPFWT0.sum()))
        if valid:supported.append(c)
    g={y:v.loc[v[field].isin(supported)] for y,v in g.items()}
    for k in ['lower','higher','own_below','joint','triple']:
        x={}
        for y,t in g.items():
            z=t.loc[t[k].notna()]
            values=z[weight].mul(z[k].astype(float),axis=0)
            denom=z.groupby(field)[weight].sum()
            num=values.groupby(z[field]).sum()
            assert (denom>0).all().all()
            rate=100*num.to_numpy()/denom.to_numpy()
            w=denom.to_numpy()/denom.to_numpy().sum(axis=0)
            x[y]=(w,rate)
        for target in ['initial','pooled']:
            first_w,first_r=x[14]
            last_w,last_r=x[17]
            def estimate(index):
                w0=first_w if index==14 else first_w[:,[0]]
                w1=last_w if index==17 else last_w[:,[0]]
                u0=first_r if index==14 else first_r[:,[0]]
                u1=last_r if index==17 else last_r[:,[0]]
                w=w0 if target=='initial' else (w0+w1)/2
                return (w*u0).sum(axis=0),(w*u1).sum(axis=0)
            a,b=estimate(14)
            c,d=estimate(17)
            assert np.allclose(a[0],c[0]) and np.allclose(b[0],d[0])
            out=estimates(a,b,field+'_'+target,k,g[14][k].count(),g[17][k].count())
            se=np.sqrt(var(b-a)+var(d-c))
            out.update(se14=np.sqrt(var(a)+var(c)),se17=np.sqrt(var(b)+var(d)),se=se,
                       low=out['difference']-1.96*se,high=out['difference']+1.96*se,
                       p=2*stats.norm.sf(abs(out['difference']/se)))
            results.append(out)
    for k in ['lower','higher','own_below','joint','triple']:
        results.append(estimates(mean(g[14],k),mean(g[17],k),field+'_observed',k,g[14][k].count(),g[17][k].count()))
r=pd.DataFrame(results)
p=r.p.sort_values()
r.loc[p.index,'holm']=(p*np.arange(len(p),0,-1)).cummax().clip(upper=1)
r.to_csv('review.csv',index=False)
pd.DataFrame(coverage).to_csv('support.csv',index=False)
print('Tests',len(r),'signals',r.holm.lt(.05).sum())
print(r.query('item=="lower" or sample=="prime"')[['sample','item','n14','n17','rate14','rate17','difference','low','high','holm']].round(3).to_string(index=False))
