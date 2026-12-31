"""Extract public country-level occupation tables only. Run from research/MASSMECH."""
from pathlib import Path
import hashlib
import pandas as pd
import numpy as np
out=Path(__file__).resolve().parent
cache=Path.home()/'overnight-research-local/massmech-ilo'
old=pd.read_csv('progression-dec30/labour/occupation_panel.csv')
income=pd.read_csv('matrix-dec31/income.csv').rename(columns={'iso_code':'iso'})
groups=['Low income countries','Lower middle income countries','Upper middle income countries']
print('income coverage',old.iso.isin(income[income.income_group.isin(groups)].iso).mean())
keys=['iso','source','year']
age=pd.read_csv('progression-dec30/labour/age_panel.csv').query("age=='YGE15'").set_index(keys)
tables=[]
hashes=[]
for kind in ['EMP_TEMP','EES_TEES','EMP_NIFL']:
    file=cache/f'{kind}_SEX_OCU_EDU_NB_A.csv.gz'
    hashes.append(hashlib.sha256(file.read_bytes()).hexdigest()+'  '+file.name)
    d=pd.read_csv(file,low_memory=False).rename(columns={'time':'year','ref_area':'iso'})
    d=d[(d.sex=='SEX_T') & d.iso.isin(old.iso) & d.classif1.str.startswith('OCU_SKILL_') & d.classif2.str.startswith('EDU_ISCED11_')]
    d=d[~d.obs_status.isin(['U','B','M','I','P'])].copy()
    d['skill']=d.classif1.str.replace('OCU_SKILL_','',regex=False)
    d['school']=d.classif2.str.replace('EDU_ISCED11_','',regex=False)
    d['notes']=d[['note_source','note_indicator','note_classif']].fillna('').agg('|'.join,axis=1)
    z=d.pivot(index=keys+['school'],columns='skill',values='obs_value')
    z['notes']=d[d.skill=='TOTAL'].set_index(keys+['school']).notes
    z['type']=kind
    tables.append(z.reset_index())
(out/'sources.sha256').write_text(chr(10).join(hashes)+chr(10))
data=pd.concat(tables,ignore_index=True)
data.to_csv(out/'counts.csv.gz',index=False,compression={'method':'gzip','mtime':0})
print(data.groupby('type').agg(rows=('iso','size'),systems=('iso','nunique')))
print(data[data.school.isin(['TOTAL','1','2','3'])].groupby(['type','school'])[['TOTAL','L34']].count())
print(old.groupby('level').iso.nunique())
old.to_csv(out/'reference.csv.gz',index=False,compression={'method':'gzip','mtime':0})
