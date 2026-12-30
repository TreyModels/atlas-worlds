"""Same-programme consecutive common dates. No threshold. Annual points.
DHS primary analysis. Compare next gain, acceleration and reverse direction.
Country-clustered CR1 intervals. Scale exposure by one annual point.
"""
import numpy as np
import pandas as pd
from scipy.stats import t
r=pd.read_csv('intervals.csv')
keys=['survey','iso','year','end','level']
b=r[r.q<=3].groupby(keys).agg(bottom=('own','mean'),poor_gain=('gain','mean'),catch=('gapclosed','mean')).reset_index()
a=r[r.q==5].merge(b,on=keys)
assert np.allclose(a.catch,a.poor_gain-a.gain)
results=[]
windows=[]
for low,high in [('primary','lower'),('lower','upper'),('upper','two'),('upper','four')]:
 dates=['survey','iso','year','end']
 z=a[a.level==low].merge(a[a.level==high],on=dates,suffixes=('_low','_high'))
 g=z.merge(z,left_on=['survey','iso','end'],right_on=['survey','iso','year'],suffixes=('_pre','_post'))
 g['pair']=low+'-'+high
 g['acceleration']=g.gain_high_post-g.gain_high_pre
 windows.append(g)
 s=g[g.survey=='DHS'].copy()
 print(low,high,len(s),s.iso.nunique(),(s.catch_low_pre>0).sum(),((s.catch_low_pre>0)&(s.poor_gain_low_pre>0)).sum())
 for name,x,y in [('next','catch_low_pre','gain_high_post'),('acceleration','catch_low_pre','acceleration'),('reverse','gain_high_pre','catch_low_post'),('bottom','poor_gain_low_pre','gain_high_post'),('rich','gain_low_pre','gain_high_post')]:
  for spec in ['raw','adjusted','prior']:
   if spec=='prior' and name!='next':continue
   cols=[x]
   if spec!='raw':cols+=['bottom_low_pre','own_low_pre','own_high_pre','year_pre','duration_low_pre','duration_low_post']
   if spec=='prior':cols+=['gain_high_pre']
   X=np.column_stack([np.ones(len(s)),s[cols].values])
   n,k=X.shape
   m=s.iso.nunique()
   if n<=k or np.linalg.matrix_rank(X)<k:continue
   inv=np.linalg.pinv(X)
   beta=inv@s[y].values
   scores=pd.Series(inv[1]*(s[y].values-X@beta)).groupby(s.iso.values).sum()
   se=np.sqrt((scores**2).sum()*m/(m-1)*(n-1)/(n-k))
   lo,hi=beta[1]+np.array([-1,1])*t.ppf(.975,m-1)*se
   loo=[np.linalg.lstsq(X[s.iso!=i],s.loc[s.iso!=i,y],rcond=None)[0][1] for i in s.iso.unique()]
   results.append(dict(pair=low+'-'+high,test=name,spec=spec,n=n,countries=m,slope=beta[1],lo=lo,hi=hi,loo_min=min(loo),loo_max=max(loo)))
pd.concat(windows).to_csv('next_windows.csv',index=False)
f=pd.DataFrame(results)
f.to_csv('next_results.csv',index=False)
print(f.round(2).to_string(index=False))
