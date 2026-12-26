"""Outcome-blind matching on starting conditions; each country used once per design."""
from pathlib import Path
from itertools import combinations
import json
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent
h=pd.read_csv(root.parents[1]/'global-history-dec26/historical_cells.csv')
h=h.pivot(index=['code','year'],columns='stage',values='enrolment').reset_index()
later=h.copy()
later.year-=5
stage=['pri','sec','ter']
d=h.merge(later,on=['code','year'],suffixes=('','_end')).query('year>=1990').copy()
archive=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data'
for name,source in [('income','gdppc_log'),('urban','urban'),('power','electricity')]:
    vals={(c,int(t)):v for c,t,v in json.loads((archive/(source+'.json')).read_text()) if isinstance(v,(float,int))}
    d[name]=[vals.get((c,t),np.nan) for c,t in zip(d.code,d.year)]
vac=pd.read_csv(Path.home()/'overnight-research-local/historical/expanded_matrix/owid/dtp.csv')
vac=vac.iloc[:,:4];vac.columns=['name','code','year','dtp']
d=d.merge(vac.dropna(subset=['code'])[['code','year','dtp']],on=['year','code'],validate='one_to_one').dropna()
d['reach']=(d.power+d.dtp)/2
d.to_csv(root/'historical_reach_inputs.csv',index=False)
rows=[]
for design in stage+['common','both_higher']:
    levels=stage if design in ['common','both_higher'] else [design]
    candidates=[]
    for year,g in d.groupby('year'):
        for a,b in combinations(g.itertuples(index=False),2):
            if a.reach<b.reach:a,b=b,a
            if design=='both_higher' and min(a.power-b.power,a.dtp-b.dtp)<=0:continue
            diffs=[np.log(a.income/b.income)/np.log(1.5),(a.urban-b.urban)/10]
            diffs.extend((getattr(a,s)-getattr(b,s))/10 for s in levels)
            if max(abs(x) for x in diffs)>1 or a.reach-b.reach<10:continue
            candidates.append((sum(x*x for x in diffs)/len(diffs),a.code,b.code,year,a,b))
    used=set()
    for dist,hi,lo,year,a,b in sorted(candidates,key=lambda v:v[:4]):
        if hi in used or lo in used:continue
        used.update([hi,lo])
        for s in levels:
            rows.append(dict(design=design,stage=s,year=year,higher=hi,lower=lo,reach_gap=a.reach-b.reach,
              power_gap=a.power-b.power,dtp_gap=a.dtp-b.dtp,log_income_gap=np.log(a.income/b.income),
              urban_gap=a.urban-b.urban,school_gap=getattr(a,s)-getattr(b,s),
              gain_difference=(getattr(a,s+'_end')-getattr(a,s))-(getattr(b,s+'_end')-getattr(b,s))))
pd.DataFrame(rows).to_csv(root/'historical_reach_pairs.csv',index=False)
