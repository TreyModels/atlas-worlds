import os,sys,time,json,gzip,collections
from pathlib import Path
import numpy as np
from scipy.special import stdtr
P=Path(__file__).resolve().parent;source=(P.parent/'specification_battery/grid.py').read_text().split('start=time.time();limit=')[0];ns={'__file__':str((P.parent/'specification_battery/grid.py').resolve())};exec(compile(source,'grid_prefix','exec'),ns);g=ns['g'];fit=ns['fit'];outer={'__file__':str(P.parent/'focal_allrank.py')};focal=(P.parent/'focal_allrank.py').read_text().split("X=['sec'")[0];exec(compile(focal,'focal_prefix','exec'),outer);legacy_fit=outer['original_fit'];pairs=g['PAIRS'];pairlimit=int(os.environ.get('PAIR_LIMIT','342'));pairs=pairs[:pairlimit];rows={}
for y,x in pairs:
 L=g['build_rows'](y,x,0,'L');C=g['build_rows'](y,x,0,'C')
 if C is not None:
  lev=np.array([g['MEAS'][y][(g['PANEL'][i],int(t))] for i,t in zip(C['iso'],C['year'])]);M={**C,'y':lev}
 else:M=None
 rows[(y,x)]={'original_level':L,'matched_level':M,'change':C}
maxpart=int(sys.argv[1]) if len(sys.argv)>1 else 13800;shard=int(sys.argv[2]) if len(sys.argv)>2 else 0;workers=int(sys.argv[3]) if len(sys.argv)>3 else 1;out=P/(sys.argv[4] if len(sys.argv)>4 else 'chunks');out.mkdir(exist_ok=True);start=time.time();parts=[i for i in range(maxpart) if i%workers==shard]
for block in range(0,len(parts),10):
 ids=parts[block:block+10];dest=out/f's{shard}_{ids[0]:05}_{ids[-1]:05}.json.gz'
 if dest.exists():continue
 result=[];status=collections.Counter()
 for part in ids:
  rng=np.random.default_rng(90210+part);N=len(g['PANEL']);sizes=[N//6]*6
  for k in range(N-sum(sizes)):sizes[k]+=1
  perm=rng.permutation(np.array(g['PANEL'],dtype=object));mapping=np.full(N,-1,dtype=int);pos=0
  for j,sz in enumerate(sizes):
   for country in perm[pos:pos+sz]:mapping[g['CIDX'][country]]=j
   pos+=sz
  for y,x in pairs:
   for mode,fe in [('original_level','dec'),('matched_level','dec'),('change','country')]:
    row=rows[(y,x)][mode];cnt=collections.Counter()
    if row is None:cnt['no_base_rows']+=1;result.append([part,y,x,mode,dict(cnt)]);continue
    for group in range(6):
     mask=mapping[row['iso']]==group
     try:
      corrected,st=fit(row,fe,g['CTRLS'][2],mask);cnt['corrected_'+st]+=1
      if corrected:
       b,se,se1,n,G,k=corrected;cnt['negative_CR0']+=int(b/se < -1.96);cnt['negative_CR1t']+=int(b<0 and 2*stdtr(G-1,-abs(b/se1))<.05)
      if mode!='matched_level':
       old=legacy_fit(row,fe,g['CTRLS'][2],mask)
       if old and np.isfinite(old[0]) and np.isfinite(old[1]) and old[1]>0:cnt['legacy_eligible']+=1;cnt['legacy_negative_CR0']+=int(old[0]/old[1]<-1.96)
     except Exception as e:cnt['exception_'+type(e).__name__]+=1
    result.append([part,y,x,mode,dict(cnt)])
 tmp=dest.with_suffix('.tmp')
 with gzip.open(tmp,'wt',compresslevel=3) as f:json.dump({'partitions':ids,'rows':result},f,separators=(',',':'))
 tmp.replace(dest);print('shard',shard,'completed',block+len(ids),'/',len(parts),'elapsed',round(time.time()-start,1),flush=True)
