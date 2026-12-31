"""Compare education-specific unemployment, employment and participation on same-country dates."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
out=Path(__file__).resolve().parent
x=pd.read_csv(out/'panel.csv.gz',low_memory=False)
keys=['code','source','age']
raw=[]
for age,g in x.groupby('age'):
    for spec in ['intermediate','upper','neet']:
        if spec!='intermediate' and age!='15-24':continue
        if spec=='neet':
            z=g.dropna(subset=['neet_intermediate','neet_advanced']).copy()
            variables=['neet_intermediate','neet_advanced','gap_neet_intermediate']
            z['note_intermediate']=z['note_intermediate'].fillna('')
            z['note_advanced']=z['note_advanced'].fillna('')
        else:
            z=g[g.consistent if spec=='intermediate' else g.exact].copy()
            variables=[key+'_'+group for key in ['u','e','p','unemp_pop'] for group in [spec,'advanced']]+['gap_'+key+'_'+spec for key in ['u','e','p','unemp_pop']]
        z['spec']=spec
        z=z.sort_values(['code','source','year'])
        y=z.set_index(['code','source','year'])
        for horizon in [3,4,5]:
            b=z.copy()
            def at(v,k):
                return v.reindex(pd.MultiIndex.from_arrays([b.code,b.source,b.year-k])).to_numpy()
            for col in variables:
                b['before_'+col]=at(y[col],horizon)
                b['change_'+col]=b[col]-b['before_'+col]
            b['continuous']=True
            b['same_notes']=True
            for k in range(1,horizon+1):
                b['continuous'] &= np.isfinite(at(y[variables[0]],k))
                for name in ['note_intermediate','note_advanced']:
                    b['same_notes'] &= at(y[name].fillna(''),k)==b[name].fillna('')
            b['horizon']=horizon
            b['start']=b.year-horizon
            b['period']=np.select([b.horizon.eq(4)&b.year.eq(2019),b.horizon.eq(5)&b.year.eq(2024),b.horizon.eq(3)],['2015-19','2019-24','three-year'],default='other')
            b=b[b.period!='other'].dropna(subset=['change_'+variables[0]])
            raw.append(b)
data=pd.concat(raw,ignore_index=True)
data.to_csv(out/'changes.csv.gz',index=False,compression={'method':'gzip','mtime':0})
def summary(g,sample,age,spec,period):
    variables=['neet'] if spec=='neet' else ['u','e','p','unemp_pop']
    label='intermediate' if spec=='neet' else spec
    stats=[]
    for var in variables:
        y='change_gap_'+var+'_'+label
        fields=[y,'before_gap_'+var+'_'+label,'gap_'+var+'_'+label,'change_'+var+'_'+label,'change_'+var+'_advanced']
        z=g.dropna(subset=fields)
        if not len(z):continue
        times=z.groupby(['code','year'])[fields].mean()
        k=times.groupby('code').mean()
        n=len(k)
        if n<3:continue
        m=k[y].mean()
        se=k[y].sem()
        ci=t.ppf(.975,n-1)*se
        stats.append(dict(sample=sample,age=age,spec=spec,period=period,outcome=var,countries=n,windows=len(times),source_windows=len(z),before=k[fields[1]].mean(),after=k[fields[2]].mean(),secondary=k[fields[3]].mean(),tertiary=k[fields[4]].mean(),gap=m,lo=m-ci,hi=m+ci,p=2*t.sf(abs(m/se),n-1),positive_pct=100*(k[y]>0).mean()))
    return stats
rows=[]
for (age,spec,period),g in data.groupby(['age','spec','period']):
    strict=g[g.continuous&g.same_notes]
    for key,z in [('continuous',strict),('endpoints',g),('all consecutive',g[g.continuous]),('LMIC',strict[strict.lmic]),('2020 excluded',strict[(strict.start>2020)|(strict.year<2020)]),('no US',strict[strict.code!='USA'])]:
        rows.extend(summary(z,key,age,spec,period))
    if spec=='intermediate' and age in ['20-24','25-29']:
        other='20-24' if age=='25-29' else '25-29'
        keys=data[(data.age==other)&(data.spec==spec)&(data.period==period)&data.continuous&data.same_notes][['code','source','year']]
        q=strict.merge(keys,on=['code','source','year'],validate='1:1')
        rows.extend(summary(q,'both ages',age,spec,period))
r=pd.DataFrame(rows)
main=r['sample'].eq('continuous')&r.spec.eq('intermediate')&r.period.eq('three-year')&r.outcome.isin(['u','e'])
r.loc[main,'holm']=multipletests(r.loc[main,'p'],method='holm')[1]
r.to_csv(out/'results.csv',index=False)
print(r.loc[main,['age','outcome','countries','windows','before','after','secondary','tertiary','gap','lo','hi','holm']].round(2).to_string(index=False))
print(r.query("sample=='continuous' and spec=='intermediate' and period=='2019-24' and outcome in ['u','e']")[['age','outcome','countries','before','after','secondary','tertiary','gap','lo','hi']].round(2).to_string(index=False))
