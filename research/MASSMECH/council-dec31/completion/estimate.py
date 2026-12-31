"""Conditional changes in reported and modelled completion."""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from scipy.stats import t
out=Path(__file__).resolve().parent
d=pd.read_csv(out/'pairs.csv.gz',low_memory=False)
rows=[]
gains=[]
def estimate(g,tag,outcome='change',suffix='',within=False):
    for stage,x in g.groupby('stage'):
        x=x.dropna(subset=[outcome,'dnet'+suffix,'dgross'+suffix]).copy()
        if x.code.nunique()<8:continue
        x['net_gain']=x['dnet'+suffix]/5
        x['gross_gain']=x['dgross'+suffix]/5
        x['initial']=x.modelled0 if outcome=='change_model' else x.reported0
        x['year']=x.year0-2010
        x['base_net']=x['net'+suffix+'0']
        x['base_gross']=x['gross'+suffix+'0']
        controls=['initial','year','gap','base_net','base_gross']
        X=x[controls].copy()
        if within:
            X=pd.concat([X,pd.get_dummies(x.code,drop_first=True,dtype=float)],axis=1)
        X=sm.add_constant(X)
        weights=1/x.groupby('code').year0.transform('size')
        for measure,terms in [('net',['net_gain']),('gross',['gross_gain']),('joint',['net_gain','gross_gain'])]:
            design=pd.concat([X,x[terms]],axis=1)
            fit=sm.WLS(x[outcome],design,weights=weights).fit(cov_type='cluster',cov_kwds={'groups':x.code},use_t=True)
            for term in terms:
                value=fit.params[term]
                se=fit.bse[term]
                n=x.code.nunique()
                margin=t.ppf(.975,n-1)*se
                rows.append(dict(sample=tag,stage=stage,measure=measure,term=term,systems=n,windows=len(x),estimate=value,lo=value-margin,hi=value+margin,p=2*t.sf(abs(value/se),n-1)))
        for key in ['net_gain','gross_gain']:
            for group,z in [('all',x),('large',x[x[key]>=1]),('smaller',x[x[key]<1]),('decline',x[x[key]<=0])]:
                if len(z)==0:continue
                v=z.assign(positive=100*z[outcome].gt(0)).groupby('code')[[outcome,'positive',key]].mean()
                gains.append(dict(sample=tag,stage=stage,term=key,group=group,systems=len(v),windows=len(z),gain=5*v[key].mean(),completion=v[outcome].mean(),positive=v.positive.mean()))
u=d.query("edition=='nov' and usable").copy()
a=u[u.source=='reported']
b=u[u.source=='WIDE']
f=d.query("edition=='feb' and usable and source=='reported'")
estimate(a,'reported')
estimate(a,'reported country FE',within=True)
estimate(a[a.joint],'reported joint dates')
estimate(a[a.same_program],'reported same programme')
estimate(a[a.program0!='EU-LFS'],'reported no EU-LFS')
estimate(a[a.gap==3],'reported fixed 3')
estimate(a[a.gap>=4],'reported gap 4 to 6')
estimate(a[a.clean],'reported clean')
estimate(a[a.separate],'reported separated')
estimate(a,'modelled same dates',outcome='change_model')
estimate(u[u.source=='modelled all'],'modelled all')
estimate(b,'WIDE')
estimate(b[b.program!='EU-LFS'],'WIDE no EU-LFS')
estimate(f,'February reported')
common=a[a.id.isin(f.id)]
estimate(common,'November common')
estimate(f[f.id.isin(a.id)],'February common')
for suffix in ['_first','_last','_mid','_same']:
    estimate(a,'reported'+suffix,suffix=suffix)
    estimate(d.query("edition=='nov' and source=='reported' and entry0==entry1 and duration0==duration1"),'broad'+suffix,suffix=suffix)
for name,z in [('reported gross only',d.query("edition=='nov' and source=='reported' and entry0==entry1 and duration0==duration1").dropna(subset=['dgross']))]:
    for stage,g in z.groupby('stage'):
        x=g.assign(initial=g.reported0,year=g.year0-2010,gross_gain=g.dgross/5)
        X=sm.add_constant(x[['initial','year','gap','gross0','gross_gain']])
        fit=sm.WLS(x.change,X,weights=1/x.groupby('code').year0.transform('size')).fit(cov_type='cluster',cov_kwds={'groups':x.code},use_t=True)
        value=fit.params['gross_gain']
        n=x.code.nunique()
        margin=t.ppf(.975,n-1)*fit.bse['gross_gain']
        rows.append(dict(sample=name,stage=stage,measure='gross',term='gross_gain',systems=n,windows=len(x),estimate=value,lo=value-margin,hi=value+margin,p=fit.pvalues['gross_gain']))
r=pd.DataFrame(rows)
k=r['sample'].eq('reported')&r.measure.isin(['gross','net'])
r.loc[k,'holm']=multipletests(r.loc[k,'p'],method='holm')[1]
r.to_csv(out/'estimates.csv',index=False)
pd.DataFrame(gains).to_csv(out/'gains.csv',index=False)
print(r.query("sample in ['reported','modelled same dates','modelled all','WIDE'] and measure!='joint'").round(3).to_string(index=False))
