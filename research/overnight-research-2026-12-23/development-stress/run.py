import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,pandas as pd,json,hashlib
from pathlib import Path
r=Path('/Users/treymenefee/overnight-research-local');p=r/'development-bundle/bundle.py';s=p.read_text().split('prev=d.copy()')[0];g={'__file__':str(p)};exec(compile(s,str(p),'exec'),g);d=g['d'];o=Path(__file__).parent
h=pd.read_csv(r/'historical/expanded_matrix/owid/dtp.csv',usecols=[1,2,3]);h.columns=['code','year','dtp'];V=['u5mr','fertility','mys_female','sec','electricity','dtp'];x=d[['code','year']+V[:-1]].merge(h.dropna().drop_duplicates(['code','year']),on=['code','year']);old=x.copy();old.year+=5;old=old.rename(columns={v:v+'_0' for v in V});a=x.merge(old,on=['code','year']).dropna();a['held']=a.code.map(lambda c:int(hashlib.sha256(c.encode()).hexdigest()[:8],16)%5==0);tr=a[(a.year<=2010)&~a.held];te=a[(a.year==2015)&a.held].merge(a[(a.year==2020)&a.held][['code']+V],on='code',suffixes=('_5','_10'))
def f(x):
 x=x.copy();x[...,:4]=np.log1p(np.maximum(x[...,:4],0));q=np.clip(x[...,4:]/100,1e-4,1-1e-4);x[...,4:]=np.log(q/(1-q));return x
def inv(x):
 x=x.copy();x[...,:4]=np.maximum(np.expm1(np.clip(x[...,:4],-10,10)),0);x[...,4:]=100/(1+np.exp(-np.clip(x[...,4:],-20,20)));return x
Z=tr[[v+'_0' for v in V]].to_numpy();np.testing.assert_allclose(inv(f(Z)),Z,atol=.011);x0=f(Z);y=f(tr[V].to_numpy());mu=x0.mean(0);sd=x0.std(0);sd[sd==0]=1;X=(x0-mu)/sd;Y=(y-x0)/sd;T=np.column_stack([np.ones(len(X)),X]);P=np.eye(7);P[0,0]=0;B=np.linalg.solve(T.T@T+P,T.T@Y);res=Y-T@B;cov=np.cov(res,rowvar=False);L=np.linalg.cholesky(.9*cov+.1*np.diag(np.diag(cov))+np.eye(6)*1e-8);start=f(te[[v+'_0' for v in V]].to_numpy());rng=np.random.default_rng(90125);eps=rng.normal(size=(2000,len(te),2,6));initial=np.broadcast_to(start,(2000,*start.shape));out={};paths={}
for mode,idx in [('free',None),('freeze_dtp',5),('freeze_electricity',4),('freeze_secondary',3)]:
 z=initial.copy();det=start.copy(); off=[]
 for j in range(2):
  xx=(z-mu)/sd;z=z+(np.concatenate([np.ones((*xx.shape[:-1],1)),xx],axis=-1)@B+eps[:,:,j]@L.T)*sd
  xx=(det-mu)/sd;det=det+np.column_stack([np.ones(len(det)),xx])@B*sd
  if idx is not None:z[...,idx]=initial[...,idx];det[...,idx]=start[...,idx]
  off.append(float(np.mean(np.any(((z-mu)/sd<X.min(0))|((z-mu)/sd>X.max(0)),axis=-1))))
 paths[mode]=inv(z);p=inv(det);truth=te[[v+'_10' for v in V]].to_numpy();out[mode]={'off_support_fraction_any_state_per_step':off,'deterministic_10y_rmse':{v:float(np.sqrt(np.mean((p[:,i]-truth[:,i])**2))) for i,v in enumerate(V)}}
for mode in ['freeze_dtp','freeze_electricity','freeze_secondary']:
 delta=paths[mode]-paths['free'];out[mode]['paired_outcome_delta']={v:{'mean':float(delta[...,i].mean()),'p05':float(np.quantile(delta[...,i],.05)),'p95':float(np.quantile(delta[...,i],.95))} for i,v in enumerate(V[:2])}
(o/'results.json').write_text(json.dumps({'train_rows':len(tr),'train_countries':int(tr.code.nunique()),'test_countries':len(te),'draws':2000,'seed':90125,'scenarios':out},indent=2));print(json.dumps({'train':len(tr),'test':len(te),'results':out},indent=2))
