import os
from pathlib import Path
import csv,json
from pathlib import Path
from collections import defaultdict
import numpy as np
p=Path(str(Path(os.environ.get('ATLAS_MODEL_REPO', str(Path.home() / 'code/atlas-of-education'))) / 'research/guangzhou-final'))
res={}
for name,arm in [('ban','nored'),('full','boardlag')]:
 data=defaultdict(list)
 with (p/f'final_repeat_{name}.csv').open() as f:
  for r in csv.DictReader(f):data[int(r['draw'])].append(r)
 for v in data.values():v.sort(key=lambda r:int(r['k']))
 metric={}
 for outcome in ('S','Sstar','T'):
  values=np.array([[float(r[f'{arm}_{outcome}'])-float(r[f'base_{outcome}']) for r in v] for v in data.values()]);sd=values.std(axis=1,ddof=1); full=values.mean(axis=1)
  metric[outcome]={'median_within_setting_sd':float(np.median(sd)),'median_mcse_full_replicates':float(np.median(sd/np.sqrt(values.shape[1]))),'nested_prefix_median_abs_difference_from_full_mean':{str(n):float(np.median(abs(values[:,:n].mean(axis=1)-full))) for n in (2,3,5)}}
 res[name]={'settings':len(data),'seeds_per_setting':len(next(iter(data.values()))),'cohort_size':int(next(iter(data.values()))[0]['n']),'contrast':f'{arm} minus base','outcomes':metric}
Path('repeat_convergence.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res,indent=2))
