import pandas as pd,numpy as np
from scipy.stats import t
d=pd.read_csv('predictions.csv')
models=['flat','drift','ridge','progression','network','hybrid']
scores=[]
for stage,q in d.groupby('stage'):
    for sample,sub in [('all',q),('common',q.dropna(subset=models))]:
        use=models if sample=='common' else models[:3]+['network']
        e=sub[use].sub(sub.actual,axis=0).abs().groupby(sub.code).mean()
        counts=np.exp(sub[use].add(sub.base,axis=0)/100)
        actual=np.exp((sub.base+sub.actual)/100)
        pupils=counts.sub(actual,axis=0).abs().groupby(sub.code).mean()
        for m in use:
            diff=e.network-e[m]
            n=len(diff)
            se=diff.std()/np.sqrt(n)
            v=diff.mean()
            margin=t.ppf(.975,n-1)*se
            scores.append(dict(stage=stage,sample=sample,model=m,countries=n,dates=len(sub),mae=e[m].mean(),pupils=pupils[m].mean(),difference=v,lo=v-margin,hi=v+margin,p=2*t.sf(abs(v/se),n-1) if se else np.nan))
r=pd.DataFrame(scores)
r['holm']=np.nan
for sample,g in r.dropna(subset=['p']).groupby('sample'):
    idx=g.p.sort_values().index
    r.loc[idx,'holm']=np.minimum(1,np.maximum.accumulate(r.loc[idx,'p']*np.arange(len(idx),0,-1)))
r.to_csv('scores.csv',index=False)
print(r.round(4).to_string(index=False))
