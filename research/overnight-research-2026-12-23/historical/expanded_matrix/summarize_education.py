import csv,json,collections,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
with open(P/'health_cells_final.csv') as f:
 old=list(csv.DictReader(f))
for r in old:
 for k in ('country_p','two_way_p_min_df','country_decade_p_min_df','beta','offset'):
  try:r[k]=float(r[k])
  except (ValueError,TypeError):r[k]=None
 r['trend']=str(r['trend']).lower()=='true'
rows=[];ids=[]
for f in sorted((P/'education_pairs').glob('*.json')):
 z=json.loads(f.read_text());ids.append(z['pair_index'])
 for a in z['cells']:
  rows.append({'outcome':z['outcome'],'predictor':z['predictor'],'pair_index':z['pair_index'],'common_rows':z['common_rows'],**{k:v for k,v in a.items() if k!='result'},**(a['result'] or {})})
allrows=old+rows
for field in ('country_p','two_way_p_min_df','country_decade_p_min_df'):
 v=np.array([r.get(field) if isinstance(r.get(field),(int,float)) else np.nan for r in allrows]); ix=np.flatnonzero(np.isfinite(v));o=ix[np.argsort(v[ix])];m=len(o)
 for name,mult in [('BH',1.),('BY',sum(1/i for i in range(1,m+1)))]:
  q=np.full(len(v),np.nan)
  if m:q[o]=np.minimum(1,np.minimum.accumulate((v[o]*m*mult/np.arange(1,m+1))[::-1])[::-1])
  for i,r in enumerate(allrows):r[field+'_'+name]=float(q[i]) if np.isfinite(q[i]) else None
fields=sorted({k for row in allrows for k in row})
with open(P/'education_combined_cells.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(allrows)
res={'new_pairs':len(ids),'unique_new_pair_ids':len(set(ids)),'complete_index':sorted(ids)==list(range(650)),'new_attempts':len(rows),'old_saved_attempts':len(old),'combined_attempts':len(allrows),'new_status_counts':dict(collections.Counter(r['status'] for r in rows)),'family':'all estimable saved 28-variable cells plus new 10-series cells, separate country, country-year and country-decade BH/BY; exploratory post hoc family'}
(P/'education_summary.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res))
