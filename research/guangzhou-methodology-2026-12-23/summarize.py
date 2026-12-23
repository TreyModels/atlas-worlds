import json,numpy as np
from pathlib import Path
x=json.loads(Path('analysis.json').read_text());s=x['new_sobol'];r={}
for y in ('S','Sstar','T'):
 rows=[]
 for k,v in s.items():
  d,seed=map(int,k.split('/'));z=v[y]['all'];rows.append((d,seed,z))
 if not rows:continue
 top={}
 for name in rows[0][2]:
  vals=[q[2][name] for q in rows];top[name]={'mean':float(np.mean(vals)),'min':float(np.min(vals)),'max':float(np.max(vals)),'top_rank_count':sum(max(q[2],key=q[2].get)==name for q in rows)}
 r[y]={'completed':len(rows),'indices':top}
summary={'scope':'Observed spreads are design/cohort variability, not confidence intervals or seed-averaged-model Sobol indices. Designs and cohorts are crossed, so nine indices are not nine independent replicates.','sobol':r,'shapley':{}}
for setting,v in x['shapley'].items():
 row={}
 for y,threshold in [('gap',.5),('T',.02)]:
  entries=v['summary'][y];row[y]={'target_mcse':threshold,'max_mcse':max(z['mcse'] for z in entries.values()),'num_meeting':sum(z['mcse']<=threshold for z in entries.values()),'contribution_mean_and_mcse':entries}
 row['max_efficiency_error']=max(abs(rep[y]['efficiency_error']) for rep in v['replicates'] for y in ('gap','T','S','Sstar'))
 summary['shapley'][setting]=row
Path('summary.json').write_text(json.dumps(summary,indent=2)+'\n')
