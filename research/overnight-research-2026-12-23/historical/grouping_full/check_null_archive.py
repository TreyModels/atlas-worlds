import csv,gzip,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent;m=json.load(open(P/'metadata_final_0.json'));families=sorted(set(g['family'] for g in m['groups']));idx=[[i for i,g in enumerate(m['groups']) if g['family']==f] for f in families];path='/Users/treymenefee/atlas-work-2026-11-23/server_backup/groups_out/results400/null_shares_TR.csv.gz';errors=[];draws=0
with gzip.open(path,'rt') as f:
 for row in csv.DictReader(f):
  draw=int(row['draw']);p=P/'draws_final'/f'{draw:03}.npz'
  if not p.exists():continue
  z=np.load(p);n=z['num'][0].astype(float);d=z['den'][0];v=np.divide(n,d,out=np.full_like(n,np.nan),where=d>0);S=np.nanmean([np.nanmean(v[j],axis=0) for j in idx],axis=0)
  for k,(x,y,t) in enumerate(m['specs']):
   if t and row[x+'->'+y]:errors.append(abs(S[k]-float(row[x+'->'+y])))
  draws+=1
print('checked draws',draws,'scores',len(errors),'median discrepancy',np.median(errors),'max',max(errors),'over 0.00006',sum(x>.00006 for x in errors))
