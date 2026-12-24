import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np,pandas as pd,json,hashlib
from pathlib import Path
P=Path('/Users/treymenefee/overnight-research-local/development-bundle/bundle.py');src=P.read_text();src=src[:src.index('prev=d.copy()')];g={"__file__":str(P)};exec(compile(src,str(P),'exec'),g);d=g['d'];O=Path(__file__).parent
V=['mys_female','fertility','u5mr','sec','gdppc_log','wage_emp'];old=d[['code','year']+V].copy();old.year+=5;old=old.rename(columns={v:v+'_0' for v in V});a=d.merge(old,on=['code','year']);a=a[['code','region','year']+V+[v+'_0' for v in V]].dropna();a['test_country']=a.code.map(lambda x:int(hashlib.sha256(x.encode()).hexdigest()[:8],16)%5==0)
records=[];folds=[]
for origin in [1995,2005,2015]:
 for mode in ['future','new_country_future']:
  tr=a[(a.year<=origin)&(~a.test_country if mode=='new_country_future' else True)];te=a[(a.year==origin+5)&(a.test_country if mode=='new_country_future' else True)]
  if len(tr)<30 or len(te)<5:folds.append({'origin':origin,'mode':mode,'train':len(tr),'test':len(te),'status':'insufficient'});continue
  x=tr[[v+'_0' for v in V]].to_numpy();t=te[[v+'_0' for v in V]].to_numpy();y=tr[V].to_numpy();means=x.mean(0);scale=x.std(0);scale[scale==0]=1;xt=(x-means)/scale;tt=(t-means)/scale
  forecasts={'persistence':t}
  for ab in ['joint']+V:
   ids=[j for j,v in enumerate(V) if ab=='joint' or v!=ab];X=np.column_stack([np.ones(len(x)),xt[:,ids]]);T=np.column_stack([np.ones(len(t)),tt[:,ids]]);reg=np.eye(X.shape[1])*1.;reg[0,0]=0;coef=np.linalg.solve(X.T@X+reg,X.T@y);forecasts[ab]=T@coef
  truth=te[V].to_numpy()
  for j,row in enumerate(te.itertuples()):
   stage='massification' if 15<=getattr(row,'sec_0')<50 else 'higher' if getattr(row,'sec_0')>=50 else 'pre_massification'
   for model,p in forecasts.items():
    for k,var in enumerate(V):records.append({'origin':origin,'mode':mode,'country':row.code,'stage':stage,'variable':var,'model':model,'error':float(p[j,k]-truth[j,k])})
  folds.append({'origin':origin,'mode':mode,'train':len(tr),'test':len(te),'train_countries':tr.code.nunique(),'test_countries':te.code.nunique(),'status':'complete'})
r=pd.DataFrame(records);r.to_csv(O/'errors.csv',index=False);summary=[]
for keys,z in r.groupby(['mode','variable','model','stage'],sort=True):summary.append(dict(zip(['mode','variable','model','stage'],keys))|{'n':len(z),'countries':int(z.country.nunique()),'rmse':float(np.sqrt((z.error**2).mean())),'bias':float(z.error.mean())})
(O/'results.json').write_text(json.dumps({'variables':V,'complete_rows':len(a),'folds':folds,'summary':summary},indent=2));print(json.dumps({'complete_rows':len(a),'folds':folds},indent=2))
