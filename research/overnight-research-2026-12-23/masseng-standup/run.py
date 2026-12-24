#!/usr/bin/env python3
"""Run existing eduengine toy scenarios and export only population aggregates."""
import os
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
import argparse
import hashlib
import json
import math
from pathlib import Path
import platform
import sys
import warnings

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'engine'))
import numpy as np
import scipy
import worlds
from eduengine.measure import oos_admin, completion_cohort

OUTCOMES=('primary','lower','upper','tertiary')
AGES={'primary_age':(6,11),'lower_secondary_age':(12,14),'upper_secondary_age':(15,17)}
QUOTAS=[{'kind':'bar','bar':3.0},{'kind':'quota','share':.55,'cut0':7.0},
        {'kind':'quota','share':.45,'cut0':10.0},{'kind':'bar','bar':11.5}]
SCENARIOS={'baseline':{},'higher_credit':{'borrow':.4},'quota_gates':{'gates':QUOTAS}}

def finite(x):
    if x is None:return None
    x=float(x)
    return x if math.isfinite(x) else None

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--cohort-size',type=int,default=200)
    p.add_argument('--seeds',type=int,default=5)
    p.add_argument('--start-year',type=int,default=1960)
    p.add_argument('--years',type=int,default=60)
    p.add_argument('--base-seed',type=int,default=20261224)
    a=p.parse_args()
    if a.cohort_size<100 or a.cohort_size>1000 or not 1<=a.seeds<=20 or not 60<=a.years<=100:
        p.error('cohort-size 100..1000; seeds 1..20; years 60..100')
    if a.out.exists():p.error('output already exists; choose a new path')
    runs=[]; warning_counts={}
    for scenario,overrides in SCENARIOS.items():
      for seed in range(a.base_seed,a.base_seed+a.seeds):
        with warnings.catch_warnings(record=True) as caught:
          warnings.simplefilter('always')
          engine=worlds.make('formal_loop',N=a.cohort_size,T=a.years,measure_from=a.years//2,
                             start_year=a.start_year,seed=seed,**overrides)
          summary=engine.run()
          series=[]
          # Wait for all 6-17 year old cohorts to exist before calculating the ratios.
          for t in range(11,a.years,5):
            year=a.start_year+t
            row={'year':year}
            for label,(lo,hi) in AGES.items():
                value=finite(1-oos_admin(engine,lo,hi,year))
                if value is None or not 0<=value<=1:raise ValueError((scenario,seed,label,year,value))
                row[label+'_any_level']=value
            for level,name in enumerate(OUTCOMES):
                value=finite(completion_cohort(engine,level,year))
                if value is not None and not 0<=value<=1:raise ValueError((scenario,seed,name,year,value))
                row[name+'_completion_cohort']=value
            series.append(row)
          for w in caught:
            k=f'{w.category.__name__}: {w.message}'
            warning_counts[k]=warning_counts.get(k,0)+1
          runs.append({'scenario':scenario,'seed':seed,'series':series,
                       'model_summary':{key:finite(summary.get(key)) for key in
                         ('completion_primary','completion_lower','completion_upper','completion_tertiary',
                          'formal_rate','q_pub','tut_rate')}})
    code=[ROOT/'engine/worlds.py']+sorted((ROOT/'engine/eduengine').rglob('*.py'))+[Path(__file__).resolve()]
    result={'status':'synthetic_exploration_not_country_calibrated','world':'formal_loop',
            'definitions':{'any_level':'enrolled at any level within fixed age group / constant-sized cohorts; not level-specific net enrolment',
                           'completion':'model cohort completion indicator; not matched to an empirical source',
                           'seeds':'same seed IDs do not guarantee aligned random streams across scenarios'},
            'limitations':['no sex or gender','constant cohort sizes','no demographic fertility dynamics',
                           'not calibrated; no empirical holdout','no migration or rural-urban sorting',
                           'scenario differences are model-dependent and not real-world causal effects'],
            'settings':{'N_per_cohort':a.cohort_size,'T':a.years,'start_year':a.start_year,
                        'seed_count':a.seeds,'base_seed':a.base_seed,'scenarios':SCENARIOS},
            'environment':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__},
            'code_sha256':{str(path.relative_to(ROOT)):digest(path) for path in code},
            'warnings':warning_counts,'runs':runs}
    a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x') as f:json.dump(result,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({'out':str(a.out),'runs':len(runs),'warning_counts':warning_counts}))

if __name__=='__main__':main()
