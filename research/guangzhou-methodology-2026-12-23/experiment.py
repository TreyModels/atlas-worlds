import os
from pathlib import Path
import sys, os, json, time, traceback, math
os.environ['OPENBLAS_NUM_THREADS']='1'; os.environ['OMP_NUM_THREADS']='1'
sys.path.insert(0,str(Path(os.environ.get('ATLAS_MODEL_REPO', str(Path.home() / 'code/atlas-of-education'))) / 'research/guangzhou-final'))
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import final_sobol as s
import final_shapley as sh
from final_common import main_setting, kept_ids
from pathlib import Path
HERE=Path(__file__).resolve().parent
N=128
DESIGNS=[91001,91002,91003]
COHORTS=[92001,92002,92003]
SH_SEEDS=[93001,93002,93003,93004,93005,93006]
IDS=sorted(kept_ids()); SETTINGS=[IDS[int(round(x*(len(IDS)-1)))] for x in (0,.25,.5,.75,1)]
lo=np.array([s.RANGES[k][0] for k in s.NAMES]); hi=np.array([s.RANGES[k][1] for k in s.NAMES])

def task(t):
 kind, a,b,c=t
 try:
  if kind=='sobol':
   rng=np.random.default_rng(a); A=lo+(hi-lo)*rng.random((N,s.D)); B=lo+(hi-lo)*rng.random((N,s.D)); block,row=divmod(c,N)
   x=A[row] if block==0 else B[row] if block==1 else np.where(np.arange(s.D)==block-2,B[row],A[row])
   m=s.metrics(s.gz_v5.run(n=s.N_PUPILS,seed=b,**s.to_kw(x)),'y')
   out={k:float(m['y_'+k]) for k in s.OUTS}
  else:
   _,kw=main_setting(a); mod={}
   for i,name in enumerate(sh.NAMES):
    if c & (1<<i):mod.update(sh.MECHS[name])
   out=sh.outcome(sh.gz_v5.run(n=sh.N_PUPILS,seed=b,**{**kw,**mod}),'y')
  return {'task':t,'out':out}
 except Exception:
  return {'task':t,'error':traceback.format_exc()}

def run():
 tasks=[('sobol',d,seed,j) for d in DESIGNS for seed in COHORTS for j in range(N*(s.D+2))]
 tasks += [('shapley',i,seed,mask) for i in SETTINGS for seed in SH_SEEDS for mask in range(64)]
 path=HERE/'runs.jsonl'; done=set()
 if path.exists():
  with path.open() as f:
   for line in f:
    try:
     r=json.loads(line)
     if 'out' in r: done.add(tuple(r['task']))
    except Exception: pass
 todo=[t for t in tasks if t not in done]
 print('settings',SETTINGS,'remaining',len(todo),'total',len(tasks),flush=True)
 start=time.time()
 with ProcessPoolExecutor(max_workers=4) as pool, path.open('a') as f:
  for k,r in enumerate(pool.map(task,todo,chunksize=8),1):
   f.write(json.dumps(r,allow_nan=True)+'\n')
   if k%200==0 or k==len(todo):
    f.flush(); print(k,'/',len(todo),'seconds',round(time.time()-start),'rate',round(k/(time.time()-start),1),flush=True)
if __name__=='__main__':run()
