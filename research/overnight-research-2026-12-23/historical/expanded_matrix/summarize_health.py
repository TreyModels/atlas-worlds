import csv,json,collections,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;files=sorted((P/'health_pairs').glob('*.json'));rows=[];ids=[]
for f in files:
 z=json.load(open(f));ids.append(z['pair_index'])
 for a in z['cells']:
  d={'outcome':z['outcome'],'predictor':z['predictor'],'pair_index':z['pair_index'],'common_rows':z['common_rows'],**{k:v for k,v in a.items() if k!='result'},**(a['result'] or {})};rows.append(d)
for field in ('country_p','two_way_p_min_df','country_decade_p_min_df'):
 v=np.array([r.get(field) if r.get(field) is not None else np.nan for r in rows]);ix=np.flatnonzero(np.isfinite(v));o=ix[np.argsort(v[ix])];m=len(o)
 for name,mult in [('BH',1.),('BY',sum(1/i for i in range(1,m+1)))]:
  q=np.full(len(v),np.nan)
  if m:q[o]=np.minimum(1,np.minimum.accumulate((v[o]*m*mult/np.arange(1,m+1))[::-1])[::-1])
  for i,r in enumerate(rows):r[field+'_'+name]=float(q[i]) if np.isfinite(q[i]) else None
fields=sorted({k for row in rows for k in row});suffix='final' if len(ids)==756 and sorted(ids)==list(range(756)) else 'partial'
with open(P/f'health_cells_{suffix}.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
st=collections.Counter(r['status'] for r in rows);res={'variables':28,'pairs':len(ids),'expected_pairs':756,'unique_pair_ids':len(set(ids)),'complete_pair_index_range':sorted(ids)==list(range(756)),'attempts':len(rows),'expected_attempts':18144,'status_counts':dict(st),'family':'all estimable 756 ordered pairs x 4 predictor timings x 3 outcome definitions x 2 FE models, separately for each clustering method','counts':{}}
for mode in ('current_level','forward_level','decade_change'):
 res['counts'][mode]={}
 for off in (-5,0,5,10):
  z=[r for r in rows if r['mode']==mode and r['offset']==off and r.get('country_p') is not None];res['counts'][mode][str(off)]={'estimable':len(z),'negative':sum(r['beta']<0 for r in z),'negative_nominal':sum(r['beta']<0 and r['country_p']<.05 for r in z),'negative_BH':sum(r['beta']<0 and r['country_p_BH']<.05 for r in z),'negative_BY':sum(r['beta']<0 and r['country_p_BY']<.05 for r in z)}
(P/f'health_summary_{suffix}.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res))
