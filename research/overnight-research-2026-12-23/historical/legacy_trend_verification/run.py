import os,sys,json,time,collections
from pathlib import Path
import numpy as np
from scipy.linalg import cho_factor,cho_solve
P=Path(__file__).resolve().parent;source=(P.parent/'reproduce.py').read_text().split('archive=json.load(ARC.open())')[0];ns={'__file__':str(P.parent/'reproduce.py')};exec(compile(source,'reproduce_prefix','exec'),ns);arc=json.load(open(ns['ARC']))['main'];keys=[k for k in arc if k.endswith('|1')];variables=sorted({v for k in keys for v in k.split('|')[:2]}|{'gdppc_log','urban'});out=P/'draws';out.mkdir(exist_ok=True)
def oldtrend(s,x,y):
 ctrl=[v for v in ['gdppc_log','urban'] if v not in (x,y)];rows=[]
 for (c,t),v in s[y].items():
  needed=[(y,(c,t+10)),(x,(c,t))]+[(k,(c,t)) for k in ctrl]
  if all(q in s[a] for a,q in needed):rows.append((c,t,s[y][c,t+10]-v,s[x][c,t],v,*[s[k][c,t] for k in ctrl]))
 cnt=collections.Counter(r[0] for r in rows);rows=[r for r in rows if cnt[r[0]]>=4];n=len(rows);countries=sorted({r[0] for r in rows})
 if n<150 or len(countries)<10:return None
 ci_map={v:i for i,v in enumerate(countries)};dec_map={v:i for i,v in enumerate(sorted({r[1]//10 for r in rows}))};ci=np.array([ci_map[r[0]] for r in rows]);gy=np.array([dec_map[r[1]//10] for r in rows]);year=np.array([r[1] for r in rows],float);nc=len(countries);nd=len(dec_map);cn=np.bincount(ci);dn=np.bincount(gy);tc=year-np.bincount(ci,weights=year)[ci]/cn[ci];a=np.array([r[2:] for r in rows],float);a=np.column_stack([ns['dm'](ns['dm'](a[:,j],ci),gy) for j in range(a.shape[1])]);B=np.zeros((nd,nc));np.add.at(B,(gy,ci),tc);diag=np.bincount(ci,weights=tc*tc,minlength=nc);gram=np.diag(diag)-B.T@(B/dn[:,None]);rhs=np.column_stack([np.bincount(ci,weights=tc*a[:,j],minlength=nc) for j in range(a.shape[1])])
 try:gamma=cho_solve(cho_factor(gram,lower=True,check_finite=False),rhs,check_finite=False)
 except Exception:gamma=np.linalg.pinv(gram)@rhs
 a-=tc[:,None]*gamma[ci]-(B@gamma/dn[:,None])[gy];Y=a[:,0];X=a[:,1:];b=np.linalg.lstsq(X.T@X,X.T@Y,rcond=None)[0];u=Y-X@b;meat=np.zeros((X.shape[1],X.shape[1]))
 for i in range(nc):
  z=ci==i;q=X[z].T@u[z];meat+=np.outer(q,q)
 bread=np.linalg.pinv(X.T@X);se=float(np.sqrt(max(0,(bread@meat@bread)[0,0])));return [float(b[0]),se,n,nc]
N=int(sys.argv[1]) if len(sys.argv)>1 else 20;limit=int(sys.argv[2]) if len(sys.argv)>2 else len(keys);start=time.time();shard=int(sys.argv[3]) if len(sys.argv)>3 else 0;workers=int(sys.argv[4]) if len(sys.argv)>4 else 1
for m in range(1,N+1):
 if (m-1)%workers!=shard:continue
 dst=out/(f'draw_{m:02d}.json' if limit==len(keys) else f'pilot_draw_{m:02d}_{limit}.json')
 if dst.exists():continue
 sample={v:ns['load'](f'm{m:02}',v) for v in variables};result={};t0=time.time()
 for j,key in enumerate(keys[:limit]):
  x,y,_=key.split('|')
  try:result[key]={'fit':oldtrend(sample,x,y),'archive':arc[key]['per'][m-1]}
  except Exception as e:result[key]={'error':type(e).__name__}
  if (j+1)%20==0:print('draw',m,'edges',j+1,'/',limit,'elapsed',round(time.time()-t0,1),flush=True)
 tmp=dst.with_suffix('.tmp');tmp.write_text(json.dumps({'draw':m,'results':result,'seconds':time.time()-t0}));tmp.replace(dst);print('done draw',m,'seconds',round(time.time()-t0,1),flush=True)
