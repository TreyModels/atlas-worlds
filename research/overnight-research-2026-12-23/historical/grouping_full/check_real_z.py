import os,pickle,sys,numpy as np
from pathlib import Path
os.environ['GM_DATA']='/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data';P=Path(__file__).resolve().parent;sys.path.insert(0,str(P));import gm_core as g
D=pickle.load(open('/Users/treymenefee/atlas-work-2026-11-23/server_backup/groups_out/final400.pkl','rb'));G=g.make_groupings();j=g.SPECS.index(('flfp','electricity',0));zold=D['res'][0]['z'][:,j];ref=np.sign(D['res'][0]['pooled'][0][j]);offset=0;changed=[]
for gi,gr in enumerate(G):
 for label,tag,m in gr['groups']:
  f=g.fit_edge(g.EDGES[j],g.mask(m));znew=f[0]/f[1] if f and f[1]>0 else np.nan;za=float(zold[offset]);old=bool(np.isfinite(za) and abs(za)>1.96 and np.sign(za)==ref);new=bool(np.isfinite(znew) and abs(znew)>1.96 and np.sign(znew)==ref)
  if old!=new:changed.append({'grouping':gr['name'],'label':label,'archived_z':za,'reproduced_z':float(znew),'archive_sig':old,'rerun_sig':new})
  offset+=1
print(changed)
