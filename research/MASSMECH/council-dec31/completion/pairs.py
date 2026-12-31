"""Pair cohort-specific school exposures with survey completion."""
from pathlib import Path
import numpy as np
import pandas as pd
out=Path(__file__).resolve().parent
e=pd.read_csv(out/'exposures.csv.gz')
c=pd.read_csv(out/'uis.csv')
w=pd.read_csv(out/'wide.csv')
rows=[]
def pair(d,source,by,minimum=3,maximum=6):
    d=d.dropna(subset=['reported']).copy()
    d=d[d.year.between(2004,2026)]
    fields=['code','stage']+by
    q=d.merge(d,on=fields,suffixes=('0','1'),validate='m:m')
    q=q[(q.year1-q.year0).between(minimum,maximum)]
    q=q.sort_values('year1').drop_duplicates(fields+['year0'])
    q['source']=source
    if 'program' not in q:q['program']='all'
    q['gap']=q.year1-q.year0
    q['change']=q.reported1-q.reported0
    return q
c['shared']=False
c['n']=np.nan
w['modelled']=np.nan
w['source']='WIDE'
c0=c.copy()
c0['reported']=c0.modelled
rows.append(pair(c,'reported',[]))
rows.append(pair(c0,'modelled all',[],3,3))
rows.append(pair(w,'WIDE',['program']))
pairs=pd.concat(rows,ignore_index=True)
pairs['program']=pairs.program.fillna('all')
pairs['change_model']=pairs.modelled1-pairs.modelled0
pairs['both_sources']=pairs.shared0&pairs.shared1
pairs['overlap']=pairs.uis_reported0.notna()&pairs.uis_reported1.notna()
pairs['same_program']=pairs.program0.eq(pairs.program1)&pairs.program0.ne('other')
pairs['same_program']=pairs.same_program.fillna(False)
pairs['same_program']=pairs.same_program|pairs.source.eq('WIDE')
pairs['two_dhs']=pairs.program.isin(['DHS','MICS'])
pairs['id']=np.arange(len(pairs))
pairs.to_csv(out/'survey_pairs.csv',index=False)
print(pairs.groupby(['source','stage']).agg(n=('code','nunique'),windows=('code','size')).to_string())
all_pairs=[]
for edition,g in e.groupby('edition'):
    g=g.drop(columns='edition')
    a=pairs.copy()
    for k in [0,1]:
        a=a.merge(g.rename(columns={col:col+str(k) for col in g if col not in ['code','stage']}),on=['code','stage','year'+str(k)],how='left',validate='m:1')
    a['edition']=edition
    a['usable']=a[['gross0','gross1','net0','net1']].notna().all(axis=1)&a.entry0.eq(a.entry1)&a.duration0.eq(a.duration1)
    a['separate']=a.first_exposure1>a.last_exposure0
    a['forecast']=a.last_exposure1>=a.year0
    a['future_only']=a.first_exposure1>a.year0
    a['overlap_at_start']=a.first_exposure1<=a.year0
    a['clean']=a.clean0.eq(True)&a.clean1.eq(True)
    for col in ['gross','net']:
        for suffix in ['','_mid','_same','_last','_first']:
            key=col+suffix
            a['d'+key]=a[key+'1']-a[key+'0']
    a['gain']=a.change.gt(0).astype(int)
    a['joint']=a.groupby(['source','code','program','year0','year1']).usable.transform('sum').eq(2)
    all_pairs.append(a)
d=pd.concat(all_pairs,ignore_index=True)
d.to_csv(out/'pairs.csv.gz',index=False,compression={'method':'gzip','mtime':0})
for label,x in [('all',d),('usable',d[d.usable]),('joint',d[d.usable&d.joint]),('DHS/MICS',d[d.usable&d.two_dhs]),('disjoint',d[d.usable&d.separate])]:
    q=x.groupby(['edition','stage','source']).agg(n=('code','nunique'),m=('code','size')).reset_index()
    q['sample']=label
    rows.append(q)
cov=pd.concat(rows[3:],ignore_index=True)
cov.to_csv(out/'coverage.csv',index=False)
print(cov.query("edition=='nov' and source!='modelled all'").to_string(index=False))
