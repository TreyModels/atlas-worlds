"""Prepare the historical checks from the aggregate research archive only."""
from pathlib import Path
from hashlib import sha256
import gzip,sys
import pandas as pd
import numpy as np
D=Path(__file__).resolve().parent
src=Path(sys.argv[1])
paths=['motor-test/aggregate.csv.gz','persistence-hysteresis/government/spending.csv',
       'persistence-hysteresis/premiums.csv','dhs-advantage/changes.csv',
       'motor-test/OPRI_reported.csv.gz','motor-test/SDG_reported.csv.gz']
manifest=''.join(sha256((src/p).read_bytes()).hexdigest()+'  '+p+'\n' for p in paths)
target=D/'SOURCES.sha256'
if target.exists():
    assert target.read_text()==manifest
else:
    target.write_text(manifest)
a,g,w,d,op,sd=[pd.read_csv(src/p,low_memory=False) for p in paths]
flags=pd.concat([op,sd],ignore_index=True).rename(columns={'COUNTRY_ID':'code','YEAR':'year'})
flags['flag']=(flags.QUALIFIER.fillna('')+' '+flags.MAGNITUDE.fillna('')).str.strip()
flags=flags.set_index(['INDICATOR_ID','code','year'])
keys=['code','year','stage']
levels={'1':'primary','3':'secondary','5T8':'tertiary'}
enrol={'1':'20062','3':'20070','5T8':'25053'}
rows=[]
for k,stage in levels.items():
    b=a.loc[a.stage==k,['code','year','roll','age','hhpc']].set_index(['code','year'])
    for col,idx in [('roll',enrol[k]),('age','SAP.'+k),('household','XGDP.FSHH.FFNTR')]:
        b[col+'_flag']=flags.loc[idx].flag.reindex(b.index)
    rows.append(b.reset_index().assign(stage=stage))
z=pd.concat(rows,ignore_index=True)
z=z.merge(g[keys+['real_total','population','flag']],on=keys,how='left',validate='1:1')
z=z.merge(w[w.definition.eq('monthly_'+w.stage)][keys+['premium','source','notes']],on=keys,how='left',validate='1:1')
z['government']=z.real_total/z.population.where(z.population>0)
z['pay']=np.exp(z.premium/100)
z=z.drop(columns=['real_total','premium','population']).rename(columns={'flag':'government_flag','hhpc':'household'})
z=z.sort_values(['stage','code','year'])
assert z.groupby(['stage','code']).size().eq(55).all()
(D/'series.csv.gz').write_bytes(gzip.compress(z.to_csv(index=False,float_format='%.15g').encode(),mtime=0))
# Only the national, already published, derived differences enter the survey comparison.
s=d[['iso3','stage','start','end']].rename(columns={'iso3':'code'}).copy()
s['stage']=s.stage.replace({'higher':'tertiary'})
for y,name in [('bottom','poorer'),('top','richer')]:
    s[name+'_change_pp']=(d[y+'1']-d[y+'0']).round(8)
assert len(s)==99 and not s.duplicated(['code','stage']).any() and not s.isna().any().any()
s.to_csv(D/'survey_changes.csv',index=False)
print('National year-stage rows:',len(z),'Survey pairs:',len(s))
