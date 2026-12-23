import json,time,math
from pathlib import Path
import numpy as np
from scipy.special import stdtr
P=Path(__file__).resolve().parent;source=(P/'grid.py').read_text().split('start=time.time();limit=')[0];ns={'__file__':str((P/'grid.py').resolve())};exec(compile(source,'grid_prefix','exec'),ns);g=ns['g'];fit=ns['fit'];out=[];statuses={}
for x in ['sec','lsc','prm_cmp','ter','gpi_sec','gpi_ter','mys_total','mys_female']:
 row=g['build_rows']('fertility',x,0,'C')
 if row is None:continue
 lev=np.array([g['MEAS']['fertility'][(g['PANEL'][i],int(t))] for i,t in zip(row['iso'],row['year'])]);level={**row,'y':lev}
 for fi,fe in enumerate(g['FE_LEVEL']):
  for ci,ctrl in enumerate(g['CTRLS']):
   for era,mask in [('early',(row['year']>=1960)&(row['year']<1980)),('late',(row['year']>=1990)&(row['year']<2024))]:
    for mode,rr in [('level',level),('change',row)]:
     try:
      z,st=fit(rr,fe,ctrl,mask);statuses[st]=statuses.get(st,0)+1
      if z:
       b,se,se1,n,G,k=z;out.append({'predictor':x,'fe':fi,'control':ci,'era':era,'mode':mode,'n':n,'countries':G,'beta':b,'se_CR1':se1,'p':float(2*stdtr(G-1,-abs(b/se1)))})
     except Exception as e:st='exception_'+type(e).__name__;statuses[st]=statuses.get(st,0)+1
m=len(out);h=sum(1/i for i in range(1,m+1));order=sorted(range(m),key=lambda i:out[i]['p']);q=1
for j in range(m-1,-1,-1):r=out[order[j]];q=min(q,r['p']*m*h/(j+1));r['q_BY']=q
paired={}
for r in out:paired.setdefault((r['predictor'],r['fe'],r['control'],r['mode']),{})[r['era']]=r
summary={}
for mode in ('level','change'):
 v=[p for k,p in paired.items() if k[-1]==mode and 'early'in p and 'late'in p];summary[mode]={'paired_specs':len(v),'negative_both':sum(t['early']['beta']<0 and t['late']['beta']<0 for t in v),'negative_nominal_both':sum(t['early']['beta']<0 and t['late']['beta']<0 and t['early']['p']<.05 and t['late']['p']<.05 for t in v),'sign_changes':sum(t['early']['beta']*t['late']['beta']<0 for t in v),'negative_BY_both':sum(t['early']['beta']<0 and t['late']['beta']<0 and t['early']['q_BY']<.05 and t['late']['q_BY']<.05 for t in v)}
(P/'disjoint_eras.json').write_text(json.dumps({'statuses':statuses,'family_tests':m,'summary':summary,'cells':out,'caveat':'Early predictors 1960–1979 and 10y outcomes through 1989; late predictors 1990 onward and outcomes 2000 onward. No overlap of raw calendar years, but same countries and model selection reused, not independently sealed; source vintage and common shocks remain.'},indent=2)+'\n');print(summary,statuses)
