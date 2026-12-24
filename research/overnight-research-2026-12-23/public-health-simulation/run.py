import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,pandas as pd,json,hashlib
from pathlib import Path
root=Path('/Users/treymenefee/overnight-research-local');p=root/'development-bundle/bundle.py';s=p.read_text().split('prev=d.copy()')[0];g={'__file__':str(p)};exec(compile(s,str(p),'exec'),g);d=g['d'];out=Path(__file__).parent;src=root/'historical/expanded_matrix/owid';R=[];led=[]
for health in ['water','sanitation','dtp','measles','stunting']:
 h=pd.read_csv(src/(health+'.csv'),usecols=[1,2,3]);h.columns=['code','year','health'];h=h.dropna().drop_duplicates(['code','year']);V=['u5mr','fertility','mys_female','health'];x=d[['code','year','region']+V[:3]].merge(h,on=['code','year']);prior=x[['code','year']+V].copy();prior.year+=5;prior=prior.rename(columns={v:v+'_0' for v in V});a=x.merge(prior,on=['code','year']).dropna(subset=V+[v+'_0' for v in V]);a['held']=a.code.map(lambda c:int(hashlib.sha256(c.encode()).hexdigest()[:8],16)%5==0);tr=a[(a.year<=2010)&~a.held];te=a[(a.year==2015)&a.held].merge(a[(a.year==2020)&a.held][['code']+V],on='code',suffixes=('_5','_10'));led.append({'health':health,'train':len(tr),'test':len(te),'train_countries':int(tr.code.nunique()),'test_countries':int(te.code.nunique())})
 if len(tr)<30 or len(te)<5:continue
 def f(z):
  z=z.copy();z[...,:3]=np.log1p(np.maximum(z[...,:3],0));q=np.clip(z[...,3]/100,1e-4,1-1e-4);z[...,3]=np.log(q/(1-q));return z
 def inv(z):
  z=z.copy();z[...,:3]=np.maximum(np.expm1(np.clip(z[...,:3],-10,10)),0);z[...,3]=100/(1+np.exp(-np.clip(z[...,3],-20,20)));return z
 Z=tr[[v+'_0' for v in V]].to_numpy();np.testing.assert_allclose(inv(f(Z)),Z,rtol=1e-8,atol=.011);x0=f(Z);y=f(tr[V].to_numpy());mu=x0.mean(0);sd=x0.std(0);sd[sd==0]=1;X=(x0-mu)/sd;dy=(y-x0)/sd;start=f(te[[v+'_0' for v in V]].to_numpy());truth=[te[[v+'_5' for v in V]].to_numpy(),te[[v+'_10' for v in V]].to_numpy()];rng=np.random.default_rng(24680);eps=rng.normal(size=(2000,len(te),2,4))
 for mode in ['persistence','baseline','health_block']:
  B=np.zeros((5,4))
  if mode!='persistence':
   for j in range(4):
    ids=[0,1,2] if j<3 else [3];ids=ids+([3] if mode=='health_block' and j<3 else []);T=np.column_stack([np.ones(len(X)),X[:,ids]]);pen=np.eye(len(ids)+1);pen[0,0]=0;b=np.linalg.solve(T.T@T+pen,T.T@dy[:,j]);B[0,j]=b[0];B[np.array(ids)+1,j]=b[1:]
  res=dy-np.column_stack([np.ones(len(X)),X])@B;cov=np.cov(res,rowvar=False);L=np.linalg.cholesky(.9*cov+.1*np.diag(np.diag(cov))+np.eye(4)*1e-8)
  def step(z,e=None):
   xx=(z-mu)/sd;delta=np.concatenate([np.ones((*xx.shape[:-1],1)),xx],axis=-1)@B
   if e is not None:delta+=e@L.T
   return z+delta*sd
  z=start.copy();sim=np.broadcast_to(start,(2000,*start.shape)).copy()
  for j in range(2):
   z=step(z);sim=step(sim,eps[:,:,j]);p=inv(z);q=inv(sim);real=truth[j]
   for k,v in enumerate(V):
    err=p[:,k]-real[:,k];lo,hi=np.quantile(q[:,:,k],[.05,.95],axis=0);R.append({'health':health,'mode':mode,'horizon':5*(j+1),'variable':v,'n':len(err),'rmse':float(np.sqrt(np.mean(err**2))),'bias':float(err.mean()),'coverage90':float(np.mean((real[:,k]>=lo)&(real[:,k]<=hi))),'boundary_health_below_0_1':float((q[:,:,3]<.1).mean()),'boundary_health_above_99_9':float((q[:,:,3]>99.9).mean())})
 (out/'checkpoint.json').write_text(json.dumps({'ledger':led,'results':R},indent=2));print(health,led[-1],flush=True)
(out/'results.json').write_text(json.dumps({'ledger':led,'results':R,'seed':24680,'draws':2000},indent=2))
