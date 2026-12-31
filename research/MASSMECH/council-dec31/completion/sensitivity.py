"""Diagnose influence, date support, earlier trends and programme overlap."""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import t
out=Path(__file__).resolve().parent
d=pd.read_csv(out/'pairs.csv.gz',low_memory=False)
a=d.query("edition=='nov' and usable and source=='reported'").copy()
base=pd.read_csv(out/'uis.csv')
a['years']=(a.year0-2010)
a['net_five']=a.dnet/5
a['gross_five']=a.dgross/5
a['big']=a.dnet>=5
def fit(z,label):
    v=z.copy()
    n=v.code.nunique()
    if n<8:return
    base=['reported0','years','gap','net0','gross0']
    if 'extra' in v.columns:base+=['extra']
    fits=[]
    for key in ['net_five','gross_five','big']:
        X=sm.add_constant(v[base+[key]].astype(float))
        result=sm.WLS(v.change,X,weights=1/v.groupby('code').year0.transform('size')).fit(cov_type='cluster',cov_kwds={'groups':v.code},use_t=True)
        value=result.params[key]
        ci=t.ppf(.975,n-1)*result.bse[key]
        fits.append(dict(sample=label,stage=v.stage.iloc[0],systems=n,windows=len(v),measure=key,estimate=value,lo=value-ci,hi=value+ci))
    return fits
rows=[]
leave=[]
for stage,x in a.groupby('stage'):
    for key,g in [('all',x),('known by baseline',x[x.last_exposure1<=x.year0]),('no large outcome',x[x.change.abs()<=10]),('no large input',x[x.dnet.abs()<=10]),('no large change',x[(x.change.abs()<=10)&(x.dnet.abs()<=10)]),('same programme',x[x.same_program]),('no switches or large change',x[x.same_program&x.change.abs().le(10)]),('annual programmes',x[x.program0.isin(['EU-LFS','LFS','ECLAC'])&x.same_program]),('non annual programmes',x[~x.program0.isin(['EU-LFS','LFS','ECLAC'])]),('no IDN',x[x.code!='IDN'])]:
        r=fit(g,key)
        if r:rows.extend(r)
    for code in x.code.unique():
        leave.extend(fit(x[x.code!=code],code))
    z=x.sort_values(['code','year0'])
    q=[]
    for code,y in z.groupby('code'):
        last=-1
        for r in y.itertuples():
            if r.year0>=last:
                q.append(r.Index)
                last=r.year1
    rows.extend(fit(z.loc[q],'nonoverlap survey intervals'))
    history=x.merge(base[['code','stage','year','reported']].rename(columns={'year':'earlier','reported':'before'}),on=['code','stage'],validate='m:m')
    history=history[(history.year0-history.earlier).between(3,6)&history.before.notna()]
    history=history.sort_values('earlier').drop_duplicates('id',keep='last')
    history['extra']=(history.reported0-history.before)/(history.year0-history.earlier)
    rows.extend(fit(history,'prior completion'))
    rows.extend(fit(history.drop(columns='extra'),'same prior dates'))
    k=history.copy()
    k['change']=(k.reported0-k.before)*k.gap/(k.year0-k.earlier)
    k['reported0']=k.before
    k['years']=k.earlier-2010
    k['gap']=k.year0-k.earlier
    k['change']=history.reported0-history.before
    rows.extend(fit(k.drop(columns='extra'),'earlier outcome comparison'))
r=pd.DataFrame(rows)
r.to_csv(out/'sensitivity.csv',index=False)
l=pd.DataFrame(leave)
l.to_csv(out/'leave.csv',index=False)
print(r.query("stage=='upper' and measure=='net_five'").round(2).to_string(index=False))
print(l.query("stage=='upper' and measure=='net_five'").sort_values('estimate').iloc[[0,1,-2,-1]].round(2).to_string(index=False))
# Recheck stability all the way to the survey year when the school structure is available.
panel=pd.read_csv(out.parent/'joint/panel.csv.gz').query("edition=='nov'").set_index(['code','stage','year']).sort_index()
flag=[]
for x in a.itertuples():
    history=panel.loc[(x.code,x.stage)].reindex(range(int(x.first_exposure0),x.year1+1))
    flag.append(history.entry.eq(x.entry0).all() and history.duration.eq(x.duration0).all())
a['stable_through_survey']=flag
for stage,g in a[a.stable_through_survey].groupby('stage'):
    rows.extend(fit(g,'stable through survey'))
pd.DataFrame(rows).to_csv(out/'sensitivity.csv',index=False)
print(pd.DataFrame(rows).query("sample=='stable through survey' and measure=='net_five'").round(2).to_string(index=False))
