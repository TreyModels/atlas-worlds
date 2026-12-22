"""Validate and summarize common-seed regional runs."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

out=Path(__file__).resolve().parent
d=pd.read_csv(out/'regional.csv')
p=pd.read_csv(out/'polities.csv')
keys=['region','seed','arm','elapsed']
assert not d.duplicated(keys).any()
assert not p.duplicated(keys+['polity']).any()
assert (d.groupby(['region','arm','elapsed']).seed.apply(lambda s:set(s)==set(range(1,25)))).all()
audit=p.groupby(keys).agg(n=('polity','size'),km=('area_km2','sum'),largest=('area_km2','max'),people_sum=('people','sum'),tax=('revenue','sum')).join(d.set_index(keys))
assert (audit.n==audit.states).all()
for x,y in [('km','assigned_km2'),('largest','largest_km2'),('people_sum','governed_population'),('tax','revenue')]:
    assert ((audit[x]-audit[y]).abs()<=audit.n*.51+1+1e-7*audit[y].abs()).all(),(x,y)
metrics=['states','largest_km2','population','governed_population','revenue','largest_people','largest_revenue']
d.groupby(['region','arm','elapsed'])[metrics].median().to_csv(out/'medians.csv')
rows=[]
for region,z in d[d.elapsed==2000].groupby('region'):
    for metric in metrics:
        w=z.pivot(index='seed',columns='arm',values=metric)
        for arm in w.columns.drop('area'):
            change=w[arm]-w.area
            sample=np.random.default_rng(101).integers(len(change),size=(10000,len(change)))
            low,high=np.quantile(change.to_numpy()[sample].mean(axis=1),[.025,.975])
            rows.append(dict(mean_change_lo=low,mean_change_hi=high,region=region,metric=metric,arm=arm,baseline_median=w.area.median(),median=w[arm].median(),median_difference=change.median(),mean_difference=change.mean(),higher=(change>0).sum(),lower=(change<0).sum(),equal=(change==0).sum()))
effects=pd.DataFrame(rows)
effects.to_csv(out/'paired-endpoints.csv',index=False)
prior=pd.read_csv(out.parent/'trajectories.csv').query('elapsed==2000').set_index(['region','seed'])
base=d.query('arm=="area" and elapsed==2000').set_index(['region','seed'])
(base[['states','largest_km2']]-prior[['states','largest_km2']]).to_csv(out/'prior-baseline-differences.csv')
fig,axes=plt.subplots(2,2,figsize=(11,7),sharex=True,layout='constrained')
for j,(region,g) in enumerate(d.groupby('region')):
    for i,(metric,title,factor) in enumerate([('largest_km2','Largest polity (million km²)',1e6),('states','Number of polities',1)]):
        ax=axes[i,j]
        for arm,color in [('area','#777777'),('economy','#177c72')]:
            q=g[g.arm==arm].groupby('elapsed')[metric].quantile([.1,.5,.9]).unstack()/factor
            ax.fill_between(q.index,q[.1],q[.9],color=color,alpha=.15)
            ax.plot(q.index,q[.5],color=color,label=arm)
        ax.set_ylabel(title);ax.set_title(region);ax.grid(alpha=.2)
        ax.set_xticks([0,299,799,1299,1799,2000],['300 BCE','1 BCE','500','1000','1500','1701'])
axes[0,0].legend()
fig.suptitle('Area and economy runs · median and middle 80% of 24 seeds')
fig.savefig(out/'paired-histories.png',dpi=170)
print(effects.query('arm=="economy" and metric in ["largest_km2","states"]').to_string(index=False))
