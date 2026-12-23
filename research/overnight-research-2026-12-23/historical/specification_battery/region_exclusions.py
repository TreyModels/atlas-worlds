import json
from pathlib import Path
import numpy as np
from scipy.special import stdtr
P=Path(__file__).resolve().parent;src=(P/'grid.py').read_text().split('start=time.time();limit=')[0];ns={'__file__':str((P/'grid.py').resolve())};exec(compile(src,'grid_prefix','exec'),ns);g=ns['g'];fit=ns['fit'];out=[];status={}
for x in ['sec','lsc','prm_cmp','ter','gpi_sec','gpi_ter','mys_total','mys_female']:
 row=g['build_rows']('fertility',x,0,'C')
 if row is None:continue
 level={**row,'y':np.array([g['MEAS']['fertility'][(g['PANEL'][i],int(t))] for i,t in zip(row['iso'],row['year'])])}
 for fi,fe in enumerate(g['FE_LEVEL']):
  for ci,ctrl in enumerate(g['CTRLS']):
   for excluded in ['none']+g['REGIONS']:
    mask=np.ones(row['n'],dtype=bool) if excluded=='none' else row['reg']!=g['RCODE'][excluded]
    for mode,rr in [('level',level),('change',row)]:
     try:
      z,st=fit(rr,fe,ctrl,mask);status[st]=status.get(st,0)+1
      if z:
       b,se,se1,n,G,k=z;out.append({'predictor':x,'fe':fi,'control':ci,'excluded':excluded,'mode':mode,'n':n,'countries':G,'beta':b,'se_CR1':se1,'p':float(2*stdtr(G-1,-abs(b/se1)))})
     except Exception as e:st='exception_'+type(e).__name__;status[st]=status.get(st,0)+1
index={(r['predictor'],r['fe'],r['control'],r['mode'],r['excluded']):r for r in out};summ={}
for mode in ('level','change'):
 pair=[]
 for r in out:
  if r['mode']!=mode or r['excluded']=='none':continue
  base=index.get((r['predictor'],r['fe'],r['control'],r['mode'],'none'))
  if base:pair.append((base,r))
 summ[mode]={'paired_exclusions':len(pair),'sign_changes':sum(a['beta']*b['beta']<0 for a,b in pair),'negative_both':sum(a['beta']<0 and b['beta']<0 for a,b in pair),'negative_nominal_both':sum(a['beta']<0 and b['beta']<0 and a['p']<.05 and b['p']<.05 for a,b in pair)}
(P/'region_exclusions.json').write_text(json.dumps({'summary':summ,'statuses':status,'cells':out,'caveat':'Leave-one-region-out sensitivity, not prediction on held-out region; controls/masks and repeated data shared, CR1/t p unadjusted, new MYS vintage.'},indent=2)+'\n');print(summ,status)
