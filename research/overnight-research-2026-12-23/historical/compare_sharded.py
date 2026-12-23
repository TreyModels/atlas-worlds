import json,collections,os
from pathlib import Path
base=Path('/Users/treymenefee/Documents/Codex/2026-12-23/look-up-atlas-bridge-look-at/overnight-research/historical');old=base/'placebo_pairs';new=base/'placebo_pairs_joint_exact';shard=int(os.environ['SHARD']);files=[p for i,p in enumerate(sorted(new.glob('*.json'))) if i%3==shard];out=collections.defaultdict(collections.Counter);errors=[];paircount=0
for p in files:
 d=json.load(p.open());a=json.load((old/p.name).open());paircount+=1;errors.extend([[*d['pair'],*e] for e in d['errors']]);A={tuple(v[:3]):v for v in a['cells']};B={tuple(v[:3]):v for v in d['cells']};common=A.keys()&B.keys();focal=d['pair'][0]=='fertility' and d['pair'][1] in {'sec','lsc','prm_cmp','ter','mys_total','mys_female'}
 for group in ('all','focal' if focal else 'other'):
  z=out[group];z['old_eligible']+=len(A);z['new_eligible']+=len(B);z['common']+=len(common);z['old_only']+=len(A.keys()-B.keys());z['new_only']+=len(B.keys()-A.keys())
  for k in common:
   for mode,j in [('current',5),('forward',7),('future',9)]:
    for label,cell in [('old',A[k]),('new',B[k])]:
     t=cell[j]/cell[j+1];z[label+'_'+mode+'_negative_nominal']+=int(t<-1.96);z[label+'_'+mode+'_positive_nominal']+=int(t>1.96);z[label+'_'+mode+'_nonsignificant']+=int(abs(t)<=1.96)
    z[mode+'_negative_changed']+=int((A[k][j]/A[k][j+1]<-1.96)!=(B[k][j]/B[k][j+1]<-1.96))
res={'pairs_completed':paircount,'model_exceptions':len(errors),'errors':errors,'summary':dict(out),'caveat':'All 3 temporal contrasts share matched sample within pair/specification; original vs corrected comparison uses intersection of estimable keys. New-vintage MYS plus old other sources. Country-trend FE corrected only; other FE retained. Dependent unadjusted descriptive cells, not causal inference.'};Path(f'full_placebo_summary_shard_{shard}.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps({'pairs_completed':paircount,'model_exceptions':len(errors),'summary':dict(out)}))
