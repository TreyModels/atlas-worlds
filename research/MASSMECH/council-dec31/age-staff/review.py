"""Check source-consistent professional histories and effects of individual countries."""
import pandas as pd
import numpy as np
from pathlib import Path
from zipfile import ZipFile
out=Path(__file__).resolve().parent
d=pd.read_csv(out/'windows.csv.gz')
z=d[d.verified_prof].copy()
c=pd.read_csv('council-dec30/qualified_support/periods.csv').rename(columns={'level':'stage','start':'year'})
c.year+=3
q=z.merge(c,on=['code','year','stage'],validate='1:1')
assert np.allclose(q.staff0,q.T0) and np.allclose(q.staff,q.T3)
assert np.allclose(q.dprof,q.S_pp)
q.to_csv(out/'source_consistent.csv',index=False)
fields=['log_roll','log_staff','log_ptr','dprof','log_qualified_count','prof_lower','count_qualified','count_unqualified']
results=[]
for stage,g in q.groupby('stage'):
    for k,subset in [('all',g),('net gain',g[g.gain]),('stable net',g[g.flat_net]),('net gain and pupil growth',g[g.gain&g.rise])]:
        v=subset.groupby('code')[fields].mean()
        results.append(dict(stage=stage,group=k,systems=len(v),windows=len(subset),**v.mean().to_dict()))
pd.DataFrame(results).to_csv(out/'qualifications.csv',index=False)
print(pd.DataFrame(results).query("group=='net gain'").round(2).to_string(index=False))
review=[]
for stage,g in d.query("edition=='nov' and gain and age_flat").groupby('stage'):
    x=g.groupby('code')[['log_staff','log_roll','log_ptr','log_age_count']].mean()
    for code in x.index:
        review.append(dict(stage=stage,code=code,**x.loc[code].to_dict(),**{'without_'+k:v for k,v in x.drop(code).mean().items()}))
pd.DataFrame(review).to_csv(out/'influence.csv',index=False)
print(pd.DataFrame(review).groupby('stage').without_log_ptr.agg(['min','max']).round(2))
for ed,file in [('feb','astra-inputs/OPRI-202602.zip'),('nov','entry-validation/opri-tail')]:
    with ZipFile(Path.home()/'overnight-research-local'/file) as z:
        keep=[]
        for q in pd.read_csv(z.open('OPRI_METADATA.csv'),chunksize=200000,dtype=str,keep_default_na=False):
            x=q[q.COUNTRY_ID.isin(['FSM','BDI'])&q.INDICATOR_ID.isin(['20164','20170','20064','20070'])]
            keep.append(x[x.YEAR.astype(int).between(2009,2023)])
    a=pd.concat(keep)
    a.to_csv(out/f'case_sources-{ed}.csv',index=False)
    print(ed,a.query("COUNTRY_ID=='BDI' and INDICATOR_ID=='20170' and YEAR in ['2009','2010','2012','2014']").METADATA.unique().tolist()[:3])
