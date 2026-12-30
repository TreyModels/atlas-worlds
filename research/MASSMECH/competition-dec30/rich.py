import pandas as pd
from pathlib import Path
d=pd.read_csv(Path.home()/'code/atlas-wt-mass-schooling-figures/research/MASSMECH/dhs-saturation/inputs.csv')
d['gain']=(d.q1_1-d.q1_0)/(d.end-d.start)
d['sat']=d.q5_0>=90
print(d.groupby(['stage','sat']).gain.agg(['size','mean']))
for stage,g in d.groupby('stage'):
 a=g[g.sat]
 b=g[~g.sat]
 pairs=[]
 for r in a.itertuples():
  m=b[abs(b.q1_0-r.q1_0)<=10]
  if len(m):
   t=m.loc[abs(m.q1_0-r.q1_0).idxmin()]
   pairs.append([r.iso3,t.iso3,r.gain-t.gain])
 print(stage,pairs)
d.to_csv('rich.csv',index=False)
