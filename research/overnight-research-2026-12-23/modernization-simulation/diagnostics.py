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
start=trans(test[[v+'_0' for v in V]].to_numpy());truth5=test[[v+'_5' for v in V]].to_numpy();truth10=test[[v+'_10' for v in V]].to_numpy();scale=sd.copy();rng=np.random.default_rng(20261224);z=rng.standard_normal((2000,len(test),2,6));models=['persist','drift','ridge']+[f'blocks_{i}' for i in range(8)];results=[]; predictions={}; audits=[]; edges=[[(2,0),(0,3)],[(3,1),(1,0)],[(4,3),(4,2),(1,5),(5,4),(5,3)]]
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
 a5=step(start);a10=step(a5);s5=step(np.broadcast_to(start,(2000,*start.shape)),z[:,:,0]);s10=step(s5,z[:,:,1]);
 for h,pred,sims,truth in [(5,inverse(a5),inverse(s5),truth5),(10,inverse(a10),inverse(s10),truth10)]:
  predictions[model,h]=(pred,truth); audits.append({'model':model,'horizon':h,'fraction_wage_below_0_1':float((sims[:,:,5]<0.1).mean()),'fraction_wage_above_99_9':float((sims[:,:,5]>99.9).mean()),'fraction_secondary_ger_above_150':float((sims[:,:,3]>150).mean()),'fraction_secondary_ger_zero':float((sims[:,:,3]==0).mean()),'fraction_female_schooling_above_25':float((sims[:,:,1]>25).mean())})
  for j,v in enumerate(V):
   e=pred[:,j]-truth[:,j];lo,hi=np.quantile(sims[:,:,j],[.05,.95],axis=0);results.append({'model':model,'horizon':h,'variable':v,'n':len(e),'rmse':float(np.sqrt(np.mean(e**2))),'bias':float(e.mean()),'coverage90':float(np.mean((truth[:,j]>=lo)&(truth[:,j]<=hi))),'mc_replications':2000,'coverage90_first1000':float(np.mean((truth[:,j]>=np.quantile(sims[:1000,:,j],.05,axis=0))&(truth[:,j]<=np.quantile(sims[:1000,:,j],.95,axis=0)))),'coverage90_last1000':float(np.mean((truth[:,j]>=np.quantile(sims[1000:,:,j],.05,axis=0))&(truth[:,j]<=np.quantile(sims[1000:,:,j],.95,axis=0))))})
 (O/'diagnostics_checkpoint.json').write_text(json.dumps({'completed_model':model,'results':results},indent=2));print('completed',model,flush=True)
(O/'diagnostics_model_results.json').write_text(json.dumps({'train_rows':len(tr),'train_countries':tr.code.nunique(),'held_countries':len(test),'seed':20261224,'results':results},indent=2))

rng=np.random.default_rng(240126); comps=[]
for h in [5,10]:
 for variable in range(6):
  for left,right in [('blocks_0','blocks_7'),('persist','blocks_7'),('ridge','blocks_7')]:
   p,t=predictions[left,h];q,_=predictions[right,h];diff=(p[:,variable]-t[:,variable])**2-(q[:,variable]-t[:,variable])**2;bs=np.mean(diff[rng.integers(0,len(diff),size=(5000,len(diff)))],axis=1);comps.append({'horizon':h,'variable':V[variable],'comparison':left+' minus '+right,'mean_mse_difference':float(diff.mean()),'p025_p975':np.quantile(bs,[.025,.975]).tolist(),'n_countries':len(diff)})
summary={'audits':audits,'paired_country_bootstrap':comps,'note':'95% bootstrap intervals on mean squared-error differences resample held-out countries; split is selected once, post hoc and small; not causality or independent confirmation.'}
(O/'diagnostics_results.json').write_text(json.dumps(summary,indent=2)); print('diagnostics saved',flush=True)
