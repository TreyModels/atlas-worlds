"""Preserve source IDs and survey notes. Keep ILO modelled and survey series distinct."""
import pandas as pd
from pathlib import Path
import numpy as np
import re
src=Path.home()/'overnight-research-local/massmech-ilo'
codes=set(Path('codes.txt').read_text().split())
inventory=pd.read_csv('ilo_inventory.csv')
toc=pd.read_csv(src.parent/'relational-floor/toc.csv',low_memory=False)
toc=toc[['id','indicator.label','unit_measure.label','database.label']].drop_duplicates('id')
inventory['id']=inventory.file.str.replace('.csv.gz','',regex=False)
inventory=inventory.merge(toc,on='id',how='left')
inventory.sort_values('id').to_csv('ilo_coverage.csv',index=False)
pattern=r'_(?:SEX(?:_(?:AGE|EDU|ECO|OCU|STE|AGE_EDU|AGE_STU|EDU_OCU))?|NOC)_(?:NB|RT|PCT|USD)_A$'
use=inventory[inventory.id.str.contains(pattern)&inventory.national_values.gt(0)]
print('Selected',len(use),flush=True)
rows=[]
for k in use.itertuples():
    data=pd.read_csv(src/k.file,low_memory=False)
    data=data[data.ref_area.isin(codes)&data.obs_value.notna()].copy()
    data['obs_value']=pd.to_numeric(data.obs_value,errors='coerce')
    data=data.dropna(subset=['obs_value'])
    # Keep the survey source and all classifications in the source tables.
    for field in ['sex','classif1','classif2','obs_status','note_source','note_indicator','note_classif']:
        if field not in data:data[field]=''
        data[field]=data[field].fillna('')
    data=data[['ref_area','time','indicator','source','sex','classif1','classif2','obs_value','obs_status','note_source','note_indicator','note_classif']]
    data.columns=['code','year','indicator','source','sex','class1','class2','value','status','note_source','note_indicator','note_classif']
    rows.append(data)
    if len(rows)%50==0:print(len(rows),flush=True)
d=pd.concat(rows,ignore_index=True)
print('Raw',d.shape,flush=True)
d.to_csv('ilo.csv.gz',index=False,compression={'method':'gzip','compresslevel':2,'mtime':0})
# A single source per indicator and stratum is required for a national feature.
q=d[d.sex.isin(['SEX_T',''])&d.status.eq('')].copy()
q['kind']=np.where(q.source.str.startswith('XA:'),'model','survey')
q['id']=q.indicator+'_'+q['kind']+'_'+q.class1+'_'+q.class2
q=q.drop_duplicates(['code','year','id'],keep=False)
q=q[q.groupby('id').value.transform('size')>=100]
q[['code','year','id','value','source']].to_csv('ilo_features.csv.gz',index=False,compression={'method':'gzip','compresslevel':2,'mtime':0})
print('Features',q.shape,q.id.nunique(),flush=True)
