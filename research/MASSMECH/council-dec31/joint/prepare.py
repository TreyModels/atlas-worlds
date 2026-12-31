"""Rebuild two official vintages and the population, enrolment and net rate histories."""
from pathlib import Path
from zipfile import ZipFile
import hashlib
import pandas as pd
import numpy as np
out = Path(__file__).resolve().parent
root = Path.home()/'overnight-research-local'
inputs = {'feb':('astra-inputs/OPRI-202602.zip','7e35482e817d63b0cf638fb695f8a9fd2df9139ae830c0d13f2eba4706d50eca'),
          'nov':('entry-validation/opri-tail','eac7b6f4ae6544974337d65e444330508b44ce94885b74364e59787be659bdac')}
map_ids = [('primary','20062','299905','299932'),('lower','20064','999975','999976'),('upper','20070','999977','999978')]
ids = [x for _,*row in map_ids for x in row]+[f'{k}.{j}{s}' for j in range(1,4) for k,s in [('SAP',''),('NERT','.CP'),('OFST','.CP')]]
p = pd.read_csv('trajectories/data/panel.csv.gz').query("stage!='tertiary'").set_index(['code','year','stage']).sort_index()
fields = ['region','income','fold','population']
records = []
for edition,(path,checksum) in inputs.items():
    src = root/path
    assert hashlib.sha256(src.read_bytes()).hexdigest()==checksum
    with ZipFile(src) as f:
        chunks = pd.read_csv(f.open('OPRI_DATA_NATIONAL.csv'),chunksize=200000,dtype=str,keep_default_na=False)
        raw = pd.concat([c[c.INDICATOR_ID.isin(ids)&c.YEAR.astype(int).between(1998,2024)] for c in chunks])
    raw = raw.rename(columns={'INDICATOR_ID':'item','COUNTRY_ID':'code','YEAR':'year','VALUE':'value'})
    raw['year'] = raw.year.astype(int)
    raw['value'] = pd.to_numeric(raw.value,errors='coerce')
    raw['flag'] = raw.MAGNITUDE+raw.QUALIFIER
    data = raw.pivot(index=['code','year'],columns='item',values='value')
    flags = raw.pivot(index=['code','year'],columns='item',values='flag')
    for j,(stage,roll,entry,duration) in enumerate(map_ids,1):
        a = p.xs(stage,level='stage')[fields].copy()
        keys = {'roll':roll,'entry':entry,'duration':duration,'age':f'SAP.{j}','net':f'NERT.{j}.CP','outside':f'OFST.{j}.CP'}
        for field,k in keys.items():
            a[field] = data[k].reindex(a.index)
        a['clean'] = flags[list(keys.values())].reindex(a.index).eq('').all(axis=1)
        a['gross'] = 100*a.roll/a.age
        a['valid'] = a.net.between(0,100)&a.gross.gt(0)&a.age.gt(0)&(a.net+100*a.outside/a.age-100).abs().le(.01)
        a['stage'] = stage
        a['edition'] = edition
        records.append(a.reset_index())
panel = pd.concat(records,ignore_index=True)
panel.to_csv(out/'panel.csv.gz',compression={'method':'gzip','mtime':0},index=False)
print(panel.groupby(['edition','stage'])[['valid','clean']].sum())
