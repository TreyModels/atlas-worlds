"""Forecast national lower-secondary growth using only earlier observations from other countries."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
out=Path(__file__).resolve().parent
d=pd.read_csv('four-tests/03/inputs/source.csv.gz').set_index(['code','year']).sort_index()
assert d.index.is_unique
d=d.where(d>0)
d['entrants']=d.primary_intake*d.primary_age/100
d=np.log(d)
def at(k,j):
    idx=d.index
    look=pd.MultiIndex.from_arrays([idx.get_level_values(0),idx.get_level_values(1)+j])
    return d[k].reindex(look).set_axis(idx)
def predict(a,b,cols):
    x=a[cols]
    mu=x.mean()
    sd=x.std(ddof=0).replace(0,1)
    X=((x-mu)/sd).values
    y=a.y-a.y.mean()
    beta=np.linalg.solve(X.T@X+np.eye(len(cols)),X.T@y)
    return a.y.mean()+((b[cols]-mu)/sd).values@beta
folds={k:i%5 for i,k in enumerate(sorted(d.index.get_level_values(0).unique()))}
predictions=[]
for horizon in [1,3]:
    frame=pd.DataFrame(dict(level=d.lower_roll,roll1=d.lower_roll-at('lower_roll',-1),roll3=d.lower_roll-at('lower_roll',-3),roll5=d.lower_roll-at('lower_roll',-5),age3=d.lower_age-at('lower_age',-3),age5=d.lower_age-at('lower_age',-5),primary3=d.primary_age-at('primary_age',-3),primary5=d.primary_age-at('primary_age',-5),y=at('lower_roll',horizon)-d.lower_roll))
    for gap in [0,1,2]:
        frame['intake'+str(gap)]=at('entrants',-gap)-at('entrants',-gap-3)
        frame['size'+str(gap)]=at('primary_age',-gap)-at('primary_age',-gap-3)
    frame=frame.dropna().reset_index()
    frame['fold']=frame.code.map(folds)
    for (year,fold),test in frame.groupby(['year','fold']):
        train=frame[(frame.year+horizon<year)&(frame.fold!=fold)]
        if train.code.nunique()<30:continue
        assert not set(train.code)&set(test.code)
        assert train.year.max()+horizon<year
        base=['level','roll1','roll3','roll5','age3','age5','primary3','primary5']
        pred=test[['code','year','y']].copy()
        pred['horizon']=horizon
        pred['base']=predict(train,test,base)
        for gap in [0,1,2]:
            g=str(gap)
            pred['demo'+g]=predict(train,test,base+['size'+g])
            pred['added'+g]=predict(train,test,base+['size'+g,'intake'+g])
        predictions.append(pred)
p=pd.concat(predictions,ignore_index=True)
assert not p.duplicated(['code','year','horizon']).any()
p.to_csv(out/'forecasts.csv',index=False)
rows=[]
rng=np.random.default_rng(20261231)
for h,z in p.groupby('horizon'):
    for gap in [0,1,2]:
        for benchmark in ['base','demo'+str(gap)]:
            col='added'+str(gap)
            a=pd.DataFrame(dict(code=z.code,old=(z.y-z[benchmark])**2,new=(z.y-z[col])**2,oldabs=abs(z.y-z[benchmark]),newabs=abs(z.y-z[col])))
            s=a.groupby('code').mean()
            n=len(s)
            diff=s.old-s.new
            pval=2*t.sf(abs(diff.mean()/diff.sem()),n-1)
            draw=rng.integers(n,size=(20000,n))
            bs=100*(1-s.new.values[draw].mean(axis=1)/s.old.values[draw].mean(axis=1))
            lo,hi=np.quantile(bs,[.025,.975])
            rows.append(dict(horizon=h,gap=gap,benchmark=benchmark,systems=n,windows=len(z),better=(diff>0).sum(),improvement=100*(1-s.new.mean()/s.old.mean()),lo=lo,hi=hi,absolute_change=100*(s.newabs.mean()-s.oldabs.mean()),p=pval,first_year=z.year.min(),last_year=z.year.max()))
s=pd.DataFrame(rows)
s['holm']=multipletests(s.p,method='holm')[1]
s.to_csv(out/'scores.csv',index=False)
print(s.round(3).to_string(index=False))
