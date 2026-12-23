import os
from pathlib import Path
import csv,json,sys,math
from pathlib import Path
from collections import defaultdict
import numpy as np
sys.path.insert(0,str(Path(os.environ.get('ATLAS_MODEL_REPO', str(Path.home() / 'code/atlas-of-education'))) / 'research/guangzhou-final'))
import final_sobol as s
import final_shapley as sh
from experiment import N,DESIGNS,COHORTS,SETTINGS,SH_SEEDS
P=Path(__file__).resolve().parent

def estimate(v):
 a,b,ab=v[0],v[1],v[2:]; ok=np.isfinite(a)&np.isfinite(b)&np.isfinite(ab).all(axis=0); a,b,ab=a[ok],b[ok],ab[:,ok];var=np.var(np.r_[a,b]); return .5*np.mean((a-ab)**2,axis=1)/var, int(ok.sum())
def ranked(v): return [{'name':s.NAMES[i],'total':float(v[i])} for i in np.argsort(-v)[:10]]
archive={}
with (s.HERE/'final_sobol_N4096.csv').open() as f:
 rows={int(r['run']):r for r in csv.DictReader(f)}
for y in ('S','Sstar','T'):
 v=np.array([float(rows[j][y]) for j in range(4096*(s.D+2))]).reshape(s.D+2,4096)
 archive[y]={str(n):ranked(estimate(v[:,:n])[0]) for n in [128,256,512,1024,2048,4096]}
new=defaultdict(dict); errors=[]
with (P/'runs.jsonl').open() as f:
 for line in f:
  try:r=json.loads(line)
  except:continue
  kind,a,b,c=r['task']
  if 'error' in r:errors.append(r);continue
  new[(kind,a,b)][c]=r['out']
out={'scope':'Exploratory; total Sobol effects conditional on each fixed cohort seed and independent uniform input ranges; N=128 random independent A/B rows. Whole-design variation is not a confidence interval with only three replicates.','archive_prefix_convergence':archive,'new_sobol':{},'shapley':{},'errors':len(errors)}
for d in DESIGNS:
 for seed in COHORTS:
  data=new[('sobol',d,seed)]
  if len(data)!=N*(s.D+2):continue
  block={}
  for y in ('S','Sstar','T'):
   v=np.array([float(data[j][y]) for j in range(N*(s.D+2))]).reshape(s.D+2,N); est,used=estimate(v);block[y]={'finite_blocks':used,'ranking':ranked(est),'all':dict(zip(s.NAMES,map(float,est)))}
  out['new_sobol'][f'{d}/{seed}']=block
for setting in SETTINGS:
 allseeds=[]
 for seed in SH_SEEDS + ([93007,93008,93009] if setting == 20325 else []):
  data=new[('shapley',setting,seed)]
  if len(data)!=64:continue
  row={'seed':seed}
  for y in sh.OUTS:
   v=np.array([data[i][y] for i in range(64)]);phis=[]
   for b in range(6):
    phi=sum(sh.FACT[mask.bit_count()]*sh.FACT[5-mask.bit_count()]/sh.FACT[6]*(v[mask]-v[mask|(1<<b)]) for mask in range(64) if not mask&(1<<b));phis.append(phi)
   row[y]={'total':float(v[0]-v[63]),'contributions':dict(zip(sh.NAMES,map(float,phis))),'efficiency_error':float(sum(phis)-(v[0]-v[63]))}
  allseeds.append(row)
 if allseeds:
  summaries={}
  for y in sh.OUTS:
   summaries[y]={}
   for name in sh.NAMES:
    vals=np.array([r[y]['contributions'][name] for r in allseeds]);summaries[y][name]={'mean':float(vals.mean()),'sd':float(vals.std(ddof=1)) if len(vals)>1 else None,'mcse':float(vals.std(ddof=1)/np.sqrt(len(vals))) if len(vals)>1 else None}
  out['shapley'][str(setting)]={'replicates':allseeds,'summary':summaries}
(P/'analysis.json').write_text(json.dumps(out,indent=2)+'\n'); print('complete sobol designs',len(out['new_sobol']),'shapley settings',len(out['shapley']),'errors',len(errors))
