import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import pandas as pd,numpy as np,json,hashlib
from pathlib import Path
root=Path('/Users/treymenefee/overnight-research-local');p=root/'development-bundle/bundle.py';s=p.read_text().split('prev=d.copy()')[0];g={'__file__':str(p)};exec(compile(s,str(p),'exec'),g);d=g['d'];o=Path(__file__).parent
V=['sec','wage_emp','emp_agri','gdppc_log','urban'];lag=d[['code','year']+V].copy();lag.year+=5;lag=lag.rename(columns={v:v+'_0' for v in V});a=d.merge(lag,on=['code','year']).dropna(subset=V+[v+'_0' for v in V]);a['held']=a.code.map(lambda c:int(hashlib.sha256(c.encode()).hexdigest()[:8],16)%5==0);records=[];folds=[]
for origin in [2005,2010,2015]:
 tr=a[(a.year<=origin)&~a.held];te=a[(a.year==origin+5)&a.held];folds.append({'origin':origin,'train_rows':len(tr),'test_rows':len(te),'train_countries':int(tr.code.nunique()),'test_countries':int(te.code.nunique())})
 if len(tr)<30 or len(te)<5:continue
 for target in V:
  own=[target];others=['wage_emp','emp_agri','gdppc_log','urban'] if target=='sec' else ['sec'];cols=own+others;pred={'persistence':te[target+'_0'].to_numpy()}
  for name,vs in [('own',own),('augmented',cols)]:
   C=[v+'_0' for v in vs];X=tr[C].to_numpy();T=te[C].to_numpy();mu=X.mean(0);sd=X.std(0);sd[sd==0]=1;X=np.column_stack([np.ones(len(X)),(X-mu)/sd]);T=np.column_stack([np.ones(len(T)),(T-mu)/sd]);P=np.eye(X.shape[1]);P[0,0]=0;b=np.linalg.solve(X.T@X+P,X.T@tr[target].to_numpy());pred[name]=T@b
  for model,yhat in pred.items():
   for code,actual,prediction in zip(te.code,te[target],yhat):records.append({'origin':origin,'country':code,'target':target,'model':model,'error':float(prediction-actual)})
e=pd.DataFrame(records);e.to_csv(o/'errors.csv',index=False);out=[];rng=np.random.default_rng(65431)
for target,z in e.groupby('target'):
 w=z.pivot_table(index=['country','origin'],columns='model',values='error');countries=w.index.get_level_values('country').unique();by=w.assign(gain=w.own**2-w.augmented**2).groupby(level='country').gain.mean();boot=np.mean(by.to_numpy()[rng.integers(0,len(by),(5000,len(by)))],axis=1);out.append({'target':target,'rows':len(w),'countries':len(countries),'rmse':{k:float(np.sqrt((w[k]**2).mean())) for k in ['persistence','own','augmented']},'bias':{k:float(w[k].mean()) for k in ['persistence','own','augmented']},'equal_country_mean_mse_gain_own_minus_augmented':float(by.mean()),'country_bootstrap_95':np.quantile(boot,[.025,.975]).tolist()})
(o/'results.json').write_text(json.dumps({'folds':folds,'results':out,'seed':65431},indent=2));print(json.dumps({'folds':folds,'results':out},indent=2))
