"""Execute forecast-rule.md on archived inputs. Single-thread CPU job."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
import json
import numpy as np
import pandas as pd

here=Path(__file__).resolve().parent
archive=here.parents[1]/'overnight-research-2026-12-23/mass-schooling-figures/outcome-matrix'
stock=pd.read_csv(archive/'rank-entry/stocks.csv').pivot(index=['code','year'],columns='stage',values='pct')
worker=pd.read_csv(archive/'productivity/productivity.csv.gz').set_index(['code','year']).productivity
worker=np.log(worker[worker>0]).rename('worker')
pop_file=Path.home()/'overnight-research-local/eci-correlates/SP.POP.TOTL.json'
systems=sorted(set(stock.index.get_level_values(0)) & set(worker.index.get_level_values(0)))
pop=pd.DataFrame([(x['countryiso3code'],int(x['date']),np.log(x['value'])) for x in json.loads(pop_file.read_bytes())[1] if x['countryiso3code'] in systems and x['value'] and x['value']>0],columns=['code','year','pop']).set_index(['code','year'])
panel=stock.join(worker).join(pop).reset_index()
folds={c:i%5 for i,c in enumerate(systems)}
def predict(train,test,cols,out):
    x=train[cols].to_numpy()
    mean=x.mean(0);sd=x.std(0);sd[sd==0]=1
    x=(x-mean)/sd
    y=train[out].to_numpy()
    beta=np.linalg.solve(x.T@x+np.eye(len(cols)),x.T@(y-y.mean()))
    return y.mean()+((test[cols].to_numpy()-mean)/sd)@beta
cases=[];log=[];summary=[]
for stage in stock.columns:
    cur=panel[['code','year','pop','worker',stage]].copy()
    past=cur.assign(year=cur.year+5)
    cur=cur.merge(past,on=['code','year'],suffixes=('','_past'))
    for key in ['pop','worker',stage]:cur['d_'+key]=cur[key]-cur[key+'_past']
    for h in [5,10]:
        future=panel[['code','year','worker',stage]].assign(year=panel.year-h)
        g=cur.merge(future,on=['code','year'],suffixes=('','_future')).dropna().copy()
        g['fold']=g.code.map(folds)
        for key in ['worker',stage]:g['y_'+key]=g[key+'_future']-g[key]
        for y,x in [('worker',stage),(stage,'worker')]:
            result=[]
            for t in sorted(g.year.unique()):
                for fold in range(5):
                    train=g[(g.year+h<=t)&(g.fold!=fold)]
                    test=g[(g.year==t)&(g.fold==fold)].copy()
                    valid=train.code.nunique()>=30 and train.year.nunique()>=2 and len(test)>0
                    log.append([stage,h,y,t,fold,train.code.nunique(),train.year.nunique(),len(test),valid])
                    if not valid:continue
                    cols=[y,'d_'+y,'d_pop'];out='y_'+y
                    for name,pr in [('base',predict(train,test,cols,out)),('aug',predict(train,test,cols+[x,'d_'+x],out)),('persistence',0.),('drift',test['d_'+y]*h/5)]:
                        test[name]=(test[out]-pr)**2
                    test['actual_change']=test[out]
                    result.append(test[['code','year','fold','actual_change','base','aug','persistence','drift']])
            record=dict(stage=stage,h=h,target=y,systems=0,windows=0)
            if result:
                a=pd.concat(result);cases.append(a.assign(stage=stage,h=h,target=y))
                loss=a.groupby('code')[['base','aug','persistence','drift']].mean()
                record.update(systems=len(loss),windows=len(a),origins=a.year.nunique())
                if len(loss)>=10:
                    delta=(loss.base-loss.aug).to_numpy()
                    rs=np.random.default_rng(1027).choice(delta,(2000,len(delta))).mean(axis=1)
                    record.update({k+'_rmse':np.sqrt(loss[k].mean()) for k in loss})
                    record.update(paired_mse_gain=delta.mean(),lo=np.quantile(rs,.025),hi=np.quantile(rs,.975),countries_improved=int((delta>0).sum()),countries_worse=int((delta<0).sum()))
            summary.append(record)
pd.DataFrame(summary).to_csv(here/'forecast_summary.csv',index=False)
pd.concat(cases).to_csv(here/'forecast_cases.csv',index=False)
pd.DataFrame(log,columns=['stage','h','target','origin','fold','train_systems','train_origins','test_rows','eligible']).to_csv(here/'forecast_support.csv',index=False)
