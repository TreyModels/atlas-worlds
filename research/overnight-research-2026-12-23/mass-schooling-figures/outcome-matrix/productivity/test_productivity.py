"""Execute the locked ten-year worker-productivity rank comparison."""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
from scipy.stats import t as student

here=Path(__file__).resolve().parent
m,records=json.loads(Path(sys.argv[1]).read_bytes())
assert m['pages']==1
stocks=pd.read_csv(here.parent/'rank-entry/stocks.csv').pivot(index=['code','year'],columns='stage',values='pct')
codes=set(stocks.index.get_level_values('code'))
prod=pd.DataFrame([(r['countryiso3code'],int(r['date']),r['value']) for r in records if r['value'] is not None and r['countryiso3code'] in codes],columns=['code','year','productivity']).set_index(['code','year'])
prod.to_csv(here/'productivity.csv.gz')
base=stocks.join(prod)
future=base.reset_index()
future.year-=10
data=base.join(future.set_index(['code','year']),rsuffix='_later')
rows=[]
for sample in ['eligible','common']:
    for stage in stocks.columns:
        names=[stage,'productivity',stage+'_later','productivity_later']
        a=(data.dropna() if sample=='common' else data[names].dropna()).reset_index()
        for school_first in [True,False]:
            x,y=(stage,'productivity') if school_first else ('productivity',stage)
            ranks=a.groupby('year')[[x,y,y+'_later']].rank(pct=True)
            D=np.column_stack([pd.get_dummies(a.year,dtype=float),ranks[y]])
            Q=np.linalg.qr(D)[0]
            u=ranks[x].to_numpy();v=ranks[y+'_later'].to_numpy()
            u-=Q@(Q.T@u);v-=Q@(Q.T@v)
            u/=np.linalg.norm(u);v/=np.linalg.norm(v)
            r=u@v
            scores=pd.Series((u*v-r*(u*u+v*v)/2)/(1-r*r)).groupby(a.code).sum()
            G=len(scores);N=len(a)
            se=np.sqrt((scores@scores)*G/(G-1)*(N-1)/(N-D.shape[1]-1))
            z=np.arctanh(r);w=student.ppf(.975,G-1)*se
            rows.append(dict(sample=sample,stage=stage,early=x,systems=G,windows=N,r=r,lo=np.tanh(z-w),hi=np.tanh(z+w),p=2*student.sf(abs(z/se),G-1)))
d=pd.DataFrame(rows)
for _,g in d.groupby('sample'):
    o=g.p.sort_values();d.loc[o.index,'holm']=np.minimum(1,np.maximum.accumulate(o.to_numpy()*(len(o)-np.arange(len(o)))))
d.to_csv(here/'results.csv',index=False)
print(d.round(3).to_string(index=False))
