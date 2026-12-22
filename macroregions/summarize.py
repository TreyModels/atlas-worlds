from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
out=Path(__file__).resolve().parent
d=pd.read_csv(out/'trajectories.csv')
p=pd.read_csv(out/'polities.csv')
assert len(d)==2*24*401 and not d.duplicated(['region','seed','elapsed']).any()
keys=['region','seed','elapsed']
audit=p.groupby(keys).agg(n=('polity','count'),largest=('inside_km2','max'),total=('inside_km2','sum')).join(d.set_index(keys))
assert (audit.n==audit.states).all() and (audit.largest==audit.largest_km2).all()
assert ((audit.total-audit.assigned_km2).abs()<=audit.n/2+1).all()
q=d.groupby(['region','elapsed'])[['states','largest_km2']].quantile([.1,.5,.9]).unstack()
q.to_csv(out/'ensemble.csv')
fig,axes=plt.subplots(2,1,figsize=(10,6.5),sharex=True,layout='constrained')
for (r,t),color in zip(q.groupby(level=0),['#a54b30','#245e88']):
    x=t.index.get_level_values('elapsed')
    for ax,k,scale in zip(axes,['states','largest_km2'],[1,1e6]):
        ax.fill_between(x,t[k,.1]/scale,t[k,.9]/scale,color=color,alpha=.17,lw=0)
        ax.plot(x,t[k,.5]/scale,color=color,label=r,lw=1.8)
for ax,title in zip(axes,['Number of modeled polities','Largest polity inside the region (million km²)']):
    ax.set_ylabel(title);ax.grid(axis='y',alpha=.2);ax.spines[['top','right']].set_visible(False)
axes[0].legend();axes[-1].set_xticks([0,299,799,1299,1799,2000],['300 BCE','1 BCE','500 CE','1000 CE','1500 CE','1701 CE'])
fig.suptitle('2,000 simulated years from a partial 300 BCE map\nMedian and middle 80% of 24 histories per region')
fig.savefig(out/'histories.png',dpi=180)
for r,t in d.groupby('region'):
    print(r, t[t.elapsed.isin([0,300,800,1300,1800,2000])].groupby('elapsed')[['states','largest_km2']].median().to_dict('index'))
    print('endpoint ranges',t[t.elapsed==2000][['states','largest_km2']].agg(['min','max']))
    print('peak',t.groupby('seed').largest_km2.max().median(), 'start coverage',t.iloc[0].assigned_km2/(t.iloc[0].assigned_km2+t.iloc[0].unassigned_km2))
