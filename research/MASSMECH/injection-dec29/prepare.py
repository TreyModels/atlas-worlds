from pathlib import Path
import os,sys
import numpy as np
import pandas as pd
H=Path(os.getenv('H','../../overnight-research-2026-12-23/historical'))/'grouping_full'
sys.path.insert(0,str(H.resolve()))
os.environ.setdefault('GM_DATA',str(Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data'))
import gm_core as g
G=g.make_groupings()
p=[]
for r in range(401):
    groups=[[m for _,_,m in s['groups']] for s in G] if r==0 else g.random_version(G,np.random.default_rng(1000+r))
    p.append([g.mask(m) for group in groups for m in group])
np.savez_compressed('groups.npz',masks=np.array(p),counts=[len(s['groups']) for s in G],family=[s['family'] for s in G])
a=g.A
y=a['gdppc_log']
i,j=np.where(np.isfinite(y[:,10:]+y[:,:-10]+a['urban'][:,:-10]+a['sec'][:,:-10]))
d=pd.DataFrame(dict(country=i,code=np.array(g.ISOS)[i],year=j+g.Y0,region=np.array(list(map(g.continent,g.ISOS)))[i],
                   x=a['sec'][i,j],inc=y[i,j],urban=a['urban'][i,j],y=y[i,j+10]-y[i,j],
                   lag=np.where(j>=5,a['sec'][i,j-5],np.nan)))
d.to_csv('panel.csv',index=False)
r=pd.read_csv(H/'summary_outcomes_cells_final.csv')
r[r.variant.eq('joint all eligible CR1 t')].to_csv('archive.csv',index=False)
print(d.shape,d.country.nunique(),len(g.ISOS),len(G))
