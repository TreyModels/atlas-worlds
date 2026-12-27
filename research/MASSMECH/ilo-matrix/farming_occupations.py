"""Extract the closest occupational and industry definitions without mixing categories."""
from fetch import cache,here
import pandas as pd
from pathlib import Path

specs={'EMP_TEMP_SEX_OC2_NB_A':['OC2_ISCO08_61','OC2_ISCO08_63','OC2_ISCO08_92'],
       'EMP_TEMP_SEX_EC2_NB_A':['EC2_ISIC4_A01']}
out=[]
for ds,keys in specs.items():
    data=pd.read_csv(cache/(ds+'.csv.gz'),low_memory=False)
    data=data[(data.sex=='SEX_T') & data.classif1.isin(keys) & ~data.obs_status.isin(['B','U'])].dropna(subset='obs_value')
    data=data.drop_duplicates(['ref_area','source','classif1','time'],keep=False)
    n=data.groupby(['ref_area','classif1','source']).size().rename('n').reset_index().sort_values(['n','source'],ascending=[False,True])
    data=data.merge(n.drop_duplicates(['ref_area','classif1'])[['ref_area','source','classif1']])
    data=data[data.ref_area.str.fullmatch('[A-Z]{3}') & ~data.ref_area.str.startswith('X')]
    out.append(data.assign(id=ds,workers=data.obs_value*1000)[['id','ref_area','time','source','classif1','workers']])
a=pd.concat(out)
a.to_csv(here/'farm_occupation_counts.csv.gz',index=False)
# Same family-adjusted results as full matrix, including explicit missing coverage.
import sqlite3
db=sqlite3.connect(cache/'results.sqlite')
rows=[]
for ds,keys in specs.items():
    for key in keys:
        label='SEX_T|'+key
        q=pd.read_sql('select * from scores where id=? and stratum=?',db,params=[ds,label])
        if q.empty:
            q=pd.DataFrame([dict(id=ds,stratum=label,stage=stage,direction=direct,mode=mode,r=None)
                            for stage in ['CR.1','CR.2','CR.3','GER.5T8'] for direct in ['school_first','labour_first'] for mode in ['observed','imputed']])
        rows.append(q)
pd.concat(rows).to_csv(here/'farm_occupation_scores.csv',index=False)
