import json,gzip,csv,collections,math
from pathlib import Path
import numpy as np
from scipy.special import ndtr,stdtr
p=Path(__file__).resolve().parent;files=sorted((p/'pairs').glob('*.json.gz'));results=[];status=collections.Counter();pairs=[]
for f in files:
 with gzip.open(f,'rt') as h:d=json.load(h)
 y,x=d['pair'];status.update(d['status_counts']);pairs.append([y,x])
 for c in d['cells']:
  fi,ci,si=c[:3];a=c[3:9];b=c[9:15]
  for mode,v in [('level',a),('change',b)]:
   beta,se,se1,n,G,rank=v;p0=float(2*ndtr(-abs(beta/se)));p1=float(2*stdtr(G-1,-abs(beta/se1)))
   results.append({'outcome':y,'predictor':x,'fe':fi,'control':ci,'sample':si,'mode':mode,'n':n,'countries':G,'rank':rank,'beta':beta,'se_CR0':se,'se_CR1':se1,'p_CR0_normal':p0,'p_CR1_t':p1})
m=len(results);order=sorted(range(m),key=lambda i:results[i]['p_CR1_t']);harm=sum(1/i for i in range(1,m+1));bh=by=1.
for j in range(m-1,-1,-1):
 r=results[order[j]];v=r['p_CR1_t'];bh=min(bh,v*m/(j+1));by=min(by,v*m*harm/(j+1));r['q_BH']=bh;r['q_BY']=by
focus={'sec','lsc','prm_cmp','ter','gpi_sec','gpi_ter','mys_total','mys_female'};summary={}
for group,cond in [('all',lambda r:True),('school_fertility_eight',lambda r:r['outcome']=='fertility' and r['predictor'] in focus),('school_fertility_fullsample',lambda r:r['outcome']=='fertility' and r['predictor'] in focus and r['sample']==0)]:
 for mode in ('level','change'):
  rr=[r for r in results if cond(r) and r['mode']==mode];summary[group+'_'+mode]={'tests':len(rr),'negative':sum(r['beta']<0 for r in rr),'negative_CR0_p05':sum(r['beta']<0 and r['p_CR0_normal']<.05 for r in rr),'negative_CR1t_p05':sum(r['beta']<0 and r['p_CR1_t']<.05 for r in rr),'negative_BH':sum(r['beta']<0 and r['q_BH']<.05 for r in rr),'negative_BY':sum(r['beta']<0 and r['q_BY']<.05 for r in rr)}
with gzip.open(p/'cells.csv.gz','wt',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows(results)
out={'pairs':len(files),'tests':m,'paired_cells':m//2,'status_counts':dict(status),'summary':summary,'family':'All estimable matched level and 10-year-change tests, 342 ordered pairs × 4 FE × 3 controls × 49 strata, explored post hoc; BH/BY use CR1 t country G−1. Dependent tests; marginal p validity not established.','caveats':'Same-support only, not archived full samples. CR1 uses full design rank, country cluster G−1 t; not correction for common time shocks. Two MYS columns are newer OWID vintage; no causal interpretation. Decade-only FE for changes is exploratory.'};(p/'summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
