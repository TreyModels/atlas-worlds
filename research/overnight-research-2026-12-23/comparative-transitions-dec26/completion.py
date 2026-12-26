"""Source-matched completion gaps and distinct measures of tertiary expansion."""
from pathlib import Path
import hashlib
import json
from zipfile import ZipFile
import pandas as pd
from transitions import milestone, LOCAL, OUT

archive = LOCAL / 'comparative-transitions-dec26/sdg202611.zip'
levels = ['CR.1','CR.2','CR.3']
keys = {level+suffix for level in levels for suffix in ('','.Q1','.Q5','.F','.M')}
keys.update(['GER.5T8','EA.5T8.AG25T99'])
with ZipFile(archive) as z:
    def subset(name, cols):
        with z.open(name) as f:
            it = pd.read_csv(f,chunksize=150000,usecols=cols,dtype={'INDICATOR_ID':str},low_memory=False)
            return pd.concat([g[g.INDICATOR_ID.isin(keys)] for g in it],ignore_index=True)
    idx = ['COUNTRY_ID','YEAR','INDICATOR_ID']
    val = subset('SDG_DATA_NATIONAL.csv',idx+['VALUE','QUALIFIER','MAGNITUDE'])
    notes = subset('SDG_METADATA.csv',idx+['TYPE','METADATA'])
    countries = pd.read_csv(z.open('SDG_COUNTRY.csv')).iloc[:,0].unique()
sources = notes[notes.TYPE=='Source:Data sources'].groupby(idx).METADATA.agg(lambda s:' | '.join(sorted(set(s.dropna())))).rename('source')
p = val.set_index(idx,verify_integrity=True).join(sources).reset_index()
p = p[p.YEAR<=2024].dropna(subset=['VALUE'])
v = p.pivot(index=idx[:2],columns=idx[2],values='VALUE')
s = p.pivot(index=idx[:2],columns=idx[2],values='source')
wide = []
for level in levels:
    cols = [level,level+'.Q1',level+'.Q5']
    src=s[cols]
    good=src.notna().all(axis=1)&src.nunique(axis=1).eq(1)&src[level].ne('')
    q=v.loc[good,cols].dropna().copy()
    q.columns=['national','poorest','richest']
    assert q.ge(0).all().all() and q.le(100.001).all().all()
    q['source']=src.loc[q.index,level]
    q['level']=level
    wide.append(q.reset_index())
w=pd.concat(wide)
w.to_csv(OUT/"wealth_survey_observations.csv",index=False)
w=w[w.YEAR.between(2010,2024)].sort_values('YEAR')
latest=w.drop_duplicates(['COUNTRY_ID','level'],keep='last').copy()
joint=w.groupby(['COUNTRY_ID','YEAR','source']).filter(lambda g:g.level.nunique()==3)
joint=joint.sort_values('YEAR').drop_duplicates(['COUNTRY_ID','level'],keep='last')
latest.to_csv(OUT/'latest_wealth_completion.csv',index=False)
joint.to_csv(OUT/'same_survey_three_levels.csv',index=False)
rows=[]
for name,frame in [('latest',latest),('all_levels_same_survey',joint)]:
    for level,g in frame.groupby('level'):
        for cut in (90,95):
            h=g[g.national>=cut]
            rows.append(dict(sample=name,level=level,cut=cut,all_countries=len(g),national_reached=len(h),
                             poorest_below_cut=(h.poorest<cut).sum(),poorest_below_80=(h.poorest<80).sum(),
                             national_median=h.national.median(),poorest_median=h.poorest.median(),
                             richest_median=h.richest.median(),median_paired_gap=(h.richest-h.poorest).median()))
pd.DataFrame(rows).to_csv(OUT/'wealth_summary.csv',index=False)
records=[]
for code in countries:
    for level in levels:
        for sex,suffix in [('both',''),('female','.F'),('male','.M')]:
            q=p[(p.COUNTRY_ID==code)&(p.INDICATOR_ID==level+suffix)].set_index('YEAR').VALUE
            for cut in (50,90,95):
                status,lo,hi,confirm=milestone(q,cut,7)
                records.append(dict(code=code,level=level,sex=sex,cut=cut,status=status,below=lo,
                                    reached=hi,confirmed=confirm,n=len(q)))
d=pd.DataFrame(records)
d.to_csv(OUT/'completion_country_transitions.csv',index=False)
d.groupby(['sex','level','cut','status']).size().rename('countries').to_csv(OUT/'completion_coverage.csv')
t=v[['GER.5T8','EA.5T8.AG25T99']].dropna().reset_index().query('YEAR>=2010')
t.sort_values('YEAR').drop_duplicates('COUNTRY_ID',keep='last').to_csv(OUT/'latest_tertiary.csv',index=False)
(OUT/'completion_inputs.json').write_text(json.dumps({'source':'https://download.uis.unesco.org/bdds/202611/SDG.zip',
   'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'national_entities':len(countries),
   'date_limit':2024,'matched_wealth_period':[2010,2024]},indent=2)+'\n')
