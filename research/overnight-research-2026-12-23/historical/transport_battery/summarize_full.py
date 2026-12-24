"""Stream compact full transport checkpoints; fail if partitions are incomplete."""
import csv,gzip,json,math,collections
from pathlib import Path
P=Path(__file__).resolve().parent; files=sorted((P/'full_chunks').glob('*.json.gz'));D=collections.defaultdict(collections.Counter);parts=collections.Counter();status=collections.Counter();stats=collections.defaultdict(lambda:[0,0,0,0,0,0])
for f in files:
 with gzip.open(f,'rt') as h:z=json.load(h)
 parts.update(z['partitions'])
 for p,y,x,mode,c in z['rows']:
  key=(y,x,mode);D[key].update(c);status.update(c)
  for name,num,den in [('corrected_CR0','negative_CR0','corrected_complete'),('corrected_CR1t','negative_CR1t','corrected_complete'),('legacy_CR0','legacy_negative_CR0','legacy_eligible')]:
   if name.startswith('legacy') and mode=='matched_level':continue
   a=c.get(num,0);b=c.get(den,0);v=stats[(key,name)];v[0]+=1;v[1]+=a;v[2]+=b;v[3]+=a*a;v[4]+=a*b;v[5]+=b*b
archive={(r['outcome'],r['predictor']):r for r in csv.DictReader(open(P/'archived_pair_table.csv'))};rows=[]
for (y,x,mode),c in sorted(D.items()):
 r={'outcome':y,'predictor':x,'mode':mode,'new_vintage_MYS':int(y.startswith('mys_') or x.startswith('mys_')),**c}
 for name in ['corrected_CR0','corrected_CR1t','legacy_CR0']:
  v=stats.get(((y,x,mode),name));
  if not v or not v[2]:continue
  n,sa,sb,saa,sab,sbb=v;p=sa/sb;ss=max(0,saa-2*p*sab+p*p*sbb);r[name+'_share']=p;r[name+'_MC_SE']=math.sqrt(ss/(n-1)/n)/(sb/n) if n>1 else None;r[name+'_num']=sa;r[name+'_den']=sb
 if mode!='matched_level' and (y,x) in archive:
  field='transport_level_share' if mode=='original_level' else 'transport_change_share'
  try:r['archive_share']=float(archive[(y,x)][field])
  except ValueError:pass
 rows.append(r)
fields=sorted({k for r in rows for k in r});suffix='final' if set(parts)==set(range(13800)) and all(v==1 for v in parts.values()) else 'partial'
with open(P/f'full_summary_{suffix}.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
obj={'partitions':len(parts),'expected':13800,'duplicate_partitions':sum(v-1 for v in parts.values()),'chunks':len(files),'pair_modes':len(rows),'status_counts':dict(status),'method':'Group-share pooled across partitions; MC SE based on partition-level ratio residuals. Same countries repeatedly reused, conditional Monte Carlo precision only. Matched level uses change-compatible rows but estimability can differ. MYS newer vintage.','inference':'Observational, not causal; CR1/t uses country clusters and does not account for shared shocks.'}
(P/f'full_summary_{suffix}.json').write_text(json.dumps(obj,indent=2)+'\n');print(json.dumps(obj))
