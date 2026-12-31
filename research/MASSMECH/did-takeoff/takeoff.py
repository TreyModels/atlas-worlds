import pandas as pd, numpy as np
from pathlib import Path
from scipy.stats import t
out=Path('.')
out.mkdir(exist_ok=True)
d=pd.read_csv('../did-administration/country_year.csv.gz').set_index(['code','year']).sort_index()
d['admin']=100*np.log(d.public_admin_jobs.where(d.public_admin_jobs>0))
d['all_jobs']=100*np.log(d.jobs)
d['relative']=d.admin-d.all_jobs
d['per_head']=d.admin-d.population
d['income']=np.log(d.gdp_pc)
d['sector']=d.admin_share
d['education']=100*np.log(d.education_jobs)
d['clerks']=100*np.log(d.clerical.where(d.clerical>0))
d['sector_jobs']=d.public_admin_jobs*1000
d['lmic']=~d['class'].str.startswith('High',na=False)
def shift(k,j):
    return d[k].reindex(pd.MultiIndex.from_arrays([d.index.get_level_values(0),d.index.get_level_values(1)+j])).set_axis(d.index)
rows=[]
pairs=[]
for h,cut in [(5,10),(5,5),(3,5)]:
 for school in ['primary_gross','lower_gross','upper_gross','primary_completion','lower_completion','upper_completion']:
    z=d[['class','lmic','income','sector','sector_jobs']].copy()
    z['level']=d[school]
    z['previous']=z.level-shift(school,-h)
    z['gain']=shift(school,h)-z.level
    for k in ['admin','all_jobs','relative','per_head','sector','education','clerks','sector_jobs']:
        z[k+'_before']=d[k]-shift(k,-h)
        z[k+'_during']=shift(k,h)-d[k]
        z[k+'_earlier']=shift(k,-h)-shift(k,-2*h)
    z=z.dropna(subset=['previous','gain','admin_before','all_jobs_before','income','class']).reset_index()
    z=z[(z.level<90)&(z.previous<=cut/2)&(z.level>=0)]
    z['event']=z.gain>=cut
    z['school']=school
    z['horizon']=h
    z['cut']=cut
    z['first']=z.event&~z.groupby('code').event.cumsum().gt(1)
    rows.append(z)
    for _,g in z.groupby('year'):
        for _,a in g[g['first']].iterrows():
            b=g[(g.gain<=cut/2)&(g.lmic==a.lmic)]
            diff=(b[['income','level','previous','sector']]-a[['income','level','previous','sector']].astype(float))/[.5,10,5,2]
            dist=diff.pow(2).sum(axis=1).where(diff.abs().max(axis=1)<=1)
            if dist.notna().any():
                c=b.loc[dist.idxmin()]
                pairs.append(dict(**a.to_dict(),control=c.code,**{'c_'+k:c[k] for k in ['level','income','previous','gain','sector','sector_jobs']+list(z.filter(regex='_(before|during|earlier)$'))}))
r=pd.concat(rows)
p=pd.DataFrame(pairs)
r.to_csv(out/'windows.csv.gz',index=False)
p.to_csv(out/'pairs.csv',index=False)
summ=[]
for sample in ['all','lmic','low']:
 for keys,g in p.groupby(['school','horizon','cut']):
    if sample=='lmic':g=g[g.lmic]
    if sample=='low':g=g[g['class'].str.startswith('Low')]
    if len(g)<3:continue
    for k in ['admin','relative','per_head','sector','education','clerks','all_jobs']:
        v=g.dropna(subset=[k+'_before','c_'+k+'_before']).copy()
        if len(v)<3:continue
        diff=v[k+'_before']-v['c_'+k+'_before']
        n=len(v)
        avg=diff.mean()
        score=pd.concat([(diff-avg).groupby(v.code).sum(),-(diff-avg).groupby(v.control).sum()]).groupby(level=0).sum()
        m=v.control.nunique()
        se=np.sqrt((score**2).sum()*len(score)/(len(score)-1))/n
        width=t.ppf(.975,min(n,m)-1)*se
        summ.append(dict(school=keys[0],horizon=keys[1],cut=keys[2],sample=sample,outcome=k,n=n,controls=m,rising=(v[k+'_before']>0).sum(),average=v[k+'_before'].mean(),comparison=v['c_'+k+'_before'].mean(),gap=avg,lo=avg-width,hi=avg+width,prior=(v[k+'_earlier']-v['c_'+k+'_earlier']).mean(),during=(v[k+'_during']-v['c_'+k+'_during']).mean(),school_gain=v.gain.mean(),control_gain=v.c_gain.mean()))
s=pd.DataFrame(summ)
s.to_csv(out/'summary.csv',index=False)
print(s.query("sample=='lmic' and horizon==5 and cut==10 and outcome in ['admin','relative']")[['school','outcome','n','controls','rising','average','comparison','gap','lo','hi']].round(2).to_string(index=False))
print(r.query("first and lmic and horizon==5 and cut==10").groupby('school').agg(n=('code','size'),rise=('admin_before',lambda x:sum(x>0)),relative=('relative_before',lambda x:sum(x>0))))
