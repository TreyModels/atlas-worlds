"""Rebuild the long horizons with explicit calendar joins and clustered covariance."""
import numpy as np,pandas as pd
from scipy.stats import t
a=pd.read_csv('annual.csv.gz')
r=pd.read_csv('results.csv')
for out in ('tax_share','log_tax_pc'):
 v=a.tax_share if out=='tax_share' else 100*np.log((a.tax_share*a.income/100).where(a.tax_share>0))
 f=a.assign(v=v,exp=100*np.log(a['all'].where(a['all']>0)))
 for h in [-5,5,10,15,20,25]:
    f=f.merge(f[['code','year','v','exp']].assign(year=f.year-h).rename(columns={'v':str(h),'exp':'exp'+str(h)}),on=['code','year'],how='left',validate='one_to_one')
 for row in r.loc[r.outcome==out].itertuples():
    d=f.dropna(subset=['v','exp','income','-5','exp-5',str(row.future)]+[str(k) for k in range(5,row.through+1,5)])
    while True:
        n=len(d)
        d=d[d.code.map(d.code.value_counts())>1]
        d=d[d.year.map(d.year.value_counts())>1]
        if len(d)==n:break
    g=d.code.nunique()
    assert n==row.windows and g==row.systems
    X=np.column_stack([d.exp-d['exp-5'],d.v,d['-5'],np.log(d.income),pd.get_dummies(d.code),pd.get_dummies(d.year,drop_first=True)])
    y=(d[str(row.future)]-d.v).values
    q,u=np.linalg.qr(X,mode='reduced')
    b=np.linalg.solve(u,q.T@y)
    meat=pd.DataFrame(X*(y-X@b)[:,None]).groupby(d.code.values).sum().values
    inv=np.linalg.inv(u)
    se=np.linalg.norm(meat@(inv@inv.T)[:,0])*np.sqrt(g/(g-1)*(n-1)/(n-X.shape[1]))
    assert np.allclose([b[0],b[0]+se*t.ppf(.975,g-1)],[row.slope,row.high],atol=1e-7)
print('QR cross-check passed for all',len(r),'estimates and upper limits')
