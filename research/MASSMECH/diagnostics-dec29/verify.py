"""Independent QR check using dummy columns selected by pivoted QR."""
import numpy as np
import pandas as pd
from scipy.linalg import qr
from scipy.stats import t
s=pd.read_csv('splits.csv')
assert len(s)==136 and s.delta.count()==122
assert s.opposite.sum()==70 and (s.holm_cancel<.05).sum()==0
assert (s.holm_diff<.05).sum()==1
v=s.loc[s.holm_diff.idxmin()]
d=pd.read_csv('windows.csv.gz').query("key=='tax_CR.MOD.2'")
d=d[d.groupby('code').code.transform('size')>=2]
assert abs(v.cut-d.income.median())<1e-10
scores=[]; parts=[]
for mask in (d.income<v.cut,d.income>=v.cut):
    a=d[mask]
    a=a[a.groupby('code').code.transform('size')>=2]
    z=np.column_stack([a[['s0','s1','e0']],pd.get_dummies(a.code),pd.get_dummies(a.year)]).astype(float)
    q,r,_=qr(z,mode='economic',pivoting=True)
    q=q[:,abs(r.diagonal())>1e-8]
    f=np.stack([a.e1-a.e0,a.s2-a.s1],axis=1)
    e=f-q@(q.T@f)
    parts.append(e.T@e)
    x,y=(e/e.std(axis=0)).T
    g=a.code.nunique()
    n=len(a)
    u=x*y-x.dot(y)/n*(x*x+y*y)/2
    scores.append(pd.Series(u,index=a.code).groupby(level=0).sum()/n*np.sqrt(g/(g-1)*(n-1)/(n-q.shape[1]-1)))
se=np.linalg.norm(pd.concat(scores,axis=1).fillna(0).diff(axis=1).iloc[:,1])
assert np.isclose(se,v.delta_se)
assert np.isclose(136*2*t.sf(abs(v.delta/se),47),v.holm_diff)
m=sum(parts)
assert np.isclose(m[0,1]/np.sqrt(m[0,0]*m[1,1]),v.net)
assert np.isclose(1-abs(m[0,1])/sum(abs(i[0,1]) for i in parts),v.offset)
print('Tax split, pooled residuals, clustered contrast and Holm correction verified.')
