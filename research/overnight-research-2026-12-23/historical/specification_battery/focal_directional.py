"""Exploratory focal schooling timing comparisons on identical rows.

For each measure require x(t-5), x(t), x(t+5), x(t+10), fertility(t),
fertility(t+10), and t controls. This equalizes support within the indicator;
indicators need not share support. The lead is a temporal diagnostic, not a
negative-control proof. Family: all estimable indicator × timing × outcome × FE.
"""
import importlib.util,json,collections
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent;sp=importlib.util.spec_from_file_location('tw',p/'two_way_cluster.py');tw=importlib.util.module_from_spec(sp);sp.loader.exec_module(tw);g=tw.g
xs=['sec','lsc','prm_cmp','ter','gpi_sec','gpi_ter','mys_total','mys_female'];offsets=[-5,0,5,10];out=[]
for x in xs:
 row=g['build_rows']('fertility',x,0,'C')
 if row is None:out.append({'x':x,'status':'no_base_rows'});continue
 keep=[];xvals={k:[] for k in offsets};y0=[]
 for j in range(row['n']):
  c=g['PANEL'][row['iso'][j]];t=int(row['year'][j]);keys=[(c,t+k) for k in offsets]
  if all(k in g['MEAS'][x] for k in keys) and (c,t) in g['MEAS']['fertility']:
   keep.append(j);y0.append(g['MEAS']['fertility'][(c,t)])
   for k,key in zip(offsets,keys):xvals[k].append(g['MEAS'][x][key])
 keep=np.asarray(keep,dtype=int);base={k:v[keep] if isinstance(v,np.ndarray) else v for k,v in row.items()};base['n']=len(keep);y0=np.array(y0)
 for offset in offsets:
  for outcome in ['level','decade_change']:
   for trend in [False,True]:
    spec={**base,'x':np.asarray(xvals[offset]),'y':y0 if outcome=='level' else base['y']}
    try:r,st=tw.fit(spec,trend)
    except Exception as e:r=None;st='exception_'+type(e).__name__
    out.append({'x':x,'offset_years':offset,'outcome':outcome,'country_trend':trend,'status':st,'result':r})
for field in ['country_p','two_way_p_min_df','country_decade_p_min_df']:
 vals=np.array([r['result'][field] if r.get('result') is not None and r['result'][field] is not None else np.nan for r in out]);ix=np.flatnonzero(np.isfinite(vals));order=ix[np.argsort(vals[ix])];m=len(order)
 for name,factor in [('BH',1),('BY',sum(1/i for i in range(1,m+1)))]:
  q=np.full(len(vals),np.nan)
  if m:q[order]=np.minimum(1,np.minimum.accumulate((vals[order]*m*factor/np.arange(1,m+1))[::-1])[::-1])
  for i,r in enumerate(out):r[field+'_'+name]=float(q[i]) if np.isfinite(q[i]) else None
obj={'source':'Archived sweep commit cea80114 maps sec to SE.SEC.ENRR secondary GER, ter to SE.TER.ENRR tertiary GER, lsc to SE.SEC.CMPT.LO.ZS lower-secondary completion; parity indices are female/male ratios. Newer OWID MYS snapshots use different age ranges for female and total.','family':'all estimable 8 x 4 timings x 2 outcomes x 2 fixed-effect modes, adjusted separately for each cluster procedure','timing':'x(t-5), x(t), x(t+5), x(t+10), compared to y(t) or y(t+10)-y(t); all share same rows within indicator','caveat':'Exploratory, observational; age and source populations differ between female and total MYS. Future education diagnostic is not causal identification. Time clusters especially decade are few.','results':out}
(p/'focal_directional.json').write_text(json.dumps(obj,indent=2)+'\n');print('statuses',collections.Counter(r['status'] for r in out))
