import json
from pathlib import Path
p=Path(__file__).resolve().parent;d=json.load(open(p/'region_domains.json'))['cells'];e=json.load(open(p/'region_exclusions.json'))['cells'];idx={(x['predictor'],str(x['fe']),str(x['control']),x['mode'],x['excluded']):x for x in e};out=[]
for a in d:
 reg=a['region'].removeprefix('region:');b=idx.get((a['predictor'],str(a['fe']),str(a['control']),a['mode'],reg))
 if not b:continue
 out.append({'predictor':a['predictor'],'fe':a['fe'],'control':a['control'],'mode':a['mode'],'heldout_region':reg,'train_beta':b['beta'],'test_beta':a['beta_region'],'train_p':b['p'],'test_p':a['p_region'],'same_sign':b['beta']*a['beta_region']>0,'negative_nominal_both':b['beta']<0 and a['beta_region']<0 and b['p']<.05 and a['p_region']<.05})
s={}
for mode in ('level','change'):
 r=[x for x in out if x['mode']==mode];s[mode]={'paired_region_specs':len(r),'same_sign':sum(x['same_sign'] for x in r),'negative_nominal_both':sum(x['negative_nominal_both'] for x in r)}
(p/'region_holdout_pairs.json').write_text(json.dumps({'summary':s,'cells':out,'caveat':'Country-disjoint region split, comparing fitted associations; not prediction error. Results are unadjusted, same variables/hypotheses selected on shared data; shared time shocks and measurement dependencies remain, small region clusters. Not independently preregistered.'},indent=2)+'\n');print(s)
