import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,pandas as pd,json,hashlib
from pathlib import Path
r=Path('/Users/treymenefee/overnight-research-local');p=r/'development-bundle/bundle.py';s=p.read_text().split('prev=d.copy()')[0];g={'__file__':str(p)};exec(compile(s,str(p),'exec'),g);d=g['d'];o=Path(__file__).parent
h=pd.read_csv(r/'historical/expanded_matrix/owid/dtp.csv',usecols=[1,2,3]);h.columns=['code','year','dtp'];d=d.merge(h.dropna().drop_duplicates(['code','year']),on=['code','year'],how='left');d['held']=d.code.map(lambda x:int(hashlib.sha256(x.encode()).hexdigest()[:8],16)%5==0);targets=['fertility','u5mr','sec','mys_female','dtp'];rows=[];log=[]
for target in targets:
 for horizon in [5,10,20]:
  for origin in [2005,2010,2015]:
   # Matching targets, both later anchors, and only target-year GDP/urban as exogenous predictors.
   base=d[['code','year','held','gdppc_log','urban',target]].rename(columns={target:'y'});future=base[['code','year','y']].copy();future.year-=horizon;future=future.rename(columns={'y':'anchor'});later=base[['code','year','y']].copy();later.year-=horizon+5;later=later.rename(columns={'y':'anchor2'});a=base.merge(future,on=['code','year']).merge(later,on=['code','year']).dropna();train=a[(~a.held)&(a.year<=2000)&(a.year+horizon+5<=origin)];test=a[(a.held)&(a.year==origin-horizon)];
   if len(train)<30 or len(test)<5:log.append({'target':target,'horizon':horizon,'origin':origin,'train':len(train),'test':len(test),'status':'insufficient'});continue
   log.append({'target':target,'horizon':horizon,'origin':origin,'train':len(train),'test':len(test),'status':'complete'});pred={'constant':test.anchor.to_numpy()};raw=test.anchor+(test.anchor-test.anchor2)*horizon/5;lower=0;upper=100 if target=='dtp' else np.inf;pred['bounded_trend']=np.clip(raw,lower,upper)
   X=np.column_stack([np.ones(len(train)),train[['anchor','gdppc_log','urban']].to_numpy()]);T=np.column_stack([np.ones(len(test)),test[['anchor','gdppc_log','urban']].to_numpy()]);b=np.linalg.lstsq(X,train.y,rcond=None)[0];pred['pooled_regression']=np.clip(T@b,lower,upper);res=train.y.to_numpy()-X@b;lo,hi=np.quantile(res,[.05,.95]);truth=test.y.to_numpy()
   for m,predv in pred.items():
    for i,(c,yhat,y) in enumerate(zip(test.code,predv,truth)):rows.append({'target':target,'horizon':horizon,'origin':origin,'model':m,'code':c,'actual':float(y),'prediction':float(yhat),'error':float(yhat-y),'covered90':bool(yhat+lo<=y<=yhat+hi) if m=='pooled_regression' else None})
results=pd.DataFrame(rows);results.to_csv(o/'cell_errors.csv',index=False);summary=[]
for k,z in results.groupby(['target','horizon','model']):summary.append(dict(zip(['target','horizon','model'],k))|{'n':len(z),'countries':int(z.code.nunique()),'mae':float(z.error.abs().mean()),'bias':float(z.error.mean()),'coverage90':float(z.covered90.mean()) if k[2]=='pooled_regression' else None})
(o/'results.json').write_text(json.dumps({'folds':log,'summary':summary},indent=2,default=int));print(json.dumps({'folds':log,'summary':summary},indent=2,default=int))
