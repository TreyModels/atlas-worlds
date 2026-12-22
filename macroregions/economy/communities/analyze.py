from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
out=Path(__file__).resolve().parent
d=pd.concat(pd.read_csv(p) for p in sorted(out.glob('regional-*.csv')))
key=['region','seed','elapsed']
assert len(d)==2*24*401*5 and not d.duplicated(key+['arm']).any()
assert ((d.tribute_km2+d.trade_km2)<=d.inhabited_local_km2+.01).all()
old=pd.read_csv(out.parent/'regional.csv').query("arm=='economy'").set_index(key).sort_index()
new=d.query("arm=='baseline'").set_index(key).sort_index()
assert old.index.equals(new.index)
for m in old.columns.drop('arm'):
    np.testing.assert_allclose(new[m],old[m],rtol=1e-12,atol=1e-8)
metrics=['states','largest_km2','longest_million_km2_spell','inhabited_local_km2','tribute_km2','trade_km2']
end=d[d.elapsed==2000]
summary=end.groupby(['region','arm'])[metrics].median()
summary.to_csv(out/'endpoint-medians.csv')
rows=[]
for (reg,metric),g in end.melt(id_vars=['region','arm','seed'],value_vars=metrics).groupby(['region','variable']):
    table=g.pivot(index='seed',columns='arm',values='value')
    for arm in ('local','resist','easier','harder'):
        delta=table[arm]-table.baseline
        lo,hi=np.percentile(np.random.default_rng(87).choice(delta,(10000,24)).mean(axis=1),[2.5,97.5])
        rows.append([reg,metric,arm,delta.mean(),lo,hi,sum(delta>0),sum(delta<0),sum(delta==0)])
paired=pd.DataFrame(rows,columns=['region','metric','arm','mean_difference','lower','upper','higher','lower_count','ties'])
paired.to_csv(out/'paired.csv',index=False)
print(summary.round().to_string());print(paired.query('arm=="local"').round().to_string(index=False))
fig,axes=plt.subplots(3,2,figsize=(11,9),sharex=True,layout='constrained')
for j,(region,g) in enumerate(d.groupby('region')):
    for i,(metric,label,scale) in enumerate([(metrics[0],'States',1),(metrics[1],'Largest state (million km²)',1e6),(metrics[3],'Locally governed land (million km²)',1e6)]):
        ax=axes[i,j]
        for arm,color,title in [('baseline','#767676','Earlier rule'),('local','#007f73','Local control and agreements')]:
            z=g[g.arm==arm].groupby('elapsed')[metric].quantile([.1,.5,.9]).unstack()/scale
            ax.fill_between(z.index,z[.1],z[.9],color=color,alpha=.14);ax.plot(z.index,z[.5],label=title,color=color)
        if i==0:ax.set_title(region)
        ax.set_ylabel(label if i!=2 else 'Inhabited land outside states (million km²)')
        ax.set_xticks([0,299,799,1299,1799,2000],['300 BCE','1 BCE','500','1000','1500','1701'])
axes[0,0].legend(fontsize=8)
fig.suptitle('Local control over 2,000 years · median and middle 80% of 24 histories')
fig.savefig(out/'histories.png',dpi=155)
