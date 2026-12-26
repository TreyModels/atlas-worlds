"""Age-specific stocks and tertiary enrolment thresholds in the historical panel."""
import hashlib
import json
import pandas as pd
from transitions import OUT, LOCAL, HIST, DATA

raw=LOCAL/'comparative-transitions-dec26'
records=[]
hashes={}
for sex in ['MF','F','M']:
    path=raw/f'BL2013_{sex}_v2.2.csv'
    hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    g=pd.read_csv(path,encoding='latin1').query('agefrom==25 and ageto==29').copy()
    g['primary_or_higher']=g.lpc+g.ls+g.lh
    g['secondary_or_higher']=g.lsc+g.lh
    g['any_tertiary']=g.lh
    g['completed_tertiary']=g.lhc
    records.append(g)
v=pd.concat(records,ignore_index=True)
key=['BLcode','year','sex']
assert not v.duplicated(key).any()
assert (v.lhc<=v.lh+.02).all()
v.to_csv(OUT/'age25_29_country_panel.csv',columns=key+['country','WBcode','primary_or_higher','secondary_or_higher','any_tertiary','completed_tertiary'],index=False)
rows=[]
for (sex,year),g in v.groupby(['sex','year']):
    for measure in ('primary_or_higher','secondary_or_higher','any_tertiary','completed_tertiary'):
        s=g[measure].dropna()
        rows.append(dict(sex=sex,year=year,measure=measure,n=len(s),median=s.median(),
                         at_least_50=(s>=50).sum(),at_least_90=(s>=90).sum(),maximum=s.max()))
pd.DataFrame(rows).to_csv(OUT/'age25_29_summary.csv',index=False)
names=pd.read_stata(DATA,columns=['country','BLcode']).drop_duplicates()
codes=pd.read_csv(HIST/'episodes.csv')[['country','code']].drop_duplicates()
lookup=names.merge(codes,on='country',validate='one_to_one')
events=pd.read_csv(OUT/'historical_country_transitions.csv').query("level=='ter' and threshold==50 and status=='bounded'")
checks=[]
for offset in (0,5,10):
    e=events.merge(lookup[['code','BLcode']],on='code',validate='many_to_one')
    e['year']=e.first_above.astype(int)+offset
    tmp=e.merge(v[key+['any_tertiary','completed_tertiary']],on=key,how='left',validate='many_to_one')
    tmp['offset']=offset
    checks.append(tmp[['code','sex','first_above','offset','year','any_tertiary','completed_tertiary']])
o=pd.concat(checks)
o.to_csv(OUT/'tertiary_crossing_and_attainment.csv',index=False)
(OUT/'cohort_inputs.json').write_text(json.dumps({'files':hashes,'source':'https://barrolee.github.io/BarroLeeDataSet/Data.html'},indent=2)+'\n')
print(pd.DataFrame(rows).query('sex=="F" and year==2010').round(1).to_string(index=False))
print(o.query('sex=="F"').groupby('offset').agg(n=('any_tertiary','count'),any_median=('any_tertiary','median'),completed_median=('completed_tertiary','median')).to_string())
