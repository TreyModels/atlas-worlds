import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,pandas as pd,json,hashlib
from pathlib import Path
root=Path('/Users/treymenefee/overnight-research-local');p=root/'development-bundle/bundle.py';s=p.read_text().split('prev=d.copy()')[0];g={'__file__':str(p)};exec(compile(s,str(p),'exec'),g);d=g['d'];out=Path(__file__).parent;H=root/'historical/expanded_matrix/owid';allres=[];errs=[];ledger=[];timing=[]
for health in ['water','dtp']:
 h=pd.read_csv(H/(health+'.csv'),usecols=[1,2,3]);h.columns=['code','year','health'];h=h.dropna().drop_duplicates(['code','year']);V=['health','u5mr','fertility','mys_female','sec'];x=d[['code','year']+V[1:]].merge(h,on=['code','year']);old=x.copy();old.year+=5;old=old.rename(columns={v:v+'_0' for v in V});a=x.merge(old,on=['code','year']).dropna();a['held']=a.code.map(lambda c:int(hashlib.sha256(c.encode()).hexdigest()[:8],16)%5==0);tr=a[(a.year<=2010)&~a.held];te=a[(a.year==2015)&a.held].merge(a[(a.year==2020)&a.held][['code']+V],on='code',suffixes=('_5','_10'));ledger.append({'health':health,'train_rows':len(tr),'train_countries':int(tr.code.nunique()),'test_countries':len(te)});
 if len(tr)<30 or len(te)<5:continue
 def f(a):
  a=a.copy();q=np.clip(a[...,0]/100,1e-4,1-1e-4);a[...,0]=np.log(q/(1-q));a[...,1:]=np.log1p(np.maximum(a[...,1:],0));return a
 def inv(a):
  a=a.copy();a[...,0]=100/(1+np.exp(-np.clip(a[...,0],-20,20)));a[...,1:]=np.maximum(np.expm1(np.clip(a[...,1:],-10,10)),0);return a
 inp=tr[[v+'_0' for v in V]].to_numpy();np.testing.assert_allclose(inv(f(inp)),inp,atol=.011);a0=f(inp);y=f(tr[V].to_numpy());mu=a0.mean(0);sd=a0.std(0);sd[sd==0]=1;X=(a0-mu)/sd;dy=(y-a0)/sd;start=f(te[[v+'_0' for v in V]].to_numpy());truth=[te[[v+'_5' for v in V]].to_numpy(),te[[v+'_10' for v in V]].to_numpy()];rng=np.random.default_rng(14571);e=rng.normal(size=(2000,len(te),2,5));chain=[(0,1),(1,2),(2,3),(2,4),(3,4)];reverse=[(v,u) for u,v in chain]
 for name,links in [('self',[]),('chain',chain),('reverse',reverse),('feedback',chain+reverse)]:
  B=np.zeros((6,5))
  for j in range(5):
   ids=sorted({j}|{u for u,v in links if v==j});T=np.column_stack([np.ones(len(X)),X[:,ids]]);P=np.eye(len(ids)+1);P[0,0]=0;b=np.linalg.solve(T.T@T+P,T.T@dy[:,j]);B[0,j]=b[0];B[np.array(ids)+1,j]=b[1:]
  res=dy-np.column_stack([np.ones(len(X)),X])@B;cov=np.cov(res,rowvar=False);L=np.linalg.cholesky(.9*cov+.1*np.diag(np.diag(cov))+np.eye(5)*1e-8)
  def step(z,noise=None):
   xx=(z-mu)/sd;t=np.concatenate([np.ones((*xx.shape[:-1],1)),xx],axis=-1)@B
   if noise is not None:t+=noise@L.T
   return z+t*sd
  state=start.copy();sim=np.broadcast_to(start,(2000,*start.shape)).copy();observed=[inv(start)];predicted=[inv(start)]
  for j in range(2):
   state=step(state);sim=step(sim,e[:,:,j]);pred=inv(state);sims=inv(sim);real=truth[j];observed.append(real);predicted.append(pred)
   for k,v in enumerate(V):
    err=pred[:,k]-real[:,k];lo,hi=np.quantile(sims[:,:,k],[.05,.95],axis=0);train_sd=np.std(tr[v].to_numpy());allres.append({'health':health,'model':name,'year':2015+5*j,'variable':v,'n':len(err),'rmse':float(np.sqrt(np.mean(err**2))),'bias':float(err.mean()),'coverage90':float(np.mean((real[:,k]>=lo)&(real[:,k]<=hi)))})
    for code,ee in zip(te.code,err):errs.append({'health':health,'model':name,'year':2015+5*j,'variable':v,'code':code,'error':float(ee),'standardized_error':float(ee/train_sd)})
  # predeclared illustrative milestone: mortality <=25/1000, secondary GER >=90; observed values only at 2010/15/20
  for i,code in enumerate(te.code):
   def crossing(arr,k,threshold,down):
    hits=[2010+5*t for t,v in enumerate(arr) if (v[i,k]<=threshold if down else v[i,k]>=threshold)]
    return ('left_censored' if hits and hits[0]==2010 else f'interval_{hits[0]-5}_{hits[0]}' if hits else 'right_censored')
   timing.append({'health':health,'model':name,'code':code,**{f'{lab}_{typ}':crossing(arr,k,th,down) for lab,k,th,down in [('mortality',1,25,True),('secondary_ger',4,90,False)] for typ,arr in [('observed',observed),('predicted',predicted)]}})
 (out/'checkpoint.json').write_text(json.dumps({'ledger':ledger,'results':allres},indent=2));print(health,ledger[-1],flush=True)
(out/'results.json').write_text(json.dumps({'ledger':ledger,'results':allres,'seed':14571,'draws':2000},indent=2));pd.DataFrame(errs).to_csv(out/'country_errors.csv',index=False);pd.DataFrame(timing).to_csv(out/'timing.csv',index=False)
