import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,pandas as pd,json,hashlib
from pathlib import Path
root=Path('/Users/treymenefee/overnight-research-local');p=root/'development-bundle/bundle.py';s=p.read_text();s=s[:s.index('prev=d.copy()')];g={'__file__':str(p)};exec(compile(s,str(p),'exec'),g);d=g['d'];O=Path(__file__).parent
V=['fertility','mys_female','u5mr','sec','gdppc_log','wage_emp'];J={v:i for i,v in enumerate(V)}
def trans(a):
 a=a.copy();a[..., :4]=np.log1p(np.maximum(a[..., :4],0));a[..., 5]=np.log(np.clip(a[..., 5]/100,1e-4,1-1e-4)/(1-np.clip(a[..., 5]/100,1e-4,1-1e-4)));return a
def inverse(a):
 a=a.copy();a[..., :4]=np.maximum(np.expm1(np.clip(a[..., :4],-10,10)),0);a[..., 5]=100/(1+np.exp(-np.clip(a[..., 5],-20,20)));return a
p0=d[['code','year']+V].copy();p0.year+=5;p0=p0.rename(columns={v:v+'_0' for v in V});a=d.merge(p0,on=['code','year']).dropna(subset=V+[v+'_0' for v in V]);a['held']=a.code.map(lambda c:int(hashlib.sha256(c.encode()).hexdigest()[:8],16)%5==0)
tr=a[(a.year<=2010)&(~a.held)];first=a[(a.year==2015)&a.held];second=a[(a.year==2020)&a.held];test=first.merge(second[['code']+V],on='code',suffixes=('_5','_10'));print('training',len(tr),'test',len(test),flush=True)
x0=trans(tr[[v+'_0' for v in V]].to_numpy());y0=trans(tr[V].to_numpy());mu=x0.mean(0);sd=x0.std(0);sd[sd==0]=1;x=(x0-mu)/sd;dy=(y0-x0)/sd
start=trans(test[[v+'_0' for v in V]].to_numpy());truth5=test[[v+'_5' for v in V]].to_numpy();truth10=test[[v+'_10' for v in V]].to_numpy();scale=sd.copy();rng=np.random.default_rng(20261224);z=rng.standard_normal((100,len(test),2,6));models=['persist','drift','ridge']+[f'blocks_{i}' for i in range(8)];results=[];edges=[[(2,0),(0,3)],[(3,1),(1,0)],[(4,3),(4,2),(1,5),(5,4),(5,3)]]
for model in models:
 B=np.zeros((7,6));
 if model!='persist':
  for j in range(6):
   ids=[] if model=='drift' else list(range(6)) if model=='ridge' else sorted({j}|{u for k,es in enumerate(edges) if int(model[-1])&(1<<k) for u,v in es if v==j});X=np.column_stack([np.ones(len(x)),x[:,ids]]);reg=np.eye(X.shape[1]);reg[0,0]=0;b=np.linalg.solve(X.T@X+reg,X.T@dy[:,j]);B[0,j]=b[0];B[np.array(ids,dtype=int)+1,j]=b[1:]
 res=dy-np.column_stack([np.ones(len(x)),x])@B;cov=np.cov(res,rowvar=False);cov=.9*cov+.1*np.diag(np.diag(cov))+np.eye(6)*1e-8;L=np.linalg.cholesky(cov)
 def step(state,noise=None):
  zz=(state-mu)/sd;delta=np.concatenate([np.ones((*zz.shape[:-1],1)),zz],axis=-1)@B
  if noise is not None:delta+=noise@L.T
  return state+delta*sd
 a5=step(start);a10=step(a5);s5=step(np.broadcast_to(start,(100,*start.shape)),z[:,:,0]);s10=step(s5,z[:,:,1]);
 for h,pred,sims,truth in [(5,inverse(a5),inverse(s5),truth5),(10,inverse(a10),inverse(s10),truth10)]:
  for j,v in enumerate(V):
   e=pred[:,j]-truth[:,j];lo,hi=np.quantile(sims[:,:,j],[.05,.95],axis=0);results.append({'model':model,'horizon':h,'variable':v,'n':len(e),'rmse':float(np.sqrt(np.mean(e**2))),'bias':float(e.mean()),'coverage90':float(np.mean((truth[:,j]>=lo)&(truth[:,j]<=hi))),'mc_replications':100})
 (O/'checkpoint.json').write_text(json.dumps({'completed_model':model,'results':results},indent=2));print('completed',model,flush=True)
(O/'results.json').write_text(json.dumps({'train_rows':len(tr),'train_countries':tr.code.nunique(),'held_countries':len(test),'seed':20261224,'results':results},indent=2))
