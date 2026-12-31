"""Country-held-out forecasts on identical survey pairs."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
out=Path(__file__).resolve().parent
x=pd.read_csv(out/'pairs.csv.gz',low_memory=False).query("edition=='nov' and usable")
models={
    'initial':['reported0','year0','gap'],
    'benchmark':['reported0','year0','gap','net0','gross0'],
    'net':['reported0','year0','gap','net0','gross0','dnet'],
    'gross':['reported0','year0','gap','net0','gross0','dgross'],
    'both':['reported0','year0','gap','net0','gross0','dnet','dgross'],
    'persistence':[]
}
def fit(g,strict):
    data=g.reset_index(drop=True).copy()
    obs=data.change.to_numpy()
    data['year0']-=2010
    x=np.column_stack([np.ones(len(data)),data[models['both']].to_numpy()])
    lookup={v:i for i,v in enumerate(['intercept']+models['both'])}
    preds=[]
    for country in data.code.unique():
        for date in data.loc[data.code.eq(country),'last_exposure1'].unique() if strict else [2030]:
            train=data.code.ne(country)&data.year1.le(date)
            test=data.code.eq(country)&(data.last_exposure1.eq(date) if strict else True)
            if data[train].code.nunique()<15:continue
            w=(1/data.loc[train].groupby('code').year1.transform('size')).to_numpy()**.5
            v=data.loc[test,['code','stage','year1','change','id']].copy()
            for k,terms in models.items():
                if not terms:
                    v[k]=0
                    continue
                cols=[0]+[lookup[a] for a in terms]
                X=x[:,cols]
                b=np.linalg.lstsq(X[train]*w[:,None],obs[train]*w,rcond=None)[0]
                v[k]=X[test]@b
            preds.append(v)
    return pd.concat(preds,ignore_index=True) if preds else pd.DataFrame()
def score(z,sample,stage,strict):
    loss=z[list(models)].sub(z.change,axis=0)
    m=loss.pow(2).groupby(z.code).mean()
    a=loss.abs().groupby(z.code).mean()
    r=[]
    for key in models:
        n=len(m)
        diff=m.benchmark-m[key]
        margin=t.ppf(.975,n-1)*diff.sem()
        r.append(dict(sample=sample,stage=stage,strict=strict,model=key,n=n,windows=len(z),rmse=np.sqrt(m[key].mean()),mae=a[key].mean(),mse_gain=diff.mean(),gain_pct=100*diff.mean()/m.benchmark.mean(),lo=diff.mean()-margin,hi=diff.mean()+margin,wins=(diff>0).sum()))
    return r
rows=[]
cases=[]
for name,q in [('reported',x[x.source=='reported']),('WIDE',x[x.source=='WIDE']),('modelled',x[x.source=='modelled all']),('reported joint dates',x[(x.source=='reported')&x.joint]),('reported same programme',x[(x.source=='reported')&x.same_program]),('reported non-EU-LFS',x[(x.source=='reported')&(x.program0!='EU-LFS')])]:
    for stage,g in q.groupby('stage'):
        for strict in [False,True]:
            z=fit(g,strict)
            if len(z)==0:continue
            rows.extend(score(z,name,stage,strict))
            cases.append(z.assign(sample=name,strict=strict))
pd.concat(cases,ignore_index=True).to_csv(out/'predictions.csv',index=False)
r=pd.DataFrame(rows)
r.to_csv(out/'forecast.csv',index=False)
print(r.query("sample=='reported' and model in ['benchmark','net','gross','both']").round(2).to_string(index=False))
