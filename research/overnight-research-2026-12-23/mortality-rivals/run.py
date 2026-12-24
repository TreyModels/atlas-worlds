import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,pandas as pd,json,hashlib
from pathlib import Path
P=Path('/Users/treymenefee/overnight-research-local/development-bundle/bundle.py');s=P.read_text().split('prev=d.copy()')[0];g={'__file__':str(P)};exec(compile(s,str(P),'exec'),g);d=g['d'];O=Path(__file__).parent
V=['u5mr','mys_female','gdppc_log','urban','electricity','fertility'];old=d[['code','year']+V].copy();old.year+=5;old=old.rename(columns={v:v+'_0' for v in V});a=d.merge(old,on=['code','year']).dropna(subset=['u5mr']+[v+'_0' for v in V]);a=a[(a.u5mr>=0)&(a.u5mr_0>=0)];a['held']=a.code.map(lambda c:int(hashlib.sha256(c.encode()).hexdigest()[:8],16)%5==0);results=[];rows=[];folds=[];rng=np.random.default_rng(24680)
# Frozen rival models: autoregression, economic, education-demographic, combined. Training-only standardization, ridge fixed 1.
models={'autoregression':['u5mr'],'economic':['u5mr','gdppc_log','urban','electricity'],'education_demographic':['u5mr','mys_female','fertility'],'combined':V}
for origin in [2000,2010,2015]:
 for mode in ['future','held_country']:
  tr=a[(a.year<=origin)&(~a.held if mode=='held_country' else True)];te=a[(a.year==origin+5)&(a.held if mode=='held_country' else True)]
  if len(tr)<30 or len(te)<5:folds.append({'origin':origin,'mode':mode,'train':len(tr),'test':len(te),'status':'insufficient'});continue
  folds.append({'origin':origin,'mode':mode,'train':len(tr),'test':len(te),'countries':int(te.code.nunique()),'status':'complete'});truth=te.u5mr.to_numpy();preds={'persistence':te.u5mr_0.to_numpy()};cover={}
  for name,cols in models.items():
   cols=[v+'_0' for v in cols];X=tr[cols].to_numpy();T=te[cols].to_numpy();mu=X.mean(0);sd=X.std(0);sd[sd==0]=1;X=np.column_stack([np.ones(len(X)),(X-mu)/sd]);T=np.column_stack([np.ones(len(T)),(T-mu)/sd]);Y=np.log1p(tr.u5mr.to_numpy());pen=np.eye(X.shape[1]);pen[0,0]=0;b=np.linalg.solve(X.T@X+pen,X.T@Y);res=Y-X@b;preds[name]=np.maximum(np.expm1(T@b),0);sample=rng.choice(res,size=(2000,len(te)),replace=True);sim=np.maximum(np.expm1(np.clip(T@b+sample,-10,10)),0);lo,hi=np.quantile(sim,[.05,.95],axis=0);cover[name]=float(((truth>=lo)&(truth<=hi)).mean())
  for name,p in preds.items():
   err=p-truth;results.append({'origin':origin,'mode':mode,'model':name,'n':len(err),'rmse':float(np.sqrt(np.mean(err**2))),'bias':float(err.mean()),'coverage90':cover.get(name)});
   for c,e in zip(te.code,err):rows.append({'origin':origin,'mode':mode,'model':name,'code':c,'error':float(e)})
(O/'results.json').write_text(json.dumps({'variables':V,'folds':folds,'results':results,'mc_draws':2000},indent=2));pd.DataFrame(rows).to_csv(O/'errors.csv',index=False);print(json.dumps({'folds':folds,'results':results},indent=2))
