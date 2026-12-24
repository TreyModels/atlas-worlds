#!/usr/bin/env python3
"""Descriptive, explicitly non-blind comparison to Cambodia age participation."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import hashlib,json,sys,warnings
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'engine'))
from countries import cambodia
from eduengine.measure import oos_admin

archive=Path.home()/'overnight-research-local/astra-inputs/OPRI-202602.zip'
out=Path(__file__).resolve().parent/'cambodia_diagnostic.json'
targets={'NERT.1.CP':(6,11),'NERT.2.CP':(12,14)}
parts=[]
with ZipFile(archive) as z:
 for chunk in pd.read_csv(z.open('OPRI_DATA_NATIONAL.csv'),usecols=['INDICATOR_ID','COUNTRY_ID','YEAR','VALUE'],chunksize=200000,low_memory=False):
  parts.append(chunk[(chunk.COUNTRY_ID=='KHM') & chunk.INDICATOR_ID.isin(targets) & chunk.YEAR.isin([2015,2020])])
data=pd.concat(parts)
obs={(r.INDICATOR_ID,int(r.YEAR)):float(r.VALUE) for r in data.itertuples()}
assert len(obs)==4
results=[];warnings_count={}
for seed in range(20261224,20261229):
 with warnings.catch_warnings(record=True) as caught:
  warnings.simplefilter('always')
  e=cambodia.make(anchored=False,N=200,seed=seed)
  e.run()
  for k,(lo,hi) in targets.items():
   val=100*(1-oos_admin(e,lo,hi,2020))
   assert np.isfinite(val) and 0<=val<=100
   results.append({'seed':seed,'indicator':k,'simulated_2020_pct':val})
  for w in caught:
   key=f'{w.category.__name__}: {w.message}'
   warnings_count[key]=warnings_count.get(key,0)+1
summ=[]
for k in targets:
 vals=np.array([r['simulated_2020_pct'] for r in results if r['indicator']==k])
 summ.append({'indicator':k,'age_range_assumed':list(targets[k]),'observed_2015_pct':obs[k,2015],
              'observed_2020_pct':obs[k,2020],'simulated_2020_mean_pct':float(vals.mean()),
              'simulated_seed_range_pct':[float(vals.min()),float(vals.max())],
              'abs_error_of_seed_mean_pp':abs(float(vals.mean())-obs[k,2020]),
              'persistence_abs_error_pp':abs(obs[k,2015]-obs[k,2020])})
payload={'label':'exploratory country-pack diagnostic; NOT blind validation or causal attribution',
         'notes':['Unanchored in this run, but country-pack parameters, future paths and policy dates were previously specified using historical knowledge.',
                  'Model has no sex, fixed cohort size, no migration; Cambodia age ranges agree with UNICEF guidance, but UIS denominator/source alignment requires verification.',
                  'Two selected indicators and one postperiod are too few for model selection; five seeds quantify only limited simulation noise.',
                  'Observed 2015 persistence is a simple comparison, not an estimated causal counterfactual.'],
         'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
         'code_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'engine/worlds.py',ROOT/'engine/countries/cambodia.py',*sorted((ROOT/'engine/eduengine').rglob('*.py')),Path(__file__).resolve()]},
         'cohort_size':200,'seed_count':5,'warnings':warnings_count,'results':summ,'seed_runs':results}
out.write_text(json.dumps(payload,indent=2,allow_nan=False)+'\n')
print(json.dumps(payload,indent=2))
