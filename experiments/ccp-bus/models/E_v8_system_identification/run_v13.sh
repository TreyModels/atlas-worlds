#!/bin/bash
# v13: sweep only bus_trust; reuse v12 chunks for the other rules (their code paths are unchanged).
set -e
cd "$(dirname "$0")"
nice -n 5 python3 -I sweep_v13.py --draws 2000 --seeds 1 --workers 6 --tag v13toy --rules bus_trust
cp results/sweep_v12toy/chunk_*.csv results/sweep_v13toy/
python3 -I abc_v13.py --tag v13toy --accept 0.01 --pseudo 400 > results/sweep_v13toy/abc_stdout.txt
python3 -I abc_v13.py --tag v13toy --accept 0.01 --pseudo 400 --drop neigh_ratio,rank_gradient,phd_ratio > results/sweep_v13toy/abc_comparable_stdout.txt
python3 -I summarize_v13.py > results/sweep_v13toy/summary.txt
python3 -I -c "
import sys;sys.path.insert(0,'.')
from abc_v13 import *
df,f,d=load('v13toy');g=df[df.rule=='bus_trust'].copy()
hit=(g.senior_growth>=3)|((g.senior_growth>=2)&(g.senior_surge>=1.6))
print('runs',len(g),'growth>=2',round(float((g.senior_growth>=2).mean()),3),'growth>=3',round(float((g.senior_growth>=3).mean()),3),'strong surge',round(float(hit.mean()),3))
ps=[c for c in g.columns if c.startswith('p_') and g[c].notna().all()]
t=prcc(g,ps,['senior_growth','senior_surge','months_median','xi_ratio']);t.index=[i[2:] for i in t.index]
print(t.round(2).sort_values('senior_growth').to_string())
print('medians: strong-surge runs vs all');print(pd.DataFrame({'surge':g[hit][ps].median(),'all':g[ps].median()}).round(3).to_string())
" > results/sweep_v13toy/sensitivity.txt
echo "v13 done"
