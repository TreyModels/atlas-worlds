"""Recompute the paper's four mortality/schooling specification counts."""
import collections,csv,gzip,json
from pathlib import Path
p=Path(__file__).resolve().parent;z=collections.defaultdict(lambda:[0,0,0,0]);pairs={('u5mr','sec'),('sec','u5mr'),('u5mr','lsc'),('lsc','u5mr')}
with gzip.open(p.parent/'specification_battery/cells.csv.gz','rt') as f:
 for r in csv.DictReader(f):
  if (r['predictor'],r['outcome']) not in pairs:continue
  a=z[(r['predictor'],r['outcome'],r['mode'])];b=float(r['beta']);a[0]+=1;a[1]+=b<0;a[2]+=b<0 and float(r['p_CR1_t'])<.05;a[3]+=b<0 and float(r['q_BY'])<.05
out=[{'predictor':k[0],'outcome':k[1],'mode':k[2],'estimable_cells':v[0],'negative':v[1],'negative_nominal':v[2],'negative_BY_full_family':v[3]} for k,v in sorted(z.items())];(p/'mortality_cells.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
