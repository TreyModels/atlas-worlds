"""Compare recomputed legacy draws to their own archived per-draw values."""
import json,math
from pathlib import Path
P=Path(__file__).resolve().parent
paths=sorted((P/'draws').glob('draw_*.json'));records=[];errors=[];mismatches=[];missing=[];seconds=[]
for path in paths:
 obj=json.load(open(path));seconds.append(obj['seconds'])
 for key,z in obj['results'].items():
  if 'error' in z:errors.append([obj['draw'],key,z['error']]);continue
  a=z['fit'];b=z['archive']
  if a is None or b is None:
   if a!=b:missing.append([obj['draw'],key,'fit' if a is None else 'archive'])
   continue
  bd=abs(a[0]-b[0]);sd=abs(a[1]-b[1]);records.append([bd,sd,obj['draw'],key]);
  if not math.isclose(a[0],b[0],rel_tol=1e-7,abs_tol=1e-9) or not math.isclose(a[1],b[1],rel_tol=1e-7,abs_tol=1e-9) or a[2:]!=b[2:]:mismatches.append({'draw':obj['draw'],'edge':key,'fit':a,'archive':b,'beta_abs_diff':bd,'se_abs_diff':sd})
out={'draws':len(paths),'expected_draws':20,'comparisons':len(records),'exceptions':errors,'mismatched_availability':missing,'mismatches':mismatches,'max_beta_abs_diff':max(records,key=lambda z:z[0]) if records else None,'max_se_abs_diff':max(records,key=lambda z:z[1]) if records else None,'sum_wall_seconds':sum(seconds),'tolerance':'abs 1e-9 or rel 1e-7 for beta and SE, exact n and countries'}
(P/'summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v if k not in ('exceptions','mismatched_availability','mismatches') else len(v) for k,v in out.items()},indent=2))
