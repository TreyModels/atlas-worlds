import os,sys,json,time,gzip,collections
from pathlib import Path
import numpy as np
os.environ['GM_DATA']='/Users/treymenefee/atlas-work-2026-11-23/lead_verify/mirror/data/data'
import gm_core as g
P=Path(__file__).resolve().parent;G=g.make_groupings();selected=[0,1,2,4,8,12,18,28,37,41];pairs=[('sec','fertility'),('lsc','fertility'),('ter','fertility'),('fertility','lsc'),('u5mr','sec'),('sec','u5mr'),('urban','sec'),('gdppc_log','sec'),('agri_va','fertility'),('fertility','gpi_sec'),('wage_emp','ter'),('sec','ter')];specs=[(x,y,t) for x,y in pairs for t in (0,1)];legacy=[g.EDGES[g.SPECS.index(s)] for s in specs]
def raw(x,y,trend):
 ctrl=[v for v in g.CTRL if v not in (x,y)];Y=g.A[y];y0=Y[:,:-10];dy=Y[:,10:]-y0;cols=[g.A[x][:,:-10],y0]+[g.A[c][:,:-10] for c in ctrl];ok=np.isfinite(dy)&np.isfinite(y0)
 for c in cols:ok &=np.isfinite(c)
 ci,ti=np.nonzero(ok);yr=(ti+g.Y0).astype(float)
 if trend:
  cnt=np.bincount(ci,minlength=g.C);keep=cnt[ci]>=4;ci,ti,yr=ci[keep],ti[keep],yr[keep]
 return {'ci':ci,'year':yr,'data':np.column_stack([dy[ci,ti]]+[c[ci,ti] for c in cols])}
raws=[raw(*s) for s in specs]
def exact(E,mem,trend):
 sel=mem[E['ci']];ci=E['ci'][sel];year=E['year'][sel];a=E['data'][sel].copy();n=len(ci);Gnum=len(np.unique(ci))
 if n<150 or Gnum<10:return None,'small'
 cnt=np.bincount(ci,minlength=g.C);tc=year-np.bincount(ci,weights=year,minlength=g.C)[ci]/np.maximum(cnt[ci],1);den=np.bincount(ci,weights=tc*tc,minlength=g.C)
 def proj(z):
  mu=np.bincount(ci,weights=z,minlength=g.C)/np.maximum(cnt,1);v=z-mu[ci]
  if trend:v-= (np.bincount(ci,weights=v*tc,minlength=g.C)/np.maximum(den,1e-20))[ci]*tc
  return v
 a=np.column_stack([proj(a[:,j]) for j in range(a.shape[1])]);dec=(year//10).astype(int);D=np.column_stack([proj((dec==d).astype(float)) for d in np.unique(dec)]);a-=D@np.linalg.lstsq(D,a,rcond=None)[0];Y=a[:,0];X=a[:,1:];others=X[:,1:];uX=X[:,0]-others@np.linalg.lstsq(others,X[:,0],rcond=None)[0] if others.shape[1] else X[:,0]
 if np.linalg.norm(uX)<=1e-9*max(np.linalg.norm(E['data'][sel,1]),1):return None,'rank'
 beta=np.linalg.lstsq(X,Y,rcond=None)[0];u=Y-X@beta;V=np.linalg.pinv(X.T@X);S=np.stack([np.bincount(ci,weights=X[:,j]*u,minlength=g.C) for j in range(X.shape[1])],1);se=float(np.sqrt(max(0,(V@S.T@S@V)[0,0])))
 if not np.isfinite(se) or se<=0:return None,'se'
 return (float(beta[0]),se,n,Gnum),'complete'
out=P/'draws';out.mkdir(exist_ok=True);maxdraw=int(sys.argv[1]) if len(sys.argv)>1 else 400;shard=int(sys.argv[2]) if len(sys.argv)>2 else 0;workers=int(sys.argv[3]) if len(sys.argv)>3 else 1;start=time.time()
for r in range(maxdraw+1):
 if r%workers!=shard:continue
 dest=out/f'{r:03}.json.gz'
 if dest.exists():continue
 parts=[[m for _,_,m in G[i]['groups']] for i in selected] if r==0 else [v for j,v in enumerate(g.random_version(G,np.random.default_rng(1000+r))) if j in selected]
 cells=[];counts=collections.Counter();t=time.time()
 for j,groups in zip(selected,parts):
  for z,members in enumerate(groups):
   mem=g.mask(members)
   for k,s in enumerate(specs):
    try:
     a=g.fit_edge(legacy[k],mem);b,status=exact(raws[k],mem,s[2]);counts[status]+=1
     if a is not None and b is not None and np.isfinite(a[1]) and a[1]>0:cells.append([j,z,k,*a,*b])
     elif a is None and b is not None:counts['legacy_missing']+=1
    except Exception as e:counts['exception_'+type(e).__name__]+=1
 tmp=dest.with_suffix('.tmp')
 with gzip.open(tmp,'wt',compresslevel=3) as f:json.dump({'draw':r,'cells':cells,'counts':dict(counts)},f,separators=(',',':'))
 tmp.replace(dest)
 if r%5==0:print('draw',r,'cells',len(cells),'seconds',round(time.time()-t,2),'elapsed',round(time.time()-start,1),flush=True)
(P/f'metadata_shard_{shard}.json').write_text(json.dumps({'selected_groupings':[{'index':i,'name':G[i]['name'],'sizes':[len(v[2]) for v in G[i]['groups']]} for i in selected],'specs':specs,'seed_rule':'draw r=1..400 uses numpy.default_rng(1000+r), original random_version over all groupings','caveat':'Exploratory selected 10 of 50 groupings and 12 of 272 edges, trend and no trend. Countries reused; random partitions are not independent data. CR0, unadjusted.'},indent=2)+'\n')
