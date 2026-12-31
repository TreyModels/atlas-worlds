"""Independent survey attendance and subsequent completion, using the same programme."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
out=Path(__file__).resolve().parent
wide=Path.home()/'overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv'
cols=['iso_code','year','survey','category']
for g in ['lowsec','upsec']:
    cols+=[f'{name}_{g}{suffix}_{kind}' for name,suffix in [('eduout',''),('comp','_v2')] for kind in ['m','no']]
a=pd.read_csv(wide,usecols=cols,encoding='latin1').query("category=='Total' and survey in ['DHS','MICS']").rename(columns={'iso_code':'code','survey':'program'})
a=a.dropna(subset=['year']).copy()
a['year']=a.year.astype(int)

panel=pd.read_csv(out.parent/'joint/panel.csv.gz').query("edition=='nov' and stage in ['upper','lower']")
s=panel.set_index(['code','year','stage'])
rows=[]
for stage,level in [('lower','lowsec'),('upper','upsec')]:
    d=a.copy()
    for k,field in [('attendance','eduout_'+level),('completion','comp_'+level+'_v2')]:
        d[k]=100*d[field+'_m'].where(d[field+'_no'].ge(50)&d[field+'_m'].between(0,1))
    d['attendance']=100-d.attendance
    d=d[['code','program','year','attendance','completion']]
    assert d.groupby(['code','program','year'])[['attendance','completion']].nunique().le(1).all().all()
    d=d.groupby(['code','program','year'],as_index=False).first()
    x=d.merge(d,on=['code','program'],suffixes=('0','1'))
    x=x[(x.year1-x.year0).between(3,5)]
    z=x.merge(d,on=['code','program']).rename(columns={'year':'year2','completion':'completion2','attendance':'attendance2'})
    z=z[(z.year2-z.year1).between(3,5)]
    z=z.dropna(subset=['attendance0','attendance1','completion1','completion2']).copy()
    z['stage']=stage
    z['survey_gain']=z.attendance1-z.attendance0
    z['completion_change']=z.completion2-z.completion1
    z['net_gain']=np.nan
    z['gross_gain']=np.nan
    z['stable']=True
    for i,r in z.iterrows():
        w=s.xs((r.code,stage),level=('code','stage')).reindex(range(r.year0,r.year2+1))
        z.loc[i,'stable']=w.entry.nunique()==1 and w.duration.nunique()==1 and w.entry.notna().all() and w.duration.notna().all()
        for k in ['net','gross']:
            z.loc[i,k+'_gain']=w.loc[r.year1,k]-w.loc[r.year0,k]
    rows.append(z)
data=pd.concat(rows,ignore_index=True)
data.to_csv(out/'survey_triples.csv',index=False)
summaries=[]
for stage,g in data.groupby('stage'):
    for tag,x in [('all',g),('stable',g[g.stable]),('joint UIS',g[g.stable].dropna(subset=['gross_gain','net_gain']))]:
        if not len(x):continue
        x=x.assign(agree=100*(np.sign(x.survey_gain)==np.sign(x.completion_change)),positive=100*(x.completion_change>0))
        v=x.groupby('code')[['survey_gain','completion_change','positive','agree']].mean()
        summaries.append(dict(stage=stage,group=tag,n=len(v),windows=len(x),**v.mean().to_dict()))
        if tag=='all':
            print(x[['code','year0','year1','year2','survey_gain','completion_change','stable']].round(1).to_string(index=False)[:820])
print(pd.DataFrame(summaries).round(2).to_string(index=False))
pd.DataFrame(summaries).to_csv(out/'survey_triples_summary.csv',index=False)
