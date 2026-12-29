import numpy as np,pandas as pd
from scipy.stats import t
p=pd.read_csv('annual.csv.gz').set_index(['code','year'])
def shift(x,h):
    f=x.reset_index()
    f.year-=h
    return f.set_index(['code','year']).iloc[:,0]
def log(x):return np.log(x.where(x>0))
def fit(d):
    d=d.dropna().reset_index()
    before=d.code.nunique()
    while True:
        n=len(d)
        for k in ('code','year'):d=d[d.groupby(k).x.transform('size')>=2]
        if len(d)==n:break
    g=d.code.nunique()
    out=dict(raw=before,systems=g,windows=n,first=d.year.min(),last=d.year.max())
    if g<10 or n<25:return out
    z=np.column_stack([np.ones(n),d[['baseline','prior','income']],pd.get_dummies(d[['year','code']].astype(str),drop_first=True,dtype=float)])
    a=d[['x','y']].values
    b,_,rank,_=np.linalg.lstsq(z,a,rcond=None)
    x,y=(a-z@b).T
    if n-rank-1<3 or x@x<1e-8:return out
    beta=x@y/(x@x)
    s=pd.Series(x*(y-beta*x)).groupby(d.code.to_numpy()).sum()
    se=np.linalg.norm(s)/(x@x)*np.sqrt(g/(g-1)*(n-1)/(n-rank-1))
    h=t.ppf(.975,g-1)*se
    return dict(**out,slope=beta,low=beta-h,high=beta+h)
x=100*log(p['all'])
rows=[]
for key,y in [('tax_share',p.tax_share),('log_tax_pc',100*log(p.income*p.tax_share/100))]:
    d=pd.DataFrame(dict(x=x-shift(x,-5),baseline=y,income=log(p.income),prior=y-shift(y,-5)))
    for h in range(5,26,5):d[h]=shift(y,h)-y
    for end in (0,15,20,25):
        for h in range(5,(end or 25)+1,5):
            a=d.dropna(subset=list(range(5,end+1,5))) if end else d
            rows.append(dict(outcome=key,future=h,through=end,**fit(a[['x','baseline','income','prior',h]].rename(columns={h:'y'}))))
r=pd.DataFrame(rows)
cols=['systems','windows','slope','low','high']
def ref(a):return a.sort_values(['outcome','future'])[cols]
assert np.allclose(ref(r.query('through==15')),ref(pd.read_csv('reference.csv')),atol=1e-6)
r.to_csv('results.csv',index=False)
print(r.query('future>=20 or (through==0 and outcome=="tax_share")').round(4).to_string(index=False))
