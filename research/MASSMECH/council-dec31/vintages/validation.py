"""Empirical checks using observed 3-year changes and held-out systems."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
from scipy.special import expit
from scipy.optimize import minimize
out=Path(__file__).resolve().parent
panel=pd.read_csv(out.parent/'joint/panel.csv.gz').query("stage=='upper'").sort_values(['edition','code','year'])
base=pd.read_csv(out/'windows.csv.gz').query("stage=='upper'")
rows=[]
predictions=[]
def empirical(g):
    g=g.copy()
    a=g.groupby('code')
    g['lag']=g.gross-a.gross.shift(3)
    g['older']=a.gross.shift(3)-a.gross.shift(6)
    g['age_lag']=100*np.log(g.age/a.age.shift(3))
    g['age_growth']=100*np.log(a.age.shift(-3)/g.age)
    g['y']=(a.roll.shift(-3)>g.roll).astype(float)
    g['gross_change']=a.gross.shift(-3)-g.gross
    g['stable']=True
    for k in range(-3,4):
        for col in ['entry','duration']:
            g['stable'] &= a[col].shift(-k)==g[col]
    g=g[g.stable & g.year.between(2001,2019)].dropna(subset=['gross','lag','age_growth','gross_change','age_lag'])
    return g.merge(base[['edition','code','t','status','support']],left_on=['edition','code','year'],right_on=['edition','code','t'],how='left',validate='1:1')
def design(g,extra,forecast):
    x=pd.DataFrame({'intercept':1.,'gross':g.gross/100,'lag':g.lag.clip(-20,20)/10,'income':np.log(g.income).fillna(9)-9})
    for k in [50,80,100]:
        x[f'hinge{k}']=(g.gross-k).clip(lower=0)/100
    x['age']=(g.age_lag if forecast else g.age_growth).clip(-25,25)/10
    if extra:x['older']=g.older.clip(-20,20)/10
    return x.to_numpy()
def train(x,y,w):
    penalty=np.ones(x.shape[1])
    penalty[0]=0
    def fit(b):
        eta=x@b
        loss=np.sum(w*(np.logaddexp(0,eta)-y*eta))+.25*np.sum(penalty*b*b)
        grad=x.T@(w*(expit(eta)-y))+.5*penalty*b
        return loss,grad
    result=minimize(fit,np.zeros(x.shape[1]),jac=True,method='BFGS',tol=1e-7)
    assert np.linalg.norm(result.jac)<1e-4
    return result.x
for edition,g in panel.groupby('edition'):
    data=empirical(g)
    for cutoff,extra,mode in [(2006,False,'early'),(2014,True,'late'),(0,True,'full')]:
        for forecast in [False,True]:
            f=data.copy()
            if extra:f=f[f.support==True]
            f=f.reset_index(drop=True)
            x=design(f,extra,forecast)
            y=f.y.to_numpy()
            pre=f.year.le(cutoff-3) if cutoff else f.year.le(2019)
            pre &= f.status.ne('pause')
            test=f.support.eq(True)&f.status.isin(['pause','rise'])
            if cutoff:test &= f.year.ge(max(cutoff+1,2012))
            results=[]
            for code in f.loc[test,'code'].unique():
                a=pre&f.code.ne(code)
                b=test&f.code.eq(code)
                w=1/f.loc[a].groupby('code').year.transform('size').to_numpy()
                fit=train(x[a],y[a],w)
                results.append(f.loc[b,['code','year','status','y','gross','lag','age_growth']].assign(pred=expit(x[b]@fit)))
            r=pd.concat(results,ignore_index=True)
            r['residual']=100*(r.y-r.pred)
            r['scenario']='past age' if forecast else 'future age'
            r['method']=mode
            r['edition']=edition
            predictions.append(r)
            for key,z in r.groupby('status'):
                v=z.groupby('code')[['y','pred','residual']].mean()
                ci=t.ppf(.975,len(v)-1)*v.residual.sem()
                rows.append(dict(edition=edition,mode=mode,scenario=r.scenario.iloc[0],group=key,training_n=int(pre.sum()),training_systems=f.loc[pre,'code'].nunique(),systems=len(v),windows=len(z),observed=100*v.y.mean(),predicted=100*v.pred.mean(),excess=v.residual.mean(),lo=v.residual.mean()-ci,hi=v.residual.mean()+ci))
pd.concat(predictions,ignore_index=True).to_csv(out/'validation_cases.csv',index=False)
p=pd.DataFrame(rows)
p.to_csv(out/'validation.csv',index=False)
print(p.query("edition=='nov'").round(2).to_string(index=False))
# Respect the same support and calendar balance as the simulation when contrasting pauses and rises.
def weights(g):
    x=g.copy()
    x['weight']=1/x.groupby('code').year.transform('size')/x.code.nunique()
    return x
contrast=[]
for (edition,mode,scenario),z in pd.concat(predictions).groupby(['edition','method','scenario']):
    d=weights(z[z.status=='pause'])
    c=weights(z[z.status=='rise'])
    counts=d.groupby('year').weight.sum()
    c['weight']*=c.year.map(counts)/c.groupby('year').weight.transform('sum')
    assert np.allclose(d.groupby('year').weight.sum(),c.groupby('year').weight.sum())
    def average(v,k):return 100*np.dot(v.weight,v[k])
    record=dict(edition=edition,mode=mode,scenario=scenario)
    for key in ['y','pred']:
        record['pause_'+key]=average(d,key)
        record['rise_'+key]=average(c,key)
        record['gap_'+key]=record['pause_'+key]-record['rise_'+key]
    record['excess_gap']=record['gap_y']-record['gap_pred']
    for name,v in [('pause',d),('rise',c)]:
        record[name+'_brier']=np.dot(v.weight,(v.y-v.pred)**2)
    q=pd.concat([d,c.assign(weight=-c.weight)])
    total=q.weight.abs().sum()
    score=q.weight*(q.residual-np.sign(q.weight)*record['excess_gap']/total)
    grouped=score.groupby(q.code).sum()
    n=len(grouped)
    se=np.sqrt(np.sum(grouped**2)*n/(n-1))
    margin=t.ppf(.975,n-1)*se
    record['lo']=record['excess_gap']-margin
    record['hi']=record['excess_gap']+margin
    contrast.append(record)
cx=pd.DataFrame(contrast)
cx.to_csv(out/'validation_contrasts.csv',index=False)
print(cx.query("edition=='nov'")[['mode','scenario','gap_y','gap_pred','excess_gap','lo','hi']].round(2).to_string(index=False))
