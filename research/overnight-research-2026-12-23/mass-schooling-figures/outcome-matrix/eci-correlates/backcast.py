"""Backcast SITC ECI using empirical five-year paths from other ranked economies."""
from pathlib import Path
import numpy as np
import pandas as pd
p=Path.home()/'massification_package/massification-2026-11-20/09_relations/raw/eci_growth_proj_rankings.csv'
v=pd.read_csv(p).query('in_rankings==True').pivot(index='country_iso3_code',columns='year',values='eci_sitc')
rows=[]
for code,s in v.iterrows():
    donors=v.drop(index=code)
    bank=np.concatenate([donors[list(range(t-1,t-6,-1))].subtract(donors[t],axis=0).dropna().to_numpy() for t in [2015,2020,2024]])
    for origin in [1995,2000,2005]:
        if pd.isna(s[origin]):continue
        # Match the origin in expectation; preserve empirical error across horizons.
        draws=s[origin]+bank-np.mean(bank,axis=0)
        for h in range(1,6):
            lo,hi=np.quantile(draws[:,h-1],[.025,.975])
            rows.append(dict(code=code,origin=origin,h=h,year=origin-h,estimate=s[origin],lo=lo,hi=hi,truth=s.get(origin-h,np.nan)))
d=pd.DataFrame(rows)
d.to_csv('eci_backcasts.csv',index=False)
v=d.dropna(subset=['truth']).copy()
v['abs_error']=abs(v.estimate-v.truth)
v['covered']=v.truth.between(v.lo,v.hi)
print(v.groupby('h').agg(n=('truth','size'),mae=('abs_error','mean'),coverage=('covered','mean')))
