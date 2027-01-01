"""Lower general grade reconstruction. The latest usable roll is at t-1."""
import zipfile,sys
import pandas as pd,numpy as np
from scipy.stats import ttest_1samp
p=pd.read_csv(sys.argv[1]).sort_values(['code','year']).set_index(['code','year'])
d=pd.read_csv('predictions.csv').query("stage=='lower'").set_index(['code','year'])
ids=[str(41932+j) for j in range(1,6)]+[f'REPR.2.G{j}.CP' for j in range(1,6)]
with zipfile.ZipFile(sys.argv[2]) as z:
    chunks=pd.read_csv(z.open('OPRI_DATA_NATIONAL.csv'),dtype={'INDICATOR_ID':str},chunksize=200000,low_memory=False)
    a=pd.concat([x[x.INDICATOR_ID.isin(ids)&x.QUALIFIER.isna()] for x in chunks])
u=a.pivot(index=['COUNTRY_ID','YEAR'],columns='INDICATOR_ID',values='VALUE').reindex(p.index)
def lag(v,k):return v.groupby(level=0).shift(k)
g={}
for j in range(1,6):
    r=u[f'REPR.2.G{j}.CP']
    g[j]=100*lag(u[str(41932+j)],-1)/r.where(r>=.1)
def cohort(j,k):
    return lag(g[j],k)
def predict(n):
    # Fixed grade ratios from the last available two years. Extend first-grade trend.
    v=[cohort(j,1) for j in range(1,n+1)]
    ratios=[cohort(j,1)/cohort(j-1,2) for j in range(2,n+1)]
    trend=(v[0]/cohort(1,4))**(1/3)
    for year in range(1,5):
        v=[v[0]*trend]+[v[j]*r for j,r in enumerate(ratios)]
        if year==1:anchor=sum(v)
    return 100*np.log(sum(v)/anchor)
d['grade']=np.nan
for n in range(2,6):
    valid=p.lower_staff_duration.eq(n)
    for j in [1,2,4]:valid &= lag(p.lower_staff_duration,j).eq(n)
    d.loc[valid.reindex(d.index),'grade']=predict(n).reindex(d.index)
q=d.dropna(subset=['grade']).copy()
q.to_csv('grade-cases.csv')
e=q[['grade','network','flat','drift','ridge']].sub(q.actual,axis=0).abs().groupby(level=0).mean()
print(len(q),len(e),e.mean(),ttest_1samp(e.network-e.grade,0))
