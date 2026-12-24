"""Audit UIS total-NER provenance and lower bound on age/level mismatch."""
from pathlib import Path
from zipfile import ZipFile
import hashlib, json
import pandas as pd

L=Path.home()/'overnight-research-local'
D=Path(__file__).resolve().parent
z=L/'astra-inputs/OPRI-202602.zip'
base=L/'historical/expanded_matrix/education/extract'
paths={'primary':L/'education-sequence/primary_net.csv'}
for lv in ('lower','upper'):
    paths[lv]=next((base/f'{lv}_secondary_net_enrolment').glob('*.csv'))
labels={'primary':1,'lower':2,'upper':3}
frames=[]
for level,path in paths.items():
    x=pd.read_csv(path).melt(id_vars=['Entity','Code','Year'],value_vars=['Girls','Boys'],var_name='sex',value_name='owid').dropna()
    x=x.rename(columns={'Code':'code','Year':'year'})
    x['indicator']='NERT.'+str(labels[level])+'.'+x.sex.map({'Girls':'F','Boys':'M'})+'.CP'
    x['level']=level
    frames.append(x)
x=pd.concat(frames,ignore_index=True)
with ZipFile(z) as f:
    it=pd.read_csv(f.open('OPRI_DATA_NATIONAL.csv'),usecols=['INDICATOR_ID','COUNTRY_ID','YEAR','VALUE'],chunksize=200000)
    parts=[]
    ids=set(x.indicator)
    for chunk in it:
        parts.append(chunk[chunk.INDICATOR_ID.isin(ids)])
s=pd.concat(parts).rename(columns={'INDICATOR_ID':'indicator','COUNTRY_ID':'code','YEAR':'year','VALUE':'uis'})
y=x.merge(s,on=['indicator','code','year'],how='inner',validate='many_to_one')
y['abs_diff']=(y.owid-y.uis).abs()
summary=y.groupby(['level','sex']).agg(rows=('uis','size'),countries=('code','nunique'),max_absolute_diff=('abs_diff','max'),median_absolute_diff=('abs_diff','median')).reset_index()
summary.to_csv(D/'source_matches.csv',index=False)
res=[]
for level in ('lower','upper'):
    total=pd.read_csv(paths[level])
    gross=pd.read_csv(next((base/f'{level}_secondary_gross_enrolment').glob('*.csv')))
    p=total.merge(gross,on=['Code','Year'],suffixes=('_total','_gross'))
    for sex in ('Girls','Boys'):
        q=p[['Code','Year',sex+'_total',sex+'_gross']].dropna().copy()
        q.columns=['code','year','total','gross']
        q['level']=level; q['sex']=sex
        q['minimum_outside_level']=(q.total-q.gross).clip(lower=0)
        res.append(q)
r=pd.concat(res)
meta=json.loads((Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data/meta.json').read_text())
r=r[r.code.isin({c for c,v in meta.items() if v['region']!='Aggregates'})]
r.to_csv(L/'astra-inputs/age_group_vs_level_gross.csv',index=False)
for level in ('lower','upper'):
  for sex in ('Girls','Boys'):
    for year in (2010,2019):
      q=r[(r.level==level)&(r.sex==sex)&(r.year==year)]
      print(level,sex,year,'countries',len(q),'bound>=10pp',sum(q.minimum_outside_level>=10),'bound>=20pp',sum(q.minimum_outside_level>=20),'median',round(q.minimum_outside_level.median(),2))
print('source matches')
print(summary.to_string(index=False))
print('UIS archive sha256',hashlib.sha256(z.read_bytes()).hexdigest())
