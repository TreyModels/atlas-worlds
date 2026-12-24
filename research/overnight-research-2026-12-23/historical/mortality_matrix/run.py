"""18 predictor mortality-timing comparisons on common country-year support."""
import importlib.util,json,collections
from pathlib import Path
import numpy as np
from scipy.stats import t
P=Path(__file__).resolve().parent;sp=importlib.util.spec_from_file_location('tw',P.parent/'specification_battery/two_way_cluster.py');tw=importlib.util.module_from_spec(sp);sp.loader.exec_module(tw);g=tw.g
out=[];offsets=[-5,0,5,10];outcomes=['current_level','forward_level','decade_change'];xs=[x for x in g['ALLM'] if x!='u5mr']
for x in xs:
 row=g['build_rows']('u5mr',x,0,'C')
 if row is None:
  for off in offsets:
   for y in outcomes:
    for trend in (False,True):out.append({'x':x,'offset':off,'outcome':y,'country_trend':trend,'status':'no_base_rows','result':None})
  continue
 keep=[];vals={k:[] for k in offsets};y0=[];y10=[]
 for j in range(row['n']):
  c=g['PANEL'][row['iso'][j]];year=int(row['year'][j]);keys=[(c,year+k) for k in offsets]
  if all(k in g['MEAS'][x] for k in keys) and (c,year) in g['MEAS']['u5mr'] and (c,year+10) in g['MEAS']['u5mr']:
   keep.append(j);y0.append(g['MEAS']['u5mr'][(c,year)]);y10.append(g['MEAS']['u5mr'][(c,year+10)])
   for k,key in zip(offsets,keys):vals[k].append(g['MEAS'][x][key])
 keep=np.asarray(keep,dtype=int);base={k:v[keep] if isinstance(v,np.ndarray) else v for k,v in row.items()};base['n']=len(keep);y0=np.asarray(y0);y10=np.asarray(y10)
 for off in offsets:
  for outcome in outcomes:
   for trend in (False,True):
    spec={**base,'x':np.asarray(vals[off]),'y':{'current_level':y0,'forward_level':y10,'decade_change':y10-y0}[outcome]}
    try:r,status=tw.fit(spec,trend)
    except Exception as e:r=None;status='exception_'+type(e).__name__
    if r and r['country_se']>0:
     crit=t.ppf(.975,r['countries']-1);r['country_CI95']=[r['beta']-crit*r['country_se'],r['beta']+crit*r['country_se']]
    out.append({'x':x,'offset':off,'outcome':outcome,'country_trend':trend,'status':status,'result':r})
for field in ['country_p','two_way_p_min_df','country_decade_p_min_df']:
 vals=np.array([z['result'][field] if z['result'] is not None and z['result'][field] is not None else np.nan for z in out]);ix=np.flatnonzero(np.isfinite(vals));order=ix[np.argsort(vals[ix])];m=len(order)
 for name,factor in [('BH',1),('BY',sum(1/i for i in range(1,m+1)))]:
  q=np.full(len(vals),np.nan)
  if m:q[order]=np.minimum(1,np.minimum.accumulate((vals[order]*m*factor/np.arange(1,m+1))[::-1])[::-1])
  for i,r in enumerate(out):r[field+'_'+name]=float(q[i]) if np.isfinite(q[i]) else None
obj={'target':'under-five deaths per 1,000 live births','family':'all estimable 18 predictors x 4 timings x 3 mortality outcomes x 2 FE models, adjusted separately for each clustering procedure','timing':'x(t-5), x(t), x(t+5), x(t+10); y(t), y(t+10), y(t+10)-y(t). Same rows across all timings/outcomes within predictor; controls income and urbanization at t; two-way joint country+decade FE with/without country trends.','controls':'when predictor is income or urbanization its t value duplicates an included control and must be nonidentifiable; other offsets conditional on baseline control target a different estimand. Mortality is not itself an included control.','source':'17 archive variables, 2 newer MYS vintages; original WDI/UIS data, missing-not-random support.','caveat':'Observational, exploratory, not causal or out-of-sample predictive evidence. Future-value placebo assesses diagnostic association only; annual overlapping intervals and cross-country dependence matter. Country-decade p-values only sensitivity, few clusters; significance differences across models are not tests of coefficient differences.','results':out}
(P/'results.json').write_text(json.dumps(obj,indent=2)+'\n');print('attempts',len(out),'statuses',dict(collections.Counter(r['status'] for r in out)))
