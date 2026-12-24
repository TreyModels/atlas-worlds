"""Matched country-disjoint forward-time forecasts using national aggregates."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd
D=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data'
O=Path(__file__).resolve().parent
variables=['sec','emp_agri','wage_emp','gdppc_log','urban']
meta=json.loads((D/'meta.json').read_text())
countries={k:v['region'] for k,v in meta.items() if v['region']!='Aggregates'}
parts=[]
for name in variables:
    df=pd.DataFrame(json.loads((D/(name+'.json')).read_text()),columns=['code','year',name])
    assert not df.duplicated(['code','year']).any(),name
    if name=='gdppc_log':df[name]=np.log(df[name].where(df[name]>0))
    parts.append(df.set_index(['code','year']))
panel=pd.concat(parts,axis=1).reset_index()
panel=panel[panel.code.isin(countries)&panel.year.between(1960,2020)&(panel.year%5==0)].copy()
panel['region']=panel.code.map(countries)
old=panel[['code','year']+variables].copy();old.year+=5
old=old.rename(columns={v:v+'_prev' for v in variables})
future=panel[['code','year','sec','emp_agri','wage_emp']].copy();future.year-=5
future=future.rename(columns={v:v+'_next' for v in ['sec','emp_agri','wage_emp']})
df=panel.merge(old,on=['code','year']).merge(future,on=['code','year'])
required=variables+[v+'_prev' for v in variables]+[v+'_next' for v in ['sec','emp_agri','wage_emp']]
df=df.dropna(subset=required).copy()
for v in variables:df[v+'_change']=df[v]-df[v+'_prev']
df['fold']=df.code.map(lambda c:int(hashlib.sha256(c.encode()).hexdigest()[:8],16)%5)
def ridge(train,test,features,target):
    x=train[features].to_numpy();z=test[features].to_numpy()
    mean=x.mean(axis=0);sd=x.std(axis=0);sd[sd==0]=1
    x=np.column_stack([np.ones(len(x)),(x-mean)/sd]);z=np.column_stack([np.ones(len(z)),(z-mean)/sd])
    penalty=np.eye(x.shape[1]);penalty[0,0]=0
    return z@np.linalg.solve(x.T@x+penalty,x.T@train[target+'_next'].to_numpy())
records=[];folds=[]
for origin in [2000,2005,2010,2015]:
    for fold in range(5):
        train=df[(df.year+5<=origin)&(df.fold!=fold)]
        test=df[(df.year==origin)&(df.fold==fold)]
        folds.append({'origin':origin,'fold':fold,'train_rows':len(train),'test_rows':len(test),'train_countries':int(train.code.nunique()),'test_countries':int(test.code.nunique())})
        if len(train)<30 or len(test)==0:continue
        for target,other in [('sec','emp_agri'),('emp_agri','sec'),('wage_emp','sec')]:
            base=[target,target+'_change'];extra=base+[other,other+'_change']
            predictions={'persistence':test[target].to_numpy(),'drift':2*test[target].to_numpy()-test[target+'_prev'].to_numpy(),'own':ridge(train,test,base,target),'augmented':ridge(train,test,extra,target)}
            for name,p in predictions.items():
                for row,yhat in zip(test.itertuples(),p):
                    records.append({'country':row.code,'region':row.region,'origin':origin,'target':target,'model':name,'error':float(yhat-getattr(row,target+'_next'))})
errors=pd.DataFrame(records);errors.to_csv(O/'errors.csv',index=False)
rng=np.random.default_rng(20261224);results=[]
for target,g in errors.groupby('target'):
    e=g.pivot(index=['country','origin','region'],columns='model',values='error')
    by=(e**2).groupby(level='country').mean();gain=(by.own-by.augmented).to_numpy();n=len(gain)
    draws=rng.integers(0,n,size=(5000,n));boot=gain[draws].mean(axis=1)
    results.append({'target':target,'rows':len(e),'countries':n,'equal_country_rmse':{v:float(np.sqrt(by[v].mean())) for v in by.columns},'equal_country_mse_gain':float(gain.mean()),'country_bootstrap_95':np.quantile(boot,[.025,.975]).tolist()})
payload={'results':results,'folds':folds,'seed':20261224,'input_sha256':{v:hashlib.sha256((D/(v+'.json')).read_bytes()).hexdigest() for v in variables}}
(O/'results.json').write_text(json.dumps(payload,indent=2)+'\n')
print(json.dumps(results,indent=2))
