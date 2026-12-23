import os
from pathlib import Path
import csv,json,sys
import numpy as np
sys.path.insert(0,str(Path(os.environ.get('ATLAS_MODEL_REPO', str(Path.home() / 'code/atlas-of-education'))) / 'research/guangzhou-final'))
import final_sobol as s
from pathlib import Path
p=Path(str(Path(os.environ.get('ATLAS_MODEL_REPO', str(Path.home() / 'code/atlas-of-education'))) / 'research/guangzhou-revision-2.6/rev26_results_0_20480.csv'))
with p.open() as f: rows=[r for r in csv.DictReader(f) if not r['error'] and r['rev26_accepted4']=='1' and float(r['local_demand'])<.9]
X=np.array([[float(r['in_'+k]) for k in s.NAMES] for r in rows]); lo=np.array([s.RANGES[k][0] for k in s.NAMES]); hi=np.array([s.RANGES[k][1] for k in s.NAMES]); Z=(X-lo)/(hi-lo)
ys=['pre_share','post_share','R2zk','pre_ratio']; widths=np.array([.15,.20,.09,3.5]); Y=np.array([[float(r['rev26_'+k]) for k in ys] for r in rows]); scaled=Y/widths
pairs=[]
for i in range(len(rows)):
 for j in range(i):
  dist=float(np.linalg.norm(scaled[i]-scaled[j])); pd=float(np.linalg.norm(Z[i]-Z[j])/np.sqrt(len(s.NAMES)))
  if dist<.10:pairs.append((pd,dist,i,j))
pairs.sort(reverse=True)
item={}
if pairs:
 pd,dist,i,j=pairs[0]; item={'draws':[int(rows[i]['draw']),int(rows[j]['draw'])], 'target_scaled_euclidean_distance':dist,'parameter_range_scaled_rms_distance':pd,'targets':{y:[float(Y[i,k]),float(Y[j,k])] for k,y in enumerate(ys)},'largest_input_differences':[{'name':s.NAMES[k],'value_1':float(X[i,k]),'value_2':float(X[j,k]),'fraction_of_range':float(abs(Z[i,k]-Z[j,k]))} for k in np.argsort(-abs(Z[i]-Z[j]))[:10]]}
out={'retained_n':len(rows),'scope':'exploratory diagnostic among frozen retained settings; no probabilistic or posterior interpretation; original input designs have one cohort each','target_names':ys,'target_scaling_widths':widths.tolist(),'pair_match_threshold_euclidean':.1,'matched_pairs':len(pairs),'most_distant_input_pair':item,'input_coverage':[{'name':name,'min_fraction_of_range':float(Z[:,k].min()),'max_fraction_of_range':float(Z[:,k].max()),'p10_fraction':float(np.quantile(Z[:,k],.1)),'p90_fraction':float(np.quantile(Z[:,k],.9))} for k,name in enumerate(s.NAMES)]}
Path('calibration_diagnostic.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='input_coverage'},indent=2))
