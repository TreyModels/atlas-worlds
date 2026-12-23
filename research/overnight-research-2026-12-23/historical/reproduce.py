import os,json,csv,time,hashlib
from pathlib import Path
import numpy as np
os.environ['OPENBLAS_NUM_THREADS']='1'
ROOT=Path('/Users/treymenefee/atlas-work-2026-11-23/server_backup'); DATA=ROOT/'data_imputed'; ARC=ROOT/'impute_out/matrix_ext.json'; OUT=Path(__file__).parent
EDGES=[('sec','ter'),('wage_emp','ter'),('fertility','lsc'),('sec','u5mr'),('urban','sec')]; VARS=sorted({x for pair in EDGES for x in pair}|{'gdppc_log','urban'})
flags={}
for v in VARS:
 p=DATA/'flags'/f'{v}.json'
 if p.exists():flags[v]={(r[0],int(r[1])) for r in json.load(p.open()) if int(r[2])==0}
 else:flags[v]=None
meta=json.load((DATA/'m01/meta.json').open());countries={i for i,m in meta.items() if m.get('region','').strip()!='Aggregates' and len(i)==3}
def load(m,v):
 r=json.load((DATA/m/(v+'.json')).open()); out={(x[0],int(x[1])):float(x[2]) for x in r if x[0] in countries and x[2] is not None}; return {k:np.log(vv) for k,vv in out.items() if vv>0} if v=='gdppc_log' else out

def dm(a,g):
 n=int(g.max())+1;c=np.bincount(g,minlength=n);return a-np.bincount(g,weights=a,minlength=n)[g]/c[g]
def go(s,x,y,mask):
 ctrl=[v for v in ['gdppc_log','urban'] if v not in (x,y)]; rows=[]
 for (i,t),v in s[y].items():
  keys=[(y,(i,t)),(y,(i,t+10)),(x,(i,t))]+[(c,(i,t)) for c in ctrl]
  if not all(k in s[a] for a,k in keys):continue
  if mask and not all(flags[a] is None or k in flags[a] for a,k in keys):continue
  rows.append((i,t,s[y][i,t+10]-v,s[x][i,t],v,*[s[c][i,t] for c in ctrl]))
 c={v:i for i,v in enumerate(sorted({r[0] for r in rows}))}; d={v:i for i,v in enumerate(sorted({r[1]//10 for r in rows}))};gi=np.array([c[r[0]] for r in rows]); gy=np.array([d[r[1]//10] for r in rows]);arr=np.array([r[2:] for r in rows],float); seq=np.column_stack([dm(dm(arr[:,j],gi),gy) for j in range(arr.shape[1])]);exact=arr.copy()
 for it in range(1000):
  nxt=np.column_stack([dm(dm(exact[:,j],gi),gy) for j in range(exact.shape[1])]);err=np.max(np.abs(nxt-exact));exact=nxt
  if err<1e-10:break
 else:raise RuntimeError('FE projection did not converge')
 def fit(a):
  Y=a[:,0]; X=a[:,1:];beta=np.linalg.lstsq(X.T@X,X.T@Y,rcond=None)[0];u=Y-X@beta;meat=np.zeros((X.shape[1],X.shape[1]))
  for group in np.unique(gi):
   z=gi==group;q=X[z].T@u[z];meat+=np.outer(q,q)
  bread=np.linalg.pinv(X.T@X);v=bread@meat@bread
  return {'beta':float(beta[0]),'se':float(np.sqrt(max(v[0,0],0))),'n':len(Y),'countries':len(c)}
 return {'sequential':fit(seq),'joint_fe':fit(exact),'iterations':it+1,'sequential_max_country_mean':float(np.max(abs(np.bincount(gi,weights=seq[:,0])/np.bincount(gi))))}

def pool(rs,method):
 b=np.array([r[method]['beta'] for r in rs]);se=np.array([r[method]['se'] for r in rs]);W=float(np.mean(se**2));B=float(np.var(b,ddof=1));T=W+1.05*B;return {'b':float(b.mean()),'se':float(np.sqrt(T)),'W':W,'B':B,'lambda':1.05*B/T if T else 0,'normal_CI':[float(b.mean()-1.96*np.sqrt(T)),float(b.mean()+1.96*np.sqrt(T))]}
archive=json.load(ARC.open());out={};start=time.time()
for x,y in EDGES:
 per=[]
 for m in range(1,21):
  s={v:load(f'm{m:02d}',v) for v in VARS};per.append(go(s,x,y,False))
 obs=go({v:load('m01',v) for v in VARS},x,y,True);old=archive['main'][f'{x}|{y}|0'];out[f'{x}->{y}']={'observed_cells':obs,'sequential_pooled':pool(per,'sequential'),'joint_fe_pooled':pool(per,'joint_fe'),'per_draw':per,'archive_imputed':old['imp'],'archive_observed_only':old['obsonly'],'archive_m01':old['per'][0]}
 print(x,y,'archive',old['imp'][:2], 'legacy',out[f'{x}->{y}']['sequential_pooled'], 'joint',out[f'{x}->{y}']['joint_fe_pooled'],flush=True)
(OUT/'reproduction.json').write_text(json.dumps({'edges':out,'seconds':time.time()-start},indent=2)+'\n')
