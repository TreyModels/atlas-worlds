import gzip,json,collections,math
import numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent;meta=json.load(open(P/'metadata_archive_0.json'));sel=json.load(open(P.parent/'grouping_sensitivity/reference.json'));old=np.load(P/'draws_archive_paired/000.npz');specidx={tuple(s):i for i,s in enumerate(meta['specs'])};T=collections.defaultdict(lambda:[0,0,0]);g2={g['index'] for g in sel['selected_groupings']}
with gzip.open(P.parent/'grouping_sensitivity/draws/000.json.gz','rt') as f:d=json.load(f)
for a in d['cells']:
 gi,grp,k=a[:3];spec=tuple(sel['references'][k]['spec']);j=specidx[spec];ob,os=a[3:5];nb,ns=a[7:9];ro=sel['references'][k]['legacy'][0];rn=sel['references'][k]['joint'][0];x=T[(gi,j)];x[0]+=1;x[1]+=int(ob/os*math.copysign(1,ro)>1.96);x[2]+=int(nb/ns*math.copysign(1,rn)>1.96)
mismatch=[]
for (gi,j),v in T.items():
 got=[int(old['den'][1,gi,j]),int(old['num'][1,gi,j]),int(old['num'][2,gi,j])]
 if v!=got:mismatch.append({'group':gi,'spec':meta['specs'][j],'previous':v,'new':got})
print('matched cells',len(T),'mismatched',len(mismatch));print(mismatch[:4]);assert not mismatch
