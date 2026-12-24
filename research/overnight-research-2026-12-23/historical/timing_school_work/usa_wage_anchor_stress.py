"""1950-era source bridging stress test; not harmonized anchor validation."""
import json,math
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent;raw=Path('/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data');meta=json.load(open(raw/'meta.json'));valid={c for c,m in meta.items() if len(c)==3 and m.get('region','').strip()!='Aggregates'};d={(c,int(y)):float(v) for c,y,v in json.load(open(raw/'wage_emp.json')) if c in valid and v is not None};truth=json.load(open(p/'usa_1940_anchor.json'))['derived_percent']
def predict(c,origin,h,method):
 a=[d.get((c,origin+k)) for k in (0,10,20)]
 if any(v is None for v in a):return None
 if method=='constant':return a[0]
 return float(np.clip(np.polyval(np.polyfit([0,10,20],a,1),-h),0,100))
rows=[]
for method in ('constant','linear_bounded'):
 q=predict('USA',1991,51,method);obs1991=d.get(('USA',1991));pseudo=predict('USA',2001,10,method);errs=[]
 for c in valid-{'USA'}:
  x=d.get((c,1991));a=predict(c,2001,10,method)
  if x is not None and a is not None:errs.append(abs(a-x))
 errs.sort();rank=math.ceil(.9*(len(errs)+1));rad=errs[rank-1] if rank<=len(errs) else None
 rows.append({'method':method,'train_years':[1991,2001,2011],'target_year':1940,'prediction_percent':q,'source_1940_percent_excluding_emergency_age14plus':truth,'difference_percentage_points_not_harmonized':q-truth,'pseudo_10y_USA_target_1991':obs1991,'pseudo_10y_USA_prediction':pseudo,'pseudo_10y_USA_abs_error':abs(pseudo-obs1991),'other_countries_pseudo_10y_count':len(errs),'other_countries_pseudo_10y_p90_radius':rad})
obj={'status':'single_heldout_primary_census_anchor_definition_mismatch','method':'WDI 1991/2001/2011 predicts 1940 using constant or linear bounded [0,100]. Held-out 1940 census computed from published wage/employed counts excludes emergency workers and includes age 14; WDI modern definition differs. A separate late 10-year masking check uses 2001/2011/2021 to predict 1991 across countries, but its radius is NOT a 51-year interval.','warning':'One non-harmonized anchor and only a 33-year modern panel; no reliable 51-year predictive interval, causal conclusion or historical transition date.','results':rows};(p/'usa_wage_anchor_stress.json').write_text(json.dumps(obj,indent=2)+'\n');print(json.dumps(rows,indent=2))
