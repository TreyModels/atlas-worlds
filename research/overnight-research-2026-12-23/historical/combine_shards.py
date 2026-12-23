import json,collections
from pathlib import Path
parts=[json.load(open(f'full_placebo_summary_shard_{i}.json')) for i in range(3)];summ=collections.defaultdict(collections.Counter)
for p in parts:
 for k,v in p['summary'].items():summ[k].update(v)
out={'pairs_completed':sum(p['pairs_completed'] for p in parts),'model_exceptions':sum(p['model_exceptions'] for p in parts),'errors':[e for p in parts for e in p['errors']],'summary':dict(summ),'note':'Three disjoint pair-index shards; exact rank-checked country-trend + decade FE; other original FE retained. Each original/corrected comparison uses common identifiable matched-support cells. Two schooling inputs 2026-12-24 OWID vintage; others archival. Unadjusted dependent cells, noncausal.'};Path('full_placebo_grid_joint_exact_summary.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='errors'}))
