import numpy as np
import pandas as pd
from scipy.stats import t
w=pd.read_csv('feedback_windows.csv')
w=w[w.income.str.startswith(('Low ','Lower ','Upper '),na=False)&(w.access=='rate')]
out=[]
for (measure,calendar,stage),g in w.groupby(['measure','calendar','stage']):
    for target in ['rate','pupils','completion']:
        other='completion' if target!='completion' else 'rate'
        s=g[g[target+'_early']>0].copy()
        if s.iso.nunique()<10:continue
        s['gain']=(s[other+'_early']>0).astype(int)
        s['continues']=100*(s[target+'_late']>0)
        X=np.column_stack([np.ones(len(s)),s[['gain',target+'_early','completion0','rate0','first','u','v']]])
        q=1/np.sqrt(s.groupby('iso').iso.transform('size').values)
        X=X*q[:,None]
        y=s.continues.to_numpy()*q
        B=np.linalg.pinv(X)
        beta=B@y
        score=pd.Series(B[1]*(y-X@beta)).groupby(s.iso.to_numpy()).sum()
        m=len(score)
        se=np.sqrt((score**2).sum()*m/(m-1)*(len(s)-1)/(len(s)-np.linalg.matrix_rank(X)))
        lo,hi=beta[1]+np.array([-1,1])*t.ppf(.975,m-1)*se
        out.append(dict(measure=measure,calendar=calendar,stage=stage,target=target,countries=s.iso.nunique(),n=len(s),gained=s.gain.sum(),continued=s.continues.mean(),difference=beta[1],lo=lo,hi=hi))
pd.DataFrame(out).to_csv('continuation.csv',index=False)
print(pd.DataFrame(out).query("measure=='survey' and calendar=='disjoint'").round(1))
a=w.query("measure=='survey' and stage=='upper' and calendar=='separate'")
b=w.query("measure=='survey' and stage=='upper' and calendar=='fixed3'")
p=a.merge(b,on=['iso','first','middle'],suffixes=['_gap','_shared'])
print(len(p),p.iso.nunique())
for label in ['gap','shared']:
    v=p.filter(regex=label+'$').rename(columns=lambda x:x.replace('_'+label,''))
    v['iso']=p.iso
    v['first']=p['first']
    v['u']=v['v']=3
    v['rate_early']=v.rate_early
    from test import estimates
    print(label,estimates(v,'rate','adjusted'))
