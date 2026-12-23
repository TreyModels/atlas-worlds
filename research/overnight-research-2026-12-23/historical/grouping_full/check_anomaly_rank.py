import os,sys,numpy as np
from pathlib import Path
os.environ['GM_DATA']='/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data';P=Path(__file__).resolve().parent;sys.path.insert(0,str(P));import gm_core as g
G=g.make_groupings();j=g.SPECS.index(('flfp','electricity',0));E=g.EDGES[j];mem=g.mask(G[48]['groups'][4][2]);sel=mem[E['ci']];ci=E['ci'][sel];gy=E['gy'][sel];X=E['X'][sel];cnt=np.maximum(np.bincount(gy,minlength=gy.max()+1),1);X=X-(np.stack([np.bincount(gy,weights=X[:,k],minlength=gy.max()+1) for k in range(X.shape[1])],1)/cnt[:,None])[gy];s=np.linalg.svd(X,compute_uv=False);print('n',len(ci),'countries',len(np.unique(ci)),'columns',X.shape[1],'singular_values',s.tolist(),'ratio',float(s[-1]/s[0]));print('fit',g.fit_edge(E,mem))
