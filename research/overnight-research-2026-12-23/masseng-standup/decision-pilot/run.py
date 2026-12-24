#!/usr/bin/env python3
"""Exploratory Cambodia trajectory / synthetic recovery decision pilot."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,hashlib,itertools,json,sys,time,traceback,warnings
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'engine'))
from countries import cambodia
from eduengine.measure import oos_admin

HERE=Path(__file__).resolve().parent
INPUT=Path.home()/'overnight-research-local/astra-inputs/OPRI-202602.zip'
YEARS=(2000,2005,2010,2015,2020)
TRAIN=(2000,2005,2010)
TEST=(2015,2020)
AGES={'NERT.1.CP':(6,11),'NERT.2.CP':(12,14)}
GATES={
 'bar':{'kind':'bar','bar':4.0},
 'quota55':{'kind':'quota','share':.55,'cut0':4.0},
 'quota35':{'kind':'quota','share':.35,'cut0':4.0},
}
SEEDS=(10001,10002,20001)
CONFIGS=[{'id':f'b{int(100*b):02d}_{g}','borrow':b,'gate':g}
         for b,g in itertools.product((0.,.15,.3),GATES)]

def score(pred,target,keys):
    per=[]
    for indicator in AGES:
        ks=[k for k in keys if k[0]==indicator]
        if not ks:raise ValueError('each indicator requires observed support')
        errors=[(pred[k]-target[k])**2 for k in ks]
        if not all(np.isfinite(errors)):raise ValueError('nonfinite score')
        per.append(float(np.mean(errors)))
    return float(np.sqrt(np.mean(per)))

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    if args.out.exists():ap.error('output exists; choose a new path')
    parts=[]
    with ZipFile(INPUT) as z:
      for chunk in pd.read_csv(z.open('OPRI_DATA_NATIONAL.csv'),usecols=['INDICATOR_ID','COUNTRY_ID','YEAR','VALUE'],chunksize=200000,low_memory=False):
        parts.append(chunk[(chunk.COUNTRY_ID=='KHM')&chunk.INDICATOR_ID.isin(AGES)&chunk.YEAR.isin(YEARS)])
    obs_df=pd.concat(parts)
    if obs_df.duplicated(['INDICATOR_ID','YEAR']).any():raise ValueError('duplicate observed cells')
    obs={(r.INDICATOR_ID,int(r.YEAR)):float(r.VALUE) for r in obs_df.itertuples()}
    if any(not np.isfinite(v) for v in obs.values()):raise ValueError('nonfinite source')
    trainkeys=sorted(k for k in obs if k[1] in TRAIN)
    testkeys=sorted(k for k in obs if k[1] in TEST)
    if set(trainkeys)!={('NERT.1.CP',2000),('NERT.1.CP',2010),('NERT.2.CP',2000),('NERT.2.CP',2005),('NERT.2.CP',2010)}:raise ValueError('unexpected training support')
    if set(testkeys)!={(i,y) for i in AGES for y in TEST}:raise ValueError('unexpected test support')
    bank={};records=[];failures=[];caught_warnings={};t0=time.monotonic()
    for c in CONFIGS:
      bank[c['id']]={}
      for seed in SEEDS:
        try:
          gates=[{'kind':'bar','bar':2.0},GATES[c['gate']],{'kind':'bar','bar':5.5},{'kind':'bar','bar':10.0}]
          with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter('always')
            e=cambodia.make(anchored=False,N=200,seed=seed,borrow=c['borrow'],gates=gates)
            e.run()
            vals={(i,y):100*(1-oos_admin(e,*ages,y)) for i,ages in AGES.items() for y in YEARS}
            if any(not np.isfinite(v) or not 0<=v<=100 for v in vals.values()):raise ValueError('nonfinite or out-of-range aggregate')
          for w in ws:
            key=f'{w.category.__name__}: {w.message}'
            caught_warnings[key]=caught_warnings.get(key,0)+1
          bank[c['id']][seed]=vals
          records.append({'config':c['id'],'seed':seed,'series':[{'indicator':i,'year':y,'value_pct':v} for (i,y),v in sorted(vals.items())]})
        except Exception as ex:
          failures.append({'config':c['id'],'seed':seed,'error':repr(ex),'traceback':traceback.format_exc()})
    common={'design_sha256':digest(HERE/'DESIGN.md'),'input_sha256':digest(INPUT),
            'code_sha256':{str(p.relative_to(ROOT)):digest(p) for p in [Path(__file__).resolve(),ROOT/'engine/countries/cambodia.py',*sorted((ROOT/'engine/eduengine').rglob('*.py'))]},
            'configs':CONFIGS,'trainkeys':trainkeys,'testkeys':testkeys,'warnings':caught_warnings,
            'failures':failures,'runtime_seconds':round(time.monotonic()-t0,3),'runs':records}
    if failures:
      common['status']='failed_no_interpretation'
    else:
      avg={c['id']:{key:float(np.mean([bank[c['id']][s][key] for s in SEEDS[:2]])) for key in bank[c['id']][SEEDS[0]]} for c in CONFIGS}
      losses={cid:score(v,obs,trainkeys) for cid,v in avg.items()}
      winner=min(losses,key=lambda c:(losses[c],c))
      last={i:obs[i,max(y for j,y in trainkeys if j==i)] for i in AGES}
      persist={(i,y):last[i] for i,y in testkeys}
      cases=[]
      for c in CONFIGS:
        truth=bank[c['id']][SEEDS[2]]
        rank=min(avg,key=lambda k:(score(avg[k],truth,trainkeys),k))
        chosen=next(z for z in CONFIGS if z['id']==rank)
        cases.append({'truth':c['id'],'selected':rank,'exact':rank==c['id'],
                      'borrow_correct':chosen['borrow']==c['borrow'],'gate_correct':chosen['gate']==c['gate'],
                      'test_rmse_pp':score(avg[rank],truth,testkeys)})
      common.update({'status':'complete_exploratory','observed_cells':[{'indicator':i,'year':y,'value_pct':v} for (i,y),v in sorted(obs.items())],
                     'candidate_train_rmse_pp':losses,'selected':winner,'model_test_rmse_pp':score(avg[winner],obs,testkeys),
                     'persistence_test_rmse_pp':score(persist,obs,testkeys),
                     'test_cells':[{'indicator':i,'year':y,'observed_pct':obs[i,y],'model_pct':avg[winner][i,y],
                                    'persistence_pct':persist[i,y]} for i,y in testkeys],
                     'recovery':{'cases':cases,'exact':sum(c['exact'] for c in cases),'borrow':sum(c['borrow_correct'] for c in cases),
                                 'gate':sum(c['gate_correct'] for c in cases),'n':len(cases)}})
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('x') as f:json.dump(common,f,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps({k:common.get(k) for k in ('status','selected','model_test_rmse_pp','persistence_test_rmse_pp','recovery','runtime_seconds','warnings','failures')},indent=2))
    if failures:sys.exit(1)

if __name__=='__main__':main()
