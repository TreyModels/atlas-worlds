"""Test whether timing and stage-specific change matter within matched survey dates."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
import statsmodels.api as sm
out=Path(__file__).resolve().parent
d=pd.read_csv(out/'pairs.csv.gz',low_memory=False)
a=d.query("edition=='nov' and usable and source=='reported' and joint")
up=a.query("stage=='upper'")
lo=a.query("stage=='lower'")
pair=up.merge(lo,on=['code','year0','year1'],validate='1:1',suffixes=('_u','_l')).copy()
pair['year']=pair.year0-2010
pair['gap']=pair.year1-pair.year0
for key in ['change','dnet','dgross','reported0','net0','gross0']:
    pair[key]=pair[key+'_u']-pair[key+'_l']
for key in ['dnet','dgross']:
    pair[key]=pair[key]/5
rows=[]
for tag,z in [('all',pair),('same survey family',pair[pair.program0_u.eq(pair.program0_l)&pair.program1_u.eq(pair.program1_l)]),('exact same sources',pair[pair.source0_u.eq(pair.source0_l)&pair.source1_u.eq(pair.source1_l)])]:
    for fields in [['dnet'],['dgross'],['dnet','dgross']]:
        X=sm.add_constant(z[['year','gap','reported0','net0','gross0']+fields])
        fit=sm.WLS(z.change,X,weights=1/z.groupby('code').year0.transform('size')).fit(cov_type='cluster',cov_kwds={'groups':z.code},use_t=True)
        for key in fields:
            n=z.code.nunique()
            v=fit.params[key]
            lim=t.ppf(.975,n-1)*fit.bse[key]
            rows.append(dict(sample=tag,terms=' + '.join(fields),term=key,systems=n,windows=len(z),estimate=v,lo=v-lim,hi=v+lim))
r=pd.DataFrame(rows)
r.to_csv(out/'paired_stages.csv',index=False)
print(r.round(2).to_string(index=False))
